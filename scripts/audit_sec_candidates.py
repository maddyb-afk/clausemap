#!/usr/bin/env python3
"""Apply narrow, reproducible document-type exclusions to SEC candidates."""

import argparse
import csv
import json
import os
from pathlib import Path

from discover_sec_contracts import CANDIDATE_FIELDS, title_exclusion_reason


def audit(rows, categories):
    by_id = {category["id"]: category for category in categories}
    excluded = 0
    for row in rows:
        category = by_id.get(row.get("contract_category", ""))
        if not category:
            continue
        reason = title_exclusion_reason(category, row.get("document_title", ""))
        if reason:
            row["selection_status"] = "rejected"
            row["exclusion_reason"] = reason
            excluded += 1
    return excluded


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=root / "corpus/sec_candidates.csv")
    parser.add_argument("--categories", type=Path, default=root / "corpus/categories.json")
    args = parser.parse_args(argv)

    with args.candidates.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    categories = json.loads(args.categories.read_text(encoding="utf-8"))["categories"]
    excluded = audit(rows, categories)

    temporary = args.candidates.with_suffix(args.candidates.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, args.candidates)
    print(f"Audited {len(rows)} candidates; marked {excluded} as rejected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
