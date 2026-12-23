"""Clause-aware candidate retrieval over the local evidence index.

`index.search` answers a keyword query. This module answers the question the
product exists for: given the clause under negotiation and the confirmed position,
which stored spans are worth a lawyer's (or a model's) attention?

It applies the confirmed precedent policy as a hard eligibility gate, then ranks the
category's candidate spans in two ways: once against the clause and the whole
position with BM25 computed inside that category, and once for each issue in the
position, using legal synonyms (see `issues.py`). Places in the pool are shared out
between the overall ranking and the issues, so a passage that settles one point is
not lost because it is silent on the rest. Structural and comparability signals apply
throughout, and every candidate carries a plain-language reason. Everything here is
deterministic; nothing is a legal relevance determination.
"""

import csv
import functools
import hashlib
import math
import re
import threading
from collections import Counter
from pathlib import Path

from .issues import PassageMatcher, build_issues, load_synonyms
from .index import IndexMissingError, _connect_existing, load_cues, load_taxonomy
from .recommendation import EXECUTED_STATUSES, report_title


RETRIEVAL_VERSION = "clausemap-retrieval-v2"
STANDARD_TERMS_STATUS = "not_applicable_standard_terms"
TEMPLATE_STATUS = "possible_template_or_model_form"
MIN_SUBSTANTIVE_CHARS = 150
DEFAULT_POOL = 24
MAX_POOL = 40

_STOPWORDS = frozenset("""
a about above after again against all also am an and any are as at be because been
before being below between both but by can could did do does doing down during each
either else few for from further had has have having he her here hers him his how i
if in into is it its itself just may me might more most must my no nor not now of off
on once only or other our ours out over own same she should so some such than that
the their theirs them then there these they this those through to too under until up
upon very was we were what when where which while who whom why will with within
without would you your yours
shall hereby herein hereof hereto hereunder thereof thereto therein thereunder
whereas pursuant agreement agreements party parties section sections article clause
clauses provision provisions including include includes without limitation respect
set forth accordance applicable foregoing otherwise extent event case provided
subject terms term means mean
""".split())

_GENERIC_TYPE_WORDS = frozenset(
    "agreement agreements contract contracts and of the form amended restated master "
    "standard terms unknown other".split()
)
_GENERIC_LAW_WORDS = frozenset("state states of the law laws and united commonwealth unknown".split())
_SUFFIXES = (
    "izations", "ization", "ations", "ation", "ements", "ement", "ments", "ment", "ities",
    "ity", "ances", "ance", "ences", "ence", "ings", "ing", "ably", "ables", "able", "ibles",
    "ible", "ives", "ive", "ions", "ion", "ors", "ees", "ee", "ers", "ies", "ied", "ed", "es",
    "ly", "al", "e", "y",
)
_SYNONYMS = {
    "licence": "license", "licences": "licenses", "licensor": "license", "licensee": "license",
    "saas": "software services", "msa": "master services", "nda": "confidentiality",
    "tos": "online service terms", "eula": "software license",
}
_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:['’\-][A-Za-z0-9]+)*")
_ROMAN = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}

_cache = {}
_cache_lock = threading.Lock()


@functools.lru_cache(maxsize=500_000)
def stem(word):
    """Deliberately crude suffix stripping; it only has to group inflections.

    Cached because a category of several thousand passages repeats the same few
    thousand words millions of times.
    """
    word = word.casefold()
    if word.endswith("'s") or word.endswith("’s"):
        word = word[:-2]
    for suffix in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[:-len(suffix)]
    if word.endswith("s") and not word.endswith("ss") and len(word) >= 4:
        return word[:-1]
    return word


def tokenize(text):
    """Stems of the content words in `text`, in order."""
    stems = []
    for match in _WORD.finditer(text):
        word = match.group(0).casefold()
        if len(word) < 3 or word in _STOPWORDS:
            continue
        stems.append(stem(word))
    return stems


@functools.lru_cache(maxsize=50_000)
def _descriptor_stems(value, generic):
    """Stems describing an agreement type or governing law. Callers must not mutate the result."""
    text = re.sub(r"[_/\-]+", " ", (value or "").casefold())
    words = []
    for word in re.findall(r"[a-z]+", text):
        words.extend(_SYNONYMS.get(word, word).split())
    return {stem(word) for word in words if word not in generic and len(word) > 2}


def load_document_metadata(manifest_path: Path):
    """Extra display and comparability fields that the SQLite index does not carry."""
    fields = (
        "source_company", "parties", "agreement_subtype", "effective_date", "document_nature",
        "amendment_or_version", "completeness_status", "human_review_status", "audit_flags",
        "sec_filing_form", "sec_filing_date", "sec_exhibit", "sec_accession", "retrieval_date",
        "duplicate_of_document_id", "practice_area",
    )
    metadata = {}
    manifest_path = Path(manifest_path)
    if not manifest_path.is_file():
        return metadata
    with manifest_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            metadata[row.get("document_id", "")] = {field: row.get(field, "") for field in fields}
    return metadata


def _known(value):
    return bool(value) and value.strip().casefold() not in {"unknown", "none_identified", "n/a", "none"}


def display_title(row, extra):
    return report_title({"title": row["title"], "company": extra.get("source_company", "")})


def _roman_to_int(value):
    total = 0
    previous = 0
    for char in reversed(value.casefold()):
        number = _ROMAN.get(char)
        if number is None:
            return None
        total += -number if number < previous else number
        previous = max(previous, number)
    return total


def _heading_number(text):
    """Top-level number of a heading such as '8. Limitation', 'ARTICLE IX', '## 12 |'."""
    cleaned = text.lstrip("# ").strip()
    match = re.match(r"(?:article|section|clause)?\s*(\d{1,3})(?![\d.]*\d)", cleaned, re.IGNORECASE)
    if match:
        return int(match.group(1))
    match = re.match(r"(?:article|section)\s+([ivxlc]{1,7})\b", cleaned, re.IGNORECASE)
    return _roman_to_int(match.group(1)) if match else None


def _subsection_of(section_ref, number):
    match = re.match(r"(?:section\s+)?(\d{1,3})\.\d", section_ref.lstrip("# ").strip(), re.IGNORECASE)
    return bool(match) and int(match.group(1)) == number


class _CategoryIndex:
    """Tokenized candidate spans for one category of one index build."""

    def __init__(self, rows, label, cues):
        self.rows = rows
        self.label = label
        self.cues = [cue.casefold() for cue in cues]
        self.label_stems = {stem(word) for word in re.findall(r"[a-z]+", label.casefold()) if len(word) >= 5}
        self.tokens = [Counter(tokenize(row["text"])) for row in rows]
        self.lengths = [sum(counter.values()) for counter in self.tokens]
        self.average_length = (sum(self.lengths) / len(self.lengths)) if self.lengths else 0.0
        self.document_frequency = Counter()
        for counter in self.tokens:
            self.document_frequency.update(counter.keys())
        # Neither of these depends on the query, so they are worked out once per
        # index build instead of once per search.
        self._phrases = [self.label.casefold()] + self.cues
        self._numbered_heading = re.compile(
            r"\b\d{1,3}\.?\s*[|:\-–—]?\s*(?:" + "|".join(re.escape(phrase) for phrase in self._phrases) + ")"
        )
        self.headings = [self._heading_strength(row) for row in rows]
        self.cue_lists = [self._cue_hits(row) for row in rows]
        self._matcher = None

    @property
    def matcher(self):
        if self._matcher is None:
            self._matcher = PassageMatcher([row["text"] for row in self.rows])
        return self._matcher

    def _heading_strength(self, row):
        """1.0 when the span opens with, or contains a numbered heading for, the category."""
        if row["retrieval_basis"] == "under_category_heading":
            return 0.9
        flat = " ".join(row["text"].split()).casefold()
        opening = flat[:200]
        if any(phrase in opening for phrase in self._phrases):
            return 1.0
        if self._numbered_heading.search(flat):
            return 1.0
        if self.label_stems & set(tokenize(row["section_ref"])):
            return 0.6
        return 0.0

    def heading_line(self, row):
        """`(line, offset)` for the short line of the span that names the category.

        `("", 0)` when no line does. The offset is where that line starts in the
        span text, so a long passage can be previewed from its relevant section.
        """
        label = self.label.casefold()
        offset = 0
        for line in row["text"].splitlines(keepends=True):
            flat = " ".join(line.split())
            if flat and len(flat) <= 120 and label in flat.casefold():
                return flat, offset
            offset += len(line)
        return "", 0

    def _cue_hits(self, row):
        text = row["text"].casefold()
        return [cue for cue in self.cues if cue in text]


_SPAN_COLUMNS = (
    "s.span_id, s.document_id, s.start_offset, s.end_offset, s.section_ref, s.category_ids, "
    "s.review_status, s.text, d.title, d.agreement_type, d.source_kind, d.execution_status, "
    "d.governing_law, d.source_url, d.source_file_hash, d.canonical_text_hash, "
    "d.pipeline_version, d.provenance_cluster_id"
)


def _load_category(database_path: Path, category_id, label, cues):
    database_path = Path(database_path)
    if not database_path.is_file():
        raise IndexMissingError(f"No ClauseMap index at {database_path}. Run `clausemap build` first.")
    key = (str(database_path.resolve()), database_path.stat().st_mtime_ns, category_id)
    with _cache_lock:
        cached = _cache.get(key)
    if cached:
        return cached

    connection = _connect_existing(database_path)
    tagged = [dict(row) for row in connection.execute(
        f"SELECT {_SPAN_COLUMNS} FROM spans s JOIN documents d USING(document_id) "
        "WHERE s.category_ids LIKE ? ORDER BY s.document_id, s.start_offset",
        (f"%|{category_id}|%",),
    )]
    for row in tagged:
        row["retrieval_basis"] = "category_search_cue"
    seen = {row["span_id"] for row in tagged}
    label_folded = label.casefold()
    folded_cues = [cue.casefold() for cue in cues]

    # A bare article heading ("8. Limitation of Liability") is tagged, but the
    # numbered sub-clauses under it are separate spans that may not repeat a cue
    # phrase. Pull those in so the operative text is not lost behind its heading.
    inherited = []
    for row in tagged:
        if len(row["text"]) >= MIN_SUBSTANTIVE_CHARS:
            continue
        heading = row["text"].casefold()
        if label_folded not in heading and not any(cue in heading for cue in folded_cues):
            continue
        number = _heading_number(row["text"])
        following = connection.execute(
            f"SELECT {_SPAN_COLUMNS} FROM spans s JOIN documents d USING(document_id) "
            "WHERE s.document_id = ? AND s.start_offset >= ? ORDER BY s.start_offset LIMIT 8",
            (row["document_id"], row["end_offset"]),
        ).fetchall()
        taken = 0
        for item in following:
            item = dict(item)
            if number is not None:
                if not _subsection_of(item["section_ref"], number):
                    break
            elif len(item["text"]) < MIN_SUBSTANTIVE_CHARS or taken >= 2:
                break
            taken += 1
            if item["span_id"] in seen:
                continue
            item["retrieval_basis"] = "under_category_heading"
            item["parent_heading"] = row["text"].lstrip("# ").strip()
            seen.add(item["span_id"])
            inherited.append(item)
    connection.close()

    index = _CategoryIndex(tagged + inherited, label, cues)
    with _cache_lock:
        _cache.clear() if len(_cache) > 64 else None
        _cache[key] = index
    return index


def _query_weights(clause_text, intake, query):
    """Two stem->weight maps: similarity to the clause, and support for the position.

    They are scored separately because the clause on the table is usually the
    language the client wants to move away from; a precedent that merely resembles
    it is less useful than one that contains the mechanics the client is asking for.
    """
    clause = {token: 1.0 for token in set(tokenize(clause_text or ""))}
    position = {}
    for text, weight in (
        (" ".join([intake.get("preferred_outcome", ""), intake.get("acceptable_fallback", "")]), 1.0),
        (query or "", 2.0),
    ):
        for token in set(tokenize(text)):
            position[token] = max(position.get(token, 0.0), weight)
    return clause, position


def _bm25(counter, length, average_length, weights, inverse):
    score = 0.0
    matched = []
    for token, weight in weights.items():
        frequency = counter.get(token)
        if not frequency or token not in inverse:
            continue
        saturation = frequency * 2.2 / (frequency + 1.2 * (0.25 + 0.75 * length / (average_length or 1)))
        contribution = weight * inverse[token] * saturation
        score += contribution
        matched.append((contribution, token))
    return score, matched


def _eligibility(row, extra, policy):
    """Return a reason string when the confirmed precedent policy excludes this span."""
    if policy == "executed_only" and row["execution_status"] not in EXECUTED_STATUSES:
        return f"execution status {row['execution_status']!r} is excluded by the executed-only policy"
    if _known(extra.get("duplicate_of_document_id", "")):
        return "document is recorded as a duplicate of another corpus document"
    return ""


# A passage counts as speaking to an issue when it holds at least this share of the
# issue's weight close together.
ISSUE_THRESHOLD = 0.6


def _score_issues(issues, index, eligible):
    """Score every eligible passage for each issue, keeping its best wording."""
    for issue in issues:
        best = {}
        for units in issue["units"]:
            for position, (score, offset) in index.matcher.score(units, eligible).items():
                if score > best.get(position, (0.0, 0))[0]:
                    best[position] = (score, offset)
        issue["scores"] = best
        issue["passages_matching"] = sum(1 for score, _ in best.values() if score >= ISSUE_THRESHOLD)


def _breadth(issues, position):
    """How much of the whole position a passage speaks to, from 0 to 1."""
    return sum(issue["scores"].get(position, (0.0, 0))[0] for issue in issues) / len(issues) if issues else 0.0


def _rank_issues(issues, by_position):
    """Order the passages for each issue.

    What the passage says about the issue leads. Comparability (likeness to the clause,
    agreement type, heading, governing law, execution status) settles the rest.
    """
    for issue in issues:
        scores = issue["scores"]
        issue["ranking"] = sorted(scores, key=lambda position: (
            -(0.7 * scores[position][0] + 0.3 * by_position[position][5]),
            by_position[position][1], by_position[position][2],
        ))


def _share_places(ranked, by_position, issues, limit, per_cluster, standard_terms_quota):
    """Fill the pool in turns: the best passage overall, then the best for each issue."""
    queues = [iter([item[4] for item in ranked])] + [iter(issue["ranking"]) for issue in issues]
    pool, skipped = [], Counter()
    per_cluster_count = Counter()
    seen_text, chosen_stems, refused = set(), [], set()
    standard_terms_taken = 0

    def admit(position):
        nonlocal standard_terms_taken
        candidate = by_position[position][3]
        cluster = candidate["provenance_cluster_id"] or candidate["document_id"]
        if per_cluster_count[cluster] >= per_cluster:
            return False
        fingerprint = hashlib.sha256(" ".join(candidate["text"].split()).casefold().encode("utf-8")).hexdigest()
        if fingerprint in seen_text:
            return False
        # The same agreement is sometimes filed twice under different companies.
        stems = set(tokenize(candidate["text"]))
        if any(len(stems & other) >= 0.9 * len(stems | other) for other in chosen_stems if stems or other):
            skipped["near_duplicate"] += 1
            return False
        if candidate["execution_status"] == STANDARD_TERMS_STATUS:
            if standard_terms_taken >= standard_terms_quota:
                skipped["standard_terms"] += 1
                return False
            standard_terms_taken += 1
        seen_text.add(fingerprint)
        chosen_stems.append(stems)
        per_cluster_count[cluster] += 1
        return True

    chosen = set()
    while queues and len(pool) < limit:
        for queue in list(queues):
            for position in queue:
                if position in chosen or position in refused:
                    continue
                if admit(position):
                    chosen.add(position)
                    pool.append(position)
                    break
                refused.add(position)
            else:
                queues.remove(queue)
            if len(pool) >= limit:
                break
    return pool, skipped


def _describe_issues(pool, issues, by_position):
    """Turn pool positions into ranked candidates that say which issues they speak to."""
    pool.sort(key=lambda position: (
        -(0.5 * by_position[position][0] + 0.5 * _breadth(issues, position)), by_position[position][1], by_position[position][2],
    ))
    for issue in issues:
        issue["candidates"] = 0
    for rank, position in enumerate(pool):
        candidate = by_position[position][3]
        found = []
        for issue in issues:
            score, offset = issue["scores"].get(position, (0.0, 0))
            if score >= ISSUE_THRESHOLD:
                issue["candidates"] += 1
                found.append({"issue_id": issue["id"], "label": issue["label"], "match": round(score, 2), "offset": offset})
        found.sort(key=lambda item: -item["match"])
        candidate["rank"] = rank + 1
        candidate["retrieval"]["issues"] = found
        if found:
            candidate["retrieval"]["reasons"].insert(
                0, "Appears to address: " + "; ".join(item["label"] for item in found[:4])
                + (f" and {len(found) - 4} more" if len(found) > 4 else ""))
            if not candidate["focus_offset"]:
                candidate["focus_offset"] = found[0]["offset"]
        pool[rank] = candidate


def build_candidate_pool(
    database_path: Path,
    taxonomy_path: Path,
    cues_path: Path,
    category_id: str,
    clause_text: str,
    intake=None,
    query: str = "",
    limit: int = DEFAULT_POOL,
    per_cluster: int = 2,
    manifest_path: Path = None,
    exclude_span_ids=(),
    synonyms_path: Path = None,
    wordings=None,
):
    """Rank the category's stored spans against a clause and confirmed position.

    `wordings` optionally supplies the issues and alternative ways of phrasing them;
    otherwise the position is split automatically.
    """
    intake = intake or {}
    limit = max(1, min(int(limit), MAX_POOL))
    _, categories = load_taxonomy(taxonomy_path)
    if category_id not in categories:
        raise ValueError(f"Unknown category {category_id!r}")
    _, cues = load_cues(cues_path, categories)
    label = categories[category_id]["label"]
    index = _load_category(database_path, category_id, label, cues[category_id])
    documents = load_document_metadata(manifest_path) if manifest_path else {}
    policy = intake.get("precedent_policy", "")
    excluded_ids = set(exclude_span_ids)

    clause_weights, position_weights = _query_weights(clause_text, intake, query)
    count = len(index.rows)
    inverse = {
        token: math.log(1 + (count - index.document_frequency[token] + 0.5) / (index.document_frequency[token] + 0.5))
        for token in set(clause_weights) | set(position_weights) if index.document_frequency.get(token)
    }
    intake_type = _descriptor_stems(intake.get("agreement_type", ""), _GENERIC_TYPE_WORDS)
    intake_law = _descriptor_stems(intake.get("governing_law", ""), _GENERIC_LAW_WORDS)
    input_is_standard_terms = bool(intake_type & {stem("online"), stem("clickwrap"), stem("consumer")})

    scored = []
    excluded = Counter()
    eligible_documents, eligible_clusters = set(), set()
    eligible_by_status = Counter()
    for position, row in enumerate(index.rows):
        extra = documents.get(row["document_id"], {})
        reason = _eligibility(row, extra, policy)
        if reason:
            excluded[reason] += 1
            continue
        eligible_documents.add(row["document_id"])
        eligible_clusters.add(row["provenance_cluster_id"] or row["document_id"])
        if len(row["text"]) < MIN_SUBSTANTIVE_CHARS or row["span_id"] in excluded_ids:
            continue
        eligible_by_status[row["execution_status"]] += 1
        counter = index.tokens[position]
        length = index.lengths[position] or 1
        clause_score, clause_matched = _bm25(counter, length, index.average_length, clause_weights, inverse)
        position_score, position_matched = _bm25(counter, length, index.average_length, position_weights, inverse)
        matched = [token for _, token in sorted(position_matched, reverse=True)]
        matched += [token for _, token in sorted(clause_matched, reverse=True) if token not in matched]
        scored.append((row, extra, clause_score, position_score, matched, len(position_matched), position))

    issues = build_issues(
        intake, query, load_synonyms(synonyms_path) if synonyms_path else (), tokenize, wordings,
    )
    _score_issues(issues, index, {item[6] for item in scored})

    best_clause = max((item[2] for item in scored), default=0.0)
    best_position = max((item[3] for item in scored), default=0.0)
    ranked = []
    for row, extra, clause_score, position_score, matched, position_hits, position in scored:
        clause_component = clause_score / best_clause if best_clause else 0.0
        position_component = position_score / best_position if best_position else 0.0
        if issues:  # recognised concepts, so that the result depends less on the exact words used
            position_component = 0.5 * position_component + 0.5 * _breadth(issues, position)
        if best_position and best_clause:
            text_component = 0.4 * clause_component + 0.6 * position_component
        else:
            text_component = position_component or clause_component
        heading = index.headings[position]
        cue_hits = index.cue_lists[position]
        type_stems = _descriptor_stems(
            " ".join([row["agreement_type"], extra.get("agreement_subtype", ""), row["title"]]), _GENERIC_TYPE_WORDS
        )
        type_overlap = (len(intake_type & type_stems) / len(intake_type)) if intake_type else 0.0
        law_stems = _descriptor_stems(row["governing_law"], _GENERIC_LAW_WORDS)
        law_match = bool(intake_law) and intake_law <= law_stems
        status = row["execution_status"]
        execution = 1.0 if status in EXECUTED_STATUSES else 0.0

        structure = (
            0.20 * heading + 0.05 * min(len(cue_hits), 3) / 3
            + 0.10 * type_overlap + 0.04 * (1.0 if law_match else 0.0) + 0.06 * execution
        )
        score = 0.55 * text_component + structure
        # The same without the position's own words: used to settle ties within an issue.
        comparability = 0.55 * clause_component + structure
        reasons = []
        focus_offset = 0
        if row["retrieval_basis"] == "under_category_heading":
            reasons.append(f"Sits under the heading “{row.get('parent_heading', label)}”")
        elif heading >= 1.0:
            line, focus_offset = index.heading_line(row)
            reasons.append(f"Heading matches the category: “{line}”" if line
                           else "Opens with language typical of this category")
        if position_hits:
            reasons.append(f"Contains {position_hits} of the terms in your stated position")
        if len(matched) > position_hits:
            reasons.append(f"Shares {len(matched) - position_hits} key terms with your clause")
        if type_overlap >= 0.5:
            reasons.append("Agreement type overlaps with yours")
        if law_match:
            reasons.append(f"Governing law matches: {row['governing_law']}")
        cautions = []
        if status == STANDARD_TERMS_STATUS:
            cautions.append("Standard online terms, not evidence of a negotiated deal")
            if not input_is_standard_terms:
                score *= 0.8
                comparability *= 0.8
        elif status == TEMPLATE_STATUS:
            cautions.append("May be a template or model form")
            score *= 0.85
            comparability *= 0.85
        elif status == "appears_executed_unverified":
            cautions.append("Appears executed; not verified against the signature page")
        elif status != "executed":
            cautions.append("Execution status unknown")
        if extra.get("amendment_or_version") == "possible_standalone_amendment":
            cautions.append("May be a standalone amendment; read with the underlying agreement")
            score *= 0.85
            comparability *= 0.85
        if extra.get("completeness_status") == "partially_redacted":
            cautions.append("Source filing is partially redacted")
        ranked.append((score, row["document_id"], row["start_offset"], {

            **{key: row[key] for key in (
                "span_id", "document_id", "start_offset", "end_offset", "section_ref", "review_status",
                "text", "title", "agreement_type", "source_kind", "execution_status", "governing_law",
                "source_url", "source_file_hash", "canonical_text_hash", "pipeline_version",
                "provenance_cluster_id",
            )},
            "category_id": category_id,
            "display_title": display_title(row, extra),
            "source_company": extra.get("source_company", ""),
            "agreement_subtype": extra.get("agreement_subtype", ""),
            "effective_date": extra.get("effective_date", ""),
            "filing_date": extra.get("sec_filing_date", ""),
            "filing_exhibit": extra.get("sec_exhibit", ""),
            "completeness_status": extra.get("completeness_status", ""),
            "practice_area": extra.get("practice_area", ""),
            "retrieval_basis": row["retrieval_basis"],
            "focus_offset": focus_offset,
            "retrieval": {
                "score": round(score, 4),
                "text_match": round(text_component, 4),
                "clause_similarity": round(clause_component, 4),
                "position_support": round(position_component, 4),
                "heading_match": heading,
                "category_cues": cue_hits,
                "agreement_type_overlap": round(type_overlap, 2),
                "governing_law_match": law_match,
                "matched_stems": matched[:24],
                "reasons": reasons,
                "cautions": cautions,
            },
        }, position, comparability))

    by_position = {item[4]: item for item in ranked}
    _rank_issues(issues, by_position)
    ranked.sort(key=lambda item: (-item[0], item[1], item[2]))
    standard_terms_quota = limit if input_is_standard_terms else max(2, limit // 4)
    pool, skipped = _share_places(ranked, by_position, issues, limit, per_cluster, standard_terms_quota)
    near_duplicates_skipped = skipped["near_duplicate"]
    standard_terms_skipped = skipped["standard_terms"]
    _describe_issues(pool, issues, by_position)

    warnings = []
    if not pool:
        warnings.append("No eligible source span was found for this category under the confirmed precedent policy.")
    elif len(eligible_clusters) < 5:
        warnings.append(
            f"Thin evidence: only {len(eligible_clusters)} independent source "
            f"cluster{'s' if len(eligible_clusters) != 1 else ''} support this category under the confirmed policy."
        )
    if pool and not (best_clause or best_position):
        warnings.append("No clause or position term matched; candidates are ordered by structure and metadata only.")
    unmatched = [issue["label"] for issue in issues if pool and not issue["candidates"]]
    if unmatched:
        warnings.append(
            "No candidate clearly addresses: " + "; ".join(unmatched)
            + ". Try other words for it under extra search terms."
        )
    if standard_terms_skipped:
        warnings.append(
            f"Standard online terms were limited to {standard_terms_quota} of {limit} places because the input "
            "is not itself standard online terms; they are not evidence of a negotiated deal."
        )
    return {
        "schema_version": "1.0.0",
        "retrieval_version": RETRIEVAL_VERSION,
        "category_id": category_id,
        "category_label": label,
        "query": query,
        "precedent_policy": policy,
        "issues": [
            {"id": issue["id"], "label": issue["label"], "wordings": issue["wordings"],
             "candidates": issue["candidates"], "passages_matching": issue["passages_matching"]}
            for issue in issues
        ],
        "highlight_stems": sorted(position_weights) + sorted(set(clause_weights) - set(position_weights))[:60],
        "stats": {
            "category_candidate_spans": len(index.rows),
            "eligible_spans": sum(eligible_by_status.values()),
            "eligible_documents": len(eligible_documents),
            "eligible_provenance_clusters": len(eligible_clusters),
            "eligible_spans_by_execution_status": dict(sorted(eligible_by_status.items())),
            "excluded": dict(sorted(excluded.items())),
            "near_duplicate_spans_skipped": near_duplicates_skipped,
        },
        "warnings": warnings,
        "candidates": pool,
        "notice": "Ranking is deterministic search output, not a legal relevance or comparability determination.",
    }
