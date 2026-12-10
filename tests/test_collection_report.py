import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from report_collection import build_report  # noqa: E402


class CollectionReportTests(unittest.TestCase):
    def test_report_lists_success_failure_and_unattempted(self):
        rows = [
            {"document_id": "a", "document_title": "A", "agreement_type": "services", "source_kind": "sec_edgar", "extraction_status": "success", "source_url": "https://example.com/a", "source_category_label": "one", "audit_flags": ""},
            {"document_id": "b", "document_title": "B", "agreement_type": "unknown", "source_kind": "canonical_web", "extraction_status": "failed", "source_url": "https://example.com/b", "source_category_label": "two", "audit_flags": ""},
            {"document_id": "c", "document_title": "C", "agreement_type": "unknown", "source_kind": "sec_edgar", "extraction_status": "not_attempted", "source_url": "https://example.com/c", "source_category_label": "three", "audit_flags": ""},
        ]
        sources = [{"source_url": "https://example.com/b", "failure_reason": "HTTPError: 403"}]
        report = build_report(rows, sources)
        self.assertIn("Local documents: 1", report)
        self.assertIn("HTTPError: 403", report)
        self.assertIn("Not attempted: 1", report)


if __name__ == "__main__":
    unittest.main()
