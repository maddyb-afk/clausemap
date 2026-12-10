import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from report_corpus_audit import build_summary  # noqa: E402


class CorpusAuditReportTests(unittest.TestCase):
    def test_counts_only_unique_potential_gate_documents(self):
        rows = [
            {
                "document_id": "one", "document_title": "One", "extraction_status": "success",
                "source_kind": "sec_edgar", "document_nature": "executed_agreement_candidate",
                "agreement_type": "services", "execution_status": "appears_executed_unverified",
                "completeness_status": "appears_complete_unverified", "duplicate_of_document_id": "none_identified",
                "provenance_cluster_id": "cluster-one", "audit_flags": "sec_filing_exhibit",
            },
            {
                "document_id": "two", "document_title": "Two", "extraction_status": "success",
                "source_kind": "sec_edgar", "document_nature": "executed_agreement_candidate",
                "agreement_type": "services", "execution_status": "appears_executed_unverified",
                "completeness_status": "appears_complete_unverified", "duplicate_of_document_id": "one",
                "provenance_cluster_id": "cluster-one", "audit_flags": "near_or_exact_duplicate",
            },
            {
                "document_id": "three", "document_title": "Three", "extraction_status": "failed",
                "source_kind": "sec_edgar", "document_nature": "unknown", "agreement_type": "unknown",
                "execution_status": "unknown", "completeness_status": "unavailable",
                "duplicate_of_document_id": "none_identified", "provenance_cluster_id": "unknown", "audit_flags": "",
            },
        ]
        result = build_summary(rows)
        self.assertEqual(result["local_documents"], 2)
        self.assertEqual(result["duplicate_documents"], 1)
        self.assertEqual(result["potential_overall_gate"]["machine_potentially_eligible_documents"], 1)
        self.assertEqual(result["potential_overall_gate"]["machine_potentially_eligible_clusters"], 1)
        self.assertEqual(result["failed_or_unattempted_records"], 1)


if __name__ == "__main__":
    unittest.main()
