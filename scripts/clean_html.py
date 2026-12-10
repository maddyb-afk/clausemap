#!/usr/bin/env python3
"""Turn a public legal HTML page into conservative, structured Markdown."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable, Optional

from bs4 import BeautifulSoup, Comment, Tag


DROP_TAGS = {
    "script", "style", "noscript", "svg", "canvas", "form", "button",
    "input", "select", "textarea", "template", "iframe", "footer",
    "nav", "aside",
}
NOISE_PATTERN = re.compile(
    r"(?:^|[-_\s])(nav|menu|footer|cookie|consent|modal|popup|sidebar|"
    r"breadcrumb|social|share|promo|banner|newsletter|language|locale)(?:$|[-_\s])",
    re.IGNORECASE,
)
SPACE_PATTERN = re.compile(r"[\t\r\f\v ]+")
BLANK_PATTERN = re.compile(r"\n{3,}")
MIN_CONTRACT_CHARS = 5_000


@dataclass(frozen=True)
class CleanedDocument:
    title: str
    markdown: str
    canonical_url: Optional[str]
    sha256: str


def normalize_text(value: str) -> str:
    """Normalize Unicode and horizontal whitespace without flattening paragraphs."""
    value = unicodedata.normalize("NFKC", value).replace("\u00a0", " ")
    lines = [SPACE_PATTERN.sub(" ", line).strip() for line in value.splitlines()]
    return BLANK_PATTERN.sub("\n\n", "\n".join(lines)).strip()


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "document"


def _class_and_id(tag: Tag) -> str:
    classes = tag.get("class") or []
    if isinstance(classes, str):
        classes = [classes]
    return " ".join([str(tag.get("id") or "")] + [str(item) for item in classes])


def _remove_noise(root: Tag) -> None:
    for comment in root.find_all(string=lambda item: isinstance(item, Comment)):
        comment.extract()
    for tag in list(root.find_all(True)):
        # Decomposing a noisy parent invalidates descendants already captured in
        # this snapshot. Skip those detached BeautifulSoup objects.
        if tag.attrs is None or tag.parent is None:
            continue
        if tag.name in DROP_TAGS or tag.get("aria-hidden") == "true" or tag.has_attr("hidden"):
            tag.decompose()
            continue
        if NOISE_PATTERN.search(_class_and_id(tag)):
            tag.decompose()


def _pick_content(soup: BeautifulSoup) -> Tag:
    selectors = [
        "main", "article", "[role='main']", "#legal-content", ".legal-content",
        ".terms-content", ".article-content", ".content-body",
    ]
    candidates = []
    for selector in selectors:
        candidates.extend(soup.select(selector))
    if candidates:
        return max(candidates, key=lambda tag: len(tag.get_text(" ", strip=True)))
    if soup.body:
        return soup.body
    return soup


def _has_block_parent(tag: Tag, root: Tag) -> bool:
    parent = tag.parent
    while isinstance(parent, Tag) and parent is not root:
        if parent.name in {"p", "li", "blockquote", "pre", "td", "th"}:
            return True
        parent = parent.parent
    return False


BLOCK_TAGS = ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "blockquote", "pre", "table"]
# Many filings (for example those produced with Workiva) set every paragraph in
# a bare <div> or <center> rather than a <p>. Such a container is treated as a
# paragraph only when it holds no block of its own, so that text is never
# emitted twice.
CONTAINER_TAGS = ["div", "center"]


def _markdown_blocks(root: Tag) -> Iterable[str]:
    for tag in root.find_all(BLOCK_TAGS + CONTAINER_TAGS):
        if _has_block_parent(tag, root):
            continue
        if tag.name in CONTAINER_TAGS and tag.find(BLOCK_TAGS + CONTAINER_TAGS) is not None:
            continue
        text = normalize_text(tag.get_text(" ", strip=True))
        if not text:
            continue
        if tag.name.startswith("h"):
            level = int(tag.name[1])
            yield f"{'#' * level} {text}"
        elif tag.name == "li":
            yield f"- {text}"
        elif tag.name == "blockquote":
            yield "\n".join(f"> {line}" for line in text.splitlines())
        elif tag.name == "pre":
            yield f"```text\n{text}\n```"
        elif tag.name == "table":
            for row in tag.find_all("tr"):
                cells = [normalize_text(cell.get_text(" ", strip=True)) for cell in row.find_all(["th", "td"])]
                cells = [cell for cell in cells if cell]
                if cells:
                    yield " | ".join(cells)
        else:
            yield text


def clean_html(html: bytes, source_url: str) -> CleanedDocument:
    """Extract the substantive text while retaining useful section headings."""
    digest = hashlib.sha256(html).hexdigest()
    soup = BeautifulSoup(html, "html.parser")
    canonical = soup.find("link", rel=lambda value: value and "canonical" in value)
    canonical_url = canonical.get("href") if canonical and canonical.get("href") else None

    h1 = soup.find("h1")
    title = normalize_text(h1.get_text(" ", strip=True)) if h1 else ""
    if not title and soup.title:
        title = normalize_text(soup.title.get_text(" ", strip=True))
    title = title or "Untitled agreement"

    root = _pick_content(soup)
    _remove_noise(root)
    blocks = []
    previous = None
    for block in _markdown_blocks(root):
        if block == previous:
            continue
        blocks.append(block)
        previous = block
    markdown = "\n\n".join(blocks).strip()
    if len(markdown) < MIN_CONTRACT_CHARS:
        raise ValueError(f"extracted content is implausibly short ({len(markdown)} characters)")
    return CleanedDocument(title=title, markdown=markdown, canonical_url=canonical_url, sha256=digest)
