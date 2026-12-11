"""Versioned canonical-text normalization and stable evidence chunking."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable, List


PIPELINE_VERSION = "clausemap-canonical-v1"
MAX_SPAN_CHARS = 3_500
# A later piece of a long section keeps the section's heading only while it starts
# this close to it. Further down, the heading found above is too often the wrong one
# (a document whose own headings were not recognised runs on under the last one that
# was), so the piece is labelled by its position and shown as "not identified".
NEAR_HEADING_CHARS = 2 * MAX_SPAN_CHARS


@dataclass(frozen=True)
class CanonicalSpan:
    start: int
    end: int
    text: str
    section_ref: str


def strip_collector_wrapper(markdown: str) -> str:
    text = markdown.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
    text = re.sub(
        r"\A\s*> Source text collected from the public URL above\..*?\n(?=\s*\n|\S)",
        "",
        text,
        count=1,
    )
    return text


def canonicalize(markdown: str, remove_collector_wrapper: bool = True) -> str:
    """Normalize text reproducibly while preserving paragraph boundaries."""
    source = strip_collector_wrapper(markdown) if remove_collector_wrapper else markdown
    text = unicodedata.normalize("NFKC", source)
    text = text.replace("\u00a0", " ").replace("\u200b", "")
    text = re.sub(r"(?<=\w)-\n(?=[a-z])", "", text)
    lines = [re.sub(r"[\t \f\v]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text + "\n" if text else ""


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _paragraph_ranges(text: str) -> Iterable[tuple]:
    for match in re.finditer(r"\S(?:.*?\S)?(?=\n\n|\Z)", text.rstrip(), re.DOTALL):
        yield match.start(), match.end()


def _looks_like_heading(paragraph: str) -> bool:
    stripped = paragraph.strip()
    if not stripped or len(stripped) > 220 or stripped.count("\n") > 2:
        return False
    if re.match(r"^#{1,6}\s+\S", stripped):
        return True
    one_line = " ".join(line.strip() for line in stripped.splitlines())
    if re.match(
        r"^(?:ARTICLE\s+[IVXLC]+|SECTION\s+\d+|\d{1,2}(?:\.\d{1,3}){0,3}[.)]?)"
        r"\s*(?:[|:\-]\s*)?[A-Z][A-Za-z0-9 &/;,.()'’\-]{1,180}$",
        one_line,
    ):
        return True
    return len(one_line.split()) <= 20 and bool(
        re.fullmatch(r"[A-Z0-9][A-Z0-9 &/;,.()'’\-]{2,180}", one_line)
    )


def _section_ranges(text: str) -> Iterable[tuple]:
    paragraphs = list(_paragraph_ranges(text))
    if not paragraphs:
        return
    headings = [start for start, end in paragraphs if _looks_like_heading(text[start:end])]
    boundaries = sorted(set(([paragraphs[0][0]] if not headings or headings[0] != paragraphs[0][0] else []) + headings))
    for index, start in enumerate(boundaries):
        end = boundaries[index + 1] if index + 1 < len(boundaries) else paragraphs[-1][1]
        while end > start and text[end - 1].isspace():
            end -= 1
        if end > start:
            yield start, end


def _section_reference(text: str, start: int) -> str:
    paragraph = text[start:text.find("\n\n", start) if text.find("\n\n", start) >= 0 else len(text)]
    first_line = paragraph.splitlines()[0].lstrip("# ").strip()
    if len(first_line) <= 180 and re.search(r"[A-Za-z]", first_line):
        return first_line
    return f"offset:{start}"


def chunk_canonical_text(text: str, max_chars: int = MAX_SPAN_CHARS) -> List[CanonicalSpan]:
    """Create stable, heading-aware evidence chunks with exact canonical offsets."""
    ranges = list(_section_ranges(text))
    spans: List[CanonicalSpan] = []
    for start, end in ranges:
        if end - start > max_chars:
            # A piece of a long section is labelled with that section's heading, never
            # with whatever sentence fragment the piece happens to begin with.
            heading = _section_reference(text, start)
            cursor = start
            while cursor < end:
                cut = min(cursor + max_chars, end)
                if cut < end:
                    boundary = text.rfind(" ", cursor, cut)
                    if boundary > cursor + max_chars // 2:
                        cut = boundary
                piece = text[cursor:cut].strip()
                if piece:
                    piece_start = text.find(piece, cursor, cut + 1)
                    near = piece_start - start <= NEAR_HEADING_CHARS
                    label = heading if near else f"offset:{piece_start}"
                    spans.append(CanonicalSpan(piece_start, piece_start + len(piece), piece, label))
                cursor = cut
            continue
        piece = text[start:end]
        spans.append(CanonicalSpan(start, end, piece, _section_reference(text, start)))
    return spans


def make_span_id(document_id: str, start: int, end: int) -> str:
    value = f"{document_id}|{PIPELINE_VERSION}|{start}|{end}"
    return "span-" + hashlib.sha256(value.encode("utf-8")).hexdigest()[:20]
