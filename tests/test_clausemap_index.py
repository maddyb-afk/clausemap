import contextlib
import csv
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.cli import main  # noqa: E402
from clausemap.index import (  # noqa: E402
    IndexMissingError, build_index, evidence_package, get_span, search, verify_quote,
)


class ClauseMapIndexTests(unittest.TestCase):
    def test_build_search_retrieve_and_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            documents = root / "corpus" / "documents"
            documents.mkdir(parents=True)
            source = documents / "sample.md"
            source.write_text(
                "# Limitation of Liability\n\nNeither party shall be liable for indirect damages.\n\n"
                "# Governing Law\n\nThis Agreement is governed by the laws of Delaware.\n",
                encoding="utf-8",
            )
            manifest = root / "manifest.csv"
            fields = [
                "document_id", "file_name", "document_title", "agreement_type", "source_kind",
                "execution_status", "governing_law", "source_url", "source_file_hash_sha256",
                "provenance_cluster_id", "extraction_status",
            ]
            with manifest.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow({
                    "document_id": "doc-1", "file_name": source.name, "document_title": "Sample Agreement",
                    "agreement_type": "services_agreement", "source_kind": "sec_exhibit",
                    "execution_status": "executed", "governing_law": "Delaware",
                    "source_url": "https://example.com/sample", "source_file_hash_sha256": "source-hash",
                    "provenance_cluster_id": "cluster-1", "extraction_status": "success",
                })
            database = root / "index.sqlite"
            spans = root / "spans.jsonl"
            canonical = root / "canonical"
            coverage = root / "coverage.json"
            result = build_index(
                root, manifest, ROOT / "taxonomy/clause-categories.v1.json",
                ROOT / "taxonomy/search-cues.v1.json", database, spans, canonical, coverage,
            )
            self.assertEqual(result["documents_indexed"], 1)
            self.assertGreater(result["categories"]["limitation_of_liability"]["candidate_spans"], 0)
            matches = search(database, "limitation_of_liability", "indirect damages")
            self.assertTrue(matches)
            stored = get_span(database, matches[0]["span_id"])
            self.assertIn("Neither party", stored["text"])
            self.assertTrue(verify_quote(database, stored["span_id"], "indirect damages")["verified"])
            self.assertFalse(verify_quote(database, stored["span_id"], "invented quote")["verified"])
            punctuation_query = search(database, "limitation_of_liability", 'indirect/damages: (test)')
            self.assertEqual(punctuation_query, [])
            package = evidence_package(database, stored["span_id"], neighbor_count=1)
            self.assertEqual(package["selected_span_id"], stored["span_id"])
            self.assertIn(stored["span_id"], [item["span_id"] for item in package["spans"]])
            record = json.loads(spans.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(record["canonical_text"], stored["text"])
            self.assertFalse(verify_quote(database, stored["span_id"], "")["verified"])
            self.assertFalse(verify_quote(database, stored["span_id"], "   ")["verified"])
            self.assertEqual(verify_quote(database, "span-missing", "x")["reason"], "unknown_span_id")
            # Looking up a document's spans in order must not scan the whole table.
            connection = sqlite3.connect(database)
            indexes = {row[1] for row in connection.execute("PRAGMA index_list('spans')")}
            connection.close()
            self.assertIn("spans_by_document", indexes)

    def test_queries_before_build_fail_clearly_without_creating_a_database(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "missing.sqlite"
            for call in (
                lambda: search(database, "assignment", "consent"),
                lambda: get_span(database, "span-x"),
                lambda: verify_quote(database, "span-x", "quote"),
            ):
                with self.assertRaisesRegex(IndexMissingError, "clausemap build"):
                    call()
            self.assertFalse(database.exists())

    def test_build_refuses_to_create_empty_index(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "manifest.csv"
            manifest.write_text(
                "document_id,file_name,document_title,agreement_type,source_kind,execution_status,"
                "governing_law,source_url,source_file_hash_sha256,provenance_cluster_id,extraction_status\n"
                "doc-1,absent.md,T,t,k,unknown,unknown,https://example.com,h,c,success\n",
                encoding="utf-8",
            )
            database = root / "index.sqlite"
            with self.assertRaisesRegex(IndexMissingError, "No source documents"):
                build_index(
                    root, manifest, ROOT / "taxonomy/clause-categories.v1.json",
                    ROOT / "taxonomy/search-cues.v1.json", database, root / "spans.jsonl",
                    root / "canonical", root / "coverage.json",
                )
            self.assertFalse(database.exists())

    def test_cli_reports_unreadable_files_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stderr(io.StringIO()) as stderr:
            missing = Path(directory) / "missing.txt"
            present = Path(directory) / "present.txt"
            present.write_text("some text", encoding="utf-8")
            with self.assertRaises(SystemExit) as raised:
                main(["diff", str(missing), str(present)])
            self.assertEqual(raised.exception.code, 2)
            binary = Path(directory) / "binary.txt"
            binary.write_bytes(bytes(range(256)) * 10)
            with self.assertRaises(SystemExit) as raised:
                main(["diff", str(binary), str(present)])
            self.assertEqual(raised.exception.code, 2)
            self.assertIn("does not contain plain text", stderr.getvalue())

    def test_cli_diff_reads_utf16_files(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()) as stdout:
            first, second = Path(directory) / "a.txt", Path(directory) / "b.txt"
            first.write_bytes("six months".encode("utf-16"))
            second.write_text("twelve months", encoding="utf-8")
            self.assertEqual(main(["diff", str(first), str(second)]), 0)
            self.assertIn("+twelve months", stdout.getvalue())

    def test_cli_search_before_build_exits_with_hint(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "missing.sqlite"
            with self.assertRaises(SystemExit) as raised:
                main(["--database", str(database), "search", "--category", "assignment"])
            self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
