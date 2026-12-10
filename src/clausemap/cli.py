"""Command-line interface for ClauseMap deterministic evidence operations."""

import argparse
import difflib
import json
import os
import sys
from pathlib import Path

from .input import InputError, extract_input, extract_pasted_text, prepare_input
from .index import IndexMissingError, build_index, evidence_package, get_span, load_taxonomy, search, verify_quote
from .evaluation import EvaluationError, evaluate_directories
from .recommendation import RecommendationError, finalize_recommendation


def paths(root: Path):
    return {
        "manifest": root / "corpus/manifest.csv",
        "taxonomy": root / "taxonomy/clause-categories.v1.json",
        "cues": root / "taxonomy/search-cues.v1.json",
        "database": root / "corpus/clausemap.sqlite",
        "spans": root / "corpus/clause_spans.jsonl",
        "canonical": root / "corpus/canonical",
        "coverage": root / "corpus/coverage.json",
    }


def unified_diff(original: str, revised: str):
    original = original if original.endswith("\n") else original + "\n"
    revised = revised if revised.endswith("\n") else revised + "\n"
    return "".join(difflib.unified_diff(
        original.splitlines(keepends=True), revised.splitlines(keepends=True),
        fromfile="original", tofile="revised",
    ))


def project_root():
    """Repository root holding corpus/ and taxonomy/ (override with CLAUSEMAP_ROOT)."""
    override = os.environ.get("CLAUSEMAP_ROOT")
    return Path(override).resolve() if override else Path(__file__).resolve().parents[2]


def main(argv=None):
    root = project_root()
    defaults = paths(root)
    parser = argparse.ArgumentParser(prog="clausemap", description=__doc__)
    parser.add_argument("--database", type=Path, default=defaults["database"])
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build", help="build canonical text, spans, index, and coverage")
    build.add_argument("--manifest", type=Path, default=defaults["manifest"])
    search_parser = subparsers.add_parser("search", help="search source spans by category")
    search_parser.add_argument("--category", required=True)
    search_parser.add_argument("--query", default="")
    search_parser.add_argument("--agreement-type", default="")
    search_parser.add_argument("--source-kind", default="")
    search_parser.add_argument("--execution-status", default="")
    search_parser.add_argument("--governing-law", default="")
    search_parser.add_argument("--provenance-cluster", default="")
    search_parser.add_argument("--limit", type=int, default=10)
    span_parser = subparsers.add_parser("span", help="retrieve one exact source span")
    span_parser.add_argument("span_id")
    verify = subparsers.add_parser("verify-quote", help="verify an exact quote against a stored span")
    verify.add_argument("span_id")
    verify.add_argument("quote")
    evidence = subparsers.add_parser("evidence", help="assemble an exact span with neighboring source context")
    evidence.add_argument("span_id")
    evidence.add_argument("--neighbors", type=int, default=1)
    prepare = subparsers.add_parser("prepare", help="extract a confidential input and find selected-category candidates")
    prepare_source = prepare.add_mutually_exclusive_group(required=True)
    prepare_source.add_argument("--file", type=Path)
    prepare_source.add_argument("--stdin", action="store_true")
    prepare.add_argument("--category", required=True)
    prepare.add_argument("--agreement-type", default="")
    prepare.add_argument("--represented-party", default="")
    prepare.add_argument("--commercial-role", default="")
    prepare.add_argument("--governing-law", default="")
    prepare.add_argument("--preferred-outcome", default="")
    prepare.add_argument("--acceptable-fallback", default="")
    prepare.add_argument("--precedent-policy", choices=("", "executed_only", "executed_and_standard_terms"), default="")
    prepare.add_argument("--output", type=Path)
    finalize = subparsers.add_parser("finalize", help="verify model citations and export a recommendation")
    finalize.add_argument("--prepared", type=Path, required=True)
    finalize.add_argument("--analysis", type=Path, required=True)
    finalize.add_argument("--output-dir", type=Path, required=True)
    evaluate = subparsers.add_parser("evaluate", help="calculate metrics from lawyer-validated labels")
    evaluate.add_argument("--cases-dir", type=Path, required=True)
    evaluate.add_argument("--labels-dir", type=Path, required=True)
    diff = subparsers.add_parser("diff", help="mechanically compare two text files")
    diff.add_argument("original", type=Path)
    diff.add_argument("revised", type=Path)
    args = parser.parse_args(argv)
    if not defaults["taxonomy"].is_file():
        parser.error(
            f"cannot find the ClauseMap taxonomy under {root}. Run from a source checkout "
            "(pip install -e .) or set CLAUSEMAP_ROOT to the repository root."
        )
    try:
        return _run(args, parser, root, defaults)
    except IndexMissingError as exc:
        parser.exit(2, f"clausemap: error: {exc}\n")


def _run(args, parser, root, defaults):
    exit_code = 0
    if args.command == "build":
        result = build_index(root, args.manifest, defaults["taxonomy"], defaults["cues"], args.database,
                             defaults["spans"], defaults["canonical"], defaults["coverage"])
    elif args.command == "search":
        _, categories = load_taxonomy(defaults["taxonomy"])
        if args.category not in categories:
            parser.error(f"unknown category {args.category!r}")
        if args.limit < 1 or args.limit > 100:
            parser.error("limit must be between 1 and 100")
        matches = search(
            args.database, args.category, args.query, args.limit, args.agreement_type,
            args.source_kind, args.execution_status, args.governing_law, args.provenance_cluster,
        )
        result = {
            "schema_version": "1.0.0",
            "category_id": args.category,
            "query": args.query,
            "filters": {
                "agreement_type": args.agreement_type, "source_kind": args.source_kind,
                "execution_status": args.execution_status, "governing_law": args.governing_law,
                "provenance_cluster_id": args.provenance_cluster,
            },
            "results": matches,
        }
    elif args.command == "span":
        result = get_span(args.database, args.span_id)
        if result is None:
            parser.error("unknown span ID")
    elif args.command == "verify-quote":
        result = {"schema_version": "1.0.0", "span_id": args.span_id, "quote": args.quote,
                  **verify_quote(args.database, args.span_id, args.quote)}
        exit_code = 0 if result["verified"] else 1
    elif args.command == "evidence":
        if args.neighbors < 0 or args.neighbors > 5:
            parser.error("neighbors must be between 0 and 5")
        result = evidence_package(args.database, args.span_id, args.neighbors)
        if result is None:
            parser.error("unknown span ID")
    elif args.command == "prepare":
        try:
            extracted = extract_pasted_text(sys.stdin.read()) if args.stdin else extract_input(args.file)
            result = prepare_input(
                extracted, args.category, defaults["taxonomy"], defaults["cues"],
                args.agreement_type, args.represented_party, args.commercial_role, args.governing_law,
                args.preferred_outcome, args.acceptable_fallback, args.precedent_policy,
            )
        except (InputError, OSError) as exc:
            parser.error(str(exc))
    elif args.command == "finalize":
        try:
            prepared = json.loads(args.prepared.read_text(encoding="utf-8"))
            analysis = json.loads(args.analysis.read_text(encoding="utf-8"))
            result = finalize_recommendation(prepared, analysis, args.database, args.output_dir)
            result = {
                "schema_version": result["schema_version"],
                "output_dir": str(args.output_dir),
                "files": sorted(path.name for path in args.output_dir.iterdir() if path.is_file()),
            }
        except (RecommendationError, OSError, json.JSONDecodeError) as exc:
            parser.error(str(exc))
    elif args.command == "evaluate":
        try:
            result = evaluate_directories(args.cases_dir, args.labels_dir)
        except (EvaluationError, OSError, json.JSONDecodeError) as exc:
            parser.error(str(exc))
    else:
        result = {"diff": unified_diff(args.original.read_text(encoding="utf-8"), args.revised.read_text(encoding="utf-8"))}
    if args.command == "prepare" and args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        result = {"schema_version": "1.0.0", "prepared_matter": str(args.output), "candidate_count": len(result["selected_clause_candidates"])}
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
