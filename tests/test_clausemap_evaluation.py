import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.evaluation import calculate_metrics, validate_case_splits  # noqa: E402


class ClauseMapEvaluationTests(unittest.TestCase):
    def test_no_metrics_are_reported_without_lawyer_validation(self):
        result = calculate_metrics([{"legal_review_status": "machine_draft_unvalidated"}])
        self.assertEqual(result["status"], "no_lawyer_validated_labels")
        self.assertIsNone(result["metrics"])

    def test_top_three_and_citation_metrics_use_validated_labels_only(self):
        label = {
            "legal_review_status": "lawyer_validated",
            "result_assessments": [
                {"rank": 1, "lawyer_useful": False, "citation_exact": True, "category_correct": True, "unsupported_citation": False,
                 "orientation_assessments": [{"correct": False}]},
                {"rank": 2, "lawyer_useful": True, "citation_exact": True, "category_correct": True, "unsupported_citation": False,
                 "orientation_assessments": [{"correct": True}]},
            ],
            "keyword_baseline_assessments": [{"rank": 1, "lawyer_useful": False}],
            "expected_abstention": False, "actual_abstention": False,
            "output_schema_valid": True, "seconds_to_first_useful_precedent": 42,
        }
        result = calculate_metrics([label])
        self.assertEqual(result["metrics"]["top3_lawyer_useful_rate"], 1.0)
        self.assertEqual(result["metrics"]["keyword_baseline_top3_lawyer_useful_rate"], 0.0)
        self.assertEqual(result["metrics"]["exact_citation_accuracy"], 1.0)
        self.assertEqual(result["metrics"]["issue_orientation_accuracy"], 0.5)

    def test_split_validator_rejects_cluster_leakage(self):
        cases = [
            {"case_id": "dev", "split": "development", "query_provenance_cluster_id": "cluster-a"},
            {
                "case_id": "final", "split": "final_test", "query_provenance_cluster_id": "cluster-a",
                "query_document_id": "doc-2", "excluded_documents": [
                    {"document_id": "doc-2", "reason": "query_document"},
                    {"document_id": "doc-1", "reason": "same_provenance_cluster"},
                ],
            },
        ]
        errors = validate_case_splits(cases)
        self.assertTrue(any("both splits" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
