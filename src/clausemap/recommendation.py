"""Validate model analysis, inject exact evidence, and export a ClauseMap run."""

import difflib
import json
import re
from pathlib import Path

from .canonical import _looks_like_heading
from .index import get_span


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


def _render_markdown(result):
    lines = [
        "# ClauseMap recommendation", "",
        "> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.", "",
        "## Matter", "",
        f"- **Category:** {result['category_id']}",
        f"- **Represented party:** {result['confirmed_position']['represented_party']}",
        f"- **Commercial role:** {result['confirmed_position']['commercial_role']}",
        f"- **Governing law:** {result['confirmed_position']['governing_law']}", "",
        "## Current provision", "",
        result["current_provision"]["summary"], "",
        f"**Input section:** {result['current_provision']['section_ref']}", "",
        "```text", result["current_provision"]["exact_text"], "```", "",
        "## Confirmed position", "",
        f"- **Preferred outcome:** {result['confirmed_position']['preferred_outcome']}",
        f"- **Acceptable fallback:** {result['confirmed_position']['acceptable_fallback']}", "",
    ]
    if result["abstention_reason"]:
        lines.extend(["## Retrieval result", "", f"**Abstention:** {result['abstention_reason']}", ""])
    else:
        lines.extend(["## Top precedents", ""])
        for index, precedent in enumerate(result["precedents"], 1):
            lines.extend([
                f"### {index}. {precedent['title']}", "",
                f"- **Section:** {precedent.get('quote_section_ref') or 'not identified in the stored passage'}",
                f"- **Agreement type:** {precedent['agreement_type']}",
                f"- **Execution status:** {precedent['execution_status']}",
                f"- **Governing law:** {precedent['governing_law']}",
                f"- **Public source:** [canonical page]({precedent['source_url']})",
                f"- **Span ID:** `{precedent['span_id']}`", "",
                "**Exact source quotation**", "", "```text", precedent["exact_quote"], "```", "",
                f"**Why comparable:** {precedent['comparability_explanation']}", "",
                f"**Material differences:** {precedent['material_differences']}", "",
                f"**Confidence and caveats:** {precedent['confidence']} — {'; '.join(precedent['caveats']) or 'None stated'}", "",
            ])
            if precedent["orientation_components"]:
                lines.extend(["**Issue-level orientation**", ""])
                for component in precedent["orientation_components"]:
                    lines.append(
                        f"- {component['issue']}: `{component['orientation']}` — "
                        f"{component['textual_basis']} Alignment: {component['alignment_with_confirmed_position']}"
                    )
                lines.append("")
    lines.extend(["## Drafting alternatives", ""])
    for label, value in result["drafting_alternatives"].items():
        lines.extend([f"### {label.replace('_', ' ').title()}", "", value["text"], ""])
    if result["adaptation"]:
        adaptation = result["adaptation"]
        lines.extend([
            "## Proposed revision", "", adaptation["proposed_revision"], "",
            "## Drafting rationale", "", adaptation["drafting_rationale"], "",
            "## Negotiation notes", "", adaptation["negotiation_notes"], "",
            "A mechanical comparison is provided in `redline.diff`.", "",
        ])
    lines.extend(["## Human-review flags", ""])
    lines.extend([f"- {flag}" for flag in result["human_review_flags"]] or ["- None stated."])
    lines.extend(["", "## Limitations", "", result["limitations"], ""])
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
        exact_quote = _exact_quote(span, item.get("quote_start"), item.get("quote_end"))
        caveats = list(item.get("caveats", []))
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
            "span_id", "document_id", "title", "section_ref", "quote_section_ref", "source_url",
            "source_file_hash_sha256", "canonical_text_hash_sha256",
            "extraction_pipeline_version", "source_start_offset", "source_end_offset", "exact_quote"
        )})
        seen_span_ids.add(span_id)

    alternatives = _require(analysis, "drafting_alternatives", dict)
    for name in ("preferred_position", "moderate_fallback", "minimal_amendment"):
        option = _require(alternatives, name, dict)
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
    return result
