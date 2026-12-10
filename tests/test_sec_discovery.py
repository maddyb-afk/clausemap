import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from discover_sec_contracts import (  # noqa: E402
    classify_text,
    company_name,
    extract_accession,
    extract_cik,
    extract_hit_document,
    parse_filing_index,
    title_exclusion_reason,
    title_matches,
    valid_user_agent,
)


class SecDiscoveryTests(unittest.TestCase):
    def test_user_agent_requires_name_and_email(self):
        self.assertTrue(valid_user_agent("ClauseMap maintainer@example.com"))
        self.assertFalse(valid_user_agent("maintainer@example.com"))
        self.assertFalse(valid_user_agent("DealBrief"))

    def test_extracts_hit_metadata(self):
        hit = {
            "_id": "0001234567-26-000001:example.htm",
            "_source": {
                "ciks": ["0001234567"],
                "display_names": ["Example Corp. (CIK 0001234567)"],
            },
        }
        self.assertEqual(extract_accession(hit), "0001234567-26-000001")
        self.assertEqual(extract_cik(hit), "1234567")
        self.assertEqual(company_name(hit), "Example Corp.")
        self.assertEqual(extract_hit_document(hit), "example.htm")

    def test_parses_only_exhibit_10_documents(self):
        html = b"""
        <table class="tableFile">
          <tr><td>1</td><td>Supply Agreement</td><td><a href="supply.htm">supply.htm</a></td><td>EX-10.1</td><td>10 KB</td></tr>
          <tr><td>2</td><td>Press release</td><td><a href="release.htm">release.htm</a></td><td>EX-99.1</td><td>5 KB</td></tr>
        </table>
        """
        rows = parse_filing_index(html, "https://www.sec.gov/Archives/example-index.html")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["type"], "EX-10.1")
        self.assertEqual(rows[0]["url"], "https://www.sec.gov/Archives/supply.htm")

    def test_corporate_category_can_include_exhibit_2(self):
        html = b"""
        <table class="tableFile">
          <tr><td>1</td><td>Merger Agreement</td><td><a href="merger.htm">merger.htm</a></td><td>EX-2.1</td><td>50 KB</td></tr>
          <tr><td>2</td><td>Other Contract</td><td><a href="other.htm">other.htm</a></td><td>EX-10.1</td><td>20 KB</td></tr>
        </table>
        """
        rows = parse_filing_index(
            html,
            "https://www.sec.gov/Archives/example-index.html",
            ("EX-2", "EX-10"),
        )
        self.assertEqual([row["type"] for row in rows], ["EX-2.1", "EX-10.1"])

    def test_category_match_is_phrase_based(self):
        category = {"match_phrases": ["supply agreement"]}
        self.assertTrue(classify_text(category, "", "This Supply Agreement is made on January 1."))
        self.assertFalse(classify_text(category, "", "The supplier may provide products."))

    def test_rejects_standalone_amendments_and_deep_mentions(self):
        category = {"match_phrases": ["software license agreement"]}
        self.assertFalse(classify_text(
            category,
            "Second Amendment to Credit Agreement",
            "Software License Agreement " + ("terms " * 2_000),
        ))
        self.assertFalse(classify_text(
            category,
            "Credit Agreement",
            ("credit terms " * 600) + "Software License Agreement",
        ))
        self.assertTrue(classify_text(
            category,
            "Amended and Restated Software License Agreement",
            "Amended and Restated Software License Agreement",
        ))

    def test_title_must_match_category(self):
        category = {"title_phrases": ["license agreement"]}
        self.assertTrue(title_matches(category, "Exclusive Software License Agreement"))
        self.assertFalse(title_matches(category, "Distribution Agreement"))

    def test_title_exclusions_are_narrow(self):
        sales = {"id": "sales_distribution_commercialization"}
        supply = {"id": "supply_procurement_manufacturing"}
        self.assertIn("securities", title_exclusion_reason(sales, "Amended and Restated Equity Distribution Agreement"))
        self.assertIn("standalone amendment", title_exclusion_reason(supply, "3 TO AMENDED AND RESTATED SUPPLY AGREEMENT"))
        self.assertIn("standalone amendment", title_exclusion_reason(supply, "Second Amendment to Supply Agreement"))
        self.assertIsNone(title_exclusion_reason(supply, "Amended and Restated Supply Agreement"))


if __name__ == "__main__":
    unittest.main()
