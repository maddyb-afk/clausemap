import base64
import io
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from clausemap.server import make_server  # noqa: E402
from workbench_fixture import CLAUSE, INTAKE, build_project, model_reply  # noqa: E402


POST_HEADERS = {"Content-Type": "application/json", "X-ClauseMap-Request": "1"}


class WorkbenchServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        build_project(cls.directory.name)
        cls.runs = Path(cls.directory.name) / "private-runs"
        cls.server = make_server(cls.directory.name, port=0, runs_dir=cls.runs)
        cls.server.RequestHandlerClass.log_message = lambda *args, **kwargs: None  # keep test output quiet
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
        cls.directory.cleanup()

    def request(self, path, body=None, headers=None):
        """Return `(status, headers, bytes)` without raising on HTTP errors."""
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(self.base + path, data=data, headers=headers or (POST_HEADERS if data else {}))
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return response.status, response.headers, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.headers, error.read()

    def json(self, path, body=None, headers=None, expect=200):
        status, _, payload = self.request(path, body, headers)
        self.assertEqual(status, expect, payload[:300])
        return json.loads(payload)

    def start_matter(self, **overrides):
        extracted = self.json("/api/extract", {"text": CLAUSE})
        body = {"input_id": extracted["input_id"], "category_id": "limitation_of_liability", "intake": INTAKE}
        body.update(overrides)
        return self.json("/api/matter", body)

    # ----------------------------------------------------------------- the page
    def test_page_is_self_contained_and_locked_down(self):
        status, headers, body = self.request("/")
        self.assertEqual(status, 200)
        page = body.decode("utf-8")
        self.assertIn("<title>ClauseMap</title>", page)
        policy = headers["Content-Security-Policy"]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("connect-src 'self'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        for external in ("http://", "https://", "//cdn", "@import"):
            self.assertNotIn(f'src="{external}', page)
            self.assertNotIn(f'href="{external}', page)
        self.assertNotIn("innerHTML", page)
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_meta_describes_the_corpus_and_categories(self):
        meta = self.json("/api/meta")
        self.assertTrue(meta["index_ready"])
        self.assertEqual(meta["corpus"]["documents"], 6)
        self.assertIn("limitation_of_liability", [category["id"] for category in meta["categories"]])
        self.assertEqual({backend["id"] for backend in meta["backends"]}, {"anthropic-api", "claude-cli", "command"})
        self.assertIsNone(meta["example"])
        self.assertEqual(meta["runs_dir"], str(self.runs.resolve()))

    # ------------------------------------------------------------------- guards
    def test_requests_from_other_sites_are_refused(self):
        body = {"text": CLAUSE}
        self.json("/api/extract", body, {"Content-Type": "application/json"}, expect=403)
        self.json("/api/extract", body, {"Content-Type": "text/plain", "X-ClauseMap-Request": "1"}, expect=415)
        self.json("/api/extract", body, dict(POST_HEADERS, Origin="https://evil.example"), expect=403)
        self.json("/api/meta", headers={"Host": "evil.example"}, expect=403)
        self.json("/api/extract", body, dict(POST_HEADERS, Origin=self.base))

    def test_unknown_routes_matters_and_files_are_not_found(self):
        self.json("/api/nothing", expect=404)
        self.json("/api/matter/m-20200101-000000-abcdef", expect=404)
        self.json("/api/matter/..%2F..%2Fetc", expect=404)
        self.json("/api/evidence?span_id=span-missing", expect=404)
        matter = self.start_matter()
        self.json(f"/runs/{matter['matter_id']}/file/recommendation.md", expect=404)
        self.json(f"/runs/{matter['matter_id']}/file/..%2F..%2Fcorpus%2Fmanifest.csv", expect=404)

    # --------------------------------------------------------------- the workflow
    def test_paste_search_verify_and_download(self):
        matter = self.start_matter()
        self.assertEqual(matter["status"], "ready")
        self.assertEqual(matter["clause"]["text"], CLAUSE)
        candidates = matter["pool"]["candidates"]
        self.assertEqual(candidates[0]["document_id"], "exec-msa")
        matter_id = matter["matter_id"]

        evidence = self.json(f"/api/evidence?span_id={candidates[0]['span_id']}&neighbors=1")
        self.assertIn(candidates[0]["span_id"], [span["span_id"] for span in evidence["spans"]])

        prompt = self.json(f"/api/matter/{matter_id}/prompt", {"span_ids": [candidates[0]["span_id"]]})
        self.assertIn(CLAUSE, prompt["prompt"])
        self.assertIn(candidates[0]["span_id"], prompt["prompt"])
        self.assertNotIn(candidates[1]["span_id"], prompt["prompt"])
        self.json(f"/api/matter/{matter_id}/prompt", {"span_ids": []}, expect=400)

        self.json(f"/api/matter/{matter_id}/complete", {"reply": "  "}, expect=400)
        self.json(f"/api/matter/{matter_id}/complete", {"reply": "not json"}, expect=400)
        quote = "liability for gross negligence, wilful misconduct or the intellectual property indemnity is not limited."
        view = self.json(f"/api/matter/{matter_id}/complete", {"reply": model_reply(matter["pool"], {"exec-msa": quote})})
        self.assertEqual(view["status"], "done")
        precedent = view["result"]["recommendation"]["precedents"][0]
        # The stored sentence is shown whole, around the words the model copied.
        self.assertIn(" ".join(quote.split()), " ".join(precedent["exact_quote"].split()))
        self.assertTrue(precedent["exact_quote"].startswith("9.2 Each party"))
        self.assertIn(precedent["exact_quote"], precedent["span_text"])
        self.assertTrue(view["result"]["redline"])
        self.assertEqual(self.json(f"/api/matter/{matter_id}")["status"], "done")

        status, headers, report = self.request(f"/runs/{matter_id}/file/recommendation.md")
        self.assertEqual(status, 200)
        self.assertIn("attachment", headers["Content-Disposition"])
        self.assertIn(precedent["exact_quote"], report.decode("utf-8"))
        status, _, archive = self.request(f"/runs/{matter_id}/archive.zip")
        self.assertEqual(status, 200)
        names = zipfile.ZipFile(io.BytesIO(archive)).namelist()
        self.assertIn(f"{matter_id}/recommendation.md", names)
        self.assertIn(f"{matter_id}/sources.json", names)
        self.assertTrue((self.runs / matter_id / "run.json").is_file())
        self.assertFalse((Path(self.directory.name) / "runs").exists())

    def test_uploaded_file_is_parsed_and_not_kept_on_disk(self):
        encoded = base64.b64encode(CLAUSE.encode("utf-8")).decode("ascii")
        extracted = self.json("/api/extract", {"filename": "../../clause.txt", "data_base64": encoded})
        self.assertEqual(extracted["filename"], "clause.txt")
        self.assertTrue(extracted["whole_input_ok"])
        self.assertIn("limitation_of_liability", extracted["category_counts"])
        self.assertEqual(len(extracted["sections"]), 1)
        self.assertEqual(extracted["sections"][0]["characters"], len(CLAUSE))
        self.assertNotIn("chunks", extracted)
        self.json("/api/extract", {"filename": "clause.exe", "data_base64": encoded}, expect=400)
        self.json("/api/extract", {"filename": "clause.txt", "data_base64": "***"}, expect=400)
        self.json("/api/extract", {}, expect=400)
        leftovers = [path for path in Path(self.directory.name).rglob("clause.txt")]
        self.assertEqual(leftovers, [])

    def test_missing_instructions_block_analysis_but_not_search(self):
        matter = self.start_matter(intake=dict(INTAKE, governing_law=""))
        self.assertIn("governing_law", matter["confirmation_required"])
        self.assertTrue(matter["pool"]["candidates"])
        self.json(f"/api/matter/{matter['matter_id']}/prompt", {}, expect=400)
        self.json(f"/api/matter/{matter['matter_id']}/analyse", {}, expect=400)

    def test_stale_input_and_bad_selection_are_reported(self):
        self.json("/api/matter", {"input_id": "gone", "category_id": "limitation_of_liability", "intake": INTAKE}, expect=404)
        extracted = self.json("/api/extract", {"text": CLAUSE})
        body = {"input_id": extracted["input_id"], "category_id": "limitation_of_liability", "intake": INTAKE}
        self.json("/api/matter", dict(body, selection=[1, 2]), expect=400)
        self.json("/api/matter", dict(body, category_id="nonsense"), expect=400)


if __name__ == "__main__":
    unittest.main()
