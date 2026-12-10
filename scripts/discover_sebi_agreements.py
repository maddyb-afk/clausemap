#!/usr/bin/env python3
"""Find the standard agreements SEBI publishes on its own website.

SEBI (the Indian securities regulator) is not an Indian EDGAR: companies do not file
their contracts with it. What its website does hold is a small set of agreements the
regulator itself prescribes, each published as an annexure to a circular: listing
agreements, tripartite agreements, broker and client terms.

This script searches the titles of SEBI's circulars, keeps the circulars whose title
names a whole agreement, downloads the attachment, and keeps it only if an agreement
is actually found inside. Every circular considered is written to the candidate file
with the reason it was kept or rejected.

The contracts Indian companies must show investors under SEBI's rules sit on the
companies' own websites behind a click-through disclaimer that forbids copying. They
are deliberately not collected here.
"""

import argparse
import csv
import logging
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from clean_pdf import clean_pdf
from collect import ACCEPTED_TYPES, DEFAULT_USER_AGENT, RobotsPolicy
from http_cache import RateLimitedClient, VerifiedDownloadCache


SITE = "https://www.sebi.gov.in"
LISTING_URL = f"{SITE}/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0"
SEARCH_URL = f"{SITE}/sebiweb/ajax/home/getnewslistinfo.jsp"
PUBLISHER = "Securities and Exchange Board of India"
CANDIDATE_FIELDS = [
    "contract_category", "company", "document_title", "agreement_type", "source_kind",
    "source_url", "circular_url", "circular_date", "discovery_query",
    "discovery_content_sha256", "selection_status", "exclusion_reason",
]

# The title must name a whole agreement of a kind SEBI prescribes.
WANTED_TITLE = re.compile(
    r"\b(?:listing agreement|tripartite agreement|bipartite agreement|client agreement|member agreement|"
    r"rights and obligations|trust deed|model agreement|account opening)\b",
    re.IGNORECASE,
)
# Circulars that change or discuss an agreement without setting it out in full.
# These are document-type screens, not legal judgments.
PARTIAL_TITLES = [
    (re.compile(r"^\s*amendments?\b|\bamendments?\s+(?:to|of|in)\b|\bamendments?\s*$", re.IGNORECASE),
     "amendment to an agreement, not the agreement itself"),
    (re.compile(r"\bclarification\b|\bextension of time\b|\bfine structure\b|\bformat for\b|\bcompliance with\b|"
                r"\bclauses?\s+\d|\bcontents of\b|\bcommittee on\b", re.IGNORECASE),
     "circular about an agreement, not the agreement itself"),
    (re.compile(r"\bcompetent authority agreement\b|\binter-?governmental agreement\b", re.IGNORECASE),
     "arrangement between governments, not a contract"),
]
_ROW = re.compile(
    r"<tr[^>]*>\s*<td[^>]*>(?P<date>.*?)</td>\s*<td[^>]*>.*?<a[^>]*href=['\"](?P<url>[^'\"]+)['\"][^>]*>(?P<title>.*?)</a>",
    re.IGNORECASE | re.DOTALL,
)
_RANGE = re.compile(r"(\d+)\s+to\s+(\d+)\s+of\s+(\d+)\s+records")
_ATTACHMENT = re.compile(r"(?:file=|href=['\"])((?:https?://www\.sebi\.gov\.in)?/sebi_data/[^'\"&<> ]+?\.pdf)", re.IGNORECASE)


def title_exclusion_reason(title: str) -> Optional[str]:
    """Why a circular's title rules it out, or None if it names a whole agreement."""
    for pattern, reason in PARTIAL_TITLES:
        if pattern.search(title):
            return reason
    if not WANTED_TITLE.search(title):
        return "title does not name a standard agreement"
    return None


def parse_listing(page: str) -> Tuple[List[Dict[str, str]], bool]:
    """Rows of one page of search results, and whether more pages follow."""
    rows = []
    for match in _ROW.finditer(page):
        title = html.unescape(re.sub(r"<[^>]+>", " ", match.group("title")))
        rows.append({
            "circular_date": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", match.group("date")))).strip(),
            "circular_url": urllib.parse.urljoin(SITE, match.group("url")),
            "title": re.sub(r"\s+", " ", title).strip(),
        })
    counts = _RANGE.search(page)
    more = bool(counts and rows and int(counts.group(2)) < int(counts.group(3)))
    return rows, more


def attachment_url(page: str) -> Optional[str]:
    """The PDF a circular page displays, if it has one."""
    match = _ATTACHMENT.search(page)
    return urllib.parse.urljoin(SITE, match.group(1)) if match else None


def document_title(listing_title: str, circular_date: str) -> str:
    title = re.sub(r"\s*\[.*?\]\s*", " ", listing_title).strip(" -–")
    return f"{title} (SEBI circular, {circular_date})"


def search_page(term: str, page_number: int, user_agent: str, timeout: int) -> str:
    """One page of SEBI's own title search. A search is not cached: it is the discovery step."""
    form = urllib.parse.urlencode({
        "nextValue": page_number, "next": "n", "search": term, "fromDate": "", "toDate": "",
        "fromYear": "", "toYear": "", "deptId": "-1", "sid": "1", "ssid": "7", "smid": "0",
        "ssidhidden": "7", "intmid": "-1", "sText": "Legal", "ssText": "Circulars", "smText": "",
        "doDirect": page_number - 1,
    }).encode("ascii")
    request = urllib.request.Request(SEARCH_URL, data=form, headers={"User-Agent": user_agent, "Referer": LISTING_URL})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(2_000_000).decode("utf-8", errors="replace")


def search(terms: Iterable[str], user_agent: str, delay: float, timeout: int, max_pages: int = 20):
    """Every circular whose title matches a search term, first match kept."""
    found: Dict[str, Dict[str, str]] = {}
    for term in terms:
        for page_number in range(1, max_pages + 1):
            rows, more = parse_listing(search_page(term, page_number, user_agent, timeout))
            for row in rows:
                found.setdefault(row["circular_url"], {**row, "discovery_query": term})
            time.sleep(delay)
            if not more:
                break
    return list(found.values())


def write_candidates(path: Path, rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def assess(circular: Dict[str, str], client: RateLimitedClient, category: Dict) -> Dict[str, str]:
    """A candidate row for one circular: selected with its document, or rejected with a reason."""
    row = {
        "contract_category": category["id"],
        "company": PUBLISHER,
        "document_title": document_title(circular["title"], circular["circular_date"]),
        "agreement_type": "regulator-prescribed standard agreement",
        "source_kind": "regulator_web",
        "source_url": circular["circular_url"],
        "circular_url": circular["circular_url"],
        "circular_date": circular["circular_date"],
        "discovery_query": circular.get("discovery_query", ""),
        "discovery_content_sha256": "",
        "selection_status": "rejected",
        "exclusion_reason": "",
    }
    reason = title_exclusion_reason(circular["title"])
    if reason:
        row["exclusion_reason"] = reason
        return row
    try:
        page = client.get(circular["circular_url"])
        attachment = attachment_url(page.body.decode("utf-8", errors="replace"))
        if not attachment:
            # Older circulars link their annexures as separate web pages, or not at all.
            raise ValueError("the circular page has no PDF attachment to read an agreement from")
        document = client.get(attachment, accept=ACCEPTED_TYPES)
        clean_pdf(document.body, document.final_url, trim_preamble=True)
        row["source_url"] = document.final_url
    except Exception as exc:  # recorded, never fatal: one bad circular must not stop the rest
        row["exclusion_reason"] = f"{exc}"[:300]
        return row
    row["discovery_content_sha256"] = document.sha256
    row["selection_status"] = "selected_auto_unvalidated"
    return row


def discover(args: argparse.Namespace) -> int:
    logging.getLogger("pypdf").setLevel(logging.ERROR)  # old PDFs draw harmless parser warnings
    config = json.loads(args.categories.read_text(encoding="utf-8"))
    category = next((item for item in config["categories"] if item.get("source") == "sebi"), None)
    if category is None:
        print("corpus/categories.json has no category with source 'sebi'", file=sys.stderr)
        return 2
    client = RateLimitedClient(
        DEFAULT_USER_AGENT, args.delay, args.timeout, cache=VerifiedDownloadCache(args.cache_dir),
        max_bytes=8_000_000,
    )
    allowed, reason = RobotsPolicy().check(LISTING_URL, client)
    if not allowed:
        print(f"SEBI's robots.txt does not permit this collection: {reason}", file=sys.stderr)
        return 1
    circulars = search(category["queries"], DEFAULT_USER_AGENT, args.delay, args.timeout)
    rows = [assess(circular, client, category) for circular in circulars]
    rows.sort(key=lambda row: (row["selection_status"] == "rejected", row["document_title"].casefold()))
    write_candidates(args.output, rows)
    selected = [row for row in rows if row["selection_status"] != "rejected"]
    print(f"Considered {len(rows)} SEBI circulars; kept {len(selected)} that set out a whole agreement.")
    for row in selected:
        print(f"  kept  {row['document_title']}")
    return 0


def parse_args(argv=None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--categories", type=Path, default=root / "corpus/categories.json")
    parser.add_argument("--output", type=Path, default=root / "corpus/sebi_candidates.csv")
    parser.add_argument("--cache-dir", type=Path, default=root / "corpus/cache/downloads")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests to SEBI")
    parser.add_argument("--timeout", type=int, default=45)
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(discover(parse_args()))
