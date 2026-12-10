import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from discover_sebi_agreements import (  # noqa: E402
    attachment_url, document_title, parse_listing, title_exclusion_reason,
)


LISTING = """
<div class="pagination_inner"><p>1 to 2 of 3 records</p></div>
<table><tbody>
<tr role='row' class='odd'><td>May 25, 2023</td><td><a href='https://www.sebi.gov.in/legal/circulars/may-2023/model-tripartite-agreement_71657.html' title="x">Model Tripartite Agreement between the Issuer Company, Existing Share Transfer Agent and New Share Transfer Agent</a></td></tr>
<tr role='row' class='even'><td>Feb 08, 2012</td><td><a href='/legal/circulars/feb-2012/amendments-to-the-equity-listing-agreement_22127.html'>Amendments to the Equity   Listing Agreement</a></td></tr>
</tbody></table>
"""


class SebiTitleScreenTests(unittest.TestCase):
    def test_whole_agreements_pass(self):
        for title in (
            "Model Tripartite Agreement between the Issuer Company, Existing Share Transfer Agent and New Share Transfer Agent",
            "Listing Agreement for Securitized Debt Instruments",
            "Simplified Listing Agreement for Debt Securities - As Amended till January 07, 2010",
            "Simplification of demat account opening process [Annexure - Rights and Obligations of Beneficial Owners]",
            "Implementation of the SEBI (Stock Brokers and Sub brokers) (Amendment) Regulations, 2003 and format of Model Tripartite Agreement",
        ):
            self.assertIsNone(title_exclusion_reason(title), title)

    def test_amendments_and_commentary_are_rejected_with_a_reason(self):
        cases = {
            "Amendments to the Equity Listing Agreement": "amendment",
            "Simplified Listing Agreement for Debt Securities  Amendments": "amendment",
            "Issues pertaining to primary issuance of debt securities - Amendment to Simplified Debt Listing Agreement": "amendment",
            "Corporate Governance in listed Companies - Clause 49 of the Listing Agreement": "about an agreement",
            "Extension of time limit for implementation of the Model Tripartite Agreement": "about an agreement",
            "Circular on Implementation of the Multilateral Competent Authority Agreement": "between governments",
            "Status of SPVs post conclusion or termination of Concession Agreement": "does not name",
            "Margins for USD-INR contracts": "does not name",
        }
        for title, expected in cases.items():
            self.assertIn(expected, title_exclusion_reason(title) or "", title)


class SebiListingTests(unittest.TestCase):
    def test_rows_are_read_with_absolute_links_and_a_next_page_is_noticed(self):
        rows, more = parse_listing(LISTING)
        self.assertTrue(more)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["circular_date"], "May 25, 2023")
        self.assertEqual(rows[1]["title"], "Amendments to the Equity Listing Agreement")
        self.assertEqual(
            rows[1]["circular_url"],
            "https://www.sebi.gov.in/legal/circulars/feb-2012/amendments-to-the-equity-listing-agreement_22127.html",
        )

    def test_the_last_page_reports_no_more(self):
        _, more = parse_listing(LISTING.replace("1 to 2 of 3", "1 to 2 of 2"))
        self.assertFalse(more)

    def test_the_pdf_a_circular_displays_is_found(self):
        page = "<iframe src='../../../web/?file=/sebi_data/attachdocs/1288155506095.pdf' width='100%'></iframe>"
        self.assertEqual(attachment_url(page), "https://www.sebi.gov.in/sebi_data/attachdocs/1288155506095.pdf")
        absolute = "<iframe src='../../../web/?file=https://www.sebi.gov.in/sebi_data/attachdocs/may-2023/1685019568224.pdf'>"
        self.assertEqual(attachment_url(absolute), "https://www.sebi.gov.in/sebi_data/attachdocs/may-2023/1685019568224.pdf")
        self.assertIsNone(attachment_url("<a href='/sebi_data/commondocs/cir3120044_h.html'>Annexure</a>"))

    def test_the_document_title_names_the_circular_and_its_date(self):
        self.assertEqual(
            document_title("Simplification of demat account opening process [Annexure - Rights and Obligations]", "Dec 04, 2013"),
            "Simplification of demat account opening process (SEBI circular, Dec 04, 2013)",
        )


if __name__ == "__main__":
    unittest.main()
