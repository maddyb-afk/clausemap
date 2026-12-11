"""Build and query ClauseMap's deterministic local evidence index."""

import csv
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

from .canonical import PIPELINE_VERSION, canonicalize, chunk_canonical_text, make_span_id, text_sha256


REVIEW_STATUS = "machine_candidate_unvalidated"


class IndexMissingError(FileNotFoundError):
    """Raised when a query runs before `clausemap build` has created the index."""


def _plain_text_fts_query(query: str):
    """Convert user text to a safe FTS expression without exposing query syntax."""
    tokens = re.findall(r"[\w]+", query, flags=re.UNICODE)
    return " AND ".join('"' + token.replace('"', '""') + '"' for token in tokens)


def load_taxonomy(path: Path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    categories = {item["id"]: item for item in payload["categories"]}
    if len(categories) != len(payload["categories"]):
        raise ValueError("taxonomy contains duplicate category IDs")
    return payload, categories


def load_cues(path: Path, category_ids):
    payload = json.loads(path.read_text(encoding="utf-8"))
    cues = payload["categories"]
    if set(cues) != set(category_ids):
        missing = sorted(set(category_ids) - set(cues))
        extra = sorted(set(cues) - set(category_ids))
        raise ValueError(f"search cue/category mismatch; missing={missing}, extra={extra}")
    return payload, cues


def candidate_categories(text: str, cues):
    normalized = text.casefold()
    return sorted(category for category, phrases in cues.items() if any(phrase.casefold() in normalized for phrase in phrases))


def _connect(path: Path):
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    return connection


def _connect_existing(path: Path):
    """Open a built index read-only; never silently create an empty database."""
    path = Path(path)
    if not path.is_file():
        raise IndexMissingError(f"No ClauseMap index at {path}. Run `clausemap build` first.")
    connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("SELECT 1 FROM spans LIMIT 1")
        connection.execute("SELECT company FROM documents LIMIT 1")
    except sqlite3.DatabaseError as exc:
        connection.close()
        raise IndexMissingError(
            f"ClauseMap index at {path} is incomplete, corrupt or was built by an earlier version ({exc}). "
            "Run `clausemap build` again."
        ) from exc
    return connection


def build_index(root: Path, manifest_path: Path, taxonomy_path: Path, cues_path: Path, database_path: Path, spans_path: Path, canonical_dir: Path, coverage_path: Path):
    _, categories = load_taxonomy(taxonomy_path)
    cue_payload, cues = load_cues(cues_path, categories)
    with manifest_path.open(newline="", encoding="utf-8") as handle:
        manifest = list(csv.DictReader(handle))

    canonical_dir.mkdir(parents=True, exist_ok=True)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    connection = _connect(database_path)
    connection.executescript("""
        CREATE TABLE documents (
            document_id TEXT PRIMARY KEY, title TEXT, agreement_type TEXT, source_kind TEXT,
            execution_status TEXT, governing_law TEXT, source_url TEXT, source_file_hash TEXT,
            canonical_text_hash TEXT, pipeline_version TEXT, provenance_cluster_id TEXT, company TEXT
        );
        CREATE TABLE spans (
            span_id TEXT PRIMARY KEY, document_id TEXT NOT NULL, start_offset INTEGER NOT NULL,
            end_offset INTEGER NOT NULL, section_ref TEXT, category_ids TEXT NOT NULL,
            review_status TEXT NOT NULL, text TEXT NOT NULL,
            FOREIGN KEY(document_id) REFERENCES documents(document_id)
        );
        CREATE INDEX spans_by_document ON spans(document_id, start_offset);
        CREATE VIRTUAL TABLE spans_fts USING fts5(span_id UNINDEXED, text, tokenize='unicode61');
    """)
    coverage = Counter()
    document_coverage = {category: set() for category in categories}
    span_count = 0
    document_count = 0
    missing_files = []
    with spans_path.open("w", encoding="utf-8") as span_file:
        for row in manifest:
            if not row["extraction_status"].startswith("success") or row["file_name"] == "unknown":
                continue
            source_path = root / "corpus/documents" / row["file_name"]
            if not source_path.is_file():
                missing_files.append(row["file_name"])
                continue
            canonical = canonicalize(source_path.read_text(encoding="utf-8", errors="replace"))
            canonical_path = canonical_dir / f"{row['document_id']}.txt"
            canonical_path.write_text(canonical, encoding="utf-8")
            canonical_hash = text_sha256(canonical)
            connection.execute(
                "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (row["document_id"], row["document_title"], row["agreement_type"], row["source_kind"],
                 row["execution_status"], row["governing_law"], row["source_url"], row["source_file_hash_sha256"],
                 canonical_hash, PIPELINE_VERSION, row["provenance_cluster_id"], row.get("source_company", "")),
            )
            document_count += 1
            for span in chunk_canonical_text(canonical):
                category_ids = candidate_categories(span.text, cues)
                encoded_categories = "|" + "|".join(category_ids) + "|" if category_ids else "||"
                span_id = make_span_id(row["document_id"], span.start, span.end)
                connection.execute(
                    "INSERT INTO spans VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (span_id, row["document_id"], span.start, span.end, span.section_ref,
                     encoded_categories, REVIEW_STATUS, span.text),
                )
                connection.execute("INSERT INTO spans_fts VALUES (?, ?)", (span_id, span.text))
                record = {
                    "span_id": span_id, "document_id": row["document_id"],
                    "source_file_hash_sha256": row["source_file_hash_sha256"],
                    "canonical_text_hash_sha256": canonical_hash,
                    "extraction_pipeline_version": PIPELINE_VERSION,
                    "start_offset": span.start, "end_offset": span.end,
                    "section_ref": span.section_ref, "category_candidates": category_ids,
                    "classification_status": REVIEW_STATUS, "canonical_text": span.text,
                }
                span_file.write(json.dumps(record, ensure_ascii=False) + "\n")
                span_count += 1
                for category in category_ids:
                    coverage[category] += 1
                    document_coverage[category].add(row["document_id"])
    connection.commit()
    connection.close()
    if document_count == 0:
        database_path.unlink()
        raise IndexMissingError(
            f"No source documents found under {root / 'corpus/documents'} "
            f"({len(missing_files)} manifest entries had no local file). The index was not built."
        )
    coverage_payload = {
        "taxonomy_version": "1.0.0",
        "search_cue_version": cue_payload["cue_version"],
        "extraction_pipeline_version": PIPELINE_VERSION,
        "classification_status": REVIEW_STATUS,
        "documents_indexed": document_count,
        "spans_indexed": span_count,
        "documents_missing_locally": len(missing_files),
        "categories": {
            category: {"candidate_spans": coverage[category], "candidate_documents": len(document_coverage[category])}
            for category in categories
        },
        "warning": "Counts are deterministic search candidates, not lawyer-validated clause classifications."
    }
    coverage_path.write_text(json.dumps(coverage_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return coverage_payload


def get_span(database_path: Path, span_id: str):
    connection = _connect_existing(database_path)
    row = connection.execute(
        "SELECT s.*, d.title, d.agreement_type, d.source_kind, d.execution_status, d.governing_law, "
        "d.source_url, d.source_file_hash, d.canonical_text_hash, d.pipeline_version, d.provenance_cluster_id, "
        "d.company FROM spans s JOIN documents d USING(document_id) WHERE span_id = ?",
        (span_id,),
    ).fetchone()
    connection.close()
    return dict(row) if row else None


def verify_quote(database_path: Path, span_id: str, quote: str):
    span = get_span(database_path, span_id)
    if not span:
        return {"verified": False, "reason": "unknown_span_id"}
    if not quote.strip():
        return {"verified": False, "reason": "empty_quote"}
    found = quote in span["text"]
    return {"verified": found, "reason": "exact_substring" if found else "not_an_exact_substring"}


def evidence_package(database_path: Path, span_id: str, neighbor_count: int = 1):
    selected = get_span(database_path, span_id)
    if not selected:
        return None
    connection = _connect_existing(database_path)
    previous = connection.execute(
        "SELECT span_id FROM spans WHERE document_id = ? AND end_offset <= ? "
        "ORDER BY end_offset DESC LIMIT ?",
        (selected["document_id"], selected["start_offset"], neighbor_count),
    ).fetchall()
    following = connection.execute(
        "SELECT span_id FROM spans WHERE document_id = ? AND start_offset >= ? "
        "ORDER BY start_offset ASC LIMIT ?",
        (selected["document_id"], selected["end_offset"], neighbor_count),
    ).fetchall()
    connection.close()
    context_ids = [row["span_id"] for row in reversed(previous)] + [span_id] + [row["span_id"] for row in following]
    return {
        "schema_version": "1.0.0",
        "selected_span_id": span_id,
        "document_id": selected["document_id"],
        "source_file_hash_sha256": selected["source_file_hash"],
        "canonical_text_hash_sha256": selected["canonical_text_hash"],
        "extraction_pipeline_version": selected["pipeline_version"],
        "source_url": selected["source_url"],
        "spans": [get_span(database_path, context_id) for context_id in context_ids],
        "warning": "Context spans are evidence only; inclusion is not a legal relevance determination.",
    }


def search(
    database_path: Path,
    category: str,
    query: str = "",
    limit: int = 10,
    agreement_type: str = "",
    source_kind: str = "",
    execution_status: str = "",
    governing_law: str = "",
    provenance_cluster_id: str = "",
):
    connection = _connect_existing(database_path)
    clauses = ["s.category_ids LIKE ?"]
    params = [f"%|{category}|%"]
    join = ""
    score = "0.0 AS text_score"
    fts_query = _plain_text_fts_query(query)
    if fts_query:
        join = "JOIN spans_fts f ON f.span_id = s.span_id"
        clauses.append("spans_fts MATCH ?")
        params.append(fts_query)
        score = "bm25(spans_fts) AS text_score"
    if agreement_type:
        clauses.append("d.agreement_type = ?")
        params.append(agreement_type)
    if source_kind:
        clauses.append("d.source_kind = ?")
        params.append(source_kind)
    if execution_status:
        clauses.append("d.execution_status = ?")
        params.append(execution_status)
    if governing_law:
        clauses.append("d.governing_law = ?")
        params.append(governing_law)
    if provenance_cluster_id:
        clauses.append("d.provenance_cluster_id = ?")
        params.append(provenance_cluster_id)
    params.append(limit)
    rows = connection.execute(
        f"SELECT s.span_id, s.document_id, s.start_offset, s.end_offset, s.section_ref, s.review_status, s.text, "
        f"d.title, d.agreement_type, d.source_kind, d.execution_status, d.governing_law, "
        f"d.source_url, d.source_file_hash, d.canonical_text_hash, d.pipeline_version, d.provenance_cluster_id, {score} "
        f"FROM spans s JOIN documents d USING(document_id) {join} WHERE {' AND '.join(clauses)} "
        f"ORDER BY text_score ASC, d.document_id, s.start_offset LIMIT ?",
        params,
    ).fetchall()
    connection.close()
    results = []
    for row in rows:
        result = dict(row)
        result["category_id"] = category
        result["retrieval_basis"] = "category_search_cue" + ("_and_plain_text_fts" if fts_query else "")
        results.append(result)
    return results
