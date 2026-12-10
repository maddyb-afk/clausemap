#!/usr/bin/env python3
"""Build the lawyer review sheets for the 18 ClauseMap development cases.

Writes two CSVs next to this script:

- ``case_sheet.csv``: one row per case (is the query passage a fair test?).
- ``review_sheet.csv``: one row per retrieved candidate: the top three ClauseMap
  results and the top three plain keyword-baseline results for each case, with
  blank reviewer columns. The ClauseMap results come from the same candidate search
  the product uses (``clausemap.retrieval``), given the query passage as the clause
  and the case's agreement type and governing law. No client position is supplied,
  because development cases do not have a confirmed one.

Retrieval for every case excludes the query document and every document in its
provenance cluster, and keeps at most one candidate per source document.
A baseline row that is the same span as a ClauseMap row is marked in
``same_as_clausemap_rank`` with its text left blank; the reviewer skips it and the
ingest script copies the ClauseMap judgment. Citation exactness is checked mechanically against ``corpus/canonical`` and
recorded, so the reviewer does not need to do it.

Run from the repository root after ``clausemap build``:

    python eval/review/build_review_sheet.py
"""

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.index import _plain_text_fts_query, get_span  # noqa: E402
from clausemap.retrieval import MAX_POOL, build_candidate_pool  # noqa: E402

TOP_K = 3
POOL = 60

CASE_COLUMNS = [
    "case_id", "category", "query_span_id", "query_source_title", "query_section_ref",
    "query_source_url", "matter_summary", "search_query",
    # reviewer columns
    "accept_case", "expected_abstention", "represented_party_role",
    "seconds_to_first_useful_precedent", "case_notes",
]

REVIEW_COLUMNS = [
    "case_id", "category", "system", "matter_summary", "rank", "span_id",
    "source_title", "section_ref", "source_url", "execution_status",
    "citation_exact_machine_check", "same_as_clausemap_rank", "candidate_text",
    "machine_draft_label",
    # reviewer columns
    "is_correct_category", "useful_precedent", "orientation_correct", "notes",
]


def summarise(text, limit=600):
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[: limit - 1].rstrip() + "…"


def citation_exact(span, canonical_dir):
    path = canonical_dir / f"{span['document_id']}.txt"
    if not path.exists():
        return False
    canonical = path.read_text(encoding="utf-8")
    return canonical[span["start_offset"]:span["end_offset"]] == span["text"]


def excluded_documents(connection, case):
    excluded = {case["query_document_id"]}
    excluded.update(item["document_id"] for item in case.get("excluded_documents", []))
    cluster = case.get("query_provenance_cluster_id")
    if cluster:
        excluded.update(
            row[0] for row in connection.execute(
                "SELECT document_id FROM documents WHERE provenance_cluster_id = ?", (cluster,)
            )
        )
    return excluded


def keyword_baseline(database, query, limit):
    fts = _plain_text_fts_query(query)
    if not fts:
        return []
    connection = sqlite3.connect(str(database))
    connection.row_factory = sqlite3.Row
    rows = connection.execute(
        "SELECT s.span_id, s.document_id, s.start_offset, s.end_offset, s.section_ref, s.text, "
        "d.title, d.execution_status, d.source_url, bm25(spans_fts) AS text_score "
        "FROM spans_fts f JOIN spans s ON s.span_id = f.span_id JOIN documents d USING(document_id) "
        "WHERE spans_fts MATCH ? ORDER BY text_score ASC, d.document_id, s.start_offset LIMIT ?",
        (fts, limit),
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def clausemap_candidates(root, database, case, query_span):
    """The product's own ranking for this case, one candidate per source cluster."""
    context = case.get("matter_context", {})
    pool = build_candidate_pool(
        database, root / "taxonomy/clause-categories.v1.json", root / "taxonomy/search-cues.v1.json",
        case["category_id"], query_span["text"],
        {"agreement_type": context.get("agreement_type", ""), "governing_law": context.get("governing_law", "")},
        limit=MAX_POOL, per_cluster=1, manifest_path=root / "corpus/manifest.csv",
        exclude_span_ids=[query_span["span_id"]],
    )
    return pool["candidates"]


def top_distinct(results, excluded, k=TOP_K):
    chosen, seen = [], set()
    for item in results:
        if item["document_id"] in excluded or item["document_id"] in seen:
            continue
        seen.add(item["document_id"])
        chosen.append(item)
        if len(chosen) == k:
            break
    return chosen


def build(root, output_dir):
    database = root / "corpus/clausemap.sqlite"
    canonical_dir = root / "corpus/canonical"
    if not database.exists():
        raise SystemExit("Index not found. Run `clausemap build` first.")
    cases = [json.loads(p.read_text(encoding="utf-8"))
             for p in sorted((root / "eval/cases/development").glob("*.json"))]
    connection = sqlite3.connect(str(database))
    case_rows, review_rows = [], []
    for case in cases:
        query_span = get_span(database, case["query_input_span_id"])
        if not query_span:
            raise SystemExit(f"{case['case_id']}: query span not in index")
        query = case.get("keyword_baseline_query") or case["category_id"].replace("_", " ")
        summary = summarise(query_span["text"])
        excluded = excluded_documents(connection, case)
        case_rows.append({
            "case_id": case["case_id"], "category": case["category_id"],
            "query_span_id": query_span["span_id"], "query_source_title": query_span["title"],
            "query_section_ref": query_span["section_ref"], "query_source_url": query_span["source_url"],
            "matter_summary": summary, "search_query": query,
            "accept_case": "", "expected_abstention": "N", "represented_party_role": "",
            "seconds_to_first_useful_precedent": "", "case_notes": "",
        })
        systems = {
            "clausemap": top_distinct(clausemap_candidates(root, database, case, query_span), excluded),
            "keyword_baseline": top_distinct(keyword_baseline(database, query, POOL), excluded),
        }
        clausemap_ranks = {item["span_id"]: rank for rank, item in enumerate(systems["clausemap"], start=1)}
        for system, results in systems.items():
            for rank, item in enumerate(results, start=1):
                duplicate = clausemap_ranks.get(item["span_id"], "") if system == "keyword_baseline" else ""
                span = get_span(database, item["span_id"])
                review_rows.append({
                    "case_id": case["case_id"], "category": case["category_id"], "system": system,
                    "matter_summary": summary, "rank": rank, "span_id": span["span_id"],
                    "source_title": span["title"], "section_ref": span["section_ref"],
                    "source_url": span["source_url"], "execution_status": span["execution_status"],
                    "citation_exact_machine_check": "Y" if citation_exact(span, canonical_dir) else "N",
                    "same_as_clausemap_rank": duplicate,
                    "candidate_text": "" if duplicate else span["text"],
                    "machine_draft_label": (
                        f"{span['review_status']}: ranked against the query passage within {case['category_id']}"
                        if system == "clausemap"
                        else f"keyword match for '{query}' (no category filter)"
                    ),
                    "is_correct_category": "", "useful_precedent": "",
                    "orientation_correct": "NA" if system == "clausemap" else "", "notes": "",
                })
    connection.close()
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, columns, rows in (("case_sheet.csv", CASE_COLUMNS, case_rows),
                                ("review_sheet.csv", REVIEW_COLUMNS, review_rows)):
        with (output_dir / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
    return len(case_rows), len(review_rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args(argv)
    cases, rows = build(args.root, args.output_dir)
    print(f"Wrote {cases} cases and {rows} candidate rows to {args.output_dir}")


if __name__ == "__main__":
    main()
