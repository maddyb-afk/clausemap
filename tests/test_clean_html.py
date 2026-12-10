import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from clean_html import clean_html, slugify  # noqa: E402


class CleanHtmlTests(unittest.TestCase):
    def test_preserves_headings_and_drops_navigation(self):
        body = " ".join(["Customer must pay all undisputed fees within thirty days."] * 120)
        html = f"""
        <html><head><title>Example Terms</title><link rel="canonical" href="https://example.com/terms"></head>
        <body><nav>Home Products Sign in</nav><main><h1>Example Terms</h1>
        <div class="cookie-banner">Accept all cookies</div><h2>4. Payment</h2><p>{body}</p>
        <footer>Privacy Careers</footer></main></body></html>
        """.encode()
        result = clean_html(html, "https://example.com/terms")
        self.assertIn("# Example Terms", result.markdown)
        self.assertIn("## 4. Payment", result.markdown)
        self.assertNotIn("Accept all cookies", result.markdown)
        self.assertNotIn("Home Products", result.markdown)
        self.assertEqual(result.canonical_url, "https://example.com/terms")

    def test_paragraphs_set_in_bare_div_blocks_are_kept_once(self):
        # Many SEC exhibits (for example those produced with Workiva) contain no <p> at all.
        clause = "The Supplier shall deliver the Products to the Buyer in accordance with the forecast. "
        paragraphs = "".join(f"<div><font>{index}. {clause * 3}</font></div>" for index in range(1, 30))
        html = (
            "<html><body><div><div style='text-align:center'><font>SUPPLY AGREEMENT</font></div></div>"
            f"{paragraphs}<div><p>A paragraph inside a block is not repeated.</p></div>"
            "<table><tr><td><div>Cell text stays in its table row</div></td><td>Price</td></tr></table>"
            "</body></html>"
        ).encode()
        result = clean_html(html, "https://example.com/exhibit.htm")
        self.assertIn("SUPPLY AGREEMENT", result.markdown)
        self.assertIn("29. The Supplier shall deliver", result.markdown)
        self.assertEqual(result.markdown.count("A paragraph inside a block is not repeated."), 1)
        self.assertEqual(result.markdown.count("Cell text stays in its table row"), 1)
        self.assertIn("Cell text stays in its table row | Price", result.markdown)
        self.assertEqual(result.markdown.count("17. The Supplier shall deliver"), 1)

    def test_short_extraction_fails_loudly(self):
        with self.assertRaisesRegex(ValueError, "implausibly short"):
            clean_html(b"<html><body><main><p>Too short.</p></main></body></html>", "https://example.com")

    def test_slugify_is_portable(self):
        self.assertEqual(slugify("monday.com — Terms & Conditions"), "monday-com-terms-conditions")

    def test_nested_noise_does_not_invalidate_cleanup(self):
        repeated = "Contract language allocates rights and obligations. " * 120
        html = f"<html><body><main><div class='menu'><span>Nested</span></div><h1>Terms</h1><p>{repeated}</p></main></body></html>".encode()
        result = clean_html(html, "https://example.com/terms")
        self.assertNotIn("Nested", result.markdown)
        self.assertIn("Contract language", result.markdown)


if __name__ == "__main__":
    unittest.main()
