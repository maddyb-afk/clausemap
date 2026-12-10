import sys
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import clean_pdf  # noqa: E402
from clean_pdf import _page_lines, _paragraphs, agreement_start  # noqa: E402


COVER = [
    "CIRCULAR",
    "Sub: Model Listing Agreement for listing of debt securities",
    "1. The full text of the Model Listing Agreement is given at Annexure A. This agreement shall be executed by issuers.",
    "Yours faithfully,",
]
AGREEMENT = [
    "LISTING AGREEMENT FOR DEBT SECURITIES",
    "This agreement made at ________ this ____ day of ______ by ______ (hereinafter called the Issuer).",
    "WHEREAS the Issuer has filed with the Exchange an application for listing its debt securities.",
    "1. The Issuer agrees to comply with the covenants in this agreement.",
]


class PageFurnitureTests(unittest.TestCase):
    def test_page_numbers_letterheads_and_running_headers_are_removed(self):
        pages = [
            f"¼ããÀ¦ããè¾ã ¹ãÆãä¦ã¼ãîãä¦ã\nSecurities and Exchange Board of India\nPage {number} of 4\nClause text on page {number}."
            for number in range(1, 5)
        ]
        lines = [line for page in _page_lines(pages) for line in page if line]
        self.assertEqual(lines, [f"Clause text on page {number}." for number in range(1, 5)])

    def test_ordinary_punctuation_outside_ascii_is_not_mistaken_for_a_letterhead(self):
        lines = _page_lines(["The “Issuer” shall pay ₹10 – no more – per share."])[0]
        self.assertEqual(lines, ["The “Issuer” shall pay ₹10 – no more – per share."])


class ParagraphTests(unittest.TestCase):
    def test_wrapped_lines_are_joined_and_numbered_clauses_start_paragraphs(self):
        page = [
            "1. The Issuer agrees that letters of allotment will be issued simultaneously and that",
            "in the event of its being impossible to issue letters of regret at the same time, a",
            "notice will be published.",
            "2. The Issuer will issue receipts in such forms as prescribed by the Stock Exchange for",
            "all securities deposited with it.",
            "(a) whether for registration or sub-division;",
            "(b) or for exchange.",
        ]
        paragraphs = _paragraphs([page])
        self.assertEqual(len(paragraphs), 4)
        self.assertTrue(paragraphs[0].startswith("1. The Issuer agrees"))
        self.assertTrue(paragraphs[0].endswith("notice will be published."))
        self.assertTrue(paragraphs[2].startswith("(a) whether"))

    def test_a_heading_printed_over_two_lines_stays_one_paragraph(self):
        page = [
            "MODEL TRIPARTITE AGREEMENT BETWEEN THE ISSUER, EXISTING SHARE",
            "TRANSFER AGENT AND NEW SHARE TRANSFER AGENT",
            "This Tripartite Agreement is entered into on this ____ day of ____ between the parties.",
        ]
        paragraphs = _paragraphs([page])
        self.assertEqual(
            paragraphs[0],
            "MODEL TRIPARTITE AGREEMENT BETWEEN THE ISSUER, EXISTING SHARE TRANSFER AGENT AND NEW SHARE TRANSFER AGENT",
        )
        self.assertEqual(len(paragraphs), 2)

    def test_a_sentence_that_runs_over_a_page_break_is_not_split(self):
        wide = "that letters of allotment, acceptance or rights will be serially numbered, printed on good paper and signed"
        pages = [[wide, ""], ["", "by a responsible officer of the Issuer.", "", "Next paragraph begins here and continues for a while."]]
        paragraphs = _paragraphs(pages)
        self.assertEqual(paragraphs[0], wide + " by a responsible officer of the Issuer.")
        self.assertEqual(paragraphs[1], "Next paragraph begins here and continues for a while.")


class AgreementStartTests(unittest.TestCase):
    def test_the_agreement_starts_at_its_title_after_the_covering_circular(self):
        self.assertEqual(agreement_start(COVER + AGREEMENT), len(COVER))

    def test_a_long_title_above_the_opening_words_is_still_the_start(self):
        long_title = "Model Listing Agreement for listing of Indian Depository Receipts issued by " + "issuing companies " * 12
        paragraphs = COVER + ["ANNEXURE A", long_title.strip(), "(IOSCO)."] + AGREEMENT[1:]
        self.assertEqual(agreement_start(paragraphs), len(COVER) + 1)

    def test_a_rights_and_obligations_document_starts_at_its_title(self):
        paragraphs = [
            "b. Rights and Obligations of beneficial owner and depository participant as prescribed by SEBI.",
            "Rights and Obligations of Beneficial Owner and Depository Participant as prescribed by SEBI and Depositories",
            "1. The Beneficial Owner and the Depository Participant shall be bound by the Depositories Act.",
        ]
        self.assertEqual(agreement_start(paragraphs), 1)

    def test_a_circular_that_only_discusses_an_agreement_has_no_start(self):
        self.assertIsNone(agreement_start(COVER + ["2. Stock Exchanges shall amend the Listing Agreement accordingly."]))


class CleanPdfTests(unittest.TestCase):
    def _clean(self, pages, **kwargs):
        with mock.patch.object(clean_pdf, "pdf_pages", return_value=pages):
            return clean_pdf.clean_pdf(b"%PDF-fixture", "https://regulator.example/doc.pdf", **kwargs)

    def test_the_covering_circular_is_dropped_and_the_agreement_kept(self):
        body = "\n".join(f"{number}. The Issuer agrees to covenant number {number} of this agreement in full." for number in range(2, 90))
        pages = ["\n\n".join(COVER) + "\n\nofficer@regulator.example", "\n\n".join(AGREEMENT) + "\n" + body]
        result = self._clean(pages, trim_preamble=True)
        self.assertEqual(result.title, "LISTING AGREEMENT FOR DEBT SECURITIES")
        self.assertTrue(result.markdown.startswith("LISTING AGREEMENT FOR DEBT SECURITIES\n\nThis agreement made at"))
        self.assertNotIn("officer@regulator.example", result.markdown)
        self.assertNotIn("Yours faithfully", result.markdown)
        self.assertRegex(result.sha256, r"^[0-9a-f]{64}$")

    def test_a_scanned_pdf_is_refused_with_a_plain_reason(self):
        with self.assertRaisesRegex(ValueError, "no text layer"):
            self._clean(["", " ", ""])

    def test_a_circular_without_an_agreement_is_refused_when_one_is_required(self):
        pages = ["\n\n".join(COVER) + "\n" + "Stock Exchanges are advised to implement this circular promptly. " * 40]
        with self.assertRaisesRegex(ValueError, "no annexed agreement"):
            self._clean(pages, trim_preamble=True)


if __name__ == "__main__":
    unittest.main()
