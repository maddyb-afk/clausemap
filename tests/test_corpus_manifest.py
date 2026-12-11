import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_corpus_manifest import (  # noqa: E402
    classify_document, document_id, document_nature, extract_governing_law, practice_areas, shingle_set,
)


class CorpusManifestTests(unittest.TestCase):
    def test_document_id_is_stable_and_source_specific(self):
        first = document_id("https://example.com/agreement")
        self.assertEqual(first, document_id("https://example.com/agreement"))
        self.assertNotEqual(first, document_id("https://example.com/other"))

    def test_web_source_is_not_treated_as_executed(self):
        result = classify_document(
            {"source_kind": "canonical_web", "agreement_type": "consumer terms"},
            "",
        )
        self.assertEqual(result["agreement_type"], "online_service_terms")
        self.assertEqual(result["execution_status"], "not_applicable_standard_terms")

    def test_regulator_form_is_labelled_as_a_standard_form_not_a_signed_deal(self):
        result = classify_document(
            {"source_kind": "regulator_web", "document_title": "Model SME Equity Listing Agreement (SEBI circular, May 17, 2010)"},
            "LISTING AGREEMENT This agreement made at ____ by the Issuer.",
        )
        self.assertEqual(result["agreement_type"], "regulator_standard_agreement")
        self.assertEqual(result["agreement_subtype"], "listing_agreement")
        self.assertEqual(result["execution_status"], "not_applicable_standard_form")
        self.assertEqual(document_nature(result, "regulator_web"), "regulator_standard_form")

    def test_opening_text_overrides_discovery_bucket(self):
        result = classify_document(
            {"source_kind": "sec_edgar", "document_title": "Supply Agreement"},
            "Exhibit 10.1 TERMINATION AGREEMENT This agreement terminates the prior supply arrangement.",
        )
        self.assertEqual(result["agreement_type"], "termination_agreement")

    def test_a_conformed_signature_marks_an_agreement_as_appearing_executed(self):
        def status(body):
            result = classify_document({"source_kind": "sec_edgar", "document_title": "Supply Agreement"}, body)
            return result["execution_status"], document_nature(result, "sec_edgar")

        unsigned = "SUPPLY AGREEMENT This Supply Agreement is made between A and B. Supplier shall supply."
        self.assertEqual(status(unsigned), ("unknown", "sec_filing_exhibit_unclassified"))
        signed = unsigned + " ACME INC. By: /s/ Jane Doe Name: Jane Doe Title: Chief Executive Officer"
        self.assertEqual(status(signed), ("appears_executed_unverified", "executed_agreement_candidate"))
        # "Form of" in the opening does not outweigh an actual signature block.
        form = "SUPPLY AGREEMENT Exhibit A Form of Purchase Order. " + unsigned
        self.assertEqual(status(form)[0], "possible_template_or_model_form")
        self.assertEqual(status(form + " By: /s/ Jane Doe")[0], "appears_executed_unverified")
        # A path or a fraction is not a signature.
        self.assertEqual(status(unsigned + " See http://example.com/s/ and/or items/s/3.")[0], "unknown")

    def test_standalone_amendment_is_flagged(self):
        result = classify_document(
            {"source_kind": "sec_edgar", "document_title": "Commercialization Agreement"},
            "FOURTH AMENDMENT TO AMENDED AND RESTATED SUPPLY AND COMMERCIALIZATION AGREEMENT",
        )
        self.assertIn("possible_standalone_amendment", result["flags"])

    def test_newer_agreement_types_are_classified_without_changing_older_rules(self):
        def kind(opening, title="Material Contract"):
            result = classify_document({"source_kind": "sec_edgar", "document_title": title}, opening)
            return result["agreement_type"], result["agreement_subtype"]

        self.assertEqual(kind("MASTER SERVICES AGREEMENT between A and B"), ("services", "master_services"))
        self.assertEqual(kind("HOSTING SERVICES AGREEMENT between A and B")[0], "saas_cloud_data")
        self.assertEqual(kind("COLLABORATION AND LICENSE AGREEMENT")[0], "development_collaboration")
        self.assertEqual(kind("MUTUAL NON-DISCLOSURE AGREEMENT")[0], "confidentiality_agreement")
        self.assertEqual(kind("POWER PURCHASE AGREEMENT")[0], "energy_construction")
        self.assertEqual(kind("TRADEMARK LICENSE AGREEMENT")[0], "brand_content_license")
        self.assertEqual(kind("SOFTWARE LICENSE AGREEMENT"), ("technology_license", "software_license"))
        self.assertEqual(kind("SUPPLY AGREEMENT"), ("supply_manufacturing", "supply"))
        self.assertEqual(kind("ADMINISTRATIVE SERVICES AGREEMENT"), ("services", "services"))

    def test_governing_law_is_read_from_common_phrasings(self):
        for sentence, expected in (
            ("This Agreement shall be governed by the laws of the State of New York, without regard to conflicts.",
             "State of New York"),
            ("This Agreement shall be interpreted, construed, and governed by the laws of the State of California.",
             "State of California"),
            ("GOVERNING LAW This Agreement shall be construed in accordance with the laws of the Province of Alberta.",
             "Province of Alberta"),
            ("This Agreement shall be construed, governed and enforced in accordance with the laws of Malaysia , "
             "without reference to conflict of laws.", "Malaysia"),
            ("This Agreement shall be construed and enforced in accordance with the law of the State of New York "
             "without giving effect to any choice of law provisions.", "State of New York"),
            ("This Agreement will be governed and interpreted by and under the laws of the state of Texas.",
             "State of Texas"),
            ("THIS AGREEMENT IS GOVERNED BY THE LAWS OF THE STATE OF DELAWARE.", "State of Delaware"),
            ("This Agreement is governed by the laws of England and Wales.", "England and Wales"),
        ):
            self.assertEqual(extract_governing_law(sentence), expected, sentence)
        for sentence in (
            "Seller is a corporation duly organized and in good standing under the laws of the State of Delaware.",
            "Nothing in this Agreement shall be construed to violate the laws of any jurisdiction.",
            "This Agreement shall be governed by the laws of the state in which Buyer's principal office is located.",
            "This Agreement shall be governed by the laws of [***].",
        ):
            self.assertEqual(extract_governing_law(sentence), "unknown", sentence)

    def test_governing_law_named_by_its_adjective_is_read(self):
        cases = {
            "This Agreement is governed by English law.": "England and Wales",
            "This Agreement shall be governed by and construed in accordance with Indian law.": "India",
            "This Deed is governed by, and shall be construed in accordance with, Hong Kong law.": "Hong Kong",
            "This Agreement shall be governed by Singapore law and the parties submit to its courts.": "Singapore",
        }
        for text, expected in cases.items():
            self.assertEqual(extract_governing_law(text), expected, text)
        # An express "laws of X" clause still decides when both wordings appear.
        self.assertEqual(
            extract_governing_law("Any English law opinion is excluded. This Agreement shall be governed by the laws of India."),
            "India",
        )
        self.assertEqual(extract_governing_law("The Supplier shall comply with English law on data protection."), "unknown")

    def test_the_first_title_in_an_exhibit_decides_its_type(self):
        source = {"source_kind": "sec_edgar", "document_title": "Collaboration Agreement"}
        body = (
            "Exhibit 10.1 COLLABORATION AGREEMENT This Collaboration Agreement is made between A and B. "
            "WHEREAS the parties signed a Memorandum of Understanding in 2021 and a Supply Agreement in 2022. "
            + "The parties shall collaborate on the research plan. " * 40
        )
        self.assertEqual(classify_document(source, body)["agreement_type"], "development_collaboration")

    def test_a_local_only_text_missing_from_this_computer_keeps_its_recorded_row(self):
        from build_corpus_manifest import build

        def write(path, rows):
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "corpus/documents").mkdir(parents=True)
            shutil.copy(ROOT / "corpus/categories.json", root / "corpus/categories.json")
            source = {
                "company": "Example", "document_title": "Terms of Service", "agreement_type": "consumer terms",
                "contract_category": "technology_service_agreements", "source_kind": "canonical_web",
                "source_url": "https://example.com/terms",
            }
            write(root / "corpus/source_registry.csv", [source])
            document = root / "corpus/documents/example--terms-of-service.md"
            document.write_text("---\ncompany: Example\n---\n\n# Terms\n\n" + "Customer shall pay the fees. " * 300,
                                encoding="utf-8")
            write(root / "corpus/sources.csv", [{
                **source, "collection_status": "success", "retrieved_at": "2026-12-01T00:00:00Z",
                "local_path": "corpus/documents/example--terms-of-service.md",
            }])
            first = build(root)
            write(root / "corpus/manifest.csv", first)
            document.unlink()
            self.assertEqual(build(root), first)

    def test_every_source_category_declares_a_known_practice_area(self):
        areas = practice_areas(ROOT)
        self.assertEqual(areas["corporate_transactions_alliances"], "corporate")
        self.assertEqual(areas["services_outsourcing"], "commercial")
        self.assertEqual(areas["technology_service_agreements"], "commercial")
        self.assertEqual(areas["capital_markets_standard_forms"], "capital_markets")
        declared = json.loads((ROOT / "corpus/categories.json").read_text(encoding="utf-8"))["practice_areas"]
        self.assertLessEqual(set(areas.values()), set(declared))

    def test_sampled_shingles_still_separate_duplicates_from_different_texts(self):
        base = " ".join(f"clause {n} the supplier shall deliver goods number {n} on time" for n in range(900))
        near = base.replace("number 450", "number four hundred and fifty")
        other = " ".join(f"section {n} the licensee may use software release {n} worldwide" for n in range(900))
        a, b, c = shingle_set(base), shingle_set(near), shingle_set(other)
        self.assertLess(len(a), 2_000)  # sampled, not every shingle
        self.assertGreater(len(a & b) / len(a | b), 0.9)
        self.assertLess(len(a & c) / len(a | c), 0.05)
        self.assertEqual(shingle_set("only a few words here in this short text"), shingle_set("only a few words here in this short text"))


if __name__ == "__main__":
    unittest.main()
