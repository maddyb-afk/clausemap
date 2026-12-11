#!/usr/bin/env python3
"""Discover high-confidence contract exhibits through SEC EDGAR full-text search."""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import warnings
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from build_corpus_manifest import extract_governing_law
from http_cache import RateLimitedClient, VerifiedDownloadCache


warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
SEC_ARCHIVES = "https://www.sec.gov"
SEARCH_FORMS = "8-K,10-K,10-Q,S-1,S-4,F-1,20-F,6-K"
CANDIDATE_FIELDS = [
    "contract_category", "company", "document_title", "agreement_type",
    "source_kind", "source_url", "sec_cik", "sec_accession", "sec_filing_form",
    "sec_filing_date", "sec_exhibit", "sec_filing_url", "discovery_query",
    "discovery_content_sha256", "selection_status", "exclusion_reason",
]
AGREEMENT_TITLE = re.compile(
    r"\b(?:agreement and plan of merger|(?:master services|software as a service|saas|cloud services|software licen[cs]e|"
    r"technology licen[cs]e|patent licen[cs]e|intellectual property licen[cs]e|"
    r"distribution|distributor|reseller|channel partner|dealer|supply|manufacturing|"
    r"commercialization|contract manufacturing|manufacture and supply|procurement|"
    r"merger|stock purchase|asset purchase|joint venture|strategic alliance) agreement)\b",
    re.IGNORECASE,
)
AMENDMENT_TITLE = re.compile(r"\b(amendment|amending agreement|addendum|waiver|supplement)\b", re.IGNORECASE)
# Titles that share a phrase with a commercial category but are a different kind of
# document: securities offerings, financing, fund administration, and employment.
# These are document-type screens, not legal judgments about any agreement.
OTHER_DOCUMENT_TYPES = [
    (re.compile(r"\b(?:equity distribution|at[- ]the[- ]market|open market sale|underwriting|placement agen(?:cy|t)|"
                r"securities purchase|registration rights|subscription agreement for|warrant agen(?:cy|t)|"
                # "Dealer" and "distribution" also name the selling of securities: a
                # commercial paper programme, or the brokers who sell a fund's shares.
                r"commercial paper|managing (?:broker[- ]?)?dealer|selected dealer|participating (?:broker[- ]?)?dealer|"
                r"soliciting dealer|dealer[- ]manager|broker[- ]dealer agreement|mutual fund dealer|"
                # A share offering's cover names the stock and its par value above the title
                # of the "sales agency agreement" under which a broker sells it.
                r"par value)\b"),
     "securities offering agreement, not a commercial contract"),
    (re.compile(r"\btax (?:distribution|sharing|matters|receivable)\b"),
     "tax agreement between affiliates, not a commercial contract"),
    # A parent's promise to keep a subsidiary's capital topped up, not upkeep of anything.
    (re.compile(r"\b(?:capital|net worth|liquidity|surplus)\b[\w ,&-]{0,40}?\bmaintenance agreement\b"),
     "capital maintenance (financial support) agreement, not a commercial contract"),
    (re.compile(r"\b(?:credit|loan|security|pledge|guarant[ye]e?|intercreditor|indenture|note purchase|"
                r"receivables purchase)\s+(?:and\s+\w+\s+)?agreement\b|\bindenture\b"),
     "financing agreement, not a commercial contract"),
    (re.compile(r"\b(?:investment advisory|investment management|sub-?advisory|custod(?:y|ian)|transfer agen(?:cy|t)|"
                r"fund administration|paying agen(?:cy|t)|fiscal agen(?:cy|t)|escrow agen(?:cy|t)|collateral agen(?:cy|t)|"
                r"trust agreement)\b"),
     "fund or trust administration agreement, not a commercial contract"),
    (re.compile(r"\b(?:employment|severance|separation|change in control|retention|non-?competition|"
                r"non-?solicitation|invention assignment|proprietary information and inventions|"
                r"stock option|restricted stock|indemnification agreement)\b"),
     "employment or officer agreement, not a commercial contract"),
    (re.compile(r"\b(?:real estate|economic development|redevelopment|tax increment)\b"),
     "real estate or public development agreement, not a commercial contract"),
]


def valid_user_agent(value: str) -> bool:
    """SEC examples require an identifying organization/name and contact email."""
    return bool(value and "@" in value and len(value.split()) >= 2)


class SecClient:
    """Apply one shared delay, retry policy, and verified cache to SEC requests."""

    def __init__(self, user_agent: str, delay: float, timeout: int, cache_dir: Path, refresh_cache: bool = False):
        self.client = RateLimitedClient(
            user_agent=user_agent,
            delay=delay,
            timeout=timeout,
            cache=VerifiedDownloadCache(cache_dir),
            max_attempts=4,
            max_bytes=10_000_000,
            refresh_cache=refresh_cache,
        )

    def get(self, url: str) -> Tuple[bytes, str]:
        response = self.client.get(url, accept="application/json,text/html,text/plain;q=0.9")
        return response.body, response.final_url


def extract_accession(hit: Dict) -> Optional[str]:
    source = hit.get("_source", {})
    for value in (source.get("adsh"), hit.get("_id")):
        match = re.search(r"\d{10}-\d{2}-\d{6}", str(value or ""))
        if match:
            return match.group(0)
    return None


def extract_hit_document(hit: Dict) -> Optional[str]:
    """Extract the matching attachment filename encoded in an EFTS hit id."""
    identifier = str(hit.get("_id") or "")
    if ":" not in identifier:
        return None
    document = urllib.parse.unquote(identifier.split(":", 1)[1]).split("?", 1)[0]
    return document.rsplit("/", 1)[-1] or None


def extract_cik(hit: Dict) -> Optional[str]:
    values = hit.get("_source", {}).get("ciks") or []
    value = values[0] if values else None
    if value is None:
        return None
    digits = re.sub(r"\D", "", str(value))
    return digits.lstrip("0") or "0"


def company_name(hit: Dict) -> str:
    source = hit.get("_source", {})
    names = source.get("display_names") or []
    value = names[0] if names else source.get("entity_name") or "Unknown filer"
    value = re.sub(r"\s*\([^)]*(?:CIK|Ticker|[A-Z]{1,5}:)[^)]*\)\s*", " ", str(value), flags=re.IGNORECASE)
    value = re.sub(r"\s+\([A-Z0-9., -]{1,30}\)\s*$", "", value)
    return re.sub(r"\s+", " ", value).strip(" ,")


def filing_metadata(hit: Dict) -> Dict[str, str]:
    source = hit.get("_source", {})
    accession = extract_accession(hit) or ""
    cik = extract_cik(hit) or ""
    accession_compact = accession.replace("-", "")
    filing_url = f"{SEC_ARCHIVES}/Archives/edgar/data/{cik}/{accession_compact}/{accession}-index.html"
    return {
        "company": company_name(hit),
        "sec_cik": cik.zfill(10),
        "sec_accession": accession,
        "sec_filing_form": str(source.get("form") or source.get("root_form") or ""),
        "sec_filing_date": str(source.get("file_date") or ""),
        "sec_filing_url": filing_url,
    }


def parse_filing_index(html: bytes, base_url: str, allowed_prefixes=("EX-10",)) -> List[Dict[str, str]]:
    """Return exhibit documents listed in an EDGAR filing index table."""
    soup = BeautifulSoup(html, "html.parser")
    exhibits = []
    for row in soup.select("table.tableFile tr, table[summary*='Document Format'] tr"):
        cells = row.find_all("td")
        if len(cells) < 4:
            continue
        values = [re.sub(r"\s+", " ", cell.get_text(" ", strip=True)) for cell in cells]
        link = row.find("a", href=True)
        if not link:
            continue
        document_type = values[3].upper()
        if not any(document_type.startswith(prefix.upper()) for prefix in allowed_prefixes):
            continue
        exhibits.append({
            "sequence": values[0],
            "description": values[1],
            "document": values[2],
            "type": values[3],
            "url": urllib.parse.urljoin(base_url, link["href"]),
        })
    return exhibits


def visible_text(body: bytes) -> str:
    soup = BeautifulSoup(body, "html.parser")
    for tag in soup(["script", "style", "noscript", "template", "svg"]):
        tag.decompose()
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()


def classify_text(category: Dict, description: str, text: str) -> bool:
    title_zone = f"{description} {text[:600]}"
    if AMENDMENT_TITLE.search(title_zone) and "amended and restated" not in title_zone.casefold():
        return False
    # A filing search hit can mention another contract deep in an unrelated
    # exhibit. Require the category phrase in the exhibit description or its
    # opening pages, where the agreement title and recitals normally appear.
    haystack = f"{description} {text[:5_000]}".casefold()
    return any(phrase.casefold() in haystack for phrase in category["match_phrases"])


_ORDINAL = (r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|"
            r"\d+(?:st|nd|rd|th))")
# How an exhibit names itself in its opening lines. Each of these is a document
# that changes, ends, transfers or sits under another agreement, so it cannot
# serve as a precedent for a complete agreement of the searched type.
OPENING_ZONE_CHARS = 1_000
TITLE_ZONE_CHARS = 600
PARTIAL_DOCUMENT_OPENINGS = [
    (re.compile(
        rf"\b(?:{_ORDINAL}\s+|omnibus\s+|limited\s+)?(?:amendment|addendum)(?:\s+(?:no\.?|number|#)\s*\w+)?\s+to\b|"
        rf"\b(?:amendment|addendum)\s*(?:no\.?|number|#)\s*\d+|\bagreement to amend\b|\bamending agreement\b|"
        rf"\bthis\s+(?:{_ORDINAL}\s+)?(?:amendment|addendum)\b", re.IGNORECASE),
     "amendment to another agreement rather than a complete agreement"),
    (re.compile(
        r"\b(?:mutual\s+)?termination\s+(?:and\s+\w+\s+)?agreement\b|\bmutual termination\b|\bsettlement agreement\b|"
        # "Termination of the X Agreement" as a title, not as a numbered clause
        # heading or a phrase inside a sentence of a complete agreement.
        r"(?<!\d\.\s)(?<!\d\s)(?<!on\s)(?<!upon\s)(?<!and\s)(?<!or\s)"
        r"\btermination of (?:the\s+)?[\w ,&'-]{0,80}?agreements?\b", re.IGNORECASE),
     "termination or settlement of another agreement rather than a complete agreement"),
    (re.compile(r"\bassignment and assumption\b", re.IGNORECASE),
     "assignment of another agreement rather than a complete agreement"),
    (re.compile(
        r"\b(?:statement of work|work order|change order|purchase order)\s*(?:no\.?|number|#)\s*\d+|"
        r"\bthis statement of work\b", re.IGNORECASE),
     "order under another agreement rather than a complete agreement"),
    (re.compile(r"\bside letter\b|\bletter agreement\b|\bextension of the\b[\w ,&'-]{0,80}?agreement\b", re.IGNORECASE),
     "letter agreement or side letter rather than a complete agreement"),
]
# "This Supply Agreement (this "Agreement") ..." — the document naming itself as
# a complete agreement. A partial-document phrase after this point is a recital
# about the agreement's history, not the document's own title.
_SELF_DESCRIBED_AGREEMENT = re.compile(
    r"\bthis\s+(?![^.()]{0,60}\b(?:amendment|addendum|termination|assignment|letter|statement of work)\b)"
    r"[^.()]{0,160}?\bagreement\b[^.()]{0,60}\(", re.IGNORECASE)


# Other kinds of document that may quote a commercial agreement's name in passing.
OTHER_DOCUMENT_OPENINGS = [
    (re.compile(r"\bpromissory note\b|\bthis (?:\w+ )?note\b|\bwarrant (?:to purchase|certificate)\b|\bthis warrant\b|"
                r"\bfor value received\b"),
     "note or warrant, not a commercial contract"),
    (re.compile(r"\bterm sheet\b|\bletter of intent\b|\bmemorandum of understanding\b|\bnews release\b|"
                r"\bpress release\b|\bfor immediate release\b"),
     "term sheet, letter of intent or announcement rather than a complete agreement"),
    (re.compile(r"\bdear [\w.\[\]* ]{1,40}[:,]|\bladies and gentlemen\b|\bto whom it may concern\b|\bvia e-?mail\b"),
     "letter rather than a complete agreement"),
    (re.compile(r"\binvestor day\b|\binvestor presentation\b|\bcleansing materials?\b|\bthis presentation\b"),
     "presentation rather than an agreement"),
    # "Settlement and Patent License Agreement": the licence is the price of ending a
    # lawsuit, with releases and covenants not to sue, not an ordinary commercial licence.
    (re.compile(r"\bsettlement and\b|\bsettlement,"),
     "settlement of a dispute rather than an ordinary commercial agreement"),
]


def _first_match(patterns, zone: str, limit: int):
    earliest = None
    for pattern, reason in patterns:
        match = pattern.search(zone)
        if match and match.start() < limit and (earliest is None or match.start() < earliest[0]):
            earliest = (match.start(), reason)
    return earliest


def opening_exclusion_reason(text: str, category: Optional[Dict] = None) -> Optional[str]:
    """Screen an exhibit by how it names itself in its opening lines.

    A search hit only shows that an agreement type is mentioned somewhere. A
    precedent has to *be* that type, so with a category the opening must name
    one of the category's agreement titles, and must not first name itself as
    a different kind of document (a loan, a letter, an amendment, and so on).
    These are document-type screens, not legal judgments about any agreement.
    """
    zone = re.sub(r"\s+", " ", text[:OPENING_ZONE_CHARS])
    lowered = zone.casefold()
    self_described = _SELF_DESCRIBED_AGREEMENT.search(zone)
    limit = self_described.start() if self_described else len(zone)
    partial = _first_match(PARTIAL_DOCUMENT_OPENINGS, zone, limit)
    if partial:
        return partial[1]
    if not category or not category.get("title_phrases"):
        return None
    # The title must come at the head of the document: before or inside the
    # sentence in which the document names itself, and in any case early. A
    # later mention is normally a recital about some other agreement.
    title_limit = min(self_described.end(), TITLE_ZONE_CHARS) if self_described else TITLE_ZONE_CHARS
    positions = [lowered.find(phrase.casefold()) for phrase in category["title_phrases"]]
    positions = [position for position in positions if 0 <= position < title_limit]
    if not positions:
        return f"opening does not name the document as a {category['label'].lower()} agreement type"
    other = _first_match(OTHER_DOCUMENT_TYPES + OTHER_DOCUMENT_OPENINGS, lowered, min(positions))
    return other[1] if other else None


def title_matches(category: Dict, title: str) -> bool:
    normalized = title.casefold()
    return any(phrase.casefold() in normalized for phrase in category["title_phrases"])


def title_exclusion_reason(category: Dict, title: str) -> Optional[str]:
    """Exclude obvious document-type mismatches without making legal judgments."""
    normalized = re.sub(r"\s+", " ", title).strip().casefold()
    if category["id"] == "sales_distribution_commercialization" and "equity distribution agreement" in normalized:
        return "securities offering agreement, not commercial distribution"
    for pattern, reason in OTHER_DOCUMENT_TYPES:
        if pattern.search(normalized):
            return reason
    if re.match(r"^\d+\s+to\s+(?:the\s+)?amended", normalized) or re.match(
        r"^(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+(?:st|nd|rd|th)?)\s+amendment\s+to\b",
        normalized,
    ) or (
        "amendment no" in normalized and not normalized.startswith("amended and restated")
    ):
        return "standalone amendment rather than complete agreement"
    return None


def infer_title(description: str, text: str, exhibit_type: str, category: Optional[Dict] = None) -> str:
    cleaned_description = re.sub(r"\s+", " ", description).strip()
    if "agreement" in cleaned_description.casefold() and 5 <= len(cleaned_description) <= 200:
        return cleaned_description
    if AGREEMENT_TITLE.search(description):
        return cleaned_description
    opening = text[:8_000]
    match = AGREEMENT_TITLE.search(opening)
    if not match and category:
        # Categories added after the original four name their own agreement titles.
        phrases = sorted(category.get("title_phrases", []), key=len, reverse=True)
        if phrases:
            match = re.search("|".join(re.escape(phrase) for phrase in phrases), opening, re.IGNORECASE)
    if match:
        start = max(0, opening.rfind(".", 0, match.start()) + 1)
        end_candidates = [position for position in (opening.find(".", match.end()), opening.find("\n", match.end())) if position >= 0]
        end = min(end_candidates) if end_candidates else min(len(opening), match.end() + 80)
        candidate = re.sub(r"\s+", " ", opening[start:end]).strip(" :-")
        if 5 <= len(candidate) <= 120:
            return candidate
        return match.group(0).title()
    return f"Material Contract ({exhibit_type})"


def search_hits(query: str, start_date: str, end_date: str, client: SecClient, pages: int,
                forms: str = SEARCH_FORMS) -> Iterable[Dict]:
    for page in range(pages):
        params = urllib.parse.urlencode({
            "q": query,
            "forms": forms,
            "from": page * 100,
            "size": 100,
            "startdt": start_date,
            "enddt": end_date,
        })
        try:
            body, _ = client.get(f"{SEARCH_URL}?{params}")
            payload = json.loads(body.decode("utf-8"))
        except (OSError, ValueError) as exc:
            # The search service is sometimes slow or briefly down. The request has
            # already been retried; give up on this query only, not on the whole
            # agreement type, and let a later run pick it up.
            print(f"skip search {query} (page {page + 1}): {type(exc).__name__}: {exc}", file=sys.stderr)
            return
        hits = payload.get("hits", {}).get("hits", [])
        if not hits:
            break
        yield from hits
        if len(hits) < 100:
            break


def hit_exhibit_type_allowed(hit: Dict, allowed_prefixes) -> bool:
    """False when the search hit is plainly not one of the wanted exhibit types.

    EDGAR full-text search reports the type of the matching file. A hit in the body of
    a 10-K or a press release is skipped before its filing index is downloaded, which
    avoids a request that could not yield an accepted exhibit. Unknown types pass.
    """
    file_type = str(hit.get("_source", {}).get("file_type") or "").upper()
    if not file_type:
        return True
    return any(file_type.startswith(prefix.upper()) for prefix in allowed_prefixes)


def write_candidates(path: Path, rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def read_candidates(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Backoff:
    """Wait when the SEC stops answering, instead of working through requests that fail.

    Its servers have slow stretches, and it refuses clients it considers too fast.
    After a few failures in a row this pauses, for longer each time, and starts
    again from a short pause once a request succeeds.
    """

    def __init__(self, threshold: int = 3, first_pause: float = 60.0, longest_pause: float = 600.0,
                 sleeper=time.sleep):
        self.threshold = threshold
        self.first_pause = first_pause
        self.longest_pause = longest_pause
        self.sleeper = sleeper
        self.failures = 0
        self.pause = first_pause

    @staticmethod
    def is_trouble(exc: Exception) -> bool:
        """True for a failure that says the server is struggling or refusing us."""
        if isinstance(exc, urllib.error.HTTPError):
            return exc.code in (403, 429) or exc.code >= 500
        return isinstance(exc, OSError)   # timeouts, dropped connections, network errors

    def success(self) -> None:
        self.failures = 0
        self.pause = self.first_pause

    def failure(self, exc: Exception) -> Optional[float]:
        """Record a failed request; returns the seconds paused, if it paused."""
        if not self.is_trouble(exc):
            return None
        self.failures += 1
        if self.failures < self.threshold:
            return None
        paused = self.pause
        self.sleeper(paused)
        self.failures = 0
        self.pause = min(self.pause * 2, self.longest_pause)
        return paused


def law_targets(config: Dict, wanted_ids) -> List[Dict]:
    """The governing-law targets named on the command line, from the configuration."""
    known = {item["id"]: item for item in config.get("governing_law_targets", [])}
    unknown = [law_id for law_id in wanted_ids if law_id not in known]
    if unknown:
        raise ValueError(f"unknown governing-law target(s): {', '.join(unknown)}; known: {', '.join(sorted(known))}")
    return [known[law_id] for law_id in wanted_ids]


def law_queries(category: Dict, law: Dict, queries_per_category: int) -> List[str]:
    """Each agreement-type query paired with each way the law is usually named."""
    return [
        f"{query} {phrase}"
        for query in category["queries"][:queries_per_category]
        for phrase in law["search_phrases"]
    ]


def found_by_law_search(row: Dict[str, str], law: Dict) -> bool:
    return any(row.get("discovery_query", "").endswith(phrase) for phrase in law["search_phrases"])


def governing_law_matches(text: str, law: Dict) -> bool:
    """True when the agreement's own governing-law clause names the target law.

    The search phrase alone is not enough: "a company incorporated under the laws
    of India" appears in agreements governed by New York law.
    """
    found = extract_governing_law(text)
    # Whole words only: "India" must not accept "Indiana".
    return any(re.search(rf"\b{re.escape(name)}\b", found, re.IGNORECASE) for name in law["accept"])


def search_passes(categories: List[Dict], laws: List[Dict], args: argparse.Namespace):
    """`(category, law, queries, target)` for every search to run.

    Without a governing-law target, one pass per category over its own queries.
    With targets, one pass per category and law, each with its own quota, so that
    agreements under a less common law are looked for specifically.
    """
    for category in categories:
        if laws:
            for law in laws:
                yield category, law, law_queries(category, law, args.law_queries), args.law_target
        else:
            target = min(args.target, int(category["target"])) if category.get("target") else args.target
            yield category, None, category["queries"], target


def discover(args: argparse.Namespace) -> int:
    if not valid_user_agent(args.user_agent):
        print("SEC collection requires --user-agent with an identifying name/organization and contact email.", file=sys.stderr)
        return 2
    if args.delay < 0.11:
        print("--delay must be at least 0.11 seconds to remain below the SEC's 10 requests/second ceiling.", file=sys.stderr)
        return 2

    config = json.loads(args.categories.read_text(encoding="utf-8"))
    categories = [item for item in config["categories"] if item["source"] == "sec_edgar"]
    if args.category:
        wanted = set(args.category)
        categories = [item for item in categories if item["id"] in wanted]

    candidates: List[Dict[str, str]] = read_candidates(args.output) if args.resume else []
    seen_urls = {row["source_url"] for row in candidates}
    seen_hashes = {row["discovery_content_sha256"] for row in candidates if row.get("discovery_content_sha256")}
    write_candidates(args.output, candidates)
    client = SecClient(args.user_agent, args.delay, args.timeout, args.cache_dir, args.refresh_cache)
    backoff = Backoff()

    laws = law_targets(config, args.governing_law or [])
    for category, law, queries, target in search_passes(categories, laws, args):
        existing_category = [row for row in candidates if row.get("contract_category") == category["id"]]
        accepted = sum(1 for row in existing_category if law is None or found_by_law_search(row, law))
        # A company reporting as a foreign issuer files its material contracts as
        # exhibit 4 of its annual report, not exhibit 10.
        allowed_prefixes = tuple(category.get("exhibit_types", ["EX-10"])) + (("EX-4",) if law else ())
        forms = category.get("forms", SEARCH_FORMS)
        per_company = args.per_company or (3 if law else 1)
        visited_filings = {row.get("sec_accession") for row in existing_category}
        company_counts = Counter(row.get("company", "").casefold() for row in existing_category)
        label = f"{category['id']} [{law['id']} law]" if law else category["id"]
        for query in queries:
            if accepted >= target:
                break
            for hit in search_hits(query, args.start_date, args.end_date, client, args.pages_per_query, forms):
                if not hit_exhibit_type_allowed(hit, allowed_prefixes):
                    continue
                metadata = filing_metadata(hit)
                if not metadata["sec_accession"] or metadata["sec_accession"] in visited_filings:
                    continue
                company_key = metadata["company"].casefold()
                if company_counts[company_key] >= per_company:
                    continue
                visited_filings.add(metadata["sec_accession"])
                try:
                    index_body, filing_url = client.get(metadata["sec_filing_url"])
                    backoff.success()
                    exhibits = parse_filing_index(index_body, filing_url, allowed_prefixes)
                    hit_document = extract_hit_document(hit)
                    if hit_document:
                        exact_exhibits = [
                            exhibit for exhibit in exhibits
                            if exhibit["document"].casefold() == hit_document.casefold()
                        ]
                        exhibits = exact_exhibits or [
                            exhibit for exhibit in exhibits
                            if title_matches(category, exhibit["description"])
                        ][:3]
                    for exhibit in exhibits:
                        if exhibit["url"] in seen_urls:
                            continue
                        body, final_url = client.get(exhibit["url"])
                        text = visible_text(body)
                        if len(text) < 5_000 or not classify_text(category, exhibit["description"], text):
                            continue
                        if opening_exclusion_reason(text, category):
                            continue
                        if law and not governing_law_matches(text, law):
                            continue
                        title = infer_title(exhibit["description"], text, exhibit["type"], category)
                        if not title_matches(category, title):
                            continue
                        if title_exclusion_reason(category, title):
                            continue
                        digest = hashlib.sha256(body).hexdigest()
                        if digest in seen_hashes:
                            continue
                        seen_urls.add(final_url)
                        seen_hashes.add(digest)
                        row = {
                            "contract_category": category["id"],
                            "company": metadata["company"],
                            "document_title": title,
                            "agreement_type": category["label"],
                            "source_kind": "sec_edgar",
                            "source_url": final_url,
                            "sec_cik": metadata["sec_cik"],
                            "sec_accession": metadata["sec_accession"],
                            "sec_filing_form": metadata["sec_filing_form"],
                            "sec_filing_date": metadata["sec_filing_date"],
                            "sec_exhibit": exhibit["type"],
                            "sec_filing_url": metadata["sec_filing_url"],
                            "discovery_query": query,
                            "discovery_content_sha256": digest,
                            "selection_status": "selected_auto_unvalidated",
                            "exclusion_reason": "",
                        }
                        candidates.append(row)
                        accepted += 1
                        company_counts[company_key] += 1
                        write_candidates(args.output, candidates)
                        print(f"{label}: {accepted}/{target} {metadata['company']} — {row['document_title']}", flush=True)
                        break  # one agreement per filing and company for a more diverse corpus
                except Exception as exc:
                    print(f"skip {metadata['sec_accession']}: {type(exc).__name__}: {exc}", file=sys.stderr)
                    paused = backoff.failure(exc)
                    if paused:
                        print(f"the SEC is not answering; waited {paused:.0f} seconds", file=sys.stderr, flush=True)
                if accepted >= target:
                    break
        print(f"{label}: discovered {accepted} high-confidence candidates", flush=True)

    write_candidates(args.output, candidates)
    print(f"Wrote {len(candidates)} candidates to {args.output}")
    return 0


def parse_args(argv=None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--user-agent",
        default=os.environ.get("CLAUSEMAP_SEC_USER_AGENT") or os.environ.get("DEALBRIEF_SEC_USER_AGENT", ""),
    )
    parser.add_argument("--categories", type=Path, default=root / "corpus/categories.json")
    parser.add_argument("--output", type=Path, default=root / "corpus/sec_candidates.csv")
    parser.add_argument("--category", action="append")
    parser.add_argument("--target", type=int, default=35, help="candidate buffer per SEC category")
    parser.add_argument("--start-date", default="2018-01-01")
    parser.add_argument("--end-date", default=date.today().isoformat())
    parser.add_argument("--pages-per-query", type=int, default=3)
    parser.add_argument("--governing-law", action="append", metavar="TARGET",
                        help="look specifically for agreements under this law (an id from governing_law_targets "
                             "in the categories file; repeatable)")
    parser.add_argument("--law-target", type=int, default=12, help="agreements wanted per category and governing law")
    parser.add_argument("--law-queries", type=int, default=3, help="agreement-type queries tried per category and law")
    parser.add_argument("--per-company", type=int, default=0,
                        help="agreements kept per company and category (default 1, or 3 in a governing-law search)")
    parser.add_argument("--delay", type=float, default=0.25)
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--cache-dir", type=Path, default=root / "corpus/cache/downloads")
    parser.add_argument("--refresh-cache", action="store_true", help="ignore verified cached SEC responses")
    parser.add_argument("--resume", action="store_true", help="continue from candidates already in --output")
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(discover(parse_args()))
