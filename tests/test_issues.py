import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from clausemap import model, pipeline  # noqa: E402
from clausemap.issues import PassageMatcher, build_issues, load_synonyms, query_units, split_position  # noqa: E402
from clausemap.retrieval import build_candidate_pool, tokenize  # noqa: E402
from workbench_fixture import CLAUSE, INTAKE, build_project  # noqa: E402

SYNONYMS = ROOT / "taxonomy/legal-synonyms.v1.json"


class IssueTests(unittest.TestCase):
    def setUp(self):
        self.synonyms = load_synonyms(SYNONYMS)

    def units(self, text):
        return set(query_units(text, self.synonyms, tokenize))

    def score(self, wording, passages):
        matcher = PassageMatcher(passages)
        return matcher.score(query_units(wording, self.synonyms, tokenize), range(len(passages)))

    def test_synonym_file_is_well_formed(self):
        concepts = json.loads(SYNONYMS.read_text(encoding="utf-8"))["concepts"]
        self.assertEqual(len({concept["id"] for concept in concepts}), len(concepts))
        for concept in concepts:
            self.assertTrue(concept["label"] and concept["terms"], concept["id"])
            self.assertEqual(len(set(concept["terms"])), len(concept["terms"]), concept["id"])
            for term in concept["terms"]:
                self.assertEqual(term, term.casefold())
                self.assertGreaterEqual(len(term.replace("*", "")), 2)

    def test_a_missing_synonym_file_is_not_fatal(self):
        self.assertEqual(load_synonyms(ROOT / "taxonomy/nothing.json"), ())

    def test_a_position_is_split_into_its_points(self):
        self.assertEqual(
            split_position("cap of 12 months' fees with a fixed floor; carve-outs for confidentiality, IP indemnity, "
                           "and gross negligence or wilful misconduct"),
            ["cap of 12 months' fees", "a fixed floor", "carve-outs for confidentiality", "IP indemnity",
             "gross negligence or wilful misconduct"],
        )
        self.assertEqual(split_position(""), [])

    def test_different_words_for_the_same_point_give_the_same_concepts(self):
        self.assertEqual(self.units("data restoration costs recoverable as direct loss"),
                         self.units("cost of recreating lost data as direct damages"))
        self.assertIn("ip", self.units("IP indemnity"))
        self.assertIn("ip", self.units("intellectual property indemnity"))

    def test_words_must_sit_close_together(self):
        together = "Direct damages include the cost of reloading data."
        apart = "Direct damages are recoverable. " + "The parties shall meet each quarter. " * 40 + "Vendor is reloading paper."
        scores = self.score("data restoration as direct loss", [together, apart])
        self.assertGreater(scores[0][0], scores[1][0])

    def test_offsets_point_into_the_stored_text(self):
        text = "Preliminary words. " * 60 + "The Supplier\nshall pay direct  damages including costs of reloading data."
        _, offset = self.score("data restoration as direct loss", [text])[0]
        self.assertTrue(text[offset:].startswith("direct  damages"))

    def test_the_fallback_joins_the_issue_it_restates(self):
        issues = build_issues(
            {"preferred_outcome": "gross negligence uncapped", "acceptable_fallback": "uncapped gross negligence"},
            "", self.synonyms, tokenize)
        self.assertEqual(len(issues), 1)
        self.assertEqual(len(issues[0]["wordings"]), 2)

    def test_a_position_with_nothing_searchable_gives_no_issues(self):
        self.assertEqual(build_issues({"preferred_outcome": "the, of; and"}, "", self.synonyms, tokenize), [])


class IssueRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.paths = build_project(cls.directory.name)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def prepared(self):
        return {"intake": dict(INTAKE, category_id="limitation_of_liability"), "confirmation_required": [],
                "selected_clause_candidates": [{"text": CLAUSE, "section_ref": "12.", "input_span_id": "i"}]}

    def pool(self, position, limit=1, **options):
        return build_candidate_pool(
            self.paths["database"], self.paths["taxonomy"], self.paths["cues"], "limitation_of_liability", CLAUSE,
            dict(INTAKE, preferred_outcome=position, acceptable_fallback=""), manifest_path=self.paths["manifest"],
            synonyms_path=self.paths["synonyms"], limit=limit, **options)

    def test_every_issue_gets_a_place(self):
        pool = self.pool("twelve months of fees; fraud uncapped; deliberate default", limit=6)
        self.assertEqual([issue["candidates"] > 0 for issue in pool["issues"]], [True, True, True])
        by_document = {candidate["document_id"]: candidate for candidate in pool["candidates"]}
        labels = [issue["label"] for issue in by_document["unknown-license"]["retrieval"]["issues"]]
        self.assertIn("fraud uncapped", labels)
        self.assertTrue(by_document["unknown-license"]["retrieval"]["reasons"][0].startswith("Appears to address"))

    def test_an_issue_nothing_addresses_is_reported(self):
        pool = self.pool("twelve months of fees; insurance proceeds", limit=6)
        self.assertTrue(any("No candidate clearly addresses: insurance proceeds" in text for text in pool["warnings"]))

    def test_supplied_wordings_replace_the_automatic_split(self):
        pool = self.pool("sums we can recover for deceit", limit=6,
                         wordings=[{"issue": "deceit", "wordings": ["fraud", "fraudulent misrepresentation"]}])
        self.assertEqual([issue["label"] for issue in pool["issues"]], ["deceit"])
        self.assertEqual(pool["issues"][0]["candidates"], 1)

    def test_policy_and_cluster_limits_still_apply_to_issue_places(self):
        pool = build_candidate_pool(
            self.paths["database"], self.paths["taxonomy"], self.paths["cues"], "limitation_of_liability", CLAUSE,
            dict(INTAKE, precedent_policy="executed_only", preferred_outcome="fraud uncapped"),
            manifest_path=self.paths["manifest"], synonyms_path=self.paths["synonyms"], per_cluster=1)
        documents = [candidate["document_id"] for candidate in pool["candidates"]]
        self.assertNotIn("unknown-license", documents)
        self.assertEqual(len({candidate["provenance_cluster_id"] for candidate in pool["candidates"]}), len(documents))

    def test_the_prompt_lists_the_issues(self):
        prepared = self.prepared()
        pool = pipeline.retrieve(prepared, self.paths)
        prompt = pipeline.model_request(prepared, pool, self.paths)["user"]
        self.assertIn("<issues>\nissue-1: ", prompt)
        self.assertIn("Appears to address (word match, unchecked): issue-", prompt)

    def test_suggested_wordings_are_requested_without_the_clause_and_used(self):
        reply = json.dumps({"issues": [{"issue": "deceit", "wordings": ["fraud", 7]}, {"wordings": ["x"]}, "junk"]})
        with mock.patch.object(model, "run_model", return_value=(reply, {"backend": "command", "model": "m"})) as call:
            pool = pipeline.retrieve_with_suggestions(self.prepared(), self.paths)
        self.assertNotIn(CLAUSE, call.call_args.args[1])
        self.assertIn(INTAKE["preferred_outcome"], call.call_args.args[1])
        self.assertEqual([(issue["label"], issue["wordings"]) for issue in pool["issues"]], [("deceit", ["deceit", "fraud"])])
        self.assertEqual(pool["wordings_model"]["model"], "m")

    def test_a_failed_suggestion_falls_back_to_the_local_search(self):
        for result in (dict(side_effect=model.ModelError("offline")), dict(return_value=("no json", {}))):
            with mock.patch.object(model, "run_model", **result):
                pool = pipeline.retrieve_with_suggestions(self.prepared(), self.paths)
            self.assertTrue(pool["candidates"])
            self.assertTrue(any("could not suggest other wordings" in text for text in pool["warnings"]))


if __name__ == "__main__":
    unittest.main()
