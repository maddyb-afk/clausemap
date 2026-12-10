#!/usr/bin/env python3
"""Generate a machine-readable audit summary without making legal validations."""

import argparse
import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def count_by(rows, field):
    return dict(sorted(Counter(row.get(field) or "unknown" for row in rows).items()))


def build_summary(rows, coverage=None):
    local = [row for row in rows if row.get("extraction_status", "").startswith("success")]
    collected_ids = {row["document_id"] for row in local}
    duplicate = [row for row in local if row.get("duplicate_of_document_id") not in {"", "none_identified", None}]
    potential = [
        row for row in local
        if row.get("document_nature") == "executed_agreement_candidate"
        and row.get("duplicate_of_document_id") in {"", "none_identified", None}
        and row.get("completeness_status") in {"appears_complete_unverified", "partially_redacted"}
    ]
    review_queue = []
    for row in local:
        flags = [item for item in (row.get("audit_flags") or "").split(";") if item and item != "none_identified"]
        if flags or row.get("document_nature") in {
            "sec_filing_exhibit_unclassified", "template_or_model_form_candidate", "amendment_or_supplement_candidate"
        }:
            review_queue.append({
                "document_id": row["document_id"],
                "document_title": row.get("document_title") or "unknown",
                "document_nature": row.get("document_nature") or "unknown",
                "audit_flags": flags,
            })
    category_support = (coverage or {}).get("categories", {})
    return {
        "schema_version": "1.0.0",
        "generated_on": date.today().isoformat(),
        "classification_status": "machine_audit_unvalidated",
        "registry_records": len(rows),
        "local_documents": len(local),
        "failed_or_unattempted_records": len(rows) - len(local),
        "source_kind_counts": count_by(local, "source_kind"),
        "document_nature_counts": count_by(local, "document_nature"),
        "agreement_type_counts": count_by(local, "agreement_type"),
        "execution_status_counts": count_by(local, "execution_status"),
        "completeness_status_counts": count_by(local, "completeness_status"),
        "local_provenance_clusters": len({row.get("provenance_cluster_id") for row in local}),
        "duplicate_documents": len(duplicate),
        "potential_overall_gate": {
            "required_executed_non_template_agreements": 30,
            "required_independent_provenance_clusters": 15,
            "machine_potentially_eligible_documents": len(potential),
            "machine_potentially_eligible_clusters": len({row.get("provenance_cluster_id") for row in potential}),
            "threshold_status": "not_human_validated",
            "warning": "Potential eligibility does not establish execution, completeness for any clause category, or independent provenance.",
        },
        "category_candidate_coverage": category_support,
        "review_queue": review_queue,
        "integrity": {
            "unique_collected_document_ids": len(collected_ids),
            "all_local_ids_unique": len(collected_ids) == len(local),
        },
        "warning": "All classifications, clusters, and category counts are provisional until reviewed by a lawyer.",
    }


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=root / "corpus/manifest.csv")
    parser.add_argument("--coverage", type=Path, default=root / "corpus/coverage.json")
    parser.add_argument("--output", type=Path, default=root / "corpus/audit_summary.json")
    args = parser.parse_args(argv)
    coverage = json.loads(args.coverage.read_text(encoding="utf-8")) if args.coverage.exists() else {}
    payload = build_summary(read_rows(args.manifest), coverage)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
