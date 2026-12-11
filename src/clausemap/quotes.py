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
# A quotation shorter than this ("the", "shall not exceed") can be found in almost any
# passage, so it proves nothing about the precedent it is offered for.
MIN_QUOTE_CHARS = 30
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


# --- Whole sentences -------------------------------------------------------------
#
# A model often copies only the operative words ("be liable", "$2"). Shown alone they
# can mislead: the sentence may say "shall not be liable" or "$2 million". The
# displayed quotation is therefore widened to the whole stored sentence or sentences
# around the words the model copied.

# How far one side of a quotation may be moved to reach a sentence boundary. Contract
# sentences can run to a page; past this distance the nearest semicolon or colon is
# used instead, and failing that the side is left where it was and reported.
SENTENCE_WIDEN_LIMIT = 800

_ABBREVIATIONS = {
    "inc", "corp", "co", "ltd", "llc", "llp", "lp", "plc", "no", "nos", "sec", "secs", "art", "arts",
    "para", "paras", "cl", "ex", "exh", "etc", "mr", "mrs", "ms", "messrs", "dr", "vs", "st", "jr", "sr",
    "approx", "est", "u.s", "u.k", "e.g", "i.e", "n.a", "s.a", "l.p", "p.m", "a.m", "viz", "cf", "fig",
}
_CLOSERS = "\"'”’)]"
_OPENERS = "\"'“‘(["


def _sentence_end(text, index):
    """Where the sentence ending with the mark at `index` stops, or None if it does not end there."""
    stop = index + 1
    while stop < len(text) and text[stop] in _CLOSERS:
        stop += 1
    if stop >= len(text):
        return stop
    if not text[stop].isspace():
        return None  # "2.5", "www.example.com", "Section 9.1(a)"
    following = stop
    while following < len(text) and text[following].isspace():
        following += 1
    if following < len(text):
        first = text[following]
        if not (first.isupper() or first.isdigit() or first in _OPENERS or first in "$£€"):
            return None  # the sentence carries on in lower case
    if text[index] == ".":
        word_start = index
        while word_start > 0 and (text[word_start - 1].isalnum() or text[word_start - 1] == "."):
            word_start -= 1
        word = text[word_start:index].casefold()
        if word in _ABBREVIATIONS or (len(word) == 1 and word.isalpha()):
            return None  # "Acme Inc. shall", "John Q. Smith"
    return stop


def _boundaries(text):
    """Sorted (sentence starts, sentence ends, clause starts, clause ends) for `text`."""
    sentence_ends = {len(text.rstrip())}
    clause_ends = set()
    index = 0
    while index < len(text):
        char = text[index]
        if char in ".!?":
            stop = _sentence_end(text, index)
            if stop is not None:
                sentence_ends.add(stop)
        elif char in ";:" and index + 1 < len(text) and text[index + 1].isspace():
            clause_ends.add(index + 1)
        elif char == "\n" and text.startswith("\n\n", index):
            sentence_ends.add(len(text[:index].rstrip()))
        index += 1

    def starts(ends):
        found = {len(text) - len(text.lstrip())}
        for end in ends:
            position = end
            while position < len(text) and text[position].isspace():
                position += 1
            if position < len(text):
                found.add(position)
        return sorted(found)

    clause_ends |= sentence_ends
    return starts(sentence_ends), sorted(sentence_ends), starts(clause_ends), sorted(clause_ends)


def widen_to_sentences(text, start, end, limit=SENTENCE_WIDEN_LIMIT):
    """Widen `[start, end)` to whole sentences of `text`.

    Returns `(start, end, whole)`. `whole` is False when a side could not reach a
    sentence boundary within `limit` characters; that side then stops at the nearest
    semicolon or colon within the limit, or stays where it was. Offsets are only ever
    moved outwards, and never inside a word or a number.
    """
    start, end = _snap_to_words(text, start, end)
    if end <= start:
        return start, end, True
    sentence_starts, sentence_ends, clause_starts, clause_ends = _boundaries(text)
    whole = True

    before = [position for position in sentence_starts if position <= start]
    new_start = before[-1] if before else start
    if start - new_start > limit:
        whole = False
        nearer = [position for position in clause_starts if position <= start and start - position <= limit]
        new_start = nearer[0] if nearer else start

    after = [position for position in sentence_ends if position >= end]
    new_end = after[0] if after else end
    if new_end - end > limit:
        whole = False
        nearer = [position for position in clause_ends if position >= end and position - end <= limit]
        new_end = nearer[-1] if nearer else end
    return new_start, new_end, whole
