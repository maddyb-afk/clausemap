#!/usr/bin/env python3
"""Remove collected documents that are no longer part of the corpus.

A document leaves the corpus when the candidate audit rejects its source (for
example as an amendment or a loan agreement). Its text file would otherwise
linger in corpus/documents although nothing refers to it. The verified raw
download stays in the cache, so a removed document can always be rebuilt.
"""

import argparse
import csv
from pathlib import Path


def unreferenced(documents_dir: Path, sources_path: Path, root: Path):
    with sources_path.open(newline="", encoding="utf-8") as handle:
        referenced = {(root / row["local_path"]).resolve() for row in csv.DictReader(handle) if row.get("local_path")}
    return sorted(path for path in documents_dir.glob("*.md") if path.resolve() not in referenced)


def main(argv=None) -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--documents-dir", type=Path, default=root / "corpus/documents")
    parser.add_argument("--sources", type=Path, default=root / "corpus/sources.csv")
    parser.add_argument("--dry-run", action="store_true", help="list the files without removing them")
    args = parser.parse_args(argv)
    stale = unreferenced(args.documents_dir, args.sources, root)
    for path in stale:
        if args.dry_run:
            print(path.name)
        else:
            path.unlink()
    print(f"{'Would remove' if args.dry_run else 'Removed'} {len(stale)} documents no longer in the corpus.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
