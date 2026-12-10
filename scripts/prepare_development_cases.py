#!/usr/bin/env python3
"""Prepare balanced, explicitly unvalidated ClauseMap development-case drafts."""

import argparse
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path


PLACEHOLDER = "to_be_confirmed_by_lawyer_before_freezing"
HEADING_TERMS = {
    "parties": ("parties", "agreement"),
    "term": ("term", "duration"),
    "renewal": ("renewal", "renew", "term"),
    "termination": ("termination", "terminate"),
    "fees_payment": ("fees", "payment", "invoic"),
    "warranties": ("warrant", "representations"),
    "disclaimers": ("disclaimer", "disclaim"),
    "limitation_of_liability": ("limitation of liability", "limited liability", "liability"),
    "indemnification": ("indemn",),
    "ip_ownership": ("intellectual property", "ownership"),
    "licenses": ("license", "licence", "grant of rights"),
    "confidentiality": ("confidential",),
    "data_privacy": ("data protection", "privacy", "personal data", "security"),
    "assignment": ("assignment", "assignability", "novation"),
    "governing_law": ("governing law", "choice of law", "applicable law"),
    "dispute_resolution": ("dispute", "arbitration", "jurisdiction", "venue"),
    "force_majeure": ("force majeure",),
    "modification_amendment": ("amendment", "modification", "changes to"),
}

# These spans were machine-screened for clear, category-specific headings after the
# first diversity-only pass produced incidental mentions. They are still draft
# evaluation inputs: this list is not a legal label and each passage requires lawyer
# review before a case may be frozen.
CURATED_DRAFT_SPANS = {
    "renewal": "span-426ab7c11ed0a35fa9f8",
    "fees_payment": "span-72ead8cdc91c4227a3dc",
    "indemnification": "span-aca89aefaed558f0ea16",
    "licenses": "span-1c57731d7400a43df4e9",
    "confidentiality": "span-8d6290b181ec3619ee00",
    "governing_law": "span-46b39c2e3bd52ba3dcd9",
    "dispute_resolution": "span-d9c2deac453cc2f83b00",
    "force_majeure": "span-791b5b5dcbcd04cb8fbb",
}


def read_manifest(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_spans(database):
    connection = sqlite3.connect(str(database))
    connection.row_factory = sqlite3.Row
    rows = connection.execute(
        "SELECT s.span_id, s.document_id, s.section_ref, s.category_ids, s.text, "
        "d.agreement_type, d.source_kind, d.governing_law, d.provenance_cluster_id "
        "FROM spans s JOIN documents d USING(document_id)"
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def span_quality(span, cues, category_id):
    text = span["text"]
    section = span["section_ref"] or ""
    cue_match = any(cue.casefold() in text.casefold() for cue in cues)
    heading_match = any(term in section.casefold() for term in HEADING_TERMS[category_id])
    return (
        0 if heading_match else 1,
        0 if cue_match else 1,
        1 if section.startswith("offset:") else 0,
        1 if section.casefold().startswith("exhibit") else 0,
        1 if text.count(" | ") > 10 else 0,
        1 if len(text) < 140 else 0,
        abs(min(len(text), 1_500) - 900),
        span["document_id"],
        span["span_id"],
    )


def select_cases(manifest_rows, spans, taxonomy, cue_payload):
    documents = {row["document_id"]: row for row in manifest_rows}
    cluster_members = defaultdict(list)
    for row in manifest_rows:
        if row.get("provenance_cluster_id") not in {"", "unknown", None}:
            cluster_members[row["provenance_cluster_id"]].append(row)
    used_documents = set()
    used_clusters = set()
    used_types = Counter()
    cases = []
    for category in taxonomy["categories"]:
        category_id = category["id"]
        marker = f"|{category_id}|"
        candidates = []
        for span in spans:
            if marker not in span["category_ids"]:
                continue
            row = documents.get(span["document_id"])
            if not row or row.get("duplicate_of_document_id") not in {"", "none_identified", None}:
                continue
            if row.get("document_nature") in {"template_or_model_form_candidate", "amendment_or_supplement_candidate"}:
                continue
            nature_rank = {
                "executed_agreement_candidate": 0,
                "standard_online_terms": 1,
                "sec_filing_exhibit_unclassified": 2,
            }.get(row.get("document_nature"), 3)
            quality = span_quality(span, cue_payload["categories"][category_id], category_id)
            score = (
                0 if span["span_id"] == CURATED_DRAFT_SPANS.get(category_id) else 1,
                quality[0], quality[1], quality[2], quality[3], quality[4],
                nature_rank,
                1 if row["document_id"] in used_documents else 0,
                1 if row.get("provenance_cluster_id") in used_clusters else 0,
                used_types[row.get("agreement_type") or "unknown"],
                *quality[5:],
            )
            candidates.append((score, row, span))
        if not candidates:
            raise ValueError(f"no eligible development candidate for {category_id}")
        _, row, span = min(candidates, key=lambda item: item[0])
        cluster = row["provenance_cluster_id"]
        excluded = [{"document_id": row["document_id"], "reason": "query_document"}]
        for member in cluster_members.get(cluster, []):
            if member["document_id"] == row["document_id"]:
                continue
            reason = "duplicate" if member.get("duplicate_of_document_id") not in {"", "none_identified", None} else "same_provenance_cluster"
            excluded.append({"document_id": member["document_id"], "reason": reason})
        baseline = cue_payload["categories"][category_id][0]
        case_id = f"dev-{category_id.replace('_', '-')}-001"
        case = {
            "schema_version": "1.0.0",
            "case_id": case_id,
            "case_review_status": "machine_draft_unvalidated",
            "split": "development",
            "category_id": category_id,
            "query_document_id": row["document_id"],
            "query_provenance_cluster_id": cluster,
            "query_input_span_id": span["span_id"],
            "expected_abstention": False,
            "matter_context": {
                "agreement_type": row.get("agreement_type") or "unknown",
                "represented_party_role": PLACEHOLDER,
                "governing_law": row.get("governing_law") or "unknown",
                "negotiating_position": PLACEHOLDER,
                "acceptable_fallback": PLACEHOLDER,
                "permitted_source_kinds": ["sec_edgar", "canonical_web"],
            },
            "keyword_baseline_query": baseline,
            "excluded_documents": excluded,
            "frozen_at": "",
            "preparation_notes": (
                "Machine-selected for category and corpus diversity. A lawyer must inspect the source, "
                "confirm matter context and expected abstention, then freeze or reject this case."
            ),
        }
        cases.append((case, row, span))
        used_documents.add(row["document_id"])
        used_clusters.add(cluster)
        used_types[row.get("agreement_type") or "unknown"] += 1
    return cases


def label_template(case_id):
    return {
        "schema_version": "1.0.0",
        "case_id": case_id,
        "legal_review_status": "machine_draft_unvalidated",
        "reviewer": "",
        "reviewed_at": "",
        "expected_abstention": False,
        "actual_abstention": False,
        "result_assessments": [],
        "keyword_baseline_assessments": [],
        "output_schema_valid": False,
        "seconds_to_first_useful_precedent": None,
        "review_notes": "Not reviewed. Complete only after the corresponding case is lawyer-confirmed and frozen.",
    }


def write_cases(cases, cases_dir, labels_dir, summary_path):
    cases_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Development sample prepared for lawyer review", "",
        "These 18 cases are machine-selected drafts, one per baseline clause category.",
        "They are not frozen, lawyer-validated, or benchmark results. The reviewer must confirm", 
        "the source passage, matter context, provenance cluster and abstention expectation.", "",
        "| Category | Query document | Agreement type | Source kind | Section/span |",
        "| --- | --- | --- | --- | --- |",
    ]
    for case, row, span in cases:
        case_path = cases_dir / f"{case['case_id']}.json"
        label_path = labels_dir / f"{case['case_id']}.json"
        case_path.write_text(json.dumps(case, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        label_path.write_text(json.dumps(label_template(case["case_id"]), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        section = (span.get("section_ref") or "unknown").replace("|", "\\|")
        title = (row.get("document_title") or "unknown").replace("|", "\\|")
        lines.append(
            f"| `{case['category_id']}` | {title} (`{row['document_id']}`) | "
            f"`{row.get('agreement_type') or 'unknown'}` | `{row.get('source_kind') or 'unknown'}` | "
            f"{section} / `{span['span_id']}` |"
        )
    lines.extend([
        "", "## What the reviewer does next", "",
        "Follow `docs/LAWYER_VALIDATION_GUIDE.md`. Reject or replace weak cases; fill in the",
        "represented role, negotiating position and fallback; verify cluster independence;",
        "then set `case_review_status` to `lawyer_confirmed_frozen` and record `frozen_at`.",
        "Do not calculate or publish performance from these machine drafts.", "",
    ])
    summary_path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=root / "corpus/manifest.csv")
    parser.add_argument("--database", type=Path, default=root / "corpus/clausemap.sqlite")
    parser.add_argument("--taxonomy", type=Path, default=root / "taxonomy/clause-categories.v1.json")
    parser.add_argument("--cues", type=Path, default=root / "taxonomy/search-cues.v1.json")
    parser.add_argument("--cases-dir", type=Path, default=root / "eval/cases/development")
    parser.add_argument("--labels-dir", type=Path, default=root / "eval/labels/development")
    parser.add_argument("--summary", type=Path, default=root / "eval/DEVELOPMENT_SAMPLE.md")
    args = parser.parse_args(argv)
    taxonomy = json.loads(args.taxonomy.read_text(encoding="utf-8"))
    cues = json.loads(args.cues.read_text(encoding="utf-8"))
    cases = select_cases(read_manifest(args.manifest), load_spans(args.database), taxonomy, cues)
    write_cases(cases, args.cases_dir, args.labels_dir, args.summary)
    print(f"Prepared {len(cases)} machine-draft development cases in {args.cases_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
