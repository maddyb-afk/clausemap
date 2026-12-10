import unittest

from scripts.prepare_development_cases import select_cases


class PrepareDevelopmentCasesTests(unittest.TestCase):
    def test_selects_unvalidated_case_without_inventing_context(self):
        manifest = [{
            "document_id": "doc-1", "document_title": "Agreement", "agreement_type": "services",
            "source_kind": "sec_edgar", "governing_law": "unknown", "provenance_cluster_id": "cluster-1",
            "duplicate_of_document_id": "none_identified", "document_nature": "executed_agreement_candidate",
        }]
        spans = [{
            "span_id": "span-1", "document_id": "doc-1", "section_ref": "Confidentiality",
            "category_ids": "|confidentiality|", "text": "Confidential information must be protected.",
        }]
        taxonomy = {"categories": [{"id": "confidentiality"}]}
        cues = {"categories": {"confidentiality": ["confidential information"]}}
        cases = select_cases(manifest, spans, taxonomy, cues)
        case = cases[0][0]
        self.assertEqual(case["case_review_status"], "machine_draft_unvalidated")
        self.assertIn("to_be_confirmed", case["matter_context"]["negotiating_position"])
        self.assertEqual(case["excluded_documents"][0]["reason"], "query_document")


if __name__ == "__main__":
    unittest.main()
