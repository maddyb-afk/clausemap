import sys
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_registry import build  # noqa: E402


class BuildRegistryTests(unittest.TestCase):
    def test_caps_each_sec_category_and_rejects_rows(self):
        web = [{
            "company": "Web Co", "document_title": "Terms", "agreement_type": "terms",
            "contract_category": "technology_service_agreements", "source_kind": "canonical_web",
            "source_url": "https://example.com/terms",
        }]
        candidates = []
        for category in ("ip_technology_licenses", "supply_procurement_manufacturing"):
            for index in range(4):
                candidates.append({
                    "company": f"Company {category} {index}",
                    "document_title": "Agreement", "agreement_type": "agreement",
                    "contract_category": category, "source_kind": "sec_edgar",
                    "source_url": f"https://www.sec.gov/Archives/{category}/{index}.htm",
                    "sec_filing_date": f"2026-01-0{index + 1}",
                    "selection_status": "rejected" if index == 0 else "selected_auto_unvalidated",
                })
        rows = build(web, candidates, per_category=2)
        counts = Counter(row["contract_category"] for row in rows)
        self.assertEqual(counts["technology_service_agreements"], 1)
        self.assertEqual(counts["ip_technology_licenses"], 2)
        self.assertEqual(counts["supply_procurement_manufacturing"], 2)
        self.assertNotIn("/0.htm", "\n".join(row["source_url"] for row in rows))

    def test_expansion_preserves_existing_sec_sources(self):
        existing = [{
            "company": "Existing", "document_title": "Agreement", "agreement_type": "agreement",
            "contract_category": "ip_technology_licenses", "source_kind": "sec_edgar",
            "source_url": "https://www.sec.gov/Archives/existing.htm",
        }]
        candidates = [{
            "company": "New", "document_title": "Agreement", "agreement_type": "agreement",
            "contract_category": "ip_technology_licenses", "source_kind": "sec_edgar",
            "source_url": "https://www.sec.gov/Archives/new.htm", "sec_filing_date": "2026-01-01",
            "selection_status": "selected_auto_unvalidated",
        }]
        rows = build([], candidates, per_category=2, existing_rows=existing)
        self.assertEqual(
            {row["source_url"] for row in rows},
            {"https://www.sec.gov/Archives/existing.htm", "https://www.sec.gov/Archives/new.htm"},
        )


if __name__ == "__main__":
    unittest.main()
