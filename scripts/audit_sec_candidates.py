#!/usr/bin/env python3
"""Apply narrow, reproducible document-type exclusions to SEC candidates."""

import argparse
import csv
import json
import os
import re
from pathlib import Path

from discover_sec_contracts import (
    CANDIDATE_FIELDS, OPENING_ZONE_CHARS, opening_exclusion_reason, title_exclusion_reason, visible_text,
)
from http_cache import VerifiedDownloadCache


UNNAMED_OPENING = "opening does not name the document"


def _named_title(text, category):
    """The agreement title the opening uses, taken from the category's own list."""
    opening = text[:OPENING_ZONE_CHARS].casefold()
    found = [(opening.find(phrase.casefold()), -len(phrase), phrase) for phrase in category["title_phrases"]]
    found = [item for item in found if item[0] >= 0]
    return min(found)[2].title() if found else category["label"]


def _opening_text(url, cache, local_documents):
    cached = cache.load(url) if cache is not None else None
    if cached is not None:
        return visible_text(cached.body)
    path = local_documents.get(url)
    if path is None or not path.is_file():
        return ""
    # A collected document: drop its provenance header and the notice line.
    body = path.read_text(encoding="utf-8").split("\n---\n", 1)[-1]
    return re.sub(r"^\s*>[^\n]*\n", "", body, count=1).strip()


def collected_documents(sources_path, root):
    """Map each collected source URL to its local document, where one exists."""
    if not sources_path.is_file():
        return {}
    with sources_path.open(newline="", encoding="utf-8") as handle:
        return {
            row["source_url"]: root / row["local_path"]
            for row in csv.DictReader(handle)
            if row.get("collection_status") == "success" and row.get("local_path")
        }


def audit(rows, categories, cache=None, local_documents=None):
    """Mark candidates that are the wrong kind of document.

    The title is always checked. Where the exhibit is in the verified download
    cache, or was collected before that cache existed, its opening lines are
    checked too, without contacting the network.
    An exhibit that turns out to be a complete agreement of another searched
    type is re-filed under that type instead of being rejected.

    Returns (rejected, refiled).
    """
    by_id = {category["id"]: category for category in categories}
    excluded = refiled = 0
    for row in rows:
        category = by_id.get(row.get("contract_category", ""))
        if not category or row.get("selection_status") == "rejected":
            continue
        reason = title_exclusion_reason(category, row.get("document_title", ""))
        if not reason:
            text = _opening_text(row.get("source_url", ""), cache, local_documents or {})
            if text:
                reason = opening_exclusion_reason(text, category)
                if reason and reason.startswith(UNNAMED_OPENING):
                    for other in categories:
                        if other is category or not other.get("title_phrases"):
                            continue
                        if opening_exclusion_reason(text, other) is not None:
                            continue
                        title = _named_title(text, other)
                        if title_exclusion_reason(other, title):
                            continue
                        row["contract_category"] = other["id"]
                        row["agreement_type"] = other["label"]
                        row["document_title"] = title
                        reason = None
                        refiled += 1
                        break
        if reason:
            row["selection_status"] = "rejected"
            row["exclusion_reason"] = reason
            excluded += 1
    return excluded, refiled


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=root / "corpus/sec_candidates.csv")
    parser.add_argument("--categories", type=Path, default=root / "corpus/categories.json")
    parser.add_argument("--cache-dir", type=Path, default=root / "corpus/cache/downloads")
    parser.add_argument("--sources", type=Path, default=root / "corpus/sources.csv")
    parser.add_argument("--titles-only", action="store_true", help="skip the check of cached exhibit openings")
    args = parser.parse_args(argv)

    with args.candidates.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    categories = json.loads(args.categories.read_text(encoding="utf-8"))["categories"]
    cache = None if args.titles_only else VerifiedDownloadCache(args.cache_dir)
    local_documents = {} if args.titles_only else collected_documents(args.sources, root)
    excluded, refiled = audit(rows, categories, cache, local_documents)

    temporary = args.candidates.with_suffix(args.candidates.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, args.candidates)
    rejected_total = sum(row.get("selection_status") == "rejected" for row in rows)
    print(
        f"Audited {len(rows)} candidates; newly rejected {excluded}, re-filed {refiled} under another type; "
        f"{rejected_total} rejected in total."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
