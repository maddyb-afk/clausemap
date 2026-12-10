import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_corpus_manifest import classify_document, document_id, practice_areas, shingle_set  # noqa: E402


class CorpusManifestTests(unittest.TestCase):
    def test_document_id_is_stable_and_source_specific(self):
        first = document_id("https://example.com/agreement")
        self.assertEqual(first, document_id("https://example.com/agreement"))
        self.assertNotEqual(first, document_id("https://example.com/other"))

    def test_web_source_is_not_treated_as_executed(self):
        result = classify_document(
            {"source_kind": "canonical_web", "agreement_type": "consumer terms"},
            "",
        )
        self.assertEqual(result["agreement_type"], "online_service_terms")
        self.assertEqual(result["execution_status"], "not_applicable_standard_terms")

    def test_opening_text_overrides_discovery_bucket(self):
        result = classify_document(
            {"source_kind": "sec_edgar", "document_title": "Supply Agreement"},
            "Exhibit 10.1 TERMINATION AGREEMENT This agreement terminates the prior supply arrangement.",
        )
        self.assertEqual(result["agreement_type"], "termination_agreement")

    def test_standalone_amendment_is_flagged(self):
        result = classify_document(
            {"source_kind": "sec_edgar", "document_title": "Commercialization Agreement"},
            "FOURTH AMENDMENT TO AMENDED AND RESTATED SUPPLY AND COMMERCIALIZATION AGREEMENT",
        )
        self.assertIn("possible_standalone_amendment", result["flags"])

    def test_newer_agreement_types_are_classified_without_changing_older_rules(self):
        def kind(opening, title="Material Contract"):
            result = classify_document({"source_kind": "sec_edgar", "document_title": title}, opening)
            return result["agreement_type"], result["agreement_subtype"]

        self.assertEqual(kind("MASTER SERVICES AGREEMENT between A and B"), ("services", "master_services"))
        self.assertEqual(kind("HOSTING SERVICES AGREEMENT between A and B")[0], "saas_cloud_data")
        self.assertEqual(kind("COLLABORATION AND LICENSE AGREEMENT")[0], "development_collaboration")
        self.assertEqual(kind("MUTUAL NON-DISCLOSURE AGREEMENT")[0], "confidentiality_agreement")
        self.assertEqual(kind("POWER PURCHASE AGREEMENT")[0], "energy_construction")
        self.assertEqual(kind("TRADEMARK LICENSE AGREEMENT")[0], "brand_content_license")
        self.assertEqual(kind("SOFTWARE LICENSE AGREEMENT"), ("technology_license", "software_license"))
        self.assertEqual(kind("SUPPLY AGREEMENT"), ("supply_manufacturing", "supply"))
        self.assertEqual(kind("ADMINISTRATIVE SERVICES AGREEMENT"), ("services", "services"))

    def test_every_source_category_declares_a_known_practice_area(self):
        areas = practice_areas(ROOT)
        self.assertEqual(areas["corporate_transactions_alliances"], "corporate")
        self.assertEqual(areas["services_outsourcing"], "commercial")
        self.assertEqual(areas["technology_service_agreements"], "commercial")
        self.assertLessEqual(set(areas.values()), {"commercial", "corporate"})

    def test_sampled_shingles_still_separate_duplicates_from_different_texts(self):
        base = " ".join(f"clause {n} the supplier shall deliver goods number {n} on time" for n in range(900))
        near = base.replace("number 450", "number four hundred and fifty")
        other = " ".join(f"section {n} the licensee may use software release {n} worldwide" for n in range(900))
        a, b, c = shingle_set(base), shingle_set(near), shingle_set(other)
        self.assertLess(len(a), 2_000)  # sampled, not every shingle
        self.assertGreater(len(a & b) / len(a | b), 0.9)
        self.assertLess(len(a & c) / len(a | c), 0.05)
        self.assertEqual(shingle_set("only a few words here in this short text"), shingle_set("only a few words here in this short text"))


if __name__ == "__main__":
    unittest.main()
