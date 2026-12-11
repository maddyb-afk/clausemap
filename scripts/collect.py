#!/usr/bin/env python3
"""Collect canonical public contract pages and write provenance-rich Markdown."""

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from clean_html import clean_html, slugify
from clean_pdf import clean_pdf
from http_cache import RateLimitedClient, VerifiedDownloadCache


DEFAULT_USER_AGENT = "ClauseMap/0.3 (public legal-document research; contact via repository issues)"
ACCEPTED_TYPES = "text/html,application/xhtml+xml,application/pdf,text/plain;q=0.9"
REQUIRED_REGISTRY_FIELDS = {"company", "document_title", "agreement_type", "source_url"}
REGISTRY_METADATA_FIELDS = [
    "company", "document_title", "agreement_type", "contract_category", "source_kind",
    "source_url", "sec_cik", "sec_accession", "sec_filing_form", "sec_filing_date",
    "sec_exhibit", "sec_filing_url",
]
MANIFEST_FIELDS = [
    *REGISTRY_METADATA_FIELDS, "retrieved_at", "local_path", "collection_status",
    "final_url", "content_sha256", "cache_status", "failure_reason",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def fetch(url: str, timeout: int = 30, user_agent: str = DEFAULT_USER_AGENT) -> Tuple[bytes, str, str]:
    response = RateLimitedClient(user_agent, delay=0, timeout=timeout, max_bytes=8_000_000).get(url)
    return response.body, response.final_url, response.content_type


class RobotsPolicy:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self._cache: Dict[Tuple[str, str], Tuple[Optional[urllib.robotparser.RobotFileParser], Optional[str]]] = {}

    def check(self, url: str, client: RateLimitedClient) -> Tuple[bool, str]:
        parts = urllib.parse.urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        cache_key = (origin, client.user_agent)
        if cache_key not in self._cache:
            robots_url = origin + "/robots.txt"
            parser = urllib.robotparser.RobotFileParser(robots_url)
            try:
                response = client.get(robots_url, accept="text/plain,*/*;q=0.5")
                parser.parse(response.body.decode("utf-8", errors="replace").splitlines())
                self._cache[cache_key] = (parser, None)
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    parser.parse([])
                    self._cache[cache_key] = (parser, None)
                else:
                    self._cache[cache_key] = (None, f"robots.txt returned HTTP {exc.code}")
            except Exception as exc:  # conservative: do not guess when policy cannot be read
                self._cache[cache_key] = (None, f"robots.txt unavailable: {type(exc).__name__}: {exc}")
        parser, error = self._cache[cache_key]
        if error:
            return False, error
        assert parser is not None
        allowed = parser.can_fetch(client.user_agent, url)
        return allowed, "allowed" if allowed else "disallowed by robots.txt"


def _yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_document(row: Dict[str, str], result, retrieved_at: str, final_url: str) -> str:
    canonical = result.canonical_url or final_url
    lines = [
        "---",
        f"company: {_yaml_string(row['company'])}",
        f"document_title: {_yaml_string(row['document_title'])}",
        f"agreement_type: {_yaml_string(row['agreement_type'])}",
        f"contract_category: {_yaml_string(row.get('contract_category', ''))}",
        f"source_kind: {_yaml_string(row.get('source_kind', 'canonical_web'))}",
        f"source_url: {_yaml_string(row['source_url'])}",
        f"resolved_url: {_yaml_string(final_url)}",
        f"page_canonical_url: {_yaml_string(canonical)}",
        f"retrieved_at: {_yaml_string(retrieved_at)}",
        f"content_sha256: {_yaml_string(result.sha256)}",
    ]
    for field in ("sec_cik", "sec_accession", "sec_filing_form", "sec_filing_date", "sec_exhibit", "sec_filing_url"):
        if row.get(field):
            lines.append(f"{field}: {_yaml_string(row[field])}")
    lines.extend([
        "---",
        "",
        "> Source text collected from the public URL above. This local working copy may be outdated; verify against the live source before relying on it.",
        "",
        result.markdown,
        "",
    ])
    return "\n".join(lines)


def sync_header(path: Path, row: Dict[str, str]) -> bool:
    """Bring a kept document's header into line with the registry; True if it changed.

    A document that the screen has re-filed under another agreement type keeps its
    text and its file, but its header must not go on naming the old type.
    """
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text:
        return False
    head, body = text.split("\n---\n", 1)
    lines = head.split("\n")
    wanted = {"agreement_type": row.get("agreement_type", ""), "contract_category": row.get("contract_category", "")}
    changed = False
    for index, line in enumerate(lines):
        field = line.split(":", 1)[0]
        if field in wanted and line != f"{field}: {_yaml_string(wanted[field])}":
            lines[index] = f"{field}: {_yaml_string(wanted[field])}"
            changed = True
    if changed:
        path.write_text("\n".join(lines) + "\n---\n" + body, encoding="utf-8")
    return changed


def read_registry(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_REGISTRY_FIELDS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"registry missing columns: {', '.join(sorted(missing))}")
        rows = [{key: (value or "").strip() for key, value in row.items()} for row in reader]
    return rows


def write_manifest(path: Path, rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def read_existing_manifest(path: Path) -> Dict[Tuple[str, str], Dict[str, str]]:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {
            (row["company"].casefold(), row["source_url"]): row
            for row in csv.DictReader(handle)
        }


def merge_results(registry, existing, updates):
    """Keep registry order while preserving unselected results on partial reruns."""
    merged = []
    for source in registry:
        key = (source["company"].casefold(), source["source_url"])
        if key in updates:
            merged.append(updates[key])
        elif key in existing:
            preserved = dict(existing[key])
            for field in REGISTRY_METADATA_FIELDS:
                preserved[field] = source.get(field, "")
            merged.append({field: preserved.get(field, "") for field in MANIFEST_FIELDS})
    return merged


def collect(args: argparse.Namespace) -> int:
    all_registry = read_registry(args.registry)
    registry = list(all_registry)
    if args.company:
        wanted = {item.casefold() for item in args.company}
        registry = [row for row in registry if row["company"].casefold() in wanted]
    if args.source_kind:
        registry = [row for row in registry if row.get("source_kind") == args.source_kind]
    if args.limit:
        registry = registry[: args.limit]
    if args.offline and args.refresh:
        raise ValueError("--offline reads only the verified cache and cannot be combined with --refresh")
    if not args.offline and any(row.get("source_kind") == "sec_edgar" for row in registry):
        if not args.sec_user_agent or "@" not in args.sec_user_agent:
            raise ValueError("SEC sources require --sec-user-agent with a contact email")
        if args.delay < 0.11:
            raise ValueError("SEC collection delay must be at least 0.11 seconds")

    args.documents_dir.mkdir(parents=True, exist_ok=True)
    args.log.parent.mkdir(parents=True, exist_ok=True)
    cache = VerifiedDownloadCache(args.cache_dir)
    web_client = RateLimitedClient(
        DEFAULT_USER_AGENT, args.delay, args.timeout, cache=cache,
        max_bytes=8_000_000, refresh_cache=args.refresh, offline=args.offline,
    )
    sec_client = RateLimitedClient(
        args.sec_user_agent or DEFAULT_USER_AGENT, args.delay, args.timeout, cache=cache,
        max_bytes=8_000_000, refresh_cache=args.refresh, offline=args.offline,
    )
    policy = RobotsPolicy()
    results: List[Dict[str, str]] = []
    existing = read_existing_manifest(args.manifest)
    updates: Dict[Tuple[str, str], Dict[str, str]] = {}

    with args.log.open("a", encoding="utf-8") as log:
        for index, row in enumerate(registry, start=1):
            retrieved_at = utc_now()
            base = {field: row.get(field, "") for field in MANIFEST_FIELDS}
            base.update({"retrieved_at": retrieved_at, "collection_status": "failed"})
            key = (row["company"].casefold(), row["source_url"])
            prior = existing.get(key)
            prior_path = args.root / prior.get("local_path", "") if prior and prior.get("local_path") else None
            if not args.refresh and prior and prior.get("collection_status") == "success" and prior_path and prior_path.is_file():
                preserved = {field: prior.get(field, "") for field in MANIFEST_FIELDS}
                for field in REGISTRY_METADATA_FIELDS:
                    preserved[field] = row.get(field, "")
                preserved["cache_status"] = preserved.get("cache_status") or "legacy_local_file_reused"
                sync_header(prior_path, row)
                results.append(preserved)
                updates[key] = preserved
                print(f"[{index}/{len(registry)}] reused {row['company']} (existing verified manifest file)")
                write_manifest(args.manifest, merge_results(all_registry, existing, updates))
                continue
            try:
                client = sec_client if row.get("source_kind") == "sec_edgar" else web_client
                allowed, reason = policy.check(row["source_url"], client)
                if not allowed:
                    base["collection_status"] = "robots_denied"
                    raise PermissionError(reason)

                response = client.get(row["source_url"], accept=ACCEPTED_TYPES)
                if response.content_type == "application/pdf" or response.body[:5] == b"%PDF-":
                    # A regulator publishes an agreement as an annexure to a covering
                    # circular; only the agreement is kept.
                    result = clean_pdf(
                        response.body, response.final_url,
                        trim_preamble=row.get("source_kind") == "regulator_web",
                    )
                elif response.content_type in {"text/html", "application/xhtml+xml", "text/plain"}:
                    result = clean_html(response.body, response.final_url)
                else:
                    raise ValueError(f"unsupported content type: {response.content_type}")
                if result.sha256 != response.sha256:
                    raise ValueError("cleaner input hash does not match verified download hash")
                suffix = ""
                if row.get("source_kind") == "sec_edgar":
                    suffix = f"--{slugify(row.get('sec_accession', 'filing'))}--{slugify(row.get('sec_exhibit', 'exhibit'))}"
                filename = f"{slugify(row['company'])}--{slugify(row['document_title'])}{suffix}.md"
                output = args.documents_dir / filename
                output.write_text(render_document(row, result, retrieved_at, response.final_url), encoding="utf-8")
                base.update({
                    "local_path": output.relative_to(args.root).as_posix(),
                    "collection_status": "success",
                    "final_url": response.final_url,
                    "content_sha256": result.sha256,
                    "cache_status": response.cache_status,
                    "failure_reason": "",
                })
                print(f"[{index}/{len(registry)}] success {row['company']} ({len(result.markdown):,} chars)")
            except Exception as exc:
                reason = f"{type(exc).__name__}: {exc}"
                base["failure_reason"] = reason[:500]
                print(f"[{index}/{len(registry)}] {base['collection_status']} {row['company']}: {reason}")
            results.append(base)
            updates[key] = base
            log.write(json.dumps(base, ensure_ascii=False) + "\n")
            log.flush()
            write_manifest(args.manifest, merge_results(all_registry, existing, updates))
            if index < len(registry) and args.delay and not args.offline:
                time.sleep(args.delay)

    failures = sum(row["collection_status"] != "success" for row in results)
    print(f"Collected {len(results) - failures}/{len(results)} documents; {failures} failures recorded.")
    return 1 if args.strict and failures else 0


def parse_args(argv=None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=root / "corpus/source_registry.csv")
    parser.add_argument("--manifest", type=Path, default=root / "corpus/sources.csv")
    parser.add_argument("--documents-dir", type=Path, default=root / "corpus/documents")
    parser.add_argument("--log", type=Path, default=root / "corpus/logs/collection.jsonl")
    parser.add_argument("--company", action="append", help="collect only this company (repeatable)")
    parser.add_argument("--source-kind", choices=("canonical_web", "regulator_web", "sec_edgar"), help="collect only this source kind")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between sources")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument(
        "--sec-user-agent",
        default=os.environ.get("CLAUSEMAP_SEC_USER_AGENT") or os.environ.get("DEALBRIEF_SEC_USER_AGENT", ""),
        help="SEC-required identity and contact, e.g. 'ClauseMap maintainer@example.com'",
    )
    parser.add_argument("--cache-dir", type=Path, default=root / "corpus/cache/downloads")
    parser.add_argument("--refresh", action="store_true", help="ignore verified cache and existing successful local files")
    parser.add_argument(
        "--offline", action="store_true",
        help="never contact the network: rebuild documents only from the verified download cache",
    )
    parser.add_argument("--strict", action="store_true", help="exit non-zero if any source fails")
    args = parser.parse_args(argv)
    args.root = root
    return args


if __name__ == "__main__":
    sys.exit(collect(parse_args()))
