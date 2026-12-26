"""Validate Baseline, Metric and Metric Result contracts."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schema"
EXAMPLES = SCHEMA_DIR / "examples"
CONTRACTS = {
    "baseline": ("baseline.schema.json", "baseline.example.json"),
    "metric": ("metric.schema.json", "metric.example.json"),
    "metric_result": ("metric_result.schema.json", "metric_result.example.json"),
}


class ResearchMetricSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validators = {}
        cls.examples = {}
        for artifact_type, (schema_name, example_name) in CONTRACTS.items():
            schema = json.loads((SCHEMA_DIR / schema_name).read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            cls.validators[artifact_type] = Draft202012Validator(schema)
            cls.examples[artifact_type] = json.loads(
                (EXAMPLES / example_name).read_text(encoding="utf-8")
            )

    def test_all_examples_validate(self):
        for artifact_type, example in self.examples.items():
            with self.subTest(artifact_type=artifact_type):
                errors = list(self.validators[artifact_type].iter_errors(example))
                self.assertEqual(errors, [], "\\n".join(e.message for e in errors))

    def test_all_contracts_reject_unknown_top_level_fields(self):
        for artifact_type, example in self.examples.items():
            candidate = copy.deepcopy(example)
            candidate["untracked_field"] = True
            with self.subTest(artifact_type=artifact_type):
                self.assertTrue(list(self.validators[artifact_type].iter_errors(candidate)))

    def test_baseline_requires_explicit_input_and_output_contracts(self):
        candidate = copy.deepcopy(self.examples["baseline"])
        del candidate["input_contract"]
        self.assertTrue(list(self.validators["baseline"].iter_errors(candidate)))

    def test_metric_requires_reference_policy(self):
        candidate = copy.deepcopy(self.examples["metric"])
        del candidate["reference_standard"]
        self.assertTrue(list(self.validators["metric"].iter_errors(candidate)))

    def test_metric_result_requires_exact_registry_versions(self):
        candidate = copy.deepcopy(self.examples["metric_result"])
        del candidate["metric_ref"]["version"]
        self.assertTrue(list(self.validators["metric_result"].iter_errors(candidate)))
        candidate = copy.deepcopy(self.examples["metric_result"])
        del candidate["baseline_ref"]["version"]
        self.assertTrue(list(self.validators["metric_result"].iter_errors(candidate)))

    def test_metric_result_requires_trial_and_split_provenance(self):
        candidate = copy.deepcopy(self.examples["metric_result"])
        del candidate["trial_id"]
        self.assertTrue(list(self.validators["metric_result"].iter_errors(candidate)))
        candidate = copy.deepcopy(self.examples["metric_result"])
        del candidate["split_manifest_id"]
        self.assertTrue(list(self.validators["metric_result"].iter_errors(candidate)))


if __name__ == "__main__":
    unittest.main()
