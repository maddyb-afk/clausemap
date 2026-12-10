import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_corpus_manifest import classify_document, document_id  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
