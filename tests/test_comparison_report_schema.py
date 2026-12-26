"""Validate the versioned Research Comparison Report contract."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "comparison_report.schema.json"
EXAMPLE = ROOT / "schema" / "examples" / "comparison_report.example.json"


class ComparisonReportSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.example = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_validates(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])

    def test_practical_significance_cannot_be_claimed_without_explicit_assessment(self):
        report = copy.deepcopy(self.example)
        report["results"][0]["practical_significance"] = "significant"
        self.assertTrue(list(self.validator.iter_errors(report)))

    def test_report_does_not_grant_scientific_approval_by_default(self):
        self.assertEqual(self.example["scientific_approval"], "not_approved")

    def test_rejects_missing_failure_accounting(self):
        report = copy.deepcopy(self.example)
        del report["results"][0]["counts"]["failed_candidate_count"]
        self.assertTrue(list(self.validator.iter_errors(report)))


if __name__ == "__main__":
    unittest.main()
