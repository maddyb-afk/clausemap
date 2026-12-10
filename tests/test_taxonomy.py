import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TaxonomyTests(unittest.TestCase):
    def test_baseline_is_open_versioned_and_has_eighteen_unique_categories(self):
        taxonomy = json.loads((ROOT / "taxonomy/clause-categories.v1.json").read_text(encoding="utf-8"))
        ids = [category["id"] for category in taxonomy["categories"]]
        self.assertEqual(taxonomy["taxonomy_version"], "1.0.0")
        self.assertTrue(taxonomy["open_vocabulary"])
        self.assertEqual(len(ids), 18)
        self.assertEqual(len(set(ids)), 18)

    def test_every_category_has_boundaries_and_attributes(self):
        taxonomy = json.loads((ROOT / "taxonomy/clause-categories.v1.json").read_text(encoding="utf-8"))
        for category in taxonomy["categories"]:
            self.assertTrue(category["definition"])
            self.assertTrue(category["distinguishes_from"])
            self.assertTrue(category["default_attributes"])
            self.assertEqual(category["status"], "baseline")

    def test_indemnity_requires_cap_and_settlement_safeguard_fields(self):
        taxonomy = json.loads((ROOT / "taxonomy/clause-categories.v1.json").read_text(encoding="utf-8"))
        indemnity = next(category for category in taxonomy["categories"] if category["id"] == "indemnification")
        required = {"settlement_control", "settlement_consent", "aggregate_cap", "liability_cap_interaction"}
        self.assertTrue(required.issubset(set(indemnity["default_attributes"])))


if __name__ == "__main__":
    unittest.main()
