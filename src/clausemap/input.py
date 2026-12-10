"""Confidential, in-memory contract input extraction for the ClauseMap workflow."""

import hashlib
import io
import zipfile
from pathlib import Path
from xml.etree import ElementTree
from xml.parsers import expat

from .canonical import PIPELINE_VERSION, canonicalize, chunk_canonical_text
from .index import candidate_categories, load_cues, load_taxonomy


SUPPORTED_SUFFIXES = {".txt", ".docx", ".pdf"}


class InputError(ValueError):
    pass


MAX_DOCX_XML_BYTES = 50_000_000
_WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _walk(node):
    """Elements in document order, leaving out text boxes (watermarks, labels, stamps)."""
    for child in node:
        if child.tag == _WORD + "txbxContent":
            continue
        yield child
        yield from _walk(child)


def _refuse_declarations(xml: bytes) -> None:
    """Refuse a document that declares a DOCTYPE or entities, whatever its encoding.

    Word never writes these. A crafted file can use them to expand a few hundred
    bytes into gigabytes, and this Python's XML reader does not limit that. The
    parser is stopped at the declaration itself, before anything can expand, so a
    file written in UTF-16 or any other encoding is caught the same way.
    """
    parser = expat.ParserCreate()

    def refuse(*_):
        raise InputError("The .docx file contains XML declarations that ClauseMap does not accept")

    parser.StartDoctypeDeclHandler = refuse
    parser.EntityDeclHandler = refuse
    try:
        parser.Parse(xml, True)
    except expat.ExpatError as exc:
        raise InputError(f"The .docx file's text could not be read ({exc})") from exc


def _extract_docx(data: bytes) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            info = archive.getinfo("word/document.xml")
            if info.file_size > MAX_DOCX_XML_BYTES:
                raise InputError("The .docx file is too large to read safely")
            xml = archive.read(info)
    except (zipfile.BadZipFile, KeyError) as exc:
        raise InputError("The .docx file is invalid or lacks word/document.xml") from exc
    _refuse_declarations(xml)
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError as exc:
        raise InputError(f"The .docx file's text could not be read ({exc})") from exc
    paragraphs = []
    for paragraph in (node for node in _walk(root) if node.tag == _WORD + "p"):
        parts = []
        for node in _walk(paragraph):
            if node.tag == _WORD + "t" and node.text:
                parts.append(node.text)
            elif node.tag == _WORD + "tab":
                parts.append("\t")
            elif node.tag in {_WORD + "br", _WORD + "cr"}:
                parts.append("\n")
            elif node.tag == _WORD + "noBreakHyphen":
                parts.append("-")
        text = "".join(parts).strip()
        if text:
            paragraphs.append(text)
    return "\n\n".join(paragraphs)


def _extract_pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise InputError("PDF support requires the declared pypdf dependency") from exc
    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [(page.extract_text() or "").strip() for page in reader.pages]
    except Exception as exc:
        raise InputError(f"The PDF could not be parsed: {exc}") from exc
    pages = [page for page in pages if page]
    if not pages:
        raise InputError("No extractable text was found; scanned-document OCR is outside V1")
    return "\n\n".join(pages)


def extract_input(path: Path):
    suffix = path.suffix.casefold()
    if suffix not in SUPPORTED_SUFFIXES:
        raise InputError(f"Unsupported input type {suffix or '(none)'}; use .txt, .docx, or text-based .pdf")
    data = path.read_bytes()
    if suffix == ".txt":
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):  # saved as "Unicode" (UTF-16) by Notepad or PowerShell
            data = data.decode("utf-16", errors="replace").encode("utf-8")
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("utf-8-sig", errors="replace")
            warnings = ["Invalid UTF-8 bytes were replaced during text extraction."]
        else:
            warnings = []
    elif suffix == ".docx":
        text = _extract_docx(data)
        warnings = []
    else:
        text = _extract_pdf(data)
        warnings = ["PDF text order and page structure require visual comparison with the source."]
    canonical = canonicalize(text, remove_collector_wrapper=False)
    if len(canonical.strip()) < 40:
        raise InputError("The extracted contract text is too short for review")
    return {
        "filename": path.name,
        "input_format": suffix[1:],
        "input_sha256": hashlib.sha256(data).hexdigest(),
        "canonical_text": canonical,
        "warnings": warnings,
    }


def extract_pasted_text(text: str):
    data = text.encode("utf-8")
    canonical = canonicalize(text, remove_collector_wrapper=False)
    if len(canonical.strip()) < 40:
        raise InputError("The pasted contract text is too short for review")
    return {
        "filename": "pasted-text.txt",
        "input_format": "txt",
        "input_sha256": hashlib.sha256(data).hexdigest(),
        "canonical_text": canonical,
        "warnings": [],
    }


def prepare_input(
    extracted,
    category_id: str,
    taxonomy_path: Path,
    cues_path: Path,
    agreement_type: str = "",
    represented_party: str = "",
    commercial_role: str = "",
    governing_law: str = "",
    preferred_outcome: str = "",
    acceptable_fallback: str = "",
    precedent_policy: str = "",
):
    taxonomy, categories = load_taxonomy(taxonomy_path)
    if category_id not in categories:
        raise InputError(f"Unknown category {category_id!r}")
    _, cues = load_cues(cues_path, categories)
    candidates = []
    for position, span in enumerate(chunk_canonical_text(extracted["canonical_text"])):
        if category_id in candidate_categories(span.text, cues):
            candidates.append({
                "input_span_id": f"input-span-{position:04d}",
                "start_offset": span.start,
                "end_offset": span.end,
                "section_ref": span.section_ref,
                "text": span.text,
                "classification_status": "machine_candidate_unvalidated",
            })
    intake = {
        "agreement_type": agreement_type,
        "represented_party": represented_party,
        "commercial_role": commercial_role,
        "governing_law": governing_law,
        "category_id": category_id,
        "preferred_outcome": preferred_outcome,
        "acceptable_fallback": acceptable_fallback,
        "precedent_policy": precedent_policy,
    }
    confirmation_required = [
        field for field, value in intake.items()
        if field != "category_id" and not value
    ]
    return {
        "schema_version": "1.0.0",
        "taxonomy_version": taxonomy["taxonomy_version"],
        "input": {
            "filename": extracted["filename"],
            "input_format": extracted["input_format"],
            "input_sha256": extracted["input_sha256"],
            "extraction_pipeline_version": PIPELINE_VERSION,
            "warnings": extracted["warnings"],
            "persistence": "in_memory_not_added_to_public_corpus",
        },
        "intake": intake,
        "confirmation_required": confirmation_required,
        "selected_clause_candidates": candidates,
        "review_flags": (["No deterministic candidate was found for the selected category; model review or abstention is required."] if not candidates else []),
    }
