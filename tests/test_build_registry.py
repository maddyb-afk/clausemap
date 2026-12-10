import sys
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_registry import build, selected  # noqa: E402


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

    def test_audit_rejections_and_refiling_apply_to_existing_sources(self):
        def source(name, category="ip_technology_licenses", title="Agreement"):
            return {
                "company": name, "document_title": title, "agreement_type": "agreement",
                "contract_category": category, "source_kind": "sec_edgar",
                "source_url": f"https://www.sec.gov/Archives/{name}.htm", "sec_filing_date": "2026-01-01",
            }
        existing = [source("kept"), source("amendment"), source("refiled")]
        candidates = [
            dict(source("kept"), selection_status="selected_auto_unvalidated"),
            dict(source("amendment"), selection_status="rejected"),
            dict(source("refiled", "services_outsourcing", "Transition Services Agreement"),
                 selection_status="selected_auto_unvalidated"),
        ]
        rows = {row["company"]: row for row in build([], candidates, per_category=5, existing_rows=existing)}
        self.assertEqual(set(rows), {"kept", "refiled"})
        self.assertEqual(rows["refiled"]["contract_category"], "services_outsourcing")
        self.assertEqual(rows["refiled"]["document_title"], "Transition Services Agreement")

    def test_regulator_agreements_join_the_published_sources_unless_rejected(self):
        regulator = [
            {"company": "Regulator", "document_title": "Model Listing Agreement", "agreement_type": "standard agreement",
             "contract_category": "capital_markets_standard_forms", "source_kind": "regulator_web",
             "source_url": "https://regulator.example/listing.pdf", "selection_status": "selected_auto_unvalidated"},
            {"company": "Regulator", "document_title": "Amendments to the Listing Agreement", "agreement_type": "standard agreement",
             "contract_category": "capital_markets_standard_forms", "source_kind": "regulator_web",
             "source_url": "https://regulator.example/amendment.pdf", "selection_status": "rejected"},
        ]
        rows = build(selected(regulator), [], per_category=5)
        self.assertEqual([row["source_url"] for row in rows], ["https://regulator.example/listing.pdf"])
        self.assertEqual(rows[0]["source_kind"], "regulator_web")
        # A later run keeps the regulator row exactly once.
        again = build(selected(regulator), [], per_category=5, existing_rows=rows)
        self.assertEqual(len(again), 1)


if __name__ == "__main__":
    unittest.main()
