"""Split a confirmed position into issues, and search for each in several wordings.

A client's position is usually a list: a cap, some carve-outs, a rule about data. A
single keyword score for the whole list favours passages that touch a little of
everything and buries the one that settles a single point. This module breaks the
position into its issues and expands each with a published list of legal synonyms
(`taxonomy/legal-synonyms.v1.json`), so "data restoration costs" also finds
"reasonable costs of recreating or reloading any information that is lost".

It is deterministic and local. A model may optionally suggest further wordings (see
`model.suggest_wordings`); they are only ever extra search terms.
"""

import functools
import json
import math
import re
from pathlib import Path


MAX_ISSUES = 8
MAX_WORDINGS = 6
WINDOW_CHARS = 700
_SAME_ISSUE = 0.5
# When a wording uses recognised legal concepts, they carry this share of its score and
# leftover words ("quickly", "monetary") the rest, however rare those words are.
CONCEPT_SHARE = 0.85

# Words that say how a point is dealt with, not what it is about. They would
# otherwise make unrelated issues look alike.
_FILLER = frozenset("""
least most damages costs cost recoverable basis right rights duty duties obligation obligations
between among only every each other others another party's client client's supplier
customer vendor buyer seller licensor licensee provider contractor ours us we our want
wants required require requires need needs clear express expressly reasonable appropriate
additional existing current full first second thing things made make given give being
covering covered cover treated within months month days day years year lower higher short
several upon counts count includes included
""".split())


def _pattern(term):
    """Regex source for a synonym; `*` stands for any word ending."""
    pieces = [re.escape(piece).replace(r"\*", r"[\w'’-]*") for piece in term.casefold().split()]
    return r"(?<![\w-])" + r"\s+".join(pieces) + r"(?![\w])"


@functools.lru_cache(maxsize=8)
def _load(path, modified):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    concepts, seen = [], set()
    for concept in payload["concepts"]:
        if concept["id"] in seen:
            raise ValueError(f"Duplicate synonym concept {concept['id']!r}")
        seen.add(concept["id"])
        terms = sorted(concept["terms"], key=len, reverse=True)
        concepts.append((concept["id"], concept["label"], re.compile("|".join(map(_pattern, terms)))))
    return tuple(concepts)


def load_synonyms(path):
    """`((id, label, compiled pattern), ...)`; empty when the file is absent."""
    path = Path(path)
    return _load(str(path), path.stat().st_mtime_ns) if path.is_file() else ()


def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip(" ,.;:-–—•")


def split_position(text):
    """The separate points in a position written as a sentence or a list."""
    points = []
    for block in re.split(r"[;\n•]+|(?<=[a-z)])\.\s+", text or ""):
        # "carve-outs for A, B, and C" is three points; "A and B" may well be one.
        for part in re.split(r",\s*(?:(?:and|or|with|plus)\s+)?|\s+with\s+(?=(?:a|an|no)\s)", block):
            part = re.sub(r"^(?:and|or|with|plus|also)\s+", "", _clean(part), flags=re.IGNORECASE)
            if part:
                points.append(part)
    return points


def query_units(text, synonyms, tokenize):
    """What to look for: `{unit id: compiled pattern}` for one wording of an issue.

    Every synonym concept the wording uses is one unit, whichever of its terms was
    used. Remaining content words are units of their own.
    """
    remaining = re.sub(r"\s+", " ", (text or "").casefold())
    units = {}
    for concept_id, _, pattern in synonyms:
        if pattern.search(remaining):
            units[concept_id] = pattern
    for _, _, pattern in synonyms:
        remaining = pattern.sub(" ", remaining)
    remaining = " ".join(word for word in re.findall(r"[\w'’-]+", remaining) if word not in _FILLER)
    for token in tokenize(remaining):
        if not token.isdigit():
            units.setdefault("word:" + token, re.compile(r"(?<![\w-])" + re.escape(token) + r"[\w'’-]*"))
    return units


def build_issues(intake, query, synonyms, tokenize, wordings=None):
    """The issues to search for, each `{"label", "wordings", "units"}`.

    `wordings` is an optional list of `{"issue": str, "wordings": [str, ...]}`, for
    example from a model. When it is given it replaces the automatic split of the
    position, and the lawyer's own words for the position are still searched whole by
    the overall ranking.
    """
    raw = []
    if wordings:
        for item in wordings[:MAX_ISSUES]:
            label = _clean(item.get("issue", ""))
            texts = [_clean(text) for text in item.get("wordings", []) if _clean(text)][:MAX_WORDINGS]
            if label:
                raw.append((label, [label] + texts))
    else:
        for source in (query, intake.get("preferred_outcome", ""), intake.get("acceptable_fallback", "")):
            raw.extend((point, [point]) for point in split_position(source))

    issues = []
    for label, texts in raw:
        variants = [units for units in (query_units(text, synonyms, tokenize) for text in texts) if units]
        if not variants:
            continue
        keys = set(variants[0])
        twin = None if wordings else next((
            issue for issue in issues
            if len(keys & issue["keys"]) >= _SAME_ISSUE * len(keys | issue["keys"])
        ), None)
        if twin:  # the fallback usually restates the preferred position
            twin["units"].extend(variants)
            twin["wordings"].extend(texts)
        elif len(issues) < MAX_ISSUES:
            issues.append({"label": label, "wordings": list(texts), "units": variants, "keys": keys})
    for number, issue in enumerate(issues, 1):
        issue["id"] = f"issue-{number}"
    return issues


class PassageMatcher:
    """Counts and positions of units across one category's passages, remembered."""

    def __init__(self, texts):
        # Whitespace is made uniform without moving any character, so positions
        # found here are positions in the stored text.
        self.texts = [re.sub(r"\s", " ", text).casefold() if len(text.casefold()) == len(text)
                      else re.sub(r"\s", " ", text).lower()[:len(text)] for text in texts]
        self._hits = {}

    def hits(self, pattern):
        key = pattern.pattern
        found = self._hits.get(key)
        if found is None:
            found = {}
            for position, text in enumerate(self.texts):
                starts = [match.start() for match in pattern.finditer(text)]
                if starts:
                    found[position] = starts
            if len(self._hits) > 600:
                self._hits.clear()
            self._hits[key] = found
        return found

    def score(self, units, eligible):
        """`{passage position: (score 0-1, offset)}` for one wording of an issue.

        The score is the share of the wording's weight found close together. Rare
        terms weigh more. The offset is where that stretch of text begins.
        """
        eligible = set(eligible)
        weights, positions = {}, {}
        for unit, pattern in units.items():
            found = self.hits(pattern)
            here = [position for position in found if position in eligible]
            if not here:
                continue
            weights[unit] = math.log(1 + (len(eligible) - len(here) + 0.5) / (len(here) + 0.5))
            for position in here:
                positions.setdefault(position, []).extend((start, unit) for start in found[position])
        # A concept that no passage uses still counts against a full match; a leftover
        # word that no passage uses is ignored.
        concepts = {unit for unit in units if not unit.startswith("word:")}
        missing = 2.0 * len(concepts - set(weights))
        for group, share in ((concepts, CONCEPT_SHARE if set(weights) - concepts else 1.0),
                             (set(weights) - concepts, 1 - CONCEPT_SHARE if concepts else 1.0)):
            present = group & set(weights)
            total = sum(weights[unit] for unit in present) + (missing if group is concepts else 0.0)
            for unit in present:
                weights[unit] *= share / total
        scores = {}
        for position, marks in positions.items():
            marks.sort()
            best, offset, first = 0.0, 0, 0
            inside, current = {}, 0.0
            for start, unit in marks:
                if not inside.get(unit):
                    current += weights[unit]
                inside[unit] = inside.get(unit, 0) + 1
                while start - marks[first][0] > WINDOW_CHARS:
                    leaving = marks[first][1]
                    inside[leaving] -= 1
                    if not inside[leaving]:
                        current -= weights[leaving]
                    first += 1
                if current > best + 1e-9:
                    best, offset = current, marks[first][0]
            scores[position] = (min(1.0, best), offset)
        return scores
