"""Schema tests for sample-level Metric Observation Set manifests."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema" / "metric_observation_set.schema.json").read_text(encoding="utf-8"))
EXAMPLE = json.loads((ROOT / "schema" / "examples" / "metric_observation_set.example.json").read_text(encoding="utf-8"))


class MetricObservationSetSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Draft202012Validator.check_schema(SCHEMA)
        cls.validator = Draft202012Validator(SCHEMA)

    def errors(self, candidate):
        return list(self.validator.iter_errors(candidate))

    def test_example_is_valid(self):
        self.assertEqual(self.errors(EXAMPLE), [])

    def test_rejects_unknown_top_level_fields(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["untracked"] = True
        self.assertTrue(self.errors(candidate))

    def test_requires_content_digest_and_record_count(self):
        candidate = copy.deepcopy(EXAMPLE)
        del candidate["sample_set_digest"]
        self.assertTrue(self.errors(candidate))
        candidate = copy.deepcopy(EXAMPLE)
        candidate["observation_count"] = 0
        self.assertTrue(self.errors(candidate))

    def test_identity_fields_must_be_unique(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["identity_fields"].append("joint_id")
        self.assertTrue(self.errors(candidate))

    def test_records_artifact_requires_checksum_and_format(self):
        candidate = copy.deepcopy(EXAMPLE)
        del candidate["records_artifact"]["sha256"]
        self.assertTrue(self.errors(candidate))
        candidate = copy.deepcopy(EXAMPLE)
        candidate["records_artifact"]["format"] = "pickle"
        self.assertTrue(self.errors(candidate))


if __name__ == "__main__":
    unittest.main()
