#!/usr/bin/env python3
"""Split SEC candidates into per-category shards for parallel discovery, and merge them back.

`discover_sec_contracts.py` writes one candidate file and resumes from it. To search
several categories at once without two processes writing the same file, `split` gives
every SEC category its own shard seeded with that category's existing candidates, each
discovery process runs with `--category ID --output SHARD --resume`, and `merge`
recombines the shards into `corpus/sec_candidates.csv`.

Parallel discovery must still respect the SEC's fair-access limit across all
processes together: with N processes, give each a `--delay` of at least N / 10 seconds.
"""

import argparse
import csv
import json
import os
from pathlib import Path

from discover_sec_contracts import CANDIDATE_FIELDS, read_candidates, write_candidates


def sec_category_ids(categories_path: Path):
    config = json.loads(categories_path.read_text(encoding="utf-8"))
    return [item["id"] for item in config["categories"] if item["source"] == "sec_edgar"]


def split(candidates, category_ids):
    """Return `{category_id: rows}` with every SEC category present, even if empty."""
    shards = {category_id: [] for category_id in category_ids}
    for row in candidates:
        shards.setdefault(row.get("contract_category", ""), []).append(row)
    return shards


def merge(shards, category_ids):
    """Concatenate shards in category order, keeping the first copy of any repeated exhibit.

    An exhibit can match two categories (a "license and supply agreement"). The first
    category in configuration order keeps it, identified by URL and by content hash.
    """
    ordered = list(category_ids) + sorted(set(shards) - set(category_ids))
    merged, seen_urls, seen_hashes = [], set(), set()
    for category_id in ordered:
        for row in shards.get(category_id, []):
            url, digest = row.get("source_url", ""), row.get("discovery_content_sha256", "")
            if url in seen_urls or (digest and digest in seen_hashes):
                continue
            seen_urls.add(url)
            if digest:
                seen_hashes.add(digest)
            merged.append({field: row.get(field, "") for field in CANDIDATE_FIELDS})
    return merged


def carry_rejections(merged, previous):
    """Keep rejections the audit has already recorded; returns how many were carried.

    Shards hold candidates as the search found them. The audit's verdicts live only
    in the merged file, and the audit can lose the evidence for one: the text of a
    rejected exhibit is deleted, and an older download may not be in the cache. A
    candidate that was rejected therefore stays rejected, with its reason, when the
    shards are merged again.
    """
    rejected = {
        row["source_url"]: row for row in previous if row.get("selection_status") == "rejected"
    }
    carried = 0
    for row in merged:
        earlier = rejected.get(row.get("source_url", ""))
        if earlier and row.get("selection_status") != "rejected":
            row["selection_status"] = "rejected"
            row["exclusion_reason"] = earlier.get("exclusion_reason", "")
            carried += 1
    return carried


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("split", "merge"))
    parser.add_argument("--candidates", type=Path, default=root / "corpus/sec_candidates.csv")
    parser.add_argument("--categories", type=Path, default=root / "corpus/categories.json")
    parser.add_argument("--shard-dir", type=Path, default=root / "corpus/cache/discovery")
    args = parser.parse_args(argv)
    category_ids = sec_category_ids(args.categories)

    if args.action == "split":
        args.shard_dir.mkdir(parents=True, exist_ok=True)
        for category_id, rows in split(read_candidates(args.candidates), category_ids).items():
            path = args.shard_dir / f"{category_id}.csv"
            if path.exists():
                print(f"kept existing shard {path.name} ({len(read_candidates(path))} rows)")
                continue
            write_candidates(path, rows)
            print(f"wrote {path.name} ({len(rows)} rows)")
        return 0

    shards = {path.stem: read_candidates(path) for path in sorted(args.shard_dir.glob("*.csv"))}
    if not shards:
        parser.error(f"no shards in {args.shard_dir}; run split and discovery first")
    previous = read_candidates(args.candidates)
    known = {row["source_url"] for row in previous}
    merged = merge(shards, category_ids)
    carried = carry_rejections(merged, previous)
    missing = known - {row["source_url"] for row in merged}
    if missing:
        parser.error(f"{len(missing)} existing candidates are absent from the shards; refusing to drop them")
    temporary = args.candidates.with_suffix(".csv.tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(merged)
    os.replace(temporary, args.candidates)
    print(f"Merged {len(merged)} candidates from {len(shards)} shards ({len(merged) - len(known)} new; "
          f"{carried} earlier rejections kept)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
