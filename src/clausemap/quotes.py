"""Locate a model-proposed quotation inside a stored span and return exact offsets.

A language model is unreliable at counting characters, so the automated model step
asks it to copy the passage it relies on. This module maps that copy back to offsets
in the stored span text. The displayed quotation is always sliced from the stored
text by those offsets, never taken from the model's string, so a model can pick the
wrong passage but cannot alter a single character of it.
"""

import difflib
import unicodedata


# How a quotation was matched, from strictest to loosest. Anything below
# "normalized" restores stored text the model did not copy faithfully and is
# surfaced to the reviewing lawyer as a caveat.
EXACT = "exact"
NORMALIZED = "normalized"
CASE_INSENSITIVE = "case_insensitive"
ANCHORED = "anchored"
PARTIAL = "partial"

LOOSE_METHODS = {ANCHORED, PARTIAL}

_CHAR_MAP = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-",
    " ": " ", " ": " ", " ": " ",
}
_DROP = {"​", "‌", "‍", "﻿", "­"}
_ANCHOR_CHARS = 40
_MIN_PARTIAL_CHARS = 60


def _normalize_with_map(text):
    """Return (normalized text, list mapping each normalized char to a source index)."""
    out = []
    index_map = []
    previous_space = True  # strip leading whitespace
    for index, char in enumerate(text):
        if char in _DROP:
            continue
        for piece in unicodedata.normalize("NFKC", _CHAR_MAP.get(char, char)):
            piece = _CHAR_MAP.get(piece, piece)
            if piece.isspace():
                if previous_space:
                    continue
                out.append(" ")
                index_map.append(index)
                previous_space = True
            else:
                out.append(piece)
                index_map.append(index)
                previous_space = False
    while out and out[-1] == " ":
        out.pop()
        index_map.pop()
    return "".join(out), index_map


def _clean_quote(quote):
    """Strip wrapping quotation marks and leading or trailing ellipses, in any nesting."""
    pairs = {'"': '"', "'": "'", "“": "”", "‘": "’"}
    quote = quote.strip()
    for _ in range(4):
        before = quote
        for marker in ("[...]", "[…]", "...", "…"):
            while quote.startswith(marker):
                quote = quote[len(marker):].lstrip()
            while quote.endswith(marker):
                quote = quote[:-len(marker)].rstrip()
        if len(quote) > 2 and quote[0] in pairs and quote[-1] == pairs[quote[0]]:
            inner = quote[1:-1]
            if quote[0] not in inner and pairs[quote[0]] not in inner:
                quote = inner.strip()
        if quote == before:
            break
    return quote


def _joined(text, index):
    """True when text[index - 1] and text[index] belong to one word or one number."""
    before, here = text[index - 1], text[index]
    if before.isalnum() and here.isalnum():
        return True
    # "$1,000,000" and "2.5": a separator between digits does not end the number.
    if here in ",." and before.isdigit() and index + 1 < len(text) and text[index + 1].isdigit():
        return True
    if before in ",." and here.isdigit() and index >= 2 and text[index - 2].isdigit():
        return True
    # "non-exclusive", "twenty-four": cutting at the hyphen can reverse the meaning.
    if here in "-\u2011" and before.isalnum() and index + 1 < len(text) and text[index + 1].isalnum():
        return True
    return before in "-\u2011" and here.isalnum() and index >= 2 and text[index - 2].isalnum()


def _snap_to_words(text, start, end):
    """Widen offsets so a quotation never starts or ends inside a word or a number."""
    while start > 0 and _joined(text, start):
        start -= 1
    while end < len(text) and _joined(text, end):
        end += 1
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def _from_normalized(text, index_map, position, length):
    start = index_map[position]
    end = index_map[position + length - 1] + 1
    return _snap_to_words(text, start, end)


def locate_quote(span_text, quote):
    """Find `quote` in `span_text`.

    Returns `{"start", "end", "method"}` with offsets relative to `span_text`, or
    `None` when no trustworthy match exists.
    """
    if not isinstance(quote, str) or not isinstance(span_text, str):
        return None
    quote = _clean_quote(quote)
    if not quote or not span_text:
        return None

    position = span_text.find(quote)
    if position >= 0:
        start, end = _snap_to_words(span_text, position, position + len(quote))
        return {"start": start, "end": end, "method": EXACT}

    normalized_span, index_map = _normalize_with_map(span_text)
    normalized_quote, _ = _normalize_with_map(quote)
    if not normalized_quote or not normalized_span:
        return None

    position = normalized_span.find(normalized_quote)
    if position >= 0:
        start, end = _from_normalized(span_text, index_map, position, len(normalized_quote))
        return {"start": start, "end": end, "method": NORMALIZED}

    folded_span = normalized_span.casefold()
    folded_quote = normalized_quote.casefold()
    if len(folded_span) != len(normalized_span) or len(folded_quote) != len(normalized_quote):
        # Case folding changed the length (rare ligature-like characters); offsets
        # would no longer line up, so fall back to simple lowercasing.
        folded_span = normalized_span.lower()
        folded_quote = normalized_quote.lower()
        if len(folded_span) != len(normalized_span) or len(folded_quote) != len(normalized_quote):
            return None
    position = folded_span.find(folded_quote)
    if position >= 0:
        start, end = _from_normalized(span_text, index_map, position, len(folded_quote))
        return {"start": start, "end": end, "method": CASE_INSENSITIVE}

    # The model elided or paraphrased the middle. If its opening and closing words
    # both occur in order, quote the continuous stored text between them.
    if len(folded_quote) >= 2 * _ANCHOR_CHARS:
        head = folded_quote[:_ANCHOR_CHARS]
        tail = folded_quote[-_ANCHOR_CHARS:]
        head_at = folded_span.find(head)
        if head_at >= 0:
            tail_at = folded_span.find(tail, head_at + len(head))
            if tail_at >= 0:
                length = tail_at + len(tail) - head_at
                # Refuse anchors that would balloon far past what the model quoted.
                if length <= max(3 * len(folded_quote), len(folded_quote) + 600):
                    start, end = _from_normalized(span_text, index_map, head_at, length)
                    return {"start": start, "end": end, "method": ANCHORED}

    # Last resort: the longest run the model did copy faithfully.
    matcher = difflib.SequenceMatcher(None, folded_span, folded_quote, autojunk=False)
    block = matcher.find_longest_match(0, len(folded_span), 0, len(folded_quote))
    if block.size >= max(_MIN_PARTIAL_CHARS, len(folded_quote) // 2):
        start, end = _from_normalized(span_text, index_map, block.a, block.size)
        return {"start": start, "end": end, "method": PARTIAL}
    return None
