import unittest

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.canonical import (  # noqa: E402
    PIPELINE_VERSION,
    canonicalize,
    chunk_canonical_text,
    make_span_id,
)


class LongSectionTests(unittest.TestCase):
    def test_every_piece_of_a_long_section_carries_the_section_heading(self):
        body = " ".join(f"Sentence number {n} of the limitation clause continues here." for n in range(200))
        text = canonicalize("10. LIMITATION OF LIABILITY\n\n" + body + "\n\n11. GOVERNING LAW\n\nNew York law applies.")
        pieces = [span for span in chunk_canonical_text(text) if "Sentence number" in span.text]
        self.assertGreater(len(pieces), 1)
        self.assertEqual({span.section_ref for span in pieces}, {"10. LIMITATION OF LIABILITY"})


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
