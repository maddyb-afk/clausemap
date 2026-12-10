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
