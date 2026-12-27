import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.index import build_index, search  # noqa: E402
from clausemap.input import extract_pasted_text, prepare_input  # noqa: E402
from clausemap.recommendation import RecommendationError, finalize_recommendation, report_title  # noqa: E402


class RecommendationTests(unittest.TestCase):
    def make_fixture(self, root, execution_status="executed"):
        documents = root / "corpus/documents"
        documents.mkdir(parents=True)
        source = documents / "public.md"
        source.write_text(
            "12. ASSIGNMENT\n\nNeither party may assign this Agreement without consent, except to an Affiliate in connection with a reorganization.",
            encoding="utf-8",
        )
        manifest = root / "manifest.csv"
        fields = [
            "document_id", "file_name", "document_title", "agreement_type", "source_kind",
            "execution_status", "governing_law", "source_url", "source_file_hash_sha256",
            "provenance_cluster_id", "extraction_status",
        ]
        with manifest.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerow({
                "document_id": "public-1", "file_name": source.name, "document_title": "Public Services Agreement",
                "agreement_type": "services_agreement", "source_kind": "sec_edgar", "execution_status": execution_status,
                "governing_law": "Delaware", "source_url": "https://example.com/public",
                "source_file_hash_sha256": "source-hash", "provenance_cluster_id": "cluster-1",
                "extraction_status": "success",
            })
        database = root / "index.sqlite"
        build_index(
            root, manifest, ROOT / "taxonomy/clause-categories.v1.json", ROOT / "taxonomy/search-cues.v1.json",
            database, root / "spans.jsonl", root / "canonical", root / "coverage.json",
        )
        prepared = prepare_input(
            extract_pasted_text("9. ASSIGNMENT\n\nCustomer may not assign this Agreement without Supplier consent."),
            "assignment", ROOT / "taxonomy/clause-categories.v1.json", ROOT / "taxonomy/search-cues.v1.json",
            agreement_type="services_agreement", represented_party="Customer", commercial_role="buyer",
            governing_law="Delaware", preferred_outcome="permit affiliate assignment",
            acceptable_fallback="consent not unreasonably withheld", precedent_policy="executed_only",
        )
        match = search(database, "assignment", "assign consent", limit=1)[0]
        quote_start = match["text"].index("Neither party")
        quote_end = len(match["text"])
        analysis = {
            "schema_version": "1.0.0", "model_output_status": "provisional_unvalidated",
            "category_id": "assignment",
            "current_provision": {"input_span_id": "input-span-0000", "summary": "Supplier consent is required."},
            "precedents": [{
                "span_id": match["span_id"], "quote_start": quote_start, "quote_end": quote_end,
                "comparability_explanation": "Same agreement type and assignment issue.",
                "material_differences": "The public clause includes an affiliate exception.",
                "confidence": "medium", "caveats": ["Machine-classified source metadata."],
                "orientation_components": [{
                    "issue": "affiliate transfer", "orientation": "favours_represented_party",
                    "textual_basis": "Affiliate transfers are excepted.",
                    "alignment_with_confirmed_position": "Aligns with the requested outcome.",
                }],
            }],
            "abstention_reason": "",
            "drafting_alternatives": {
                name: {"text": text, "supporting_span_ids": [match["span_id"]]}
                for name, text in {
                    "preferred_position": "Customer may assign to an Affiliate without consent.",
                    "moderate_fallback": "Consent is not required for an internal reorganization.",
                    "minimal_amendment": "Consent will not be unreasonably withheld.",
                }.items()
            },
            "adaptation": {
                "selected_precedent_span_id": match["span_id"],
                "proposed_revision": "Customer may assign this Agreement to an Affiliate without Supplier consent.",
                "drafting_rationale": "Adds the confirmed affiliate-transfer exception.",
                "negotiation_notes": "Explain that internal reorganizations do not change operational risk.",
            },
            "human_review_flags": ["Confirm Affiliate definition."], "assumptions": [],
            "limitations": "Public precedent and model analysis require lawyer review.",
        }
        return database, prepared, analysis, match

    def test_finalizer_injects_exact_quote_and_exports_audit_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, match = self.make_fixture(root)
            output = root / "run"
            result = finalize_recommendation(prepared, analysis, database, output)
            self.assertEqual(result["precedents"][0]["exact_quote"], match["text"][analysis["precedents"][0]["quote_start"]:])
            self.assertEqual(
                {"recommendation.json", "recommendation.md", "redline.diff", "review_log.json", "sources.json"},
                {path.name for path in output.iterdir()},
            )
            self.assertIn("Source quotations below were inserted from stored spans", (output / "recommendation.md").read_text())
            sources = json.loads((output / "sources.json").read_text())
            self.assertEqual(sources["sources"][0]["span_id"], match["span_id"])

    def test_offsets_inside_a_sentence_are_widened_to_the_whole_sentence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, match = self.make_fixture(root)
            start = match["text"].index("ay assign this Agreement without con")
            analysis["precedents"][0].update(quote_start=start, quote_end=start + 36)
            result = finalize_recommendation(prepared, analysis, database, root / "run")
            precedent = result["precedents"][0]
            self.assertTrue(precedent["exact_quote"].startswith("Neither party may assign"))
            self.assertTrue(precedent["exact_quote"].endswith("reorganization."))
            self.assertEqual(match["text"][precedent["quote_start"]:precedent["quote_end"]], precedent["exact_quote"])
            self.assertEqual(precedent["source_end_offset"] - precedent["source_start_offset"], len(precedent["exact_quote"]))

    def test_finalizer_rejects_a_quotation_too_short_to_mean_anything(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, match = self.make_fixture(root)
            start = match["text"].index("assign")
            analysis["precedents"][0].update(quote_start=start, quote_end=start + 6)
            with self.assertRaisesRegex(RecommendationError, "too short"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_unknown_drafting_alternatives_are_not_printed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            analysis["drafting_alternatives"]["x\n\n## Planted heading"] = {"text": "planted", "supporting_span_ids": []}
            result = finalize_recommendation(prepared, analysis, database, root / "run")
            self.assertEqual(set(result["drafting_alternatives"]),
                             {"preferred_position", "moderate_fallback", "minimal_amendment"})
            self.assertNotIn("Planted", (root / "run/recommendation.md").read_text(encoding="utf-8"))

    def test_finalizer_rejects_invalid_quote_offsets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            analysis["precedents"][0]["quote_end"] = 999999
            with self.assertRaises(RecommendationError):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_finalizer_rejects_unknown_precedent_span(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            analysis["precedents"][0]["span_id"] = "span-does-not-exist"
            with self.assertRaisesRegex(RecommendationError, "Unknown precedent span"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_model_supplied_quote_text_is_overwritten_by_stored_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, match = self.make_fixture(root)
            analysis["precedents"][0]["exact_quote"] = "Neither party may ever be liable for anything."
            result = finalize_recommendation(prepared, analysis, database, root / "run")
            quote = result["precedents"][0]["exact_quote"]
            self.assertNotIn("ever be liable", quote)
            self.assertIn(quote, match["text"])

    def test_finalizer_rejects_boolean_and_reversed_offsets(self):
        for start, end in ((True, 5), (0, False), (10, 4), (-1, 5), ("0", 5)):
            with self.subTest(start=start, end=end), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                database, prepared, analysis, _ = self.make_fixture(root)
                analysis["precedents"][0]["quote_start"] = start
                analysis["precedents"][0]["quote_end"] = end
                with self.assertRaises(RecommendationError):
                    finalize_recommendation(prepared, analysis, database, root / "run")

    def test_finalizer_rejects_whitespace_only_quote(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, match = self.make_fixture(root)
            gap = match["text"].index("\n\n")
            analysis["precedents"][0]["quote_start"] = gap
            analysis["precedents"][0]["quote_end"] = gap + 2
            with self.assertRaisesRegex(RecommendationError, "whitespace"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_executed_only_policy_rejects_standard_terms_precedent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root, execution_status="not_applicable_standard_terms")
            with self.assertRaisesRegex(RecommendationError, "executed_only"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_unconfirmed_intake_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            prepared["confirmation_required"] = ["governing_law"]
            with self.assertRaisesRegex(RecommendationError, "unconfirmed"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_drafting_alternative_cannot_cite_unincluded_span(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            analysis["drafting_alternatives"]["moderate_fallback"]["supporting_span_ids"] = ["span-elsewhere"]
            with self.assertRaisesRegex(RecommendationError, "not included as a precedent"):
                finalize_recommendation(prepared, analysis, database, root / "run")

    def test_category_mismatch_adds_review_caveat(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            prepared["intake"]["category_id"] = "governing_law"
            analysis["category_id"] = "governing_law"
            result = finalize_recommendation(prepared, analysis, database, root / "run")
            self.assertTrue(any("not tagged as a governing_law" in c for c in result["precedents"][0]["caveats"]))

    def test_titles_lose_page_furniture_but_keep_the_counterparty(self):
        for title, company, expected in (
            ("24 MASTER SERVICES AGREEMENT ∗ BY AND BETWEEN LEVI STRAUSS & CO", "LEVI STRAUSS & CO",
             "LEVI STRAUSS & CO — Master Services Agreement"),
            ("MASTER SERVICES AGREEMENT BETWEEN LIVEWIRE AND CORPTECH", "LiveWire",
             "LiveWire — Master Services Agreement Between Livewire And Corptech"),
            ("2024 Supply Agreement", "Acme", "Acme — 2024 Supply Agreement"),
        ):
            self.assertEqual(report_title({"title": title, "company": company}), expected)

    def test_the_report_shows_the_redline_and_keeps_markup_inert(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database, prepared, analysis, _ = self.make_fixture(root)
            analysis["adaptation"]["proposed_revision"] += " <script>alert(1)</script></ins> [x](http://x)"
            finalize_recommendation(prepared, analysis, database, root / "run")
            report = (root / "run/recommendation.md").read_text(encoding="utf-8")
            redline = report.split("## Redline")[1].split("## Proposed revision")[0]
            self.assertIn("<ins>", redline)
            self.assertNotIn("<script>", redline)
            self.assertNotIn("[x](", redline)
            self.assertEqual(redline.count("<ins>"), redline.count("</ins>"))


if __name__ == "__main__":
    unittest.main()
