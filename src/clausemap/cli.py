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
from .model import BACKENDS, ModelError, describe_backends, resolve_backend
from .pipeline import (
    PipelineError, complete, model_request, prepare_matter, project_paths, retrieve, retrieve_with_suggestions,
    run_matter,
)
from .recommendation import RecommendationError, finalize_recommendation
from .retrieval import DEFAULT_POOL, MAX_POOL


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


def _read_text(path: Path) -> str:
    """Read a text file a user named, in UTF-8 or (as Windows tools save it) UTF-16."""
    from .input import decode_text_file
    text, _ = decode_text_file(path.read_bytes())
    return text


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
    run = subparsers.add_parser(
        "run", help="end to end: find precedents, run the model step, verify quotations and export")
    run_source = run.add_mutually_exclusive_group(required=True)
    run_source.add_argument("--file", type=Path)
    run_source.add_argument("--stdin", action="store_true")
    run.add_argument("--category", required=True)
    run.add_argument("--agreement-type", required=True)
    run.add_argument("--represented-party", required=True)
    run.add_argument("--commercial-role", required=True)
    run.add_argument("--governing-law", required=True, help='use "unknown" if not known')
    run.add_argument("--preferred-outcome", required=True)
    run.add_argument("--acceptable-fallback", required=True)
    run.add_argument("--precedent-policy", choices=("executed_only", "executed_and_standard_terms"), required=True)
    run_clause = run.add_mutually_exclusive_group()
    run_clause.add_argument("--input-span", help="ID of the input passage that is the clause")
    run_clause.add_argument("--whole-input", action="store_true", help="treat the entire input as the clause")
    run.add_argument("--query", default="", help="extra search terms")
    run.add_argument("--pool", type=int, default=DEFAULT_POOL, help="candidate passages shown to the model")
    run.add_argument("--suggest-wordings", action="store_true",
                     help="first ask the model how contracts phrase each point (sends it the client's position)")
    run.add_argument("--backend", choices=("auto",) + BACKENDS + ("manual",), default="auto")
    run.add_argument("--model", default="", help="model name for the chosen backend")
    run.add_argument("--model-reply", type=Path, help="a saved model reply to verify instead of calling a model")
    run.add_argument("--output-dir", type=Path, required=True)
    candidates = subparsers.add_parser(
        "candidates", help="rank stored passages against a prepared matter's clause and position")
    candidates.add_argument("--prepared", type=Path, required=True)
    candidates.add_argument("--query", default="")
    candidates.add_argument("--limit", type=int, default=DEFAULT_POOL)
    serve = subparsers.add_parser("serve", help="open the local web workbench")
    serve.add_argument("--port", type=int, default=8377)
    serve.add_argument("--runs-dir", type=Path)
    serve.add_argument("--no-browser", action="store_true")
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
            prepared = json.loads(_read_text(args.prepared))
            analysis = json.loads(_read_text(args.analysis))
            if not isinstance(prepared, dict) or not isinstance(analysis, dict):
                parser.error("the prepared matter and the analysis must each be a JSON object")
            try:
                result = finalize_recommendation(prepared, analysis, args.database, args.output_dir)
            except (KeyError, TypeError, AttributeError) as exc:
                parser.error(f"the prepared matter or the analysis is not in the expected form ({type(exc).__name__}: {exc})")
            result = {
                "schema_version": result["schema_version"],
                "output_dir": str(args.output_dir),
                "files": sorted(path.name for path in args.output_dir.iterdir() if path.is_file()),
            }
        except (RecommendationError, InputError, OSError, json.JSONDecodeError) as exc:
            parser.error(str(exc))
    elif args.command == "serve":
        from .server import serve
        try:
            return serve(root, port=args.port, runs_dir=args.runs_dir, open_browser=not args.no_browser)
        except PipelineError as exc:
            parser.error(str(exc))
    elif args.command == "candidates":
        if args.limit < 1 or args.limit > MAX_POOL:
            parser.error(f"limit must be between 1 and {MAX_POOL}")
        try:
            prepared = json.loads(_read_text(args.prepared))
            result = retrieve(prepared, _pipeline_paths(root, args), query=args.query, limit=args.limit)
        except (PipelineError, InputError, ValueError, OSError) as exc:
            parser.error(str(exc))
    elif args.command == "run":
        result, exit_code = _run_end_to_end(args, parser, root)
    elif args.command == "evaluate":
        try:
            result = evaluate_directories(args.cases_dir, args.labels_dir)
        except (EvaluationError, OSError, json.JSONDecodeError) as exc:
            parser.error(str(exc))
    else:
        try:
            result = {"diff": unified_diff(_read_text(args.original), _read_text(args.revised))}
        except (InputError, OSError) as exc:
            parser.error(str(exc))
    if args.command == "prepare" and args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        result = {"schema_version": "1.0.0", "prepared_matter": str(args.output), "candidate_count": len(result["selected_clause_candidates"])}
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return exit_code


def _pipeline_paths(root, args):
    pipeline_paths = project_paths(root)
    pipeline_paths["database"] = args.database
    return pipeline_paths


def _run_end_to_end(args, parser, root):
    """`clausemap run`: one command from input to verified export."""
    if args.pool < 1 or args.pool > MAX_POOL:
        parser.error(f"pool must be between 1 and {MAX_POOL}")
    pipeline_paths = _pipeline_paths(root, args)
    intake = {
        "agreement_type": args.agreement_type, "represented_party": args.represented_party,
        "commercial_role": args.commercial_role, "governing_law": args.governing_law,
        "preferred_outcome": args.preferred_outcome, "acceptable_fallback": args.acceptable_fallback,
        "precedent_policy": args.precedent_policy,
    }
    try:
        extracted = extract_pasted_text(sys.stdin.read()) if args.stdin else extract_input(args.file)
        selection = args.input_span or ({"start": 0, "end": len(extracted["canonical_text"])} if args.whole_input else None)
        prepared = prepare_matter(extracted, args.category, intake, pipeline_paths, selection=selection)
        if args.suggest_wordings:
            if args.backend == "manual" or args.model_reply:
                parser.error("--suggest-wordings needs a connected model; it cannot be used with a pasted reply")
            pool = retrieve_with_suggestions(prepared, pipeline_paths, query=args.query, limit=args.pool,
                                             backend=args.backend, model=args.model or None)
        else:
            pool = retrieve(prepared, pipeline_paths, query=args.query, limit=args.pool)
        if args.model_reply:
            outcome = complete(prepared, pool, _read_text(args.model_reply), pipeline_paths, args.output_dir)
        elif args.backend == "manual":
            request = model_request(prepared, pool, pipeline_paths)
            args.output_dir.mkdir(parents=True, exist_ok=True)
            prompt_path = args.output_dir / "prompt.txt"
            prompt_path.write_text(request["prompt"], encoding="utf-8")
            return {
                "schema_version": "1.0.0", "status": "awaiting_model_reply", "prompt": str(prompt_path),
                "candidate_count": len(pool["candidates"]),
                "next_step": "Give prompt.txt to a model, save its reply, then repeat this command with "
                             "--model-reply REPLY_FILE in place of --backend manual.",
            }, 3
        else:
            if not resolve_backend(args.backend):
                details = " ".join(f"[{item['label']}] {item['detail']}" for item in describe_backends())
                parser.error(
                    "No model is connected, so the analysis step cannot run. " + details
                    + " Or repeat this command with --backend manual to write prompt.txt for any model you may use."
                )
            outcome = run_matter(prepared, pipeline_paths, args.output_dir, backend=args.backend,
                                 model=args.model or None, pool=pool)
    except (InputError, PipelineError, ModelError, OSError) as exc:
        parser.error(str(exc))
    recommendation = outcome["recommendation"]
    return {
        "schema_version": "1.0.0",
        "status": "abstained" if recommendation["abstention_reason"] else "completed",
        "output_dir": outcome["output_dir"],
        "files": outcome["files"],
        "model": outcome["model"],
        "abstention_reason": recommendation["abstention_reason"],
        "precedents": [
            {"span_id": item["span_id"], "title": item["display_title"],
             "section_ref": item.get("quote_section_ref") or "not identified",
             "quote_characters": len(item["exact_quote"]), "confidence": item["confidence"]}
            for item in recommendation["precedents"]
        ],
        "quote_verification": outcome["notes"],
    }, 0


if __name__ == "__main__":
    raise SystemExit(main())
