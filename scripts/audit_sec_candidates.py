#!/usr/bin/env python3
"""Apply narrow, reproducible document-type exclusions to SEC candidates.

Two screens run here. The automatic one reads how each exhibit names itself. The
reviewed one applies `corpus/reviewed_decisions.csv`: decisions taken after someone
read an exhibit's opening and found that the automatic screen had let through a
document that is not a whole agreement of its type, or had filed it under the wrong
type. Every such decision is a row in that file with its reason, and shows in
`sec_candidates.csv` as a rejection beginning "reviewed"; nothing is removed silently.
"""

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
REVIEW_FIELDS = [
    "source_url", "company", "document_title", "filed_as", "decision", "refile_category",
    "reason", "reviewed_on", "review_basis",
]
REVIEW_DECISIONS = ("exclude", "refile")


def read_reviewed(path, category_ids=None):
    """Reviewed decisions by source URL. A malformed row stops the run instead of being skipped."""
    if path is None or not Path(path).is_file():
        return {}
    decisions = {}
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle), start=2):
            url, decision = row.get("source_url", "").strip(), row.get("decision", "").strip()
            problem = None
            if not url or decision not in REVIEW_DECISIONS:
                problem = f"needs a source_url and a decision of {' or '.join(REVIEW_DECISIONS)}"
            elif not row.get("reason", "").strip() or not row.get("reviewed_on", "").strip():
                problem = "needs a reason and a review date"
            elif decision == "refile" and (
                not row.get("refile_category") or (category_ids is not None and row["refile_category"] not in category_ids)
            ):
                problem = "re-files under a category that is not in categories.json"
            elif url in decisions:
                problem = "repeats a source_url"
            if problem:
                raise ValueError(f"{path}: row {number} {problem}")
            decisions[url] = row
    return decisions


def _apply_reviewed(row, decision, by_id):
    """Apply one reviewed decision; returns "excluded", "refiled" or None when it changes nothing."""
    if decision["decision"] == "exclude":
        row["selection_status"] = "rejected"
        row["exclusion_reason"] = f"reviewed {decision['reviewed_on']}: {decision['reason']}"
        return "excluded"
    target = by_id[decision["refile_category"]]
    if row.get("contract_category") == target["id"]:
        return None
    row["contract_category"] = target["id"]
    row["agreement_type"] = target["label"]
    return "refiled"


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


def audit(rows, categories, cache=None, local_documents=None, reviewed=None):
    """Mark candidates that are the wrong kind of document.

    The title is always checked. Where the exhibit is in the verified download
    cache, or was collected before that cache existed, its opening lines are
    checked too, without contacting the network.
    An exhibit that turns out to be a complete agreement of another searched
    type is re-filed under that type instead of being rejected.
    A reviewed decision (see `read_reviewed`) overrides the automatic screen for
    its exhibit: an exclusion rejects it with the recorded reason, and a re-filing
    moves it to the reviewed type without the automatic check second-guessing it.

    Returns (rejected, refiled).
    """
    by_id = {category["id"]: category for category in categories}
    excluded = refiled = 0
    for row in rows:
        category = by_id.get(row.get("contract_category", ""))
        if not category or row.get("selection_status") == "rejected":
            continue
        decision = (reviewed or {}).get(row.get("source_url", ""))
        if decision:
            outcome = _apply_reviewed(row, decision, by_id)
            excluded += outcome == "excluded"
            refiled += outcome == "refiled"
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
    parser.add_argument("--reviewed", type=Path, default=root / "corpus/reviewed_decisions.csv",
                        help="decisions recorded after reading an exhibit's opening")
    parser.add_argument("--titles-only", action="store_true", help="skip the check of cached exhibit openings")
    args = parser.parse_args(argv)

    with args.candidates.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    categories = json.loads(args.categories.read_text(encoding="utf-8"))["categories"]
    cache = None if args.titles_only else VerifiedDownloadCache(args.cache_dir)
    local_documents = {} if args.titles_only else collected_documents(args.sources, root)
    try:
        reviewed = read_reviewed(args.reviewed, {category["id"] for category in categories})
    except ValueError as exc:
        parser.error(str(exc))
    excluded, refiled = audit(rows, categories, cache, local_documents, reviewed)

    temporary = args.candidates.with_suffix(args.candidates.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, args.candidates)
    rejected_total = sum(row.get("selection_status") == "rejected" for row in rows)
    reviewed_total = sum(row.get("exclusion_reason", "").startswith("reviewed ") for row in rows)
    print(
        f"Audited {len(rows)} candidates; newly rejected {excluded}, re-filed {refiled} under another type; "
        f"{rejected_total} rejected in total, {reviewed_total} of them by a recorded review."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
