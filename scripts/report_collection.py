#!/usr/bin/env python3
"""Generate a human-readable collection report from the corpus manifests."""

import argparse
import csv
from collections import Counter
from pathlib import Path


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def clean(value):
    return (value or "unknown").replace("|", "\\|").replace("\n", " ").strip()


def build_report(manifest_rows, source_rows):
    source_by_url = {row["source_url"]: row for row in source_rows}
    local = [row for row in manifest_rows if row["extraction_status"].startswith("success")]
    failed = [row for row in manifest_rows if row["extraction_status"] == "failed"]
    unattempted = [row for row in manifest_rows if row["extraction_status"] == "not_attempted"]
    lines = [
        "# Corpus collection report", "", "Generated from `corpus/manifest.csv` and `corpus/sources.csv`.", "",
        "Machine classifications are provisional and not lawyer-validated.", "", "## Summary", "",
        f"- Registry records: {len(manifest_rows)}",
        f"- Local documents: {len(local)}",
        f"- Recorded failures: {len(failed)}",
        f"- Not attempted: {len(unattempted)}", "",
        "## Successfully collected local documents", "",
        "| Document ID | Title | Agreement type | Source kind | Extraction | Public source |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in sorted(local, key=lambda item: (item["source_kind"], item["document_title"].casefold(), item["document_id"])):
        lines.append(
            f"| `{clean(row['document_id'])}` | {clean(row['document_title'])} | `{clean(row['agreement_type'])}` | "
            f"`{clean(row['source_kind'])}` | `{clean(row['extraction_status'])}` | [source]({row['source_url']}) |"
        )
    lines.extend(["", "## Recorded failures", "", "| Title | Source kind | Recorded reason | Public source |", "| --- | --- | --- | --- |"])
    for row in failed:
        source = source_by_url.get(row["source_url"], {})
        reason = source.get("failure_reason") or row.get("audit_flags") or "unknown"
        lines.append(
            f"| {clean(row['document_title'])} | `{clean(row['source_kind'])}` | {clean(reason)} | [source]({row['source_url']}) |"
        )
    reason_counts = Counter(
        (source_by_url.get(row["source_url"], {}).get("failure_reason") or "unknown").split(":", 1)[0]
        for row in failed
    )
    lines.extend(["", "Failure classes: " + ", ".join(f"{key} ({value})" for key, value in sorted(reason_counts.items())) + ".", ""])
    lines.extend(["## Not-yet-attempted registry sources", "", "| Document ID | Title | Discovery label | Public source |", "| --- | --- | --- | --- |"])
    for row in unattempted:
        lines.append(
            f"| `{clean(row['document_id'])}` | {clean(row['document_title'])} | `{clean(row['source_category_label'])}` | [source]({row['source_url']}) |"
        )
    lines.extend([
        "", "## Interpretation", "",
        "A local file is not automatically an executed, negotiated, complete, correctly classified, or comparable agreement. "
        "Use `docs/archive/CORPUS_AUDIT.md` and the manifest review fields before relying on a document as precedent.", "",
    ])
    return "\n".join(lines)


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=root / "corpus/manifest.csv")
    parser.add_argument("--sources", type=Path, default=root / "corpus/sources.csv")
    parser.add_argument("--output", type=Path, default=root / "docs/archive/COLLECTION_REPORT.md")
    args = parser.parse_args(argv)
    report = build_report(read_rows(args.manifest), read_rows(args.sources))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
