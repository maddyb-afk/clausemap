#!/usr/bin/env python3
"""Build `example/index.html`: the worked example as one page anyone can open.

The page is the real workbench with the limitation-of-liability demo saved inside it.
It needs no server, no installation and no model, and it sends nothing anywhere. The
search and the quotation checks are run here, against the local index, so the page
always matches the current code and corpus. Run `clausemap build` first.
"""

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.index import evidence_package  # noqa: E402
from clausemap.pipeline import complete, project_paths, retrieve  # noqa: E402
from clausemap.server import Workbench  # noqa: E402


REPOSITORY = "https://github.com/maddyb-afk/clausemap"
DEMO = "demo/limitation-of-liability"
MATTER_ID = "saved-example"
MODEL = {"backend": "pasted reply", "model": "Claude Opus 5.6"}
ABOUT = (
    "This is a saved example, not a live tool: a run of 27 December 2026, with Claude Opus 5.6 as the model. "
    "The matter is indicative, written for this example, and is not a real client's; the agreements quoted are real filings with the US Securities and Exchange Commission. "
    "No lawyer has reviewed the analysis, and it is not legal advice."
)


def build(root, output_dir):
    demo = root / DEMO
    paths = project_paths(root)
    workbench = Workbench(root)
    prepared = json.loads((demo / "prepared-matter.json").read_text(encoding="utf-8"))
    reply = (demo / "model-reply.txt").read_text(encoding="utf-8")
    pool = retrieve(prepared, paths)
    outcome = complete(prepared, pool, reply, paths, output_dir, model_meta=MODEL)
    outcome["output_dir"] = DEMO + "/output"

    meta = workbench.meta()
    for name in ("runs_dir", "supported_uploads"):
        meta.pop(name)
    for category in meta["categories"]:  # counts that depend on documents kept off the repository
        category.pop("candidate_spans")
        category.pop("candidate_documents")
    meta["backends"] = [{"id": "saved", "label": "Saved example", "available": True, "detail": ""}]
    meta["default_backend"] = "saved"

    matter = {
        "matter_id": MATTER_ID, "prepared": prepared, "pool": pool, "status": "ready", "result": None,
        "error": "", "started_at": None,
    }
    extracted = workbench.extract({"text": meta["example"]["text"]})
    extracted["input_id"] = MATTER_ID
    answers = {
        "/api/meta": meta,
        "/api/extract": extracted,
        "/api/matter": workbench._matter_view(matter, include_pool=True),
        f"/api/matter/{MATTER_ID}/analyse": workbench._matter_view({**matter, "result": outcome, "status": "done"}),
    }
    for candidate in pool["candidates"]:
        answers[candidate["span_id"]] = evidence_package(paths["database"], candidate["span_id"], 1)

    saved = {
        "about": ABOUT, "repository": REPOSITORY, "files": f"{REPOSITORY}/tree/main/{DEMO}", "answers": answers,
    }
    # "<" is escaped so that nothing in a filing can close the script element.
    payload = json.dumps(saved, ensure_ascii=False, sort_keys=True).replace("<", "\\u003c")
    page = (root / "src/clausemap/web/index.html").read_text(encoding="utf-8")
    marker = '<script>\n"use strict";'
    if page.count(marker) != 1:
        raise SystemExit("The workbench page has changed shape; update build_example_page.py.")
    policy = (
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; "
        "style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'\">"
    )
    page = page.replace("<head>", "<head>\n" + policy, 1)
    return page.replace(marker, f"<script>window.CLAUSEMAP_SAVED = {payload};</script>\n{marker}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "example/index.html")
    parser.add_argument("--run-dir", type=Path, default=ROOT / "runs/example-page")
    args = parser.parse_args()
    page = build(ROOT, args.run_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page, encoding="utf-8")
    print(f"{args.output}: {len(page.encode('utf-8')):,} bytes")


if __name__ == "__main__":
    main()
