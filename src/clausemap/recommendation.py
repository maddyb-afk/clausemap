"""Validate model analysis, inject exact evidence, and export a ClauseMap run."""

import difflib
import json
import re
from pathlib import Path

from .canonical import _looks_like_heading
from .index import get_span
from .quotes import MIN_QUOTE_CHARS, _snap_to_words, widen_to_sentences
from .redline import word_diff


ORIENTATION_VALUES = {
    "favours_represented_party", "favours_counterparty", "mutual", "mixed", "unclear"
}


# Execution statuses that satisfy an "executed_only" precedent policy.
EXECUTED_STATUSES = {"executed", "appears_executed_unverified"}


class RecommendationError(ValueError):
    pass


def _require(mapping, key, expected_type=None):
    if key not in mapping:
        raise RecommendationError(f"Missing required field: {key}")
    value = mapping[key]
    if expected_type and not isinstance(value, expected_type):
        raise RecommendationError(f"Field {key} must be {expected_type.__name__}")
    return value


def _input_span(prepared, span_id):
    for span in prepared["selected_clause_candidates"]:
        if span["input_span_id"] == span_id:
            return span
    raise RecommendationError(f"Unknown confidential input span: {span_id}")


def _is_offset(value):
    # bool is a subclass of int; True/False must not pass as offsets.
    return isinstance(value, int) and not isinstance(value, bool)


def _exact_quote(span, start, end):
    if not _is_offset(start) or not _is_offset(end) or start < 0 or end <= start or end > len(span["text"]):
        raise RecommendationError(f"Invalid quote offsets for {span['span_id']}")
    quote = span["text"][start:end]
    if not quote.strip():
        raise RecommendationError(f"Quote offsets for {span['span_id']} select only whitespace")
    return quote


_NAMED_HEADING = re.compile(r"^(?:#{1,6}\s*)?(?:section|article|clause)\s+(?:\d{1,3}|[ivxlc]{1,7})\b", re.IGNORECASE)


def quote_section_ref(span, quote_start):
    """The heading nearest above the quoted words, so a citation names the right section.

    A stored span can run across several headings; its own `section_ref` is only the
    first of them. Returns "" when no heading in the span precedes the quotation and
    the span itself has no usable label.
    """
    text = span["text"]
    found = ""
    for match in re.finditer(r"[^\n](?:[^\n]|\n(?!\n))*", text):
        if match.start() > quote_start:
            break
        paragraph = match.group(0)
        one_line = " ".join(paragraph.split())
        if len(one_line) <= 160 and (_looks_like_heading(paragraph) or _NAMED_HEADING.match(one_line)):
            found = one_line.lstrip("# ").strip()
    if found:
        return found
    return "" if span["section_ref"].startswith("offset:") else span["section_ref"]


def report_title(span):
    """The agreement's title with the filing company in front: "Acme Corp — Supply Agreement".

    Hundreds of agreements share a bare title such as "Supply Agreement", so the
    title alone does not say which one a precedent comes from.
    """
    title = (span.get("title") or "").strip()
    # Titles are read from the filing by machine and can pick up a page number in front
    # or a footnote mark.
    title = re.sub(r"^\d{1,2}\s+(?=[A-Z][\w\s,&-]*\bAgreement\b)", "", title, flags=re.IGNORECASE)
    title = re.sub(r"\s+[∗*†]+(?=\s|$)", "", title)
    if title.isupper():
        title = title.title()
    company = (span.get("company") or "").strip()
    if not company or company.casefold() in {"unknown", "none_identified", "n/a", "none"}:
        return title
    # "… By and Between <the filing company>" with nobody else named repeats the prefix.
    match = re.match(r"(.*\bagreement)\s+(?:by and )?between\s+(.+)$", title, re.IGNORECASE)
    if match and company.casefold().startswith(match.group(2).casefold().rstrip(" .,")):
        title = match.group(1)
    return f"{company} — {title}"


def _validate_orientation(components):
    for component in components:
        label = _require(component, "orientation", str)
        if label not in ORIENTATION_VALUES:
            raise RecommendationError(f"Unknown orientation label: {label}")
        _require(component, "issue", str)
        _require(component, "textual_basis", str)
        _require(component, "alignment_with_confirmed_position", str)


def _mechanical_diff(original, revised):
    original = original if original.endswith("\n") else original + "\n"
    revised = revised if revised.endswith("\n") else revised + "\n"
    return "".join(difflib.unified_diff(
        original.splitlines(keepends=True), revised.splitlines(keepends=True),
        fromfile="current-clause", tofile="proposed-clause",
    ))


_MARKDOWN_SPECIAL = re.compile(r"([\\`*_\[\]<>#|~!])")


def _md(value):
    """Text from a model, a document or the user, made inert for Markdown.

    It becomes one paragraph with every character that Markdown or HTML acts on
    escaped, so it cannot add headings, code blocks, links, images or a fabricated
    "Exact source quotation" to the report.
    """
    text = re.sub(r"\s+", " ", "" if value is None else str(value)).strip()
    text = _MARKDOWN_SPECIAL.sub(r"\\\1", text)
    text = re.sub(r"^([-+=])", r"\\\1", text)
    return re.sub(r"^(\d+)([.)])", r"\1\\\2", text)


def _fenced(text, language="text"):
    """A code block whose fence is longer than any run of backticks inside it."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return [f"{fence}{language}", text, fence]


def _redline_markdown(original, revised):
    """The redline as Markdown paragraphs: ~~deleted~~ and <ins>added</ins>, text inert."""
    paragraphs = [[]]
    for operation in word_diff(original, revised):
        for index, part in enumerate(re.split(r"\n\s*\n", operation["text"])):
            if index:
                paragraphs.append([])
            if not part.strip():
                paragraphs[-1].append(" " if part else "")
                continue
            before = " " if part[0].isspace() else ""
            after = " " if part[-1].isspace() else ""
            text = _MARKDOWN_SPECIAL.sub(r"\\\1", re.sub(r"\s+", " ", part).strip())
            if operation["op"] == "delete":
                text = f"<del>{text}</del>"
            elif operation["op"] == "insert":
                text = f"<ins>{text}</ins>"
            paragraphs[-1].append(before + text + after)
    lines = []
    for paragraph in paragraphs:
        text = re.sub(r" {2,}", " ", "".join(paragraph)).strip()
        if text:
            lines.extend([re.sub(r"^(\d+)([.)])(?=\s)", r"\1\\\2", text), ""])
    return lines


def _render_markdown(result):
    position = result["confirmed_position"]
    current = result["current_provision"]
    lines = [
        "# ClauseMap recommendation", "",
        "> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.", "",
        "## Matter", "",
        f"- **Category:** {_md(result['category_id'])}",
        f"- **Represented party:** {_md(position['represented_party'])}",
        f"- **Commercial role:** {_md(position['commercial_role'])}",
        f"- **Governing law:** {_md(position['governing_law'])}", "",
        "## Current provision", "",
        _md(current["summary"]), "",
        f"**Input section:** {_md(current['section_ref'])}", "",
        *_fenced(current["exact_text"]), "",
        "## Confirmed position", "",
        f"- **Preferred outcome:** {_md(position['preferred_outcome'])}",
        f"- **Acceptable fallback:** {_md(position['acceptable_fallback'])}", "",
    ]
    if result["abstention_reason"]:
        lines.extend(["## Retrieval result", "", f"**Abstention:** {_md(result['abstention_reason'])}", ""])
    else:
        lines.extend(["## Top precedents", ""])
        for index, precedent in enumerate(result["precedents"], 1):
            caveats = "; ".join(_md(caveat) for caveat in precedent["caveats"]) or "None stated"
            lines.extend([
                f"### {index}. {_md(precedent.get('display_title') or precedent['title'])}", "",
                f"- **Section:** {_md(precedent.get('quote_section_ref') or 'not identified in the stored passage')}",
                f"- **Agreement type:** {_md(precedent['agreement_type'])}",
                f"- **Execution status:** {_md(precedent['execution_status'])}",
                f"- **Governing law:** {_md(precedent['governing_law'])}",
                f"- **Public source:** [canonical page]({precedent['source_url']})",
                f"- **Span ID:** `{precedent['span_id']}`", "",
                "**Exact source quotation**", "", *_fenced(precedent["exact_quote"]), "",
                f"**Why comparable:** {_md(precedent['comparability_explanation'])}", "",
                f"**Material differences:** {_md(precedent['material_differences'])}", "",
                f"**Confidence and caveats:** {_md(precedent['confidence'])} — {caveats}", "",
            ])
            if precedent["orientation_components"]:
                lines.extend(["**Issue-level orientation**", ""])
                for component in precedent["orientation_components"]:
                    lines.append(
                        f"- {_md(component['issue'])}: `{component['orientation']}` — "
                        f"{_md(component['textual_basis'])} Alignment: {_md(component['alignment_with_confirmed_position'])}"
                    )
                lines.append("")
    lines.extend(["## Drafting alternatives", ""])
    for label, value in result["drafting_alternatives"].items():
        lines.extend([f"### {_md(label.replace('_', ' ').title())}", "", _md(value["text"]), ""])
    if result["adaptation"]:
        adaptation = result["adaptation"]
        lines.extend([
            "## Redline", "",
            "Your clause marked up to the proposed revision: <del>deleted</del>, <ins>added</ins>.", "",
            *_redline_markdown(current["exact_text"], adaptation["proposed_revision"]),
            "## Proposed revision (clean)", "", *_fenced(adaptation["proposed_revision"]), "",
            "## Drafting rationale", "", _md(adaptation["drafting_rationale"]), "",
            "## Negotiation notes", "", _md(adaptation["negotiation_notes"]), "",
            "The same comparison is in `redline.diff` for use with software.", "",
        ])
    lines.extend(["## Human-review flags", ""])
    lines.extend([f"- {_md(flag)}" for flag in result["human_review_flags"]] or ["- None stated."])
    lines.extend(["", "## Limitations (as stated by the model)", "", _md(result["limitations"]), ""])
    return "\n".join(lines)


def finalize_recommendation(prepared, analysis, database_path: Path, output_dir: Path):
    if prepared.get("schema_version") != "1.0.0" or analysis.get("schema_version") != "1.0.0":
        raise RecommendationError("Prepared matter and analysis must use schema version 1.0.0")
    category_id = _require(analysis, "category_id", str)
    if category_id != prepared["intake"]["category_id"]:
        raise RecommendationError("Analysis category does not match the prepared matter")
    if analysis.get("model_output_status") != "provisional_unvalidated":
        raise RecommendationError("Model output must be marked provisional_unvalidated")
    current = _input_span(prepared, _require(analysis["current_provision"], "input_span_id", str))
    intake = prepared["intake"]
    if prepared["confirmation_required"]:
        raise RecommendationError("Matter intake still has unconfirmed fields: " + ", ".join(prepared["confirmation_required"]))

    precedents = _require(analysis, "precedents", list)
    if len(precedents) > 3:
        raise RecommendationError("At most three precedents may be included")
    abstention = analysis.get("abstention_reason", "")
    if not precedents and not abstention:
        raise RecommendationError("An empty precedent list requires an abstention_reason")
    if precedents and abstention:
        raise RecommendationError("Do not combine precedents with an abstention_reason")

    enriched = []
    sources = []
    seen_span_ids = set()
    for item in precedents:
        span_id = _require(item, "span_id", str)
        if span_id in seen_span_ids:
            raise RecommendationError(f"Duplicate precedent span: {span_id}")
        span = get_span(database_path, span_id)
        if not span:
            raise RecommendationError(f"Unknown precedent span: {span_id}")
        if intake.get("precedent_policy") == "executed_only" and span["execution_status"] not in EXECUTED_STATUSES:
            raise RecommendationError(
                f"Precedent {span_id} has execution status {span['execution_status']!r}, "
                "which the confirmed executed_only precedent policy excludes"
            )
        _exact_quote(span, item.get("quote_start"), item.get("quote_end"))
        # The same protections whichever route the offsets came by: never inside a
        # word or number, never a fragment too short to mean anything, and shown as
        # whole sentences.
        snapped_start, snapped_end = _snap_to_words(span["text"], item["quote_start"], item["quote_end"])
        if snapped_end - snapped_start < MIN_QUOTE_CHARS:
            raise RecommendationError(
                f"Quotation for {span_id} is too short to stand as a precedent (under {MIN_QUOTE_CHARS} characters)"
            )
        quote_start, quote_end, whole = widen_to_sentences(span["text"], snapped_start, snapped_end)
        item = {**item, "quote_start": quote_start, "quote_end": quote_end}
        exact_quote = _exact_quote(span, quote_start, quote_end)
        raw_caveats = item.get("caveats", [])
        caveats = [raw_caveats] if isinstance(raw_caveats, str) else list(raw_caveats or [])
        if not whole:
            caveats.append(
                "This quotation begins or ends part-way through a very long sentence; read the whole "
                "passage at the source before relying on it."
            )
        if f"|{category_id}|" not in span.get("category_ids", ""):
            caveats.append(
                f"Source span is not tagged as a {category_id} search candidate; confirm the clause category."
            )
        components = _require(item, "orientation_components", list)
        _validate_orientation(components)
        record = {
            **item,
            "exact_quote": exact_quote,
            "caveats": caveats,
            "document_id": span["document_id"],
            "title": span["title"],
            "display_title": report_title(span),
            "section_ref": span["section_ref"],
            "quote_section_ref": quote_section_ref(span, item["quote_start"]),
            "agreement_type": span["agreement_type"],
            "execution_status": span["execution_status"],
            "governing_law": span["governing_law"],
            "source_url": span["source_url"],
            "source_file_hash_sha256": span["source_file_hash"],
            "canonical_text_hash_sha256": span["canonical_text_hash"],
            "extraction_pipeline_version": span["pipeline_version"],
            "source_start_offset": span["start_offset"] + item["quote_start"],
            "source_end_offset": span["start_offset"] + item["quote_end"],
        }
        enriched.append(record)
        sources.append({key: record[key] for key in (
            "span_id", "document_id", "title", "display_title", "section_ref", "quote_section_ref", "source_url",
            "source_file_hash_sha256", "canonical_text_hash_sha256",
            "extraction_pipeline_version", "source_start_offset", "source_end_offset", "exact_quote"
        )})
        seen_span_ids.add(span_id)

    supplied = _require(analysis, "drafting_alternatives", dict)
    alternatives = {}
    # Only the three named alternatives are carried into the report; any other key
    # in the analysis is ignored, not printed.
    for name in ("preferred_position", "moderate_fallback", "minimal_amendment"):
        option = alternatives[name] = _require(supplied, name, dict)
        _require(option, "text", str)
        for span_id in _require(option, "supporting_span_ids", list):
            if span_id not in seen_span_ids:
                raise RecommendationError(f"Drafting alternative cites a span not included as a precedent: {span_id}")

    adaptation = analysis.get("adaptation")
    if adaptation:
        selected = _require(adaptation, "selected_precedent_span_id", str)
        if selected not in seen_span_ids:
            raise RecommendationError("Adaptation must select one of the included precedent spans")
        _require(adaptation, "proposed_revision", str)
        _require(adaptation, "drafting_rationale", str)
        _require(adaptation, "negotiation_notes", str)

    result = {
        "schema_version": "1.0.0",
        "model_output_status": "provisional_unvalidated",
        "category_id": category_id,
        "current_provision": {
            "input_span_id": current["input_span_id"], "section_ref": current["section_ref"],
            "exact_text": current["text"], "summary": analysis["current_provision"]["summary"],
        },
        "confirmed_position": {
            "represented_party": intake["represented_party"], "commercial_role": intake["commercial_role"],
            "governing_law": intake["governing_law"], "preferred_outcome": intake["preferred_outcome"],
            "acceptable_fallback": intake["acceptable_fallback"], "precedent_policy": intake["precedent_policy"],
        },
        "precedents": enriched,
        "abstention_reason": abstention,
        "drafting_alternatives": alternatives,
        "adaptation": adaptation,
        "human_review_flags": _require(analysis, "human_review_flags", list),
        "limitations": _require(analysis, "limitations", str),
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "recommendation.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (output_dir / "sources.json").write_text(json.dumps({"schema_version": "1.0.0", "sources": sources}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    review_log = {
        "schema_version": "1.0.0",
        "input_sha256": prepared["input"]["input_sha256"],
        "confirmed_intake": intake,
        "assumptions": analysis.get("assumptions", []),
        "unresolved_issues": analysis["human_review_flags"],
        "model_output_status": "provisional_unvalidated",
    }
    (output_dir / "review_log.json").write_text(json.dumps(review_log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (output_dir / "recommendation.md").write_text(_render_markdown(result), encoding="utf-8")
    if adaptation:
        (output_dir / "redline.diff").write_text(
            _mechanical_diff(current["text"], adaptation["proposed_revision"]), encoding="utf-8"
        )
    else:
        (output_dir / "redline.diff").unlink(missing_ok=True)  # never leave an earlier run's revision
    return result
