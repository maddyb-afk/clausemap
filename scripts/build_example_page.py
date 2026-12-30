#!/usr/bin/env python3
"""Build the pages in `example/`: worked examples that anyone can open.

Each page is the real workbench with one finished demo saved inside it. It needs no
server, no installation and no model, and it sends nothing anywhere. The search and the
quotation checks are run here, against the local index, so the pages always match the
current code and corpus. Run `clausemap build` first.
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
MATTER_ID = "saved-example"
# One page per demo folder. The first is the page the README links to.
EXAMPLES = [
    {
        "slug": "limitation-of-liability", "page": "index.html", "label": "Limitation of liability",
        "model": "Claude Opus 5.6", "run_date": "27 December 2026",
        "intro": "A customer has been sent a one-sided limitation of liability clause.",
    },
    {
        "slug": "indemnification", "page": "indemnification.html", "label": "Indemnification",
        "model": "Claude Fable 5.2", "run_date": "29 December 2026",
        "intro": "A software licensee has been sent a one-sided indemnification clause.",
    },
    {
        "slug": "termination", "page": "termination.html", "label": "Termination",
        "model": "Claude Fable 5.2", "run_date": "29 December 2026",
        "intro": "A customer has been sent a one-sided termination clause in a services agreement.",
    },
    {
        "slug": "data-protection", "page": "data-protection.html", "label": "Data protection",
        "model": "Claude Fable 5.2", "run_date": "29 December 2026",
        "intro": "A customer has been sent a one-sided data protection clause in a services agreement.",
    },
]
INTRO = (
    " ClauseMap looks through agreements that public companies filed with the US Securities and Exchange "
    "Commission (SEC) for passages that support what the client wants, quotes them exactly, and redlines the clause."
)
ABOUT = (
    "This is a saved example, not a live tool: a run of {run_date}, with {model} as the model. "
    "The matter is indicative, written for this example, and is not a real client's; the agreements quoted are real filings with the US Securities and Exchange Commission. "
    "No lawyer has reviewed the analysis, and it is not legal advice."
)


def build(root, output_dir, example=EXAMPLES[0]):
    folder = "demo/" + example["slug"]
    demo = root / folder
    paths = project_paths(root)
    workbench = Workbench(root)
    prepared = json.loads((demo / "prepared-matter.json").read_text(encoding="utf-8"))
    reply = (demo / "model-reply.txt").read_text(encoding="utf-8")
    model = {"backend": "pasted reply", "model": example["model"]}
    pool = retrieve(prepared, paths)
    outcome = complete(prepared, pool, reply, paths, output_dir, model_meta=model)
    outcome["output_dir"] = folder + "/output"

    meta = workbench.meta()
    for name in ("runs_dir", "supported_uploads"):
        meta.pop(name)
    for category in meta["categories"]:  # counts that depend on documents kept off the repository
        category.pop("candidate_spans")
        category.pop("candidate_documents")
    # The matter the page fills in: this demo's clause and confirmed position.
    text = (demo / "sample-agreement.txt").read_text(encoding="utf-8").strip()
    meta["example"] = {"text": text, "category_id": prepared["intake"]["category_id"], "intake": prepared["intake"]}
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
        "about": ABOUT.format(**example), "intro": example["intro"] + INTRO, "label": example["label"],
        "others": [{"label": other["label"], "href": other["page"]} for other in EXAMPLES if other is not example],
        "examples": [{"label": other["label"], "href": other["page"], "current": other is example} for other in EXAMPLES],
        "repository": REPOSITORY, "files": f"{REPOSITORY}/tree/main/{folder}", "answers": answers,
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
    parser.add_argument("--output-dir", type=Path, default=ROOT / "example", help="folder the pages are written to")
    parser.add_argument("--run-dir", type=Path, default=ROOT / "runs/example-page")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for example in EXAMPLES:
        page = build(ROOT, args.run_dir / example["slug"], example)
        output = args.output_dir / example["page"]
        output.write_text(page, encoding="utf-8")
        print(f"{output}: {len(page.encode('utf-8')):,} bytes")


if __name__ == "__main__":
    main()
