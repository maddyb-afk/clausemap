#!/usr/bin/env python3
"""Turn a text-based PDF into the paragraph text the rest of the pipeline expects.

Regulators and governments outside the United States publish agreements as PDF, not
HTML. A PDF stores lines of print, not paragraphs, so this module removes page
furniture (page numbers, running headers), rejoins wrapped lines into paragraphs and
keeps numbered clauses and headings as paragraphs of their own.

A scanned PDF has no text to read. It is refused with a clear reason; reading it
would need OCR, which this project does not do.
"""

import hashlib
import io
import re
from collections import Counter
from typing import List, Optional

from clean_html import MIN_CONTRACT_CHARS, CleanedDocument, normalize_text


MIN_CHARS_PER_PAGE = 200

_PAGE_MARK = re.compile(r"^(?:page\s+)?\d{1,4}(?:\s+of\s+\d{1,4})?$|^-\s*\d{1,4}\s*-$", re.IGNORECASE)
_STARTS_ITEM = re.compile(
    r"^(?:\d{1,3}(?:\.\d{1,3}){0,3}[.)]\s|\d{1,3}(?:\.\d{1,3}){1,3}\s|"
    r"\((?:[a-z]{1,3}|[ivxlc]{1,6}|[A-Z]{1,2}|\d{1,3})\)\s|[a-z][.)]\s|[A-Z]\.\s|[•▪◦●○■□➢]\s|"
    r"(?:ARTICLE|SECTION|CLAUSE|PART|SCHEDULE|ANNEXURE|ANNEX|APPENDIX|EXHIBIT)\b|"
    r"(?:AND\s+)?WHEREAS\b|NOW,?\s+THEREFORE\b|IN\s+WITNESS\b)"
)
_ENDS_SENTENCE = re.compile(r"[.;:!?][\"'”’)\]]*$")
_NAMES_AGREEMENT = re.compile(r"\b(?:agreement|deed|rights and obligations)\b", re.IGNORECASE)
_RIGHTS_AND_OBLIGATIONS = re.compile(r"^rights and obligations\b", re.IGNORECASE)
# "This agreement made at ...", "This Tripartite Agreement ... is entered into on ...":
# the words an agreement opens with, as the start of a paragraph.
_AGREEMENT_OPENING = re.compile(
    r"\W*this\s+(?:[\w-]+\s+){0,4}(?:agreement|deed|indenture)\b[^.]{0,200}?\b(?:made|entered|executed)\b",
    re.IGNORECASE,
)
# Characters that are legitimately outside ASCII in English legal text.
_EXPECTED_NON_ASCII = set("“”‘’–—•₹§©®…·°½¼¾×▪◦●○■□➢€£")


def _is_garbled(line: str) -> bool:
    """A line of a non-Latin script decoded without its font (a Hindi letterhead)."""
    letters = [char for char in line if not char.isspace()]
    if len(letters) < 6:
        return False
    strange = sum(1 for char in letters if ord(char) > 127 and char not in _EXPECTED_NON_ASCII)
    return strange / len(letters) > 0.4


def _is_heading(line: str) -> bool:
    words = line.split()
    letters = [char for char in line if char.isalpha()]
    if not letters or len(words) > 30 or len(line) > 220:
        return False
    return sum(1 for char in letters if char.isupper()) / len(letters) > 0.85 and len(letters) >= 4


def _page_lines(pages: List[str]) -> List[List[str]]:
    """Lines of each page with page numbers, garbled letterheads and running headers removed."""
    cleaned = []
    for page in pages:
        lines = []
        for raw in page.replace("\r", "\n").split("\n"):
            line = re.sub(r"[\t \f\v ]+", " ", raw).strip()
            if line and (_PAGE_MARK.match(line) or _is_garbled(line)):
                continue
            lines.append(line)
        cleaned.append(lines)
    if len(cleaned) >= 4:
        seen_on = Counter()
        for lines in cleaned:
            for line in {line for line in lines if line and len(line) < 120}:
                seen_on[line] += 1
        running = {line for line, count in seen_on.items() if count / len(cleaned) >= 0.6}
        cleaned = [[line for line in lines if line not in running] for lines in cleaned]
    return cleaned


def _paragraphs(pages: List[List[str]]) -> List[str]:
    lengths = sorted(len(line) for lines in pages for line in lines if line)
    full_width = lengths[int(len(lengths) * 0.9)] if lengths else 80
    paragraphs: List[str] = []
    current: List[str] = []

    def flush():
        if current:
            paragraphs.append(normalize_text(" ".join(current)))
            current.clear()

    pending_blank = False
    for lines in pages:
        for line in lines:
            if not line:
                pending_blank = True
                continue
            if current:
                previous = current[-1]
                ends_sentence = bool(_ENDS_SENTENCE.search(previous))
                short_previous = len(previous) < 0.75 * full_width
                if _is_heading(line) and _is_heading(previous) and not ends_sentence and not pending_blank:
                    pass  # a heading printed over two lines
                elif _STARTS_ITEM.match(line) or _is_heading(line) or _is_heading(previous):
                    flush()
                elif ends_sentence and (short_previous or pending_blank):
                    flush()
                elif pending_blank and short_previous:
                    # A blank line after a short line ends a paragraph; one after a
                    # full line is only the gap a page break leaves mid-sentence.
                    flush()
            current.append(line)
            pending_blank = False
    flush()
    return [paragraph for paragraph in paragraphs if paragraph]


def _is_title(paragraph: str, max_words: int = 60) -> bool:
    return (
        len(paragraph.split()) <= max_words
        and not _STARTS_ITEM.match(paragraph)
        and bool(_NAMES_AGREEMENT.search(paragraph))
    )


def agreement_start(paragraphs: List[str]) -> Optional[int]:
    """Index of the paragraph where an annexed agreement begins, or None.

    A regulator's circular is a covering letter followed by the agreement it
    prescribes. The agreement is found by the words agreements open with ("This
    agreement made at ..."), and it starts at the title printed just above them.
    A "Rights and Obligations" document has no such opening and starts at its title.
    """
    for index, paragraph in enumerate(paragraphs):
        if _RIGHTS_AND_OBLIGATIONS.match(paragraph) and _is_title(paragraph, max_words=30):
            return index
        if _AGREEMENT_OPENING.match(paragraph):
            for back in range(1, 4):
                if index - back >= 0 and _is_title(paragraphs[index - back]):
                    return index - back
            return index
    return None


def pdf_pages(data: bytes) -> List[str]:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return [(page.extract_text() or "") for page in reader.pages]


def clean_pdf(data: bytes, source_url: str, trim_preamble: bool = False) -> CleanedDocument:
    """Paragraph text of a PDF agreement.

    With `trim_preamble`, a covering circular before the annexed agreement is dropped
    and the document must contain such an agreement.
    """
    digest = hashlib.sha256(data).hexdigest()
    pages = pdf_pages(data)
    if not pages:
        raise ValueError("the PDF has no pages")
    if sum(len(page.strip()) for page in pages) / len(pages) < MIN_CHARS_PER_PAGE:
        raise ValueError("the PDF has no text layer (a scanned document); OCR is not supported")
    paragraphs = _paragraphs(_page_lines(pages))
    title = ""
    if trim_preamble:
        start = agreement_start(paragraphs)
        if start is None:
            raise ValueError("no annexed agreement was found in the PDF")
        paragraphs = paragraphs[start:]
        title = paragraphs[0]
    if not title:
        title = next((paragraph for paragraph in paragraphs if _is_heading(paragraph)), paragraphs[0] if paragraphs else "")
    markdown = "\n\n".join(paragraphs)
    if len(markdown) < MIN_CONTRACT_CHARS:
        raise ValueError(f"extracted content is implausibly short ({len(markdown)} characters)")
    return CleanedDocument(
        title=title[:200] or "Untitled agreement",
        markdown=markdown,
        canonical_url=source_url,
        sha256=digest,
    )
