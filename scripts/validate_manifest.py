#!/usr/bin/env python3
"""Validate collection-manifest fields, provenance, and registry membership."""

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import List, Optional

from http_cache import VerifiedDownloadCache


REQUIRED = {
    "company", "document_title", "agreement_type", "contract_category", "source_kind",
    "source_url", "retrieved_at", "local_path", "collection_status",
}
STATUSES = {"success", "failed", "robots_denied"}
SOURCE_KINDS = {"canonical_web", "regulator_web", "sec_edgar"}
# Sources whose text is kept on this computer only: a company's published terms are
# its own copyrighted page, and a regulator may ask for permission before its
# material is reproduced. A fresh copy of the repository does not have these files
# until `scripts/collect.py --source-kind KIND` fetches them. Only SEC exhibits are
# kept in the repository itself.
LOCAL_ONLY_SOURCE_KINDS = {"canonical_web", "regulator_web"}
def known_categories(root: Path) -> set:
    """Source categories are defined once, in corpus/categories.json."""
    data = json.loads((root / "corpus/categories.json").read_text(encoding="utf-8"))
    return {category["id"] for category in data["categories"]}


def _frontmatter_company(text: str):
    match = re.search(r"^company:\s*(.+)$", text, flags=re.MULTILINE)
    if not match:
        return None
    value = match.group(1).strip()
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value.strip('"\'')


def _frontmatter_value(text: str, field: str):
    match = re.search(rf"^{re.escape(field)}:\s*(.+)$", text, flags=re.MULTILINE)
    if not match:
        return None
    value = match.group(1).strip()
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value.strip('"\'')


def validate(
    manifest: Path,
    root: Path,
    registry: Path = None,
    check_files: bool = True,
    require_all_registry_sources: bool = False,
    not_present: Optional[List[str]] = None,
) -> List[str]:
    """Problems found in the manifest.

    Local-only source files that have not been fetched on this computer are not a
    problem; their paths are added to `not_present` when a list is given.
    """
    errors: List[str] = []
    with manifest.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            return [f"missing columns: {', '.join(sorted(missing))}"]
        rows = list(reader)

    categories = known_categories(Path(__file__).resolve().parents[1])
    seen = set()
    for number, row in enumerate(rows, start=2):
        key = (row["company"].strip().casefold(), row["source_url"].strip())
        if key in seen:
            errors.append(f"row {number}: duplicate company/source URL")
        seen.add(key)
        if row["collection_status"] not in STATUSES:
            errors.append(f"row {number}: invalid collection_status {row['collection_status']!r}")
        if row["source_kind"] not in SOURCE_KINDS:
            errors.append(f"row {number}: invalid source_kind {row['source_kind']!r}")
        if row["contract_category"] not in categories:
            errors.append(f"row {number}: invalid contract_category {row['contract_category']!r}")
        if not row["source_url"].startswith("https://"):
            errors.append(f"row {number}: source_url must use HTTPS")
        if row["source_kind"] == "sec_edgar":
            for field in ("sec_cik", "sec_accession", "sec_filing_form", "sec_filing_date", "sec_exhibit", "sec_filing_url"):
                if not row.get(field, "").strip():
                    errors.append(f"row {number}: SEC source requires {field}")
            if "sec.gov/Archives/edgar/" not in row["source_url"]:
                errors.append(f"row {number}: SEC source_url must point to an EDGAR archive")
        if row["collection_status"] == "success":
            if not row["local_path"]:
                errors.append(f"row {number}: success requires local_path")
            elif check_files:
                local = root / row["local_path"]
                if not local.is_file() and row["source_kind"] in LOCAL_ONLY_SOURCE_KINDS:
                    if not_present is not None:
                        not_present.append(row["local_path"])
                elif not local.is_file():
                    errors.append(f"row {number}: missing local file {row['local_path']}")
                else:
                    text = local.read_text(encoding="utf-8")
                    if row["source_url"] not in text or _frontmatter_company(text) != row["company"]:
                        errors.append(f"row {number}: local file lacks manifest provenance")
                    recorded_hash = row.get("content_sha256", "").strip()
                    if not re.fullmatch(r"[0-9a-f]{64}", recorded_hash):
                        errors.append(f"row {number}: success requires a SHA-256 content hash")
                    elif _frontmatter_value(text, "content_sha256") != recorded_hash:
                        errors.append(f"row {number}: local provenance hash does not match manifest")
                    cache = VerifiedDownloadCache(root / "corpus/cache/downloads")
                    body_path, metadata_path = cache._paths(row["source_url"])
                    if body_path.exists() or metadata_path.exists():
                        try:
                            cached = cache.load(row["source_url"])
                            if cached is None or cached.sha256 != recorded_hash:
                                errors.append(f"row {number}: verified raw cache hash does not match manifest")
                        except (ValueError, json.JSONDecodeError) as exc:
                            errors.append(f"row {number}: invalid raw cache: {exc}")
        elif not row.get("failure_reason", "").strip():
            errors.append(f"row {number}: failure requires failure_reason")

    if registry:
        with registry.open(newline="", encoding="utf-8") as handle:
            expected = {(row["company"].strip().casefold(), row["source_url"].strip()) for row in csv.DictReader(handle)}
        actual = set(seen)
        if require_all_registry_sources:
            for company, url in sorted(expected - actual):
                errors.append(f"manifest missing registry entry: {company} {url}")
        for company, url in sorted(actual - expected):
            errors.append(f"manifest has unregistered entry: {company} {url}")
    return errors


def main(argv=None) -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=root / "corpus/sources.csv")
    parser.add_argument("--registry", type=Path, default=root / "corpus/source_registry.csv")
    parser.add_argument("--skip-files", action="store_true")
    parser.add_argument("--require-all-registry-sources", action="store_true")
    args = parser.parse_args(argv)
    not_present: List[str] = []
    errors = validate(
        args.manifest, root, args.registry, not args.skip_files,
        require_all_registry_sources=args.require_all_registry_sources, not_present=not_present,
    )
    if not_present:
        print(f"Note: {len(not_present)} local-only source texts are not on this computer. Fetch them with "
              "scripts/collect.py --source-kind canonical_web and --source-kind regulator_web.")
    if errors:
        print("Manifest validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Manifest validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
