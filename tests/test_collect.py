import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from collect import sync_header  # noqa: E402


class SyncHeaderTests(unittest.TestCase):
    def test_a_refiled_document_takes_its_new_type_and_keeps_its_text(self):
        text = (
            '---\ncompany: "Acme Corp"\ndocument_title: "Master Purchase Agreement"\n'
            'agreement_type: "Equipment agreements"\ncontract_category: "equipment_purchase_lease"\n'
            'source_url: "https://sec.example/a.htm"\n---\n\n> Source text collected.\n\n'
            "MASTER PURCHASE AGREEMENT\n\n---\n\nagreement_type: not a header line\n"
        )
        row = {"agreement_type": "Supply agreements", "contract_category": "supply_procurement_manufacturing"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.md"
            path.write_text(text, encoding="utf-8")
            self.assertTrue(sync_header(path, row))
            updated = path.read_text(encoding="utf-8")
            self.assertIn('agreement_type: "Supply agreements"\ncontract_category: "supply_procurement_manufacturing"\n', updated)
            self.assertEqual(updated.split("\n---\n", 1)[1], text.split("\n---\n", 1)[1])
            self.assertFalse(sync_header(path, row))  # nothing left to change
            self.assertEqual(path.read_text(encoding="utf-8"), updated)


if __name__ == "__main__":
    unittest.main()
