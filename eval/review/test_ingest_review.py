"""Run from the repository root: python -m unittest eval/review/test_ingest_review.py"""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ingest_review  # noqa: E402

SCHEMA = HERE.parents[1] / "schemas/evaluation-label.schema.json"


def case(case_id, accept):
    return {"case_id": case_id, "accept_case": accept, "expected_abstention": "N",
            "seconds_to_first_useful_precedent": "45", "case_notes": ""}


def row(case_id, system, rank, useful, category="Y", duplicate=""):
    return {"case_id": case_id, "system": system, "rank": str(rank), "span_id": f"span-{system}-{rank}",
            "citation_exact_machine_check": "Y", "same_as_clausemap_rank": duplicate,
            "useful_precedent": useful, "is_correct_category": category, "notes": ""}


class IngestReviewTest(unittest.TestCase):
    def test_accepted_case_becomes_valid_lawyer_label(self):
        reviews = [row("c1", "clausemap", 1, "N"), row("c1", "clausemap", 2, "Y"), row("c1", "clausemap", 3, "N", "N"),
                   row("c1", "keyword_baseline", 1, "", duplicate="1"), row("c1", "keyword_baseline", 2, "N")]
        labels, rejected, skipped, errors = ingest_review.build_labels(
            [case("c1", "Y"), case("c2", "N")], reviews, "Reviewer", "2026-11-29")
        self.assertEqual(errors, [])
        self.assertEqual(rejected, ["c2"])
        self.assertEqual(ingest_review.validate_labels(labels, SCHEMA), [])
        label = labels[0]
        self.assertEqual(label["legal_review_status"], "lawyer_validated")
        self.assertFalse(label["keyword_baseline_assessments"][0]["lawyer_useful"])  # copied from clausemap rank 1
        metrics = ingest_review.calculate_metrics(labels)["metrics"]
        self.assertEqual(metrics["top3_lawyer_useful_rate"], 1.0)
        self.assertEqual(metrics["keyword_baseline_top3_lawyer_useful_rate"], 0.0)
        self.assertAlmostEqual(metrics["category_classification_accuracy"], 2 / 3)

    def test_blank_reviewer_answer_is_rejected(self):
        _, _, _, errors = ingest_review.build_labels(
            [case("c1", "Y")], [row("c1", "clausemap", 1, "")], "Reviewer", "2026-11-29")
        self.assertTrue(any("useful_precedent" in e for e in errors))

    def test_blank_case_decision_requires_allow_partial(self):
        _, _, skipped, errors = ingest_review.build_labels([case("c1", "")], [], "R", "d")
        self.assertTrue(errors)
        _, _, skipped, errors = ingest_review.build_labels([case("c1", "")], [], "R", "d", allow_partial=True)
        self.assertEqual((errors, skipped), ([], ["c1"]))


if __name__ == "__main__":
    unittest.main()
