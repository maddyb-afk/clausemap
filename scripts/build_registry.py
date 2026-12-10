#!/usr/bin/env python3
"""Build the unified collection registry from web sources, regulator sources and SEC candidates."""

import argparse
import csv
import os
from collections import Counter
from pathlib import Path


REGISTRY_FIELDS = [
    "company", "document_title", "agreement_type", "contract_category", "source_kind",
    "source_url", "sec_cik", "sec_accession", "sec_filing_form", "sec_filing_date",
    "sec_exhibit", "sec_filing_url",
]


def read_csv(path: Path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def selected(rows):
    """Candidate rows a screen has not rejected."""
    return [row for row in rows if row.get("selection_status") != "rejected"]


def build(web_rows, candidate_rows, per_category=30, existing_rows=None):
    output = [{field: row.get(field, "") for field in REGISTRY_FIELDS} for row in web_rows]
    counts = Counter()
    seen_urls = {row["source_url"] for row in output}
    # Preserve previously registered SEC sources so expansion never silently drops
    # a collected file merely because newer candidates were discovered.
    # A source the audit has explicitly rejected is removed, and one it has
    # re-filed under another agreement type takes its current details.
    rejected_urls = {row["source_url"] for row in candidate_rows if row.get("selection_status") == "rejected"}
    current = {row["source_url"]: row for row in candidate_rows if row.get("selection_status") != "rejected"}
    for row in existing_rows or []:
        if row.get("source_kind") != "sec_edgar" or row.get("source_url") in seen_urls:
            continue
        if row["source_url"] in rejected_urls:
            continue
        row = current.get(row["source_url"], row)
        output.append({field: row.get(field, "") for field in REGISTRY_FIELDS})
        seen_urls.add(row["source_url"])
        counts[row.get("contract_category", "")] += 1
    candidates = sorted(
        (row for row in candidate_rows if row.get("selection_status") != "rejected"),
        key=lambda row: (row.get("contract_category", ""), row.get("sec_filing_date", ""), row.get("source_url", "")),
        reverse=True,
    )
    for row in candidates:
        category = row.get("contract_category", "")
        if not category or counts[category] >= per_category or row.get("source_url") in seen_urls:
            continue
        output.append({field: row.get(field, "") for field in REGISTRY_FIELDS})
        seen_urls.add(row["source_url"])
        counts[category] += 1
    return output


def write_registry(path: Path, rows):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REGISTRY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web", type=Path, default=root / "corpus/web_sources.csv")
    parser.add_argument("--regulator", type=Path, default=root / "corpus/sebi_candidates.csv",
                        help="agreements a regulator publishes itself; rows the screen rejected are left out")
    parser.add_argument("--sec", type=Path, default=root / "corpus/sec_candidates.csv")
    parser.add_argument("--output", type=Path, default=root / "corpus/source_registry.csv")
    parser.add_argument("--per-category", type=int, default=30)
    args = parser.parse_args(argv)
    published = read_csv(args.web) + selected(read_csv(args.regulator))
    rows = build(published, read_csv(args.sec), args.per_category, read_csv(args.output))
    write_registry(args.output, rows)
    counts = Counter(row["contract_category"] for row in rows)
    print(f"Wrote {len(rows)} registry rows to {args.output}")
    for category, count in sorted(counts.items()):
        print(f"- {category}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
