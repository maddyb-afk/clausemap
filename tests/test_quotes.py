import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.recommendation import quote_section_ref  # noqa: E402
from clausemap.quotes import (  # noqa: E402
    ANCHORED, CASE_INSENSITIVE, EXACT, LOOSE_METHODS, NORMALIZED, PARTIAL, locate_quote, widen_to_sentences,
)


STORED = (
    "9. LIMITATION OF LIABILITY\n\n"
    "9.1 NEITHER PARTY SHALL BE LIABLE for any indirect or consequential loss.\n\n"
    "9.2 Each party’s total aggregate liability under this Agreement shall not exceed the “Cap Amount”,\n"
    "being the fees paid in the twelve months preceding the claim — except that liability for breach of\n"
    "confidentiality shall not exceed three times those fees, and liability for gross negligence or wilful\n"
    "misconduct is not limited."
)


class NumberTests(unittest.TestCase):
    def test_a_quotation_never_ends_inside_a_number(self):
        from clausemap.quotes import locate_quote
        span = "The cap shall not exceed $1,000,000 in aggregate for all claims under this Agreement."
        located = locate_quote(span, "The cap shall not exceed $1,000")
        self.assertTrue(span[located["start"]:located["end"]].endswith("$1,000,000"))

    def test_a_quotation_never_starts_or_ends_inside_a_hyphenated_word(self):
        from clausemap.quotes import locate_quote
        span = "Licensor grants a non-exclusive and non-transferable license within twenty-four hours of notice."
        located = locate_quote(span, "exclusive and non-transferable license within twenty")
        self.assertEqual(span[located["start"]:located["end"]],
                         "non-exclusive and non-transferable license within twenty-four")


class WholeSentenceTests(unittest.TestCase):
    TEXT = (
        "The Supplier shall not be liable for any loss of profit. Each party's liability is capped at "
        "$2 million in aggregate. Acme Inc. shall pay Beta Corp. the fees in Section 4.2 within 30 days.\n\n"
        "9.2 This cap does not apply to fraud"
    )

    def widened(self, text, phrase, **options):
        start = text.index(phrase)
        new_start, new_end, whole = widen_to_sentences(text, start, start + len(phrase), **options)
        # Widening what is already widened changes nothing.
        self.assertEqual(widen_to_sentences(text, new_start, new_end, **options), (new_start, new_end, whole))
        return text[new_start:new_end], whole

    def test_operative_words_are_shown_in_their_whole_sentence(self):
        self.assertEqual(self.widened(self.TEXT, "be liable for any loss"),
                         ("The Supplier shall not be liable for any loss of profit.", True))
        self.assertEqual(self.widened(self.TEXT, "capped at $2"),
                         ("Each party's liability is capped at $2 million in aggregate.", True))

    def test_abbreviations_and_section_numbers_do_not_end_a_sentence(self):
        self.assertEqual(self.widened(self.TEXT, "pay Beta Corp. the fees"),
                         ("Acme Inc. shall pay Beta Corp. the fees in Section 4.2 within 30 days.", True))

    def test_a_paragraph_break_and_the_end_of_the_passage_are_boundaries(self):
        self.assertEqual(self.widened(self.TEXT, "does not apply"), ("9.2 This cap does not apply to fraud", True))

    def test_whole_sentences_already_selected_are_left_alone(self):
        sentence = "Each party's liability is capped at $2 million in aggregate."
        self.assertEqual(self.widened(self.TEXT, sentence), (sentence, True))

    def test_a_very_long_sentence_is_cut_at_a_semicolon_and_reported(self):
        text = "alpha " * 300 + "; provided that the cap shall not apply to fraud; and " + "omega " * 300
        self.assertEqual(self.widened(text, "the cap shall not apply"),
                         ("provided that the cap shall not apply to fraud;", False))
        unbroken = "alpha " * 300 + "the cap shall not apply " + "omega " * 300
        self.assertEqual(self.widened(unbroken, "the cap shall not apply"), ("the cap shall not apply", False))


class LocateQuoteTests(unittest.TestCase):
    def located(self, quote):
        found = locate_quote(STORED, quote)
        self.assertIsNotNone(found, quote)
        return found, STORED[found["start"]:found["end"]]

    def test_exact_copy_returns_the_same_characters(self):
        quote = "liability for gross negligence or wilful\nmisconduct is not limited."
        found, stored = self.located(quote)
        self.assertEqual(found["method"], EXACT)
        self.assertEqual(stored, quote)

    def test_collapsed_whitespace_and_straight_quotes_resolve_to_stored_text(self):
        quote = (
            'Each party\'s total aggregate liability under this Agreement shall not exceed the "Cap Amount", '
            "being the fees paid in the twelve months preceding the claim - except that liability for breach of "
            "confidentiality shall not exceed three times those fees"
        )
        found, stored = self.located(quote)
        self.assertEqual(found["method"], NORMALIZED)
        self.assertTrue(stored.startswith("Each party’s total"))
        self.assertIn("“Cap Amount”,\nbeing", stored)
        self.assertIn("claim — except", stored)
        self.assertTrue(stored.endswith("three times those fees"))

    def test_changed_case_resolves_to_stored_capitals(self):
        found, stored = self.located("Neither party shall be liable for any indirect or consequential loss.")
        self.assertEqual(found["method"], CASE_INSENSITIVE)
        self.assertEqual(stored, "NEITHER PARTY SHALL BE LIABLE for any indirect or consequential loss.")

    def test_elided_middle_returns_the_continuous_stored_passage(self):
        quote = (
            "Each party’s total aggregate liability under this Agreement shall not exceed [...] "
            "liability for gross negligence or wilful misconduct is not limited."
        )
        found, stored = self.located(quote)
        self.assertEqual(found["method"], ANCHORED)
        self.assertIn(found["method"], LOOSE_METHODS)
        self.assertTrue(stored.startswith("Each party’s total aggregate liability"))
        self.assertTrue(stored.endswith("misconduct is not limited."))
        self.assertIn("three times those fees", stored)

    def test_partly_invented_quote_keeps_only_the_faithful_run(self):
        quote = (
            "The supplier accepts that liability for breach of confidentiality shall not exceed three times "
            "those fees, and liability for gross negligence or fraud is uncapped in every case."
        )
        found, stored = self.located(quote)
        self.assertEqual(found["method"], PARTIAL)
        self.assertIn("confidentiality shall not exceed three times those fees", " ".join(stored.split()))
        self.assertNotIn("fraud", stored)
        self.assertNotIn("supplier accepts", stored)

    def test_wrapping_quote_marks_and_ellipses_are_ignored(self):
        found, stored = self.located("“...misconduct is not limited.”")
        self.assertEqual(stored, "misconduct is not limited.")
        self.assertEqual(found["method"], EXACT)

    def test_text_that_is_not_in_the_span_is_rejected(self):
        self.assertIsNone(locate_quote(STORED, "The Supplier shall indemnify the Customer against all losses."))
        self.assertIsNone(locate_quote(STORED, ""))
        self.assertIsNone(locate_quote(STORED, None))
        self.assertIsNone(locate_quote("", "anything"))

    def test_offsets_never_cut_a_word(self):
        found, stored = self.located("ggregate liability under this Agreement shall not excee")
        self.assertEqual(stored, "aggregate liability under this Agreement shall not exceed")
        self.assertEqual(found["method"], EXACT)


class QuoteSectionTests(unittest.TestCase):
    SPAN = {
        "section_ref": "9.5 Supplier's breach of this Agreement.",
        "text": (
            "9.5 Supplier's breach of this Agreement.\n\n5\n\n10.\nLIMITATION OF LIABILITY\n\n"
            "10.1 Neither party is liable for indirect loss, however it arises, whether or not that party was "
            "told that the loss was possible and whether the claim is made in contract or in tort.\n\n"
            "Section 11 - Insurance\n\nSupplier shall insure against the risks listed in the schedule."
        ),
    }

    def test_label_is_the_heading_above_the_quote_not_the_top_of_the_span(self):
        text = self.SPAN["text"]
        self.assertEqual(quote_section_ref(self.SPAN, text.index("10.1 Neither")), "10. LIMITATION OF LIABILITY")
        self.assertEqual(quote_section_ref(self.SPAN, text.index("Supplier shall insure")), "Section 11 - Insurance")
        self.assertEqual(quote_section_ref(self.SPAN, 0), "9.5 Supplier's breach of this Agreement.")

    def test_unlabelled_continuation_text_gets_no_invented_label(self):
        span = {"section_ref": "offset:4100", "text": "and the parties agree that the cap applies to all claims."}
        self.assertEqual(quote_section_ref(span, 4), "")


if __name__ == "__main__":
    unittest.main()
