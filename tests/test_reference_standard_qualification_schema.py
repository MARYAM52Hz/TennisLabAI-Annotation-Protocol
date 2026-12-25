"""Tests for the human 2D Reference Standard Qualification contract."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "reference_standard_qualification.schema.json"
EXAMPLE = ROOT / "schema" / "examples" / "reference_standard_qualification.example.json"


class ReferenceStandardQualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.example = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_validates_as_not_assessed_fixture(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])
        self.assertEqual(self.example["qualification"]["status"], "not_assessed")

    def test_qualified_reference_requires_completed_agreement_analysis(self):
        record = copy.deepcopy(self.example)
        record["qualification"]["status"] = "qualified"
        record["sampling"]["double_annotated_count"] = 1
        record["agreement_analysis"]["status"] = "not_assessed"
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_qualified_reference_requires_double_annotation(self):
        record = copy.deepcopy(self.example)
        record["qualification"]["status"] = "qualified"
        record["sampling"]["double_annotated_count"] = 0
        record["agreement_analysis"].update({
            "status": "completed",
            "measures": [{
                "measure_id": "joint_disagreement_px",
                "measure_type": "mean_euclidean_distance",
                "method": "paired coordinate distance",
                "estimate": 3.2,
                "unit": "pixel",
                "sample_count": 100,
                "scope": {"view": "side", "joint_or_label": "right_wrist"},
                "confidence_interval": None,
                "limitations": []
            }]
        })
        record["adjudication"]["status"] = "not_required"
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_independent_annotation_sets_cannot_be_marked_non_independent(self):
        record = copy.deepcopy(self.example)
        record["annotation_sets"][0]["independent"] = False
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_annotation_sets_must_be_blinded_to_each_other(self):
        record = copy.deepcopy(self.example)
        record["annotation_sets"][1]["blinded_to_other_annotations"] = False
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_reference_coordinates_must_remain_original_image_pixels(self):
        record = copy.deepcopy(self.example)
        record["reference_standard"]["coordinate_space"] = "processed_image_pixels"
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_2d_keypoint_reference_requires_a_keypoint_schema(self):
        record = copy.deepcopy(self.example)
        record["reference_standard"]["scope"] = ["keypoints_2d"]
        record["reference_standard"]["keypoint_schema_id"] = None
        self.assertTrue(list(self.validator.iter_errors(record)))

    def test_qualified_with_limitations_can_retain_explicit_partial_analysis(self):
        record = copy.deepcopy(self.example)
        record["qualification"]["status"] = "qualified_with_limitations"
        record["sampling"]["double_annotated_count"] = 1
        record["agreement_analysis"].update({
            "status": "partial",
            "measures": [{
                "measure_id": "joint_disagreement_px",
                "measure_type": "median_euclidean_distance",
                "method": "paired coordinate distance",
                "estimate": 4.1,
                "unit": "pixel",
                "sample_count": 50,
                "scope": {"view": "side", "joint_or_label": "right_wrist"}
            }]
        })
        record["adjudication"]["status"] = "completed"
        self.assertEqual(list(self.validator.iter_errors(record)), [])


if __name__ == "__main__":
    unittest.main()
