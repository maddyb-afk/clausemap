#!/usr/bin/env python3
"""Measure the candidate search against `eval/retrieval/probes.v1.json`.

For each matter the same instructions are given in two wordings. Three things are
counted: issues for which at least one candidate matches the issue's text pattern,
issues with two or more, and how many candidates the two wordings have in common.

The patterns are machine checks, not a lawyer's view of usefulness. To measure an
earlier version, point `--source` and `--root` at a checkout of it with its own index.
"""

import argparse
import inspect
import json
import re
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parents[1]


def measure(root, probes, limit):
    from clausemap.pipeline import project_paths
    from clausemap.retrieval import build_candidate_pool

    paths = project_paths(root)
    extra = {}
    if "synonyms_path" in inspect.signature(build_candidate_pool).parameters:
        extra["synonyms_path"] = paths["synonyms"]
    matters = []
    for matter in probes["matters"]:
        spans, counts = [], []
        for wording in matter["wordings"]:
            intake = {
                "agreement_type": matter["agreement_type"], "represented_party": matter["represented_party"],
                "commercial_role": matter["commercial_role"], "governing_law": "unknown",
                "preferred_outcome": wording, "acceptable_fallback": "", "precedent_policy": "executed_only",
            }
            pool = build_candidate_pool(
                paths["database"], paths["taxonomy"], paths["cues"], matter["category_id"], matter["clause"], intake,
                limit=limit, manifest_path=paths["manifest"], **extra)
            texts = [" ".join(candidate["text"].split()) for candidate in pool["candidates"]]
            spans.append({candidate["span_id"] for candidate in pool["candidates"]})
            counts.append({
                issue["id"]: sum(bool(re.search(issue["pattern"], text, re.IGNORECASE)) for text in texts)
                for issue in matter["issues"]
            })
        matters.append({
            "id": matter["id"], "split": matter["split"], "matching_candidates": counts,
            "shared_between_wordings": round(len(spans[0] & spans[1]) / limit, 3),
        })
    summary = {}
    for split in ("development", "other_clause_types"):
        chosen = [matter for matter in matters if matter["split"] == split]
        values = [value for matter in chosen for count in matter["matching_candidates"] for value in count.values()]
        summary[split] = {
            "matters": len(chosen), "issue_searches": len(values),
            "with_a_match": sum(value >= 1 for value in values),
            "with_two_or_more": sum(value >= 2 for value in values),
            "shared_between_wordings": round(sum(m["shared_between_wordings"] for m in chosen) / len(chosen), 3),
        }
    return {"pool": limit, "summary": summary, "matters": matters}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=HERE, help="project folder holding the corpus index")
    parser.add_argument("--source", type=Path, help="src folder of the version to measure (default: ROOT/src)")
    parser.add_argument("--pool", type=int, default=24)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str((args.source or args.root / "src").resolve()))
    from clausemap import __version__

    probes = json.loads((HERE / "eval/retrieval/probes.v1.json").read_text(encoding="utf-8"))
    result = {"clausemap_version": __version__, "probe_version": probes["probe_version"],
              **measure(args.root.resolve(), probes, args.pool)}
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("clausemap_version", "pool", "summary")}, indent=2))


if __name__ == "__main__":
    main()
