"""End-to-end ClauseMap run: confirmed matter -> retrieval -> model -> verified export.

Each stage is a plain function so the command line and the local web workbench share
one implementation. The only non-deterministic stage is the model call; everything
it returns passes through `model.resolve_draft` and the existing finalizer before a
quotation is shown.
"""

import datetime
import difflib
import json
import re
from pathlib import Path

from . import __version__
from .canonical import _looks_like_heading, chunk_canonical_text
from .index import candidate_categories, load_cues, load_taxonomy
from .input import prepare_input
from .model import (
    ModelError, build_prompt, manual_prompt, parse_reply, resolve_draft, run_model, suggest_wordings,
)
from .recommendation import RecommendationError, finalize_recommendation
from .retrieval import DEFAULT_POOL, RETRIEVAL_VERSION, build_candidate_pool


INTAKE_FIELDS = (
    "agreement_type", "represented_party", "commercial_role", "governing_law",
    "preferred_outcome", "acceptable_fallback", "precedent_policy",
)
PRECEDENT_POLICIES = ("executed_only", "executed_and_standard_terms")
# A pasted input this short is taken to be the clause itself when nothing narrower
# is selected.
WHOLE_INPUT_LIMIT = 6_000
MIN_CLAUSE_CHARS = 40
# A numbered section longer than this is offered passage by passage instead of whole.
SECTION_LIMIT = 12_000
RUN_FILES = (
    "recommendation.md", "recommendation.json", "sources.json", "review_log.json", "redline.diff",
    "prepared-matter.json", "candidates.json", "model-analysis.json", "model-reply.txt", "run.json",
)


class PipelineError(ValueError):
    """A stage could not proceed; the message is safe to show to the user."""


def project_paths(root):
    root = Path(root)
    return {
        "root": root,
        "manifest": root / "corpus/manifest.csv",
        "taxonomy": root / "taxonomy/clause-categories.v1.json",
        "cues": root / "taxonomy/search-cues.v1.json",
        "synonyms": root / "taxonomy/legal-synonyms.v1.json",
        "database": root / "corpus/clausemap.sqlite",
        "coverage": root / "corpus/coverage.json",
        "schemas": root / "schemas",
        "runs": root / "runs",
    }


_NUMBERED_LINE = re.compile(
    r"^(?:#{1,6}\s*)?(?:(?:article|section|clause)\s+)?(\d{1,3})(?:\.\d{1,3})*[.)]?(?=\s|[|:\-]|$)", re.IGNORECASE,
)
_ROMAN_LINE = re.compile(r"^(?:#{1,6}\s*)?(?:article|section|clause)\s+([ivxlc]{1,7})\b", re.IGNORECASE)


def _top_level_number(line):
    """`8` for "8.", "8.2 Cap", "Section 8 - Liability"; "" for an unnumbered line."""
    match = _NUMBERED_LINE.match(line) or _ROMAN_LINE.match(line)
    return match.group(1).upper() if match else ""


def chunk_input(extracted, paths):
    """Every heading-aware chunk of the user's input, flagged with candidate categories.

    `section_index` groups a numbered heading with its sub-clauses (8, 8.1, 8.2) and
    with any overflow pieces, so a clause can be selected as the section it is.
    """
    _, categories = load_taxonomy(paths["taxonomy"])
    _, cues = load_cues(paths["cues"], categories)
    chunks = []
    section_index, open_number = -1, None
    for position, span in enumerate(chunk_canonical_text(extracted["canonical_text"])):
        first_paragraph = span.text.split("\n\n", 1)[0].strip()
        number = _top_level_number(first_paragraph.splitlines()[0].strip()) if first_paragraph else ""
        if number:
            if number != open_number or section_index < 0:
                section_index, open_number = section_index + 1, number
        elif section_index < 0 or _looks_like_heading(first_paragraph):
            section_index, open_number = section_index + 1, None
        chunks.append({
            "input_span_id": f"input-span-{position:04d}",
            "start_offset": span.start,
            "end_offset": span.end,
            "section_ref": span.section_ref,
            "section_index": section_index,
            "text": span.text,
            "categories": candidate_categories(span.text, cues),
        })
    return chunks


def input_sections(chunks, text):
    """The units a user chooses between: whole sections, or the passages of an oversized one."""
    grouped = {}
    for chunk in chunks:
        grouped.setdefault(chunk["section_index"], []).append(chunk)
    sections = []
    for members in grouped.values():
        whole = members[-1]["end_offset"] - members[0]["start_offset"] <= SECTION_LIMIT
        for unit in ([members] if whole else [[member] for member in members]):
            start, end = unit[0]["start_offset"], unit[-1]["end_offset"]
            sections.append({
                "input_span_id": unit[0]["input_span_id"],
                "start_offset": start,
                "end_offset": end,
                "section_ref": unit[0]["section_ref"],
                "characters": end - start,
                "passages": len(unit),
                "categories": sorted({category for member in unit for category in member["categories"]}),
                "preview": " ".join(text[start:end].split())[:320],
            })
    return sections


def prepare_matter(extracted, category_id, intake, paths, selection=None):
    """Build the prepared matter with exactly one confirmed current clause.

    `selection` is `None` (use the one section that looks like the category, or a
    short input as a whole), the `input_span_id` of a passage (its whole section is
    used), or `{"start": int, "end": int}` offsets into the canonical input text.
    """
    intake = {field: (intake.get(field) or "").strip() for field in INTAKE_FIELDS}
    if intake["precedent_policy"] and intake["precedent_policy"] not in PRECEDENT_POLICIES:
        raise PipelineError(f"Unknown precedent policy {intake['precedent_policy']!r}")
    prepared = prepare_input(extracted, category_id, paths["taxonomy"], paths["cues"], **intake)
    text = extracted["canonical_text"]
    chunks = chunk_input(extracted, paths)
    sections = input_sections(chunks, text)

    if selection is None:
        matched = [section for section in sections if category_id in section["categories"]]
        if len(matched) == 1 and matched[0]["characters"] >= MIN_CLAUSE_CHARS:
            selection = {"start": matched[0]["start_offset"], "end": matched[0]["end_offset"]}
        elif len(text.strip()) <= WHOLE_INPUT_LIMIT:
            selection = {"start": 0, "end": len(text)}
        elif not matched:
            raise PipelineError(
                "No passage in the input was recognised as this kind of clause. Select the clause text to analyse."
            )
        else:
            listing = "; ".join(
                f"{section['input_span_id']} ({section['section_ref'][:50]}, {section['characters']:,} characters)"
                for section in matched[:8]
            )
            raise PipelineError(f"Several sections could be the clause. Choose one: {listing}")
    if isinstance(selection, str):
        chunk = next((item for item in chunks if item["input_span_id"] == selection), None)
        if not chunk:
            raise PipelineError(f"Unknown input passage {selection!r}")
        section = next(
            item for item in sections if item["start_offset"] <= chunk["start_offset"] < item["end_offset"]
        )
        selection = {"start": section["start_offset"], "end": section["end_offset"]}

    try:
        start, end = int(selection["start"]), int(selection["end"])
    except (KeyError, TypeError, ValueError) as exc:
        raise PipelineError("The clause selection must give start and end offsets.") from exc
    start, end = max(0, start), min(len(text), end)
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    if end - start < MIN_CLAUSE_CHARS:
        raise PipelineError("The selected clause text is too short to analyse.")
    clause_text = text[start:end]
    exact = next((chunk for chunk in chunks if chunk["start_offset"] == start and chunk["end_offset"] == end), None)
    first = next((chunk for chunk in chunks if chunk["start_offset"] <= start < chunk["end_offset"]), None)
    _, categories = load_taxonomy(paths["taxonomy"])
    _, cues = load_cues(paths["cues"], categories)
    recognised = category_id in candidate_categories(clause_text, cues)
    prepared["selected_clause_candidates"] = [{
        "input_span_id": exact["input_span_id"] if exact else "input-span-selection",
        "start_offset": start,
        "end_offset": end,
        "section_ref": (first or {}).get("section_ref") or f"offset:{start}",
        "text": clause_text,
        "classification_status": "machine_candidate_unvalidated" if recognised else "user_selected_unvalidated",
    }]
    flags = [flag for flag in prepared["review_flags"] if not flag.startswith("No deterministic candidate")]
    if not recognised:
        flags.append(
            "The selected clause text contains none of the search cues for this category; "
            "confirm that the category is right."
        )
    prepared["review_flags"] = flags
    return prepared


def current_clause(prepared):
    candidates = prepared.get("selected_clause_candidates") or []
    if len(candidates) != 1:
        raise PipelineError("The current clause has not been confirmed.")
    return candidates[0]


def retrieve(prepared, paths, query="", limit=DEFAULT_POOL, exclude_span_ids=(), wordings=None):
    clause = current_clause(prepared)
    return build_candidate_pool(
        paths["database"], paths["taxonomy"], paths["cues"], prepared["intake"]["category_id"],
        clause["text"], prepared["intake"], query=query, limit=limit,
        manifest_path=paths["manifest"], exclude_span_ids=exclude_span_ids,
        synonyms_path=paths.get("synonyms"), wordings=wordings,
    )


def retrieve_with_suggestions(prepared, paths, query="", limit=DEFAULT_POOL, backend="auto", model=None):
    """Retrieval after asking a model for other ways of phrasing each issue.

    Falls back to the local search, with a warning, if the model cannot help.
    """
    _, categories = load_taxonomy(paths["taxonomy"])
    intake = prepared["intake"]
    if not (intake["preferred_outcome"] or intake["acceptable_fallback"]):
        return retrieve(prepared, paths, query=query, limit=limit)
    try:
        wordings, meta = suggest_wordings(intake, categories[intake["category_id"]], backend=backend, model=model)
    except ModelError as exc:
        pool = retrieve(prepared, paths, query=query, limit=limit)
        pool["warnings"].append(f"The model could not suggest other wordings, so the built-in synonyms were used: {exc}")
        return pool
    pool = retrieve(prepared, paths, query=query, limit=limit, wordings=wordings)
    if not pool["issues"]:  # nothing searchable came back
        return retrieve(prepared, paths, query=query, limit=limit)
    pool["wordings_model"] = meta
    return pool


def model_request(prepared, pool, paths):
    """The prompt for the analysis step. Refuses while intake is unconfirmed."""
    if prepared["confirmation_required"]:
        raise PipelineError(
            "Confirm these instructions before analysis: "
            + ", ".join(field.replace("_", " ") for field in prepared["confirmation_required"])
        )
    _, categories = load_taxonomy(paths["taxonomy"])
    system, user = build_prompt(prepared, current_clause(prepared), pool, categories[prepared["intake"]["category_id"]])
    return {"system": system, "user": user, "prompt": manual_prompt(system, user)}


def word_diff(original, revised):
    """Word-level comparison as `[{"op": equal|delete|insert, "text": ...}]`."""
    before = re.findall(r"\s+|\S+", original)
    after = re.findall(r"\s+|\S+", revised)
    operations = []
    matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
    for tag, a_start, a_end, b_start, b_end in matcher.get_opcodes():
        if tag == "equal":
            operations.append({"op": "equal", "text": "".join(before[a_start:a_end])})
            continue
        if tag in ("delete", "replace"):
            operations.append({"op": "delete", "text": "".join(before[a_start:a_end])})
        if tag in ("insert", "replace"):
            operations.append({"op": "insert", "text": "".join(after[b_start:b_end])})
    return operations


def _validate(instance, schema_path):
    try:
        import jsonschema
    except ImportError:
        return
    try:
        jsonschema.validate(instance, json.loads(Path(schema_path).read_text(encoding="utf-8")))
    except jsonschema.ValidationError as exc:
        raise PipelineError(f"The analysis does not match the model-analysis schema: {exc.message}") from exc


def _write_json(path, payload):
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def complete(prepared, pool, reply, paths, output_dir, model_meta=None):
    """Verify a model reply against stored evidence and export the run."""
    output_dir = Path(output_dir)
    clause = current_clause(prepared)
    draft = parse_reply(reply)
    analysis, notes = resolve_draft(draft, prepared, clause["input_span_id"], pool)
    _validate(analysis, paths["schemas"] / "model-analysis.schema.json")
    output_dir.mkdir(parents=True, exist_ok=True)
    stale = output_dir / "redline.diff"
    if stale.exists():
        stale.unlink()
    try:
        result = finalize_recommendation(prepared, analysis, paths["database"], output_dir)
    except RecommendationError as exc:
        raise PipelineError(f"The finalizer rejected the analysis: {exc}") from exc

    by_id = {candidate["span_id"]: candidate for candidate in pool["candidates"]}
    for precedent in result["precedents"]:
        candidate = by_id.get(precedent["span_id"], {})
        precedent["display_title"] = candidate.get("display_title", precedent["title"])
        precedent["span_text"] = candidate.get("text", "")
        precedent["retrieval_rank"] = candidate.get("rank")
    _write_json(output_dir / "prepared-matter.json", prepared)
    _write_json(output_dir / "candidates.json", pool)
    _write_json(output_dir / "model-analysis.json", analysis)
    if isinstance(reply, str):
        (output_dir / "model-reply.txt").write_text(reply, encoding="utf-8")
    run_record = {
        "schema_version": "1.0.0",
        "clausemap_version": __version__,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "category_id": prepared["intake"]["category_id"],
        "retrieval": {
            "version": RETRIEVAL_VERSION, "query": pool.get("query", ""), "stats": pool["stats"],
            "warnings": pool["warnings"], "issues": pool.get("issues", []),
            "wordings_model": pool.get("wordings_model"),
            "candidates": [
                {"span_id": candidate["span_id"], "rank": candidate["rank"], "score": candidate["retrieval"]["score"],
                 "document_id": candidate["document_id"], "title": candidate["display_title"]}
                for candidate in pool["candidates"]
            ],
        },
        "model": model_meta or {"backend": "pasted-reply", "model": "not recorded"},
        "quote_verification": notes,
    }
    _write_json(output_dir / "run.json", run_record)
    adaptation = result.get("adaptation")
    return {
        "recommendation": result,
        "analysis": analysis,
        "notes": notes,
        "model": run_record["model"],
        "redline": word_diff(clause["text"], adaptation["proposed_revision"]) if adaptation else [],
        "output_dir": str(output_dir),
        "files": sorted(name for name in RUN_FILES if (output_dir / name).is_file()),
    }


def run_matter(prepared, paths, output_dir, backend="auto", model=None, query="", limit=DEFAULT_POOL, pool=None):
    """Retrieval, one model call (retried once if the reply is unusable), and export."""
    pool = pool or retrieve(prepared, paths, query=query, limit=limit)
    request = model_request(prepared, pool, paths)
    last_error = None
    for attempt in (1, 2):
        reply, meta = run_model(request["system"], request["user"], backend=backend, model=model)
        try:
            return complete(prepared, pool, reply, paths, output_dir, model_meta=meta)
        except ModelError as exc:
            last_error = exc
            _keep_rejected_reply(output_dir, attempt, reply, exc)
    raise last_error


def _keep_rejected_reply(output_dir, attempt, reply, reason):
    """Save a model reply the checks refused, with the reason, so it can be examined.

    Without this a rejected first attempt leaves no trace once the retry succeeds.
    The file stays in the run folder with the rest of the matter's local files.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / f"rejected-reply-{attempt}.txt").write_text(
        f"Rejected by ClauseMap: {reason}\n\n{reply}", encoding="utf-8",
    )
