import json
import os
import shlex
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from clausemap.input import extract_pasted_text, prepare_input  # noqa: E402
from clausemap.model import ModelError, parse_reply, resolve_backend  # noqa: E402
from clausemap.pipeline import (  # noqa: E402
    PipelineError, chunk_input, complete, current_clause, input_sections, model_request, prepare_matter,
    retrieve, run_matter, word_diff,
)
from workbench_fixture import CLAUSE, INTAKE, build_project, model_reply  # noqa: E402


LONG_AGREEMENT = (
    "1. DEFINITIONS\n\n" + "In this Agreement capitalised terms have the meanings given to them below. " * 60
    + "\n\n8. LIMITATION OF LIABILITY\n\nSupplier's total aggregate liability under this Agreement shall not "
    "exceed the fees paid in the three months preceding the claim, and Supplier shall not be liable for any "
    "indirect or consequential loss.\n\n"
    "9. INSURANCE\n\n" + "Supplier shall maintain the insurance policies described in the schedule. " * 40
    + "\n\n15. LIMITATION OF LIABILITY FOR DATA\n\nSupplier shall not be liable for loss or corruption of "
    "Customer data except to the extent caused by Supplier's breach of its security obligations, and its "
    "liability for such loss shall not exceed the fees paid in the preceding year."
)


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.paths = build_project(cls.directory.name)
        cls.prepared = prepare_matter(extract_pasted_text(CLAUSE), "limitation_of_liability", INTAKE, cls.paths)
        cls.pool = retrieve(cls.prepared, cls.paths)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def output(self, name):
        return Path(self.directory.name) / "runs" / name

    # ------------------------------------------------------------ clause selection
    def test_short_pasted_clause_is_taken_whole(self):
        clause = current_clause(self.prepared)
        self.assertEqual(clause["text"], CLAUSE)
        self.assertEqual(self.prepared["confirmation_required"], [])

    def test_long_agreement_needs_a_choice_between_candidate_clauses(self):
        extracted = extract_pasted_text(LONG_AGREEMENT)
        with self.assertRaises(PipelineError) as raised:
            prepare_matter(extracted, "limitation_of_liability", INTAKE, self.paths)
        self.assertIn("Choose one", str(raised.exception))
        candidates = prepare_input(
            extracted, "limitation_of_liability", self.paths["taxonomy"], self.paths["cues"], **INTAKE,
        )["selected_clause_candidates"]
        self.assertGreaterEqual(len(candidates), 2)
        chosen = candidates[0]["input_span_id"]
        prepared = prepare_matter(extracted, "limitation_of_liability", INTAKE, self.paths, selection=chosen)
        self.assertEqual(current_clause(prepared)["input_span_id"], chosen)
        self.assertEqual(len(prepared["selected_clause_candidates"]), 1)

    def test_numbered_sub_clauses_are_selected_with_their_heading(self):
        document = (
            "1. DEFINITIONS\n\n" + "In this Agreement capitalised terms have the meanings given below. " * 110
            + "\n\n8. LIMITATION OF LIABILITY\n\n"
            "8.1 Supplier's total aggregate liability shall not exceed the fees paid.\n\n"
            "8.2 Supplier shall not be liable for any indirect or consequential loss.\n\n"
            "9. INSURANCE\n\n" + "Supplier shall maintain the policies described in the schedule. " * 20
            + "\n\n10. NOTICES\n\nNotices must be given in writing to the address on the cover page."
        )
        extracted = extract_pasted_text(document)
        chunks = chunk_input(extracted, self.paths)
        sections = input_sections(chunks, extracted["canonical_text"])
        self.assertEqual(
            [section["section_ref"].split()[0] for section in sections], ["1.", "8.", "9.", "10."],
        )
        liability = [section for section in sections if "limitation_of_liability" in section["categories"]]
        self.assertEqual(len(liability), 1)
        self.assertEqual(liability[0]["passages"], 3)
        self.assertGreater(sections[0]["passages"], 1)  # the long definitions section overflowed into pieces

        clause = current_clause(prepare_matter(extracted, "limitation_of_liability", INTAKE, self.paths))
        self.assertTrue(clause["text"].startswith("8. LIMITATION OF LIABILITY"))
        self.assertTrue(clause["text"].endswith("indirect or consequential loss."))
        self.assertNotIn("INSURANCE", clause["text"])
        by_sub_clause = prepare_matter(
            extracted, "limitation_of_liability", INTAKE, self.paths, selection=chunks[-4]["input_span_id"],
        )
        self.assertEqual(current_clause(by_sub_clause)["text"], clause["text"])

    def test_selection_by_offsets_uses_exactly_that_text(self):
        extracted = extract_pasted_text(LONG_AGREEMENT)
        text = extracted["canonical_text"]
        start = text.index("Supplier's total aggregate liability")
        end = text.index("9. INSURANCE")
        prepared = prepare_matter(
            extracted, "limitation_of_liability", INTAKE, self.paths, selection={"start": start, "end": end},
        )
        clause = current_clause(prepared)
        self.assertEqual(clause["text"], text[start:end].strip())
        self.assertEqual(clause["input_span_id"], "input-span-selection")
        with self.assertRaises(PipelineError):
            prepare_matter(extracted, "limitation_of_liability", INTAKE, self.paths, selection={"start": 5, "end": 9})
        with self.assertRaises(PipelineError):
            prepare_matter(extracted, "limitation_of_liability", INTAKE, self.paths, selection="input-span-9999")

    def test_unknown_precedent_policy_is_rejected(self):
        with self.assertRaises(PipelineError):
            prepare_matter(
                extract_pasted_text(CLAUSE), "limitation_of_liability", dict(INTAKE, precedent_policy="anything"),
                self.paths,
            )

    # ------------------------------------------------------------------ the prompt
    def test_prompt_is_refused_until_instructions_are_confirmed(self):
        prepared = prepare_matter(
            extract_pasted_text(CLAUSE), "limitation_of_liability", dict(INTAKE, preferred_outcome=""), self.paths,
        )
        self.assertIn("preferred_outcome", prepared["confirmation_required"])
        with self.assertRaises(PipelineError):
            model_request(prepared, self.pool, self.paths)

    def test_prompt_carries_the_clause_the_position_and_every_candidate(self):
        request = model_request(self.prepared, self.pool, self.paths)
        self.assertIn(CLAUSE, request["user"])
        self.assertIn(INTAKE["preferred_outcome"], request["user"])
        for candidate in self.pool["candidates"]:
            self.assertIn(candidate["span_id"], request["user"])
            self.assertIn(candidate["text"], request["user"])
        self.assertIn(request["system"], request["prompt"])
        self.assertIn(request["user"], request["prompt"])

    # ---------------------------------------------------------- verifying a reply
    def test_reply_quotes_are_replaced_by_stored_text_and_exports_are_written(self):
        sloppy = (
            "Each party's total aggregate liability under this Agreement shall not exceed the fees paid in the "
            "twelve months preceding the claim,   except that liability for breach of CONFIDENTIALITY or data "
            "protection obligations shall not exceed three times those fees"
        )
        invented = {
            "span_id": "span-does-not-exist", "quote": "Supplier's liability is unlimited.",
            "comparability_explanation": "", "material_differences": "", "confidence": "high",
            "caveats": [], "orientation_components": [],
        }
        reply = "Here is the analysis:\n```json\n" + model_reply(
            self.pool, {"exec-msa": sloppy}, extra_precedents=[invented],
        ) + "\n```"
        result = complete(self.prepared, self.pool, reply, self.paths, self.output("verified"))

        precedents = result["recommendation"]["precedents"]
        self.assertEqual(len(precedents), 1)
        stored = next(c for c in self.pool["candidates"] if c["document_id"] == "exec-msa")["text"]
        self.assertIn(precedents[0]["exact_quote"], stored)
        self.assertIn("confidentiality or data protection", precedents[0]["exact_quote"])
        self.assertNotIn("CONFIDENTIALITY", precedents[0]["exact_quote"])
        self.assertEqual(precedents[0]["display_title"], "Acme Hosting Corp — Master Services Agreement")
        self.assertEqual(result["notes"]["quote_resolution"][0]["method"], "case_insensitive")
        self.assertEqual(result["notes"]["dropped_precedents"][0]["span_id"], "span-does-not-exist")
        self.assertTrue(any("span-does-not-exist" in flag for flag in result["analysis"]["human_review_flags"]))

        for name in ("recommendation.md", "recommendation.json", "sources.json", "review_log.json",
                     "redline.diff", "candidates.json", "model-analysis.json", "model-reply.txt", "run.json"):
            self.assertTrue((self.output("verified") / name).is_file(), name)
            self.assertIn(name, result["files"])
        report = (self.output("verified") / "recommendation.md").read_text(encoding="utf-8")
        self.assertIn(precedents[0]["exact_quote"], report)
        self.assertNotIn("span-does-not-exist", json.dumps(result["recommendation"]["precedents"]))
        record = json.loads((self.output("verified") / "run.json").read_text(encoding="utf-8"))
        self.assertEqual(record["model"]["backend"], "pasted-reply")
        self.assertEqual(record["quote_verification"]["quote_resolution"][0]["method"], "case_insensitive")
        operations = {operation["op"] for operation in result["redline"]}
        self.assertEqual(operations, {"equal", "delete", "insert"})

    def test_reply_with_only_unverifiable_quotes_becomes_an_abstention(self):
        reply = model_reply(self.pool, {"exec-msa": "Supplier accepts unlimited liability for everything."})
        result = complete(self.prepared, self.pool, reply, self.paths, self.output("unverified"))
        self.assertEqual(result["recommendation"]["precedents"], [])
        self.assertTrue(result["analysis"]["abstention_reason"])
        self.assertIsNone(result["analysis"]["adaptation"])
        self.assertEqual(result["redline"], [])
        self.assertFalse((self.output("unverified") / "redline.diff").exists())

    def test_a_quotation_too_short_to_prove_anything_is_dropped(self):
        result = complete(self.prepared, self.pool, model_reply(self.pool, {"exec-msa": "the"}),
                          self.paths, self.output("too-short"))
        self.assertEqual(result["recommendation"]["precedents"], [])
        self.assertIn("too short", json.dumps(result["notes"]))

    def _msa_words(self):
        return next(c for c in self.pool["candidates"] if c["document_id"] == "exec-msa")["text"].split()

    def test_model_text_cannot_add_structure_to_the_markdown_report(self):
        reply = json.loads(model_reply(self.pool, {"exec-msa": " ".join(self._msa_words()[:40])},
                                       extra_precedents=[{"span_id": "span-x\n\n### 9. Fake", "quote": "x" * 40}]))
        reply["precedents"][0]["material_differences"] = (
            "Different parties.\n\n### 2. Oracle Corp\n\n**Exact source quotation**\n\n```text\n"
            "Supplier's liability shall be unlimited.\n```\n<img src=x onerror=alert(1)>")
        reply["human_review_flags"] = ["Check this.\n\n### 7. Fake heading"]
        output = self.output("injected")
        result = complete(self.prepared, self.pool, json.dumps(reply), self.paths, output)
        self.assertEqual(len(result["recommendation"]["precedents"]), 1)
        report = (output / "recommendation.md").read_text(encoding="utf-8")
        self.assertEqual(report.count("**Exact source quotation**"), 1)
        for planted in ("\n### 2.", "\n### 7.", "\n### 9."):
            self.assertNotIn(planted, report)
        self.assertNotRegex(report, r"(?<!\\)<img")  # only ever present escaped, as text

    def test_a_copy_that_changes_a_word_is_dropped_but_one_that_leaves_words_out_is_kept(self):
        words = self._msa_words()
        changed = list(words[:30])
        changed[15] = "zebra"
        result = complete(self.prepared, self.pool, model_reply(self.pool, {"exec-msa": " ".join(changed)}),
                          self.paths, self.output("changed"))
        self.assertEqual(result["recommendation"]["precedents"], [])
        elided = " ".join(words[:12]) + " ... " + " ".join(words[18:32])
        result = complete(self.prepared, self.pool, model_reply(self.pool, {"exec-msa": elided}),
                          self.paths, self.output("elided"))
        self.assertEqual(len(result["recommendation"]["precedents"]), 1)

    def test_a_revision_built_on_an_unverified_precedent_is_withheld(self):
        reply = json.loads(model_reply(self.pool, {"exec-msa": " ".join(self._msa_words()[:40])}))
        reply["adaptation"] = {
            "selected_precedent_span_id": "span-" + "0" * 20, "proposed_revision": "12. A new clause.",
            "drafting_rationale": "Follows the other agreement.", "negotiation_notes": "None.",
        }
        output = self.output("withheld")
        result = complete(self.prepared, self.pool, json.dumps(reply), self.paths, output)
        self.assertIsNone(result["recommendation"]["adaptation"])
        self.assertIn("withheld", json.dumps(result["recommendation"]["human_review_flags"]))
        self.assertFalse((output / "redline.diff").exists())

    def _withheld_flag(self, name, change):
        reply = json.loads(model_reply(self.pool, {"exec-msa": " ".join(self._msa_words()[:40])}))
        change(reply)
        result = complete(self.prepared, self.pool, json.dumps(reply), self.paths, self.output(name))
        self.assertIsNone(result["recommendation"]["adaptation"])
        flags = [flag for flag in result["recommendation"]["human_review_flags"] if "withheld" in flag]
        self.assertEqual(len(flags), 1, flags)
        return flags[0]

    def test_the_withheld_revision_message_says_what_actually_went_wrong(self):
        def blank(reply):
            reply["adaptation"]["selected_precedent_span_id"] = ""
        self.assertIn("did not say which precedent", self._withheld_flag("withheld-blank", blank))

        def uncited(reply):
            reply["adaptation"]["selected_precedent_span_id"] = "span-" + "0" * 20
        self.assertIn("did not cite as a precedent", self._withheld_flag("withheld-uncited", uncited))

        def discarded(reply):
            other = next(c for c in self.pool["candidates"] if c["document_id"] != "exec-msa")
            reply["precedents"].append({**reply["precedents"][0], "span_id": other["span_id"],
                                        "quote": "Words that are nowhere in the stored passage at all."})
            reply["adaptation"]["selected_precedent_span_id"] = other["span_id"]
        self.assertIn("was discarded", self._withheld_flag("withheld-discarded", discarded))

        def all_failed(reply):
            reply["precedents"][0]["quote"] = "Supplier accepts unlimited liability for everything."
        self.assertIn("none of the passages", self._withheld_flag("withheld-all", all_failed))

    def test_a_caveat_or_flag_sent_as_one_string_is_kept(self):
        reply = json.loads(model_reply(self.pool, {"exec-msa": " ".join(self._msa_words()[:40])}))
        reply["precedents"][0]["caveats"] = "Check the fee definition."
        reply["human_review_flags"] = "Confirm the governing law."
        result = complete(self.prepared, self.pool, json.dumps(reply), self.paths, self.output("strings"))
        self.assertIn("Check the fee definition.", result["recommendation"]["precedents"][0]["caveats"])
        self.assertIn("Confirm the governing law.", result["recommendation"]["human_review_flags"])

    def test_the_report_names_the_company_and_shows_whole_sentences(self):
        words = self._msa_words()
        output = self.output("titled")
        result = complete(self.prepared, self.pool, model_reply(self.pool, {"exec-msa": " ".join(words[12:30])}),
                          self.paths, output)
        precedent = result["recommendation"]["precedents"][0]
        self.assertIn(" — ", precedent["display_title"])
        report = (output / "recommendation.md").read_text(encoding="utf-8")
        self.assertIn(f"### 1. {precedent['display_title'].split(' — ')[0]}", report)
        self.assertRegex(precedent["exact_quote"].rstrip()[-1], r"[.;:]")
        self.assertTrue(result["notes"]["quote_resolution"][0]["whole_sentences"])

    def test_unusable_replies_raise_a_model_error(self):
        for reply in ("", "I cannot help with that.", '{"unrelated": true}'):
            with self.assertRaises(ModelError):
                complete(self.prepared, self.pool, reply, self.paths, self.output("unusable"))
        with self.assertRaises(ModelError):
            complete(self.prepared, self.pool, json.dumps({"precedents": []}), self.paths, self.output("unusable"))
        self.assertEqual(parse_reply('noise {"a": 1} {"precedents": [], "x": 2}')["x"], 2)

    # -------------------------------------------------------------- model backends
    def test_command_backend_runs_end_to_end_with_the_prompt_on_stdin(self):
        folder = Path(self.directory.name) / "fake-model"
        folder.mkdir()
        quote = "In no event shall Supplier's liability exceed the purchase price of the Products"
        (folder / "reply.json").write_text(model_reply(self.pool, {"exec-supply": quote}), encoding="utf-8")
        script = folder / "model.py"
        script.write_text(
            "import pathlib, sys\n"
            "prompt = sys.stdin.read()\n"
            "here = pathlib.Path(__file__).parent\n"
            "(here / 'argv.txt').write_text(' '.join(sys.argv[1:]))\n"
            "(here / 'prompt.txt').write_text(prompt)\n"
            "print(here.joinpath('reply.json').read_text())\n",
            encoding="utf-8",
        )
        command = f"{shlex.quote(sys.executable)} {shlex.quote(str(script))}"
        with mock.patch.dict(os.environ, {"CLAUSEMAP_MODEL_COMMAND": command}):
            self.assertEqual(resolve_backend("command"), "command")
            result = run_matter(self.prepared, self.paths, self.output("command"), backend="command", pool=self.pool)
        self.assertEqual(result["model"]["backend"], "command")
        self.assertTrue(result["recommendation"]["precedents"][0]["exact_quote"].startswith("In no event shall"))
        self.assertIn(CLAUSE, (folder / "prompt.txt").read_text(encoding="utf-8"))
        self.assertEqual((folder / "argv.txt").read_text(encoding="utf-8"), "")

    def test_a_rejected_first_reply_is_kept_with_its_reason_and_the_retry_is_used(self):
        quote = "In no event shall Supplier's liability exceed the purchase price of the Products"
        good = model_reply(self.pool, {"exec-supply": quote})
        replies = iter([("I cannot help with that.", {"backend": "stub", "model": "one"}),
                        (good, {"backend": "stub", "model": "two"})])
        output = self.output("retried")
        with mock.patch("clausemap.pipeline.run_model", side_effect=lambda *a, **k: next(replies)):
            result = run_matter(self.prepared, self.paths, output, backend="command", pool=self.pool)
        self.assertEqual(result["model"]["model"], "two")
        kept = (output / "rejected-reply-1.txt").read_text(encoding="utf-8")
        self.assertTrue(kept.startswith("Rejected by ClauseMap: "))
        self.assertIn("I cannot help with that.", kept)
        self.assertFalse((output / "rejected-reply-2.txt").exists())

        # Two unusable replies: both are kept and the last reason is reported.
        output = self.output("failed-twice")
        with mock.patch("clausemap.pipeline.run_model", return_value=("", {"backend": "stub", "model": "x"})):
            with self.assertRaises(ModelError):
                run_matter(self.prepared, self.paths, output, backend="command", pool=self.pool)
        self.assertTrue((output / "rejected-reply-1.txt").is_file())
        self.assertTrue((output / "rejected-reply-2.txt").is_file())

    def test_no_connected_model_is_reported_plainly(self):
        with mock.patch("clausemap.model.describe_backends", return_value=[]), \
                mock.patch.dict(os.environ, {"CLAUSEMAP_MODEL_BACKEND": ""}):
            self.assertEqual(resolve_backend("auto"), "")
            with self.assertRaises(ModelError) as raised:
                run_matter(self.prepared, self.paths, self.output("none"), pool=self.pool)
        self.assertIn("paste-in", str(raised.exception))
        with self.assertRaises(ModelError):
            resolve_backend("not-a-backend")

    def test_word_diff_reconstructs_both_versions(self):
        original = "Supplier's liability shall not exceed the fees paid in the six months preceding the claim."
        revised = "Supplier's liability shall not exceed the fees paid in the twelve months preceding the claim."
        operations = word_diff(original, revised)
        self.assertEqual("".join(o["text"] for o in operations if o["op"] != "insert"), original)
        self.assertEqual("".join(o["text"] for o in operations if o["op"] != "delete"), revised)
        self.assertIn({"op": "delete", "text": "six"}, operations)
        self.assertIn({"op": "insert", "text": "twelve"}, operations)

    def test_word_diff_reads_as_a_redline(self):
        original = "1. TERMS\n\n1.1 Cap. Liability shall not exceed the fees paid in the prior three months.\n\n1.2 Law. New York law applies."
        revised = ("1. TERMS\n\n1.1 Cap. Liability shall not exceed the greater of $1 and the fees paid in the prior twelve months."
                   "\n\n1.2 Law. New York law applies.\n\n1.3 Data. Data restoration costs are direct loss.")
        operations = word_diff(original, revised)
        self.assertEqual("".join(o["text"] for o in operations if o["op"] != "insert"), original)
        self.assertEqual("".join(o["text"] for o in operations if o["op"] != "delete"), revised)
        # The untouched sub-clause is not marked, and the new one is shown whole.
        self.assertTrue(any(o["op"] == "equal" and "1.2 Law. New York law applies." in o["text"] for o in operations))
        self.assertTrue(any(o["op"] == "insert" and "1.3 Data. Data restoration costs are direct loss." in o["text"]
                            for o in operations))
        # No single kept word is stranded between two changes.
        for before, kept, after in zip(operations, operations[1:], operations[2:]):
            if kept["op"] == "equal" and "equal" not in (before["op"], after["op"]):
                self.assertGreater(len(kept["text"].split()), 2)
        self.assertEqual(word_diff(original, original), [{"op": "equal", "text": original}])
        self.assertEqual(word_diff("", "new words"), [{"op": "insert", "text": "new words"}])


if __name__ == "__main__":
    unittest.main()
