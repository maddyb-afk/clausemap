import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.input import InputError, extract_input, extract_pasted_text, prepare_input  # noqa: E402


class DocxSafetyTests(unittest.TestCase):
    def test_entities_broken_xml_text_boxes_and_hyphens(self):
        import io
        import zipfile
        from clausemap.input import InputError, _extract_docx

        def docx(xml):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as archive:
                archive.writestr("word/document.xml", xml)
            return buffer.getvalue()

        w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        bomb = (f'<?xml version="1.0"?><!DOCTYPE d [<!ENTITY a "aaaa">]><w:document {w}><w:body>'
                '<w:p><w:r><w:t>&a;</w:t></w:r></w:p></w:body></w:document>')
        with self.assertRaises(InputError):
            _extract_docx(docx(bomb))
        # The same declarations in UTF-16 contain no ASCII "<!DOCTYPE" bytes to search for.
        wide = bomb.replace('<?xml version="1.0"?>', '<?xml version="1.0" encoding="UTF-16"?>').encode("utf-16")
        self.assertNotIn(b"<!DOCTYPE", wide)
        with self.assertRaises(InputError):
            _extract_docx(docx(wide))
        with self.assertRaises(InputError):
            _extract_docx(docx(f"<w:document {w}><w:body><w:p>"))
        boxed = (f"<w:document {w}><w:body><w:p><w:r><w:t>12. LIMITATION</w:t></w:r><w:r><w:pict><w:txbxContent>"
                 "<w:p><w:r><w:t>DRAFT</w:t></w:r></w:p></w:txbxContent></w:pict></w:r></w:p>"
                 "<w:p><w:r><w:t>third</w:t><w:noBreakHyphen/><w:t>party</w:t></w:r></w:p></w:body></w:document>")
        self.assertEqual(_extract_docx(docx(boxed)), "12. LIMITATION\n\nthird-party")


class ConfidentialInputTests(unittest.TestCase):
    @staticmethod
    def write_minimal_text_pdf(path, text):
        stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("ascii")
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
        ]
        data = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for number, body in enumerate(objects, 1):
            offsets.append(len(data))
            data.extend(f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n")
        xref = len(data)
        data.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        data.extend(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        data.extend(
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii")
        )
        path.write_bytes(data)

    def test_txt_is_prepared_without_persisting_contract_text_in_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matter.txt"
            path.write_text(
                "CONFIDENTIALITY\n\nEach party shall protect Confidential Information using reasonable care.",
                encoding="utf-8",
            )
            extracted = extract_input(path)
            result = prepare_input(
                extracted, "confidentiality", ROOT / "taxonomy/clause-categories.v1.json",
                ROOT / "taxonomy/search-cues.v1.json", represented_party="Customer",
            )
            self.assertEqual(result["input"]["persistence"], "in_memory_not_added_to_public_corpus")
            self.assertTrue(result["selected_clause_candidates"])
            self.assertNotIn("canonical_text", result["input"])
            self.assertIn("preferred_outcome", result["confirmation_required"])

    def test_pasted_text_is_processed_without_a_temporary_file(self):
        extracted = extract_pasted_text(
            "ASSIGNMENT\n\nNeither party may assign this Agreement without the other party's consent."
        )
        self.assertEqual(extracted["filename"], "pasted-text.txt")
        self.assertIn("Neither party", extracted["canonical_text"])

    def test_minimal_docx_text_is_extracted_with_standard_library(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matter.docx"
            xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:body><w:p><w:r><w:t>GOVERNING LAW</w:t></w:r></w:p>'
                '<w:p><w:r><w:t>This Agreement is governed by the laws of Delaware.</w:t></w:r></w:p>'
                '</w:body></w:document>'
            )
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            extracted = extract_input(path)
            self.assertIn("Delaware", extracted["canonical_text"])
            self.assertEqual(extracted["input_format"], "docx")

    def test_a_binary_file_named_txt_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clause.txt"
            path.write_bytes(bytes(range(256)) * 40)
            with self.assertRaisesRegex(InputError, "does not contain plain text"):
                extract_input(path)
            path.write_bytes(b"PK\x03\x04" + b"\x00\x14\x08" * 300 + b"word/document.xml")
            with self.assertRaisesRegex(InputError, "does not contain plain text"):
                extract_input(path)

    def test_utf16_and_windows_text_are_read_as_text(self):
        clause = "Supplier\u2019s liability shall not exceed the fees paid in the preceding twelve months."
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clause.txt"
            for encoding in ("utf-16", "utf-16-le", "utf-16-be", "cp1252", "utf-8"):
                with self.subTest(encoding=encoding):
                    path.write_bytes(clause.encode(encoding))
                    self.assertEqual(extract_input(path)["canonical_text"].strip(), clause)

    def test_unsupported_input_fails_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matter.rtf"
            path.write_text("some content", encoding="utf-8")
            with self.assertRaises(InputError):
                extract_input(path)

    def test_clean_text_pdf_is_extracted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matter.pdf"
            self.write_minimal_text_pdf(
                path,
                "This Agreement is governed by Delaware law and contains sufficient contractual text.",
            )
            extracted = extract_input(path)
            self.assertIn("Delaware", extracted["canonical_text"])
            self.assertEqual(extracted["input_format"], "pdf")
            self.assertTrue(extracted["warnings"])


if __name__ == "__main__":
    unittest.main()
