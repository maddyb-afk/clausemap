import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_manifest import validate  # noqa: E402


FIELDS = [
    "company", "document_title", "agreement_type", "contract_category", "source_kind",
    "source_url", "sec_cik", "sec_accession", "sec_filing_form", "sec_filing_date",
    "sec_exhibit", "sec_filing_url", "retrieved_at", "local_path", "collection_status",
    "final_url", "content_sha256", "failure_reason",
]


class ManifestTests(unittest.TestCase):
    def write_csv(self, path, rows):
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def test_valid_success_with_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "corpus/documents"
            docs.mkdir(parents=True)
            source_url = "https://example.com/terms"
            digest = hashlib.sha256(b"raw source").hexdigest()
            (docs / "example.md").write_text(
                f"company: Example\nsource_url: {source_url}\ncontent_sha256: {digest}\n" + "terms " * 200,
                encoding="utf-8",
            )
            manifest = root / "sources.csv"
            self.write_csv(manifest, [{
                "company": "Example", "document_title": "Terms", "agreement_type": "terms",
                "contract_category": "technology_service_agreements", "source_kind": "canonical_web",
                "source_url": source_url, "retrieved_at": "2026-01-01T00:00:00Z",
                "local_path": "corpus/documents/example.md", "collection_status": "success",
                "final_url": source_url, "content_sha256": digest, "failure_reason": "",
            }])
            self.assertEqual(validate(manifest, root), [])

    def test_an_unfetched_local_only_text_is_noted_but_a_missing_sec_exhibit_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "sources.csv"

            def row(kind, category):
                return {
                    "company": kind, "document_title": "Agreement", "agreement_type": "agreement",
                    "contract_category": category, "source_kind": kind,
                    "source_url": f"https://example.com/{kind}.pdf", "retrieved_at": "2026-01-01T00:00:00Z",
                    "local_path": f"corpus/documents/{kind}.md", "collection_status": "success",
                    "final_url": f"https://example.com/{kind}.pdf", "content_sha256": "a" * 64, "failure_reason": "",
                }
            self.write_csv(manifest, [
                row("regulator_web", "capital_markets_standard_forms"),
                row("canonical_web", "technology_service_agreements"),
            ])
            not_present = []
            self.assertEqual(validate(manifest, root, not_present=not_present), [])
            self.assertEqual(not_present, ["corpus/documents/regulator_web.md", "corpus/documents/canonical_web.md"])
            # SEC exhibits are kept in the repository, so one that is missing is a fault.
            exhibit = row("sec_edgar", "services_outsourcing")
            exhibit.update({
                "source_url": "https://www.sec.gov/Archives/edgar/data/42/000004225000001/msa.htm",
                "sec_cik": "42", "sec_accession": "0000042-25-000001", "sec_filing_form": "8-K",
                "sec_filing_date": "2025-03-01", "sec_exhibit": "EX-10.1",
                "sec_filing_url": "https://www.sec.gov/Archives/edgar/data/42/000004225000001/0000042-25-000001-index.html",
            })
            self.write_csv(manifest, [exhibit])
            self.assertEqual(
                [item for item in validate(manifest, root) if "missing local file" in item],
                ["row 2: missing local file corpus/documents/sec_edgar.md"],
            )

    def test_every_category_in_categories_json_is_accepted_and_others_are_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "sources.csv"

            def row(category):
                return {
                    "company": category, "document_title": "Agreement", "agreement_type": "agreement",
                    "contract_category": category, "source_kind": "canonical_web",
                    "source_url": f"https://example.com/{category}", "retrieved_at": "2026-01-01T00:00:00Z",
                    "local_path": "", "collection_status": "failed", "final_url": "",
                    "content_sha256": "", "failure_reason": "not attempted in this test",
                }
            self.write_csv(manifest, [row("services_outsourcing"), row("confidentiality_nondisclosure")])
            self.assertEqual(validate(manifest, root), [])
            self.write_csv(manifest, [row("made_up_category")])
            self.assertTrue(any("invalid contract_category" in item for item in validate(manifest, root)))

    def test_failure_requires_reason(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "sources.csv"
            self.write_csv(manifest, [{
                "company": "Example", "document_title": "Terms", "agreement_type": "terms",
                "contract_category": "technology_service_agreements", "source_kind": "canonical_web",
                "source_url": "https://example.com/terms", "retrieved_at": "2026-01-01T00:00:00Z",
                "local_path": "", "collection_status": "failed", "final_url": "",
                "content_sha256": "", "failure_reason": "",
            }])
            self.assertTrue(any("failure requires" in item for item in validate(manifest, root)))

    def test_registry_may_contain_unattempted_sources_but_strict_mode_detects_them(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "sources.csv"
            registry = root / "registry.csv"
            row = {
                "company": "Example", "document_title": "Terms", "agreement_type": "terms",
                "contract_category": "technology_service_agreements", "source_kind": "canonical_web",
                "source_url": "https://example.com/terms", "retrieved_at": "2026-01-01T00:00:00Z",
                "local_path": "", "collection_status": "failed", "final_url": "",
                "content_sha256": "", "failure_reason": "HTTP 403",
            }
            self.write_csv(manifest, [row])
            self.write_csv(registry, [row, {**row, "company": "Second", "source_url": "https://example.com/second"}])
            self.assertEqual(validate(manifest, root, registry, check_files=False), [])
            self.assertTrue(validate(manifest, root, registry, check_files=False, require_all_registry_sources=True))


if __name__ == "__main__":
    unittest.main()
