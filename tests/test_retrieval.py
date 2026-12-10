import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from clausemap.retrieval import build_candidate_pool, stem, tokenize  # noqa: E402
from workbench_fixture import CLAUSE, INTAKE, build_project  # noqa: E402


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.paths = build_project(cls.directory.name)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def pool(self, intake=None, **options):
        return build_candidate_pool(
            self.paths["database"], self.paths["taxonomy"], self.paths["cues"], "limitation_of_liability",
            CLAUSE, intake or INTAKE, manifest_path=self.paths["manifest"], **options,
        )

    def test_natural_language_position_finds_the_closest_clause_first(self):
        pool = self.pool()
        documents = [candidate["document_id"] for candidate in pool["candidates"]]
        self.assertEqual(documents[0], "exec-msa")
        self.assertNotIn("no-liability", documents)
        self.assertEqual([candidate["rank"] for candidate in pool["candidates"]], list(range(1, len(documents) + 1)))
        top = pool["candidates"][0]
        self.assertEqual(top["display_title"], "Acme Hosting Corp — Master Services Agreement")
        self.assertGreater(top["retrieval"]["position_support"], 0)
        self.assertTrue(any("Governing law matches" in reason for reason in top["retrieval"]["reasons"]))

    def test_candidates_carry_the_stored_text_and_offsets(self):
        for candidate in self.pool()["candidates"]:
            canonical = (Path(self.directory.name) / "corpus/canonical" / f"{candidate['document_id']}.txt")
            if canonical.is_file():
                text = canonical.read_text(encoding="utf-8")
                self.assertEqual(text[candidate["start_offset"]:candidate["end_offset"]], candidate["text"])
            self.assertTrue(candidate["span_id"].startswith("span-"))
            self.assertTrue(candidate["source_url"].startswith("https://example.com/"))

    def test_executed_only_policy_is_a_hard_gate(self):
        pool = self.pool(dict(INTAKE, precedent_policy="executed_only"))
        statuses = {candidate["execution_status"] for candidate in pool["candidates"]}
        self.assertLessEqual(statuses, {"executed", "appears_executed_unverified"})
        self.assertEqual(sum(pool["stats"]["excluded"].values()), 2)
        self.assertEqual(pool["precedent_policy"], "executed_only")

    def test_standard_terms_are_labelled_and_never_ranked_first(self):
        pool = self.pool()
        online = next(candidate for candidate in pool["candidates"] if candidate["document_id"] == "online-terms")
        self.assertGreater(online["rank"], 1)
        self.assertTrue(any("online terms" in caution for caution in online["retrieval"]["cautions"]))

    def test_one_source_cluster_cannot_fill_the_pool(self):
        pool = self.pool(per_cluster=1)
        clusters = [candidate["provenance_cluster_id"] for candidate in pool["candidates"]]
        self.assertEqual(len(clusters), len(set(clusters)))
        self.assertIn("exec-msa", [candidate["document_id"] for candidate in pool["candidates"]])
        self.assertNotIn("exec-msa-amended", [candidate["document_id"] for candidate in pool["candidates"]])

    def test_excluded_spans_and_limit_are_respected(self):
        first = self.pool()["candidates"][0]
        pool = self.pool(exclude_span_ids=[first["span_id"]], limit=2)
        self.assertEqual(len(pool["candidates"]), 2)
        self.assertNotIn(first["span_id"], [candidate["span_id"] for candidate in pool["candidates"]])

    def test_thin_evidence_is_reported(self):
        pool = self.pool()
        self.assertEqual(pool["stats"]["eligible_provenance_clusters"], 4)
        self.assertTrue(any("Thin evidence" in warning for warning in pool["warnings"]))

    def test_unknown_category_is_rejected(self):
        with self.assertRaises(ValueError):
            build_candidate_pool(
                self.paths["database"], self.paths["taxonomy"], self.paths["cues"], "not_a_category", CLAUSE, INTAKE,
            )

    def test_stemming_joins_inflected_forms(self):
        self.assertEqual(stem("indemnified"), stem("indemnify"))
        self.assertEqual(stem("liabilities"), stem("liability"))
        self.assertNotIn("the", tokenize("The liability of the Supplier"))


if __name__ == "__main__":
    unittest.main()
