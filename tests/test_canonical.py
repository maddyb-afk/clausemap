import unittest

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.canonical import (  # noqa: E402
    NEAR_HEADING_CHARS,
    PIPELINE_VERSION,
    canonicalize,
    chunk_canonical_text,
    make_span_id,
)


class LongSectionTests(unittest.TestCase):
    def _pieces(self, sentences):
        body = " ".join(f"Sentence number {n} of the limitation clause continues here." for n in range(sentences))
        text = canonicalize("10. LIMITATION OF LIABILITY\n\n" + body + "\n\n11. GOVERNING LAW\n\nNew York law applies.")
        return [span for span in chunk_canonical_text(text) if "Sentence number" in span.text]

    def test_pieces_near_the_heading_carry_the_section_heading(self):
        pieces = self._pieces(120)
        self.assertGreater(len(pieces), 1)
        self.assertEqual({span.section_ref for span in pieces}, {"10. LIMITATION OF LIABILITY"})

    def test_pieces_far_below_the_heading_are_not_given_it(self):
        pieces = self._pieces(600)
        heading_start = pieces[0].start
        for span in pieces:
            if span.start - heading_start <= NEAR_HEADING_CHARS:
                self.assertEqual(span.section_ref, "10. LIMITATION OF LIABILITY")
            else:
                self.assertEqual(span.section_ref, f"offset:{span.start}")
        self.assertTrue(pieces[-1].section_ref.startswith("offset:"))
        self.assertFalse(any("Sentence number" in span.section_ref for span in pieces))


class CanonicalTextTests(unittest.TestCase):
    def test_normalization_is_reproducible_and_removes_collection_wrapper(self):
        source = "---\nsource_url: https://example.com\n---\n\n# Terms\r\n\r\nConfi-\ndential\u00a0information.\n"
        expected = "# Terms\n\nConfidential information.\n"
        self.assertEqual(canonicalize(source), expected)
        self.assertEqual(canonicalize(source), canonicalize(source))

    def test_spans_are_exact_slices_with_stable_ids(self):
        text = canonicalize("# One\n\nFirst paragraph.\n\n# Two\n\nSecond paragraph.\n")
        spans = chunk_canonical_text(text, max_chars=30)
        self.assertGreaterEqual(len(spans), 2)
        for span in spans:
            self.assertEqual(text[span.start:span.end], span.text)
            self.assertEqual(
                make_span_id("doc-1", span.start, span.end),
                make_span_id("doc-1", span.start, span.end),
            )
        self.assertEqual(PIPELINE_VERSION, "clausemap-canonical-v1")

    def test_markdown_and_plain_numbered_headings_create_clause_sized_spans(self):
        text = canonicalize(
            "Preamble text.\n\n## 1. Fees\n\nFees are due monthly.\n\n"
            "2. CONFIDENTIALITY\n\nEach party protects information.\n\n"
            "3. ordinary sentence that is not a heading because it does not begin uppercase.\n"
        )
        spans = chunk_canonical_text(text)
        self.assertEqual(len(spans), 3)
        self.assertEqual(spans[1].section_ref, "1. Fees")
        self.assertEqual(spans[2].section_ref, "2. CONFIDENTIALITY")


if __name__ == "__main__":
    unittest.main()
