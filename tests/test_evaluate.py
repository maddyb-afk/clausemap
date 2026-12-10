import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from evaluate import score, section_matches  # noqa: E402


class EvaluationTests(unittest.TestCase):
    def test_section_matching_normalizes_punctuation(self):
        self.assertTrue(section_matches("Section 12 — Liability", "12. Liability"))
        self.assertFalse(section_matches("Payment", "Termination"))

    def test_precision_recall_and_citation(self):
        labels = {"case": {"categories": {
            "fees_payment": {"present": True, "section": "4. Payment"},
            "force_majeure": {"present": False, "section": None},
        }}}
        predictions = {"case": {"categories": {
            "fees_payment": {"present": True, "section": "Section 4 Payment"},
            "force_majeure": {"present": True, "section": "Availability"},
        }}}
        result = score(labels, predictions)
        self.assertEqual(result["micro"]["precision"], 0.5)
        self.assertEqual(result["micro"]["recall"], 1.0)
        self.assertEqual(result["citation_section_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()

