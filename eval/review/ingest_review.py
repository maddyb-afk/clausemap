#!/usr/bin/env python3
"""Turn a completed lawyer review sheet into lawyer-validated evaluation labels.

Dry run by default: validates the filled sheets, builds the labels in memory,
checks them against ``schemas/evaluation-label.schema.json`` and prints the
metrics they would produce. Nothing is written unless ``--write`` is given.

    python eval/review/ingest_review.py --reviewer "Madhav Behl"
    python eval/review/ingest_review.py --reviewer "Madhav Behl" --write
    clausemap evaluate --cases-dir eval/cases/development \\
        --labels-dir eval/labels/development

Only cases marked ``accept_case = Y`` become ``lawyer_validated``. Rejected (N)
cases keep their machine-draft label, so they are excluded from metrics.
"""

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from clausemap.evaluation import calculate_metrics  # noqa: E402

YES, NO = {"y", "yes", "true", "1"}, {"n", "no", "false", "0"}


class ReviewError(ValueError):
    pass


def parse_bool(value, field, where, allow_blank=False):
    text = (value or "").strip().casefold()
    if text in YES:
        return True
    if text in NO:
        return False
    if allow_blank and text in {"", "na", "n/a"}:
        return None
    raise ReviewError(f"{where}: {field} must be Y or N (got {value!r})")


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def build_labels(case_rows, review_rows, reviewer, reviewed_at, allow_partial=False):
    """Return (labels, rejected_case_ids, skipped_case_ids, errors)."""
    errors, labels, rejected, skipped = [], [], [], []
    by_case = {}
    for row in review_rows:
        by_case.setdefault(row["case_id"], []).append(row)
    for case in case_rows:
        case_id = case["case_id"]
        decision = (case.get("accept_case") or "").strip()
        if not decision:
            (skipped if allow_partial else errors).append(
                case_id if allow_partial else f"{case_id}: accept_case is blank"
            )
            continue
        try:
            accepted = parse_bool(decision, "accept_case", case_id)
            if not accepted:
                rejected.append(case_id)
                continue
            expected_abstention = parse_bool(case.get("expected_abstention") or "N", "expected_abstention", case_id)
            seconds = (case.get("seconds_to_first_useful_precedent") or "").strip()
            seconds = float(seconds) if seconds else None
            rows = by_case.get(case_id, [])
            clausemap = sorted((r for r in rows if r["system"] == "clausemap"), key=lambda r: int(r["rank"]))
            baseline = sorted((r for r in rows if r["system"] == "keyword_baseline"), key=lambda r: int(r["rank"]))
            useful_by_rank = {}
            assessments = []
            for row in clausemap:
                where = f"{case_id} clausemap rank {row['rank']}"
                useful = parse_bool(row.get("useful_precedent"), "useful_precedent", where)
                category = parse_bool(row.get("is_correct_category"), "is_correct_category", where)
                exact = (row.get("citation_exact_machine_check") or "").strip().upper() == "Y"
                useful_by_rank[row["rank"]] = useful
                assessments.append({
                    "rank": int(row["rank"]), "span_id": row["span_id"],
                    "lawyer_useful": useful, "citation_exact": exact,
                    "category_correct": category, "unsupported_citation": not exact,
                    "orientation_assessments": [], "notes": (row.get("notes") or "").strip(),
                })
            baseline_assessments = []
            for row in baseline:
                where = f"{case_id} keyword_baseline rank {row['rank']}"
                duplicate = (row.get("same_as_clausemap_rank") or "").strip()
                if duplicate:
                    if duplicate not in useful_by_rank:
                        raise ReviewError(f"{where}: refers to missing clausemap rank {duplicate}")
                    useful = useful_by_rank[duplicate]
                else:
                    useful = parse_bool(row.get("useful_precedent"), "useful_precedent", where)
                baseline_assessments.append({
                    "rank": int(row["rank"]), "span_id": row["span_id"],
                    "lawyer_useful": useful, "notes": (row.get("notes") or "").strip(),
                })
        except (ReviewError, ValueError) as error:
            errors.append(str(error))
            continue
        labels.append({
            "schema_version": "1.0.0",
            "case_id": case_id,
            "legal_review_status": "lawyer_validated",
            "reviewer": reviewer,
            "reviewed_at": reviewed_at,
            "expected_abstention": expected_abstention,
            "actual_abstention": not assessments,
            "result_assessments": assessments,
            "keyword_baseline_assessments": baseline_assessments,
            # Retrieval-only cases have no model output; this field is not meaningful here.
            "output_schema_valid": True,
            "seconds_to_first_useful_precedent": seconds,
            "review_notes": ("Retrieval-only development review via eval/review sheet. "
                             + (case.get("case_notes") or "").strip()).strip(),
        })
    return labels, rejected, skipped, errors


def validate_labels(labels, schema_path):
    import jsonschema
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    problems = []
    for label in labels:
        problems.extend(f"{label['case_id']}: {e.message}" for e in validator.iter_errors(label))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--case-sheet", type=Path, default=HERE / "case_sheet.csv")
    parser.add_argument("--review-sheet", type=Path, default=HERE / "review_sheet.csv")
    parser.add_argument("--labels-dir", type=Path, default=ROOT / "eval/labels/development")
    parser.add_argument("--schema", type=Path, default=ROOT / "schemas/evaluation-label.schema.json")
    parser.add_argument("--reviewer", required=True, help="name of the reviewing lawyer")
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--allow-partial", action="store_true", help="skip cases with blank accept_case")
    parser.add_argument("--write", action="store_true", help="write label files (default: dry run)")
    args = parser.parse_args(argv)

    labels, rejected, skipped, errors = build_labels(
        read_csv(args.case_sheet), read_csv(args.review_sheet), args.reviewer, args.date, args.allow_partial
    )
    errors += validate_labels(labels, args.schema)
    if errors:
        print("Review sheet has problems; nothing written:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"Accepted: {len(labels)}  Rejected: {len(rejected)}  Skipped (blank): {len(skipped)}")
    if rejected:
        print("Rejected cases (left as machine drafts):", ", ".join(rejected))
    print(json.dumps(calculate_metrics(labels), indent=2))
    if args.write:
        args.labels_dir.mkdir(parents=True, exist_ok=True)
        for label in labels:
            path = args.labels_dir / f"{label['case_id']}.json"
            path.write_text(json.dumps(label, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Wrote {len(labels)} label files to {args.labels_dir}")
    else:
        print("Dry run: re-run with --write to save the labels.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
