"""Validate sidecar research assessment contracts and examples."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "research_assessment.schema.json"
EXAMPLES = [
    ROOT / "schema" / "examples" / "dataset_quality_report.example.json",
    ROOT / "schema" / "examples" / "scientific_validation_report.example.json",
    ROOT / "schema" / "examples" / "research_report_manifest.example.json",
]


class ResearchAssessmentSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.examples = [json.loads(path.read_text(encoding="utf-8")) for path in EXAMPLES]

    def test_all_examples_validate(self):
        for example in self.examples:
            with self.subTest(report_type=example["report_type"]):
                errors = list(self.validator.iter_errors(example))
                self.assertEqual(errors, [], "\n".join(error.message for error in errors))

    def test_quality_report_does_not_require_composite_score(self):
        report = copy.deepcopy(self.examples[0])
        self.assertNotIn("overall_score", report)
        self.assertIn("task_eligibility", report)

    def test_field_quality_does_not_fail_for_missing_imu_by_default(self):
        report = copy.deepcopy(self.examples[0])
        report["task_eligibility"] = [{
            "analysis_type": "2d_pose_trajectory",
            "status": "eligible",
            "reason_codes": [],
            "evidence_refs": [],
            "limitations": []
        }]
        self.assertEqual(list(self.validator.iter_errors(report)), [])

    def test_not_assessed_is_not_a_pass(self):
        report = copy.deepcopy(self.examples[0])
        report["dimensions"][0]["status"] = "not_assessed"
        self.assertEqual(list(self.validator.iter_errors(report)), [])

    def test_rejects_unknown_report_fields(self):
        report = copy.deepcopy(self.examples[0])
        report["untracked_score"] = 0.99
        self.assertTrue(list(self.validator.iter_errors(report)))


if __name__ == "__main__":
    unittest.main()
