import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]


class SchemaTests(unittest.TestCase):
    def schemas_and_registry(self):
        paths = sorted((ROOT / "schemas").glob("*.schema.json"))
        schemas = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
        registry = Registry().with_resources(
            (schema["$id"], Resource.from_contents(schema)) for schema in schemas
        )
        return paths, schemas, registry

    def test_all_json_schemas_pass_the_draft_2020_12_metaschema(self):
        paths, schemas, _ = self.schemas_and_registry()
        self.assertGreaterEqual(len(paths), 10)
        for path in paths:
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertTrue(payload["$id"])
            self.assertEqual(payload["type"], "object")
            Draft202012Validator.check_schema(payload)

    def test_checked_in_demo_and_taxonomy_validate(self):
        _, schemas, registry = self.schemas_and_registry()
        by_title = {schema["title"]: schema for schema in schemas}
        fixtures = {
            "ClauseMap clause taxonomy": ROOT / "taxonomy/clause-categories.v1.json",
            "ClauseMap prepared confidential matter": ROOT / "demo/prepared-matter.json",
            "ClauseMap provisional model analysis": ROOT / "demo/model-analysis.json",
            "ClauseMap negotiation playbook": ROOT / "playbooks/demo-assignment-customer.v1.json",
            "ClauseMap finalized recommendation": ROOT / "demo/output/recommendation.json",
            "ClauseMap recommendation sources": ROOT / "demo/output/sources.json",
            "ClauseMap review log": ROOT / "demo/output/review_log.json",
            "ClauseMap lawyer evaluation label": ROOT / "eval/annotation-template.json",
        }
        for title, path in fixtures.items():
            instance = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator(by_title[title], registry=registry).validate(instance)

    def test_development_cases_and_draft_labels_validate(self):
        _, schemas, registry = self.schemas_and_registry()
        by_title = {schema["title"]: schema for schema in schemas}
        directories = {
            "ClauseMap evaluation case": ROOT / "eval/cases/development",
            "ClauseMap lawyer evaluation label": ROOT / "eval/labels/development",
        }
        for title, directory in directories.items():
            paths = sorted(directory.glob("*.json"))
            self.assertEqual(len(paths), 18)
            validator = Draft202012Validator(by_title[title], registry=registry)
            for path in paths:
                validator.validate(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
