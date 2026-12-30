import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_example_page import EXAMPLES  # noqa: E402


def saved_in(page):
    found = re.search(r"<script>window\.CLAUSEMAP_SAVED = (\{.*?\});</script>", page, re.DOTALL)
    return json.loads(found.group(1))


class ExamplePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {}
        for example in EXAMPLES:
            page = (ROOT / "example" / example["page"]).read_text(encoding="utf-8")
            cls.pages[example["slug"]] = (example, page, saved_in(page))

    def test_there_is_a_page_for_every_demo_and_the_first_is_the_index(self):
        self.assertEqual(EXAMPLES[0]["page"], "index.html")
        self.assertEqual(sorted(path.name for path in (ROOT / "example").glob("*.html")),
                         sorted(example["page"] for example in EXAMPLES))

    def test_the_pages_can_send_nothing(self):
        for slug, (_, page, _) in self.pages.items():
            with self.subTest(slug):
                self.assertIn("default-src 'none'", page)
                self.assertNotIn("connect-src", page)
                for external in ('src="http', '//cdn', '@import'):
                    self.assertNotIn(external, page)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_the_page_script_parses(self):
        script = re.findall(r"<script>(.*?)</script>", self.pages[EXAMPLES[0]["slug"]][1], re.DOTALL)[-1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "page.js"
            path.write_text(script, encoding="utf-8")
            checked = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_each_says_what_it_is(self):
        for slug, (example, _, saved) in self.pages.items():
            with self.subTest(slug):
                for words in ("saved example, not a live tool", "matter is indicative", "not a real client's",
                              "No lawyer has reviewed", "not legal advice", example["model"], example["run_date"]):
                    self.assertIn(words, saved["about"])

    def test_each_links_to_the_others(self):
        for slug, (example, _, saved) in self.pages.items():
            with self.subTest(slug):
                self.assertEqual(sorted(other["href"] for other in saved["others"]),
                                 sorted(other["page"] for other in EXAMPLES if other is not example))
                # The row of buttons at the top of every view lists all of them, this one marked.
                self.assertEqual([(item["href"], item["current"]) for item in saved["examples"]],
                                 [(other["page"], other is example) for other in EXAMPLES])

    def test_each_shows_its_committed_demo_and_nothing_private(self):
        for slug, (example, _, saved) in self.pages.items():
            with self.subTest(slug):
                result = saved["answers"]["/api/matter/saved-example/analyse"]["result"]
                report = json.loads((ROOT / "demo" / slug / "output/recommendation.json").read_text(encoding="utf-8"))
                self.assertEqual([item["exact_quote"] for item in result["recommendation"]["precedents"]],
                                 [item["exact_quote"] for item in report["precedents"]])
                self.assertEqual(result["model"]["model"], example["model"])
                self.assertTrue(result["redline"])
                for path in ("/home/", "/Users/", "/tmp/", "runs_dir"):
                    self.assertNotIn(path, json.dumps(saved))
                for key, answer in saved["answers"].items():
                    if key.startswith("span-"):  # every passage shown comes from an SEC filing
                        self.assertIn("sec.gov", json.dumps(answer), key)


if __name__ == "__main__":
    unittest.main()
