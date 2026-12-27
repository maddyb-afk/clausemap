import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "example/index.html"
DEMO = ROOT / "demo/limitation-of-liability"


class ExamplePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PAGE.read_text(encoding="utf-8")
        saved = re.search(r"<script>window\.CLAUSEMAP_SAVED = (\{.*?\});</script>", cls.page, re.DOTALL)
        cls.saved = json.loads(saved.group(1))

    def test_the_page_can_send_nothing(self):
        self.assertIn("default-src 'none'", self.page)
        self.assertNotIn("connect-src", self.page)
        for external in ('src="http', '//cdn', '@import'):
            self.assertNotIn(external, self.page)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_the_page_script_parses(self):
        script = re.findall(r"<script>(.*?)</script>", self.page, re.DOTALL)[-1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "page.js"
            path.write_text(script, encoding="utf-8")
            checked = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_it_says_what_it_is(self):
        for words in ("saved example, not a live tool", "matter is indicative", "not a real client's", "No lawyer has reviewed", "not legal advice"):
            self.assertIn(words, self.saved["about"])

    def test_it_shows_the_committed_demo_and_nothing_private(self):
        result = self.saved["answers"]["/api/matter/saved-example/analyse"]["result"]
        report = json.loads((DEMO / "output/recommendation.json").read_text(encoding="utf-8"))
        self.assertEqual([item["exact_quote"] for item in result["recommendation"]["precedents"]],
                         [item["exact_quote"] for item in report["precedents"]])
        for path in ("/home/", "/Users/", "/tmp/", "runs_dir"):
            self.assertNotIn(path, json.dumps(self.saved))


if __name__ == "__main__":
    unittest.main()
