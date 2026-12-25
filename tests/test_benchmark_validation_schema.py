"""Tests for the scientific Benchmark Validation contract."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "benchmark_validation.schema.json"
EXAMPLE = ROOT / "schema" / "examples" / "benchmark_validation.example.json"


class BenchmarkValidationSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.example = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_validates(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])

    def test_2d_human_reference_requires_image_coordinates_and_keypoint_schema(self):
        report = copy.deepcopy(self.example)
        report["reference_standard"]["coordinate_space"] = "world_3d"
        self.assertTrue(list(self.validator.iter_errors(report)))

    def test_3d_reference_requires_calibration_and_world_frame(self):
        report = copy.deepcopy(self.example)
        ref = report["reference_standard"]
        ref.update({
            "type": "motion_capture_3d",
            "coordinate_space": "world_3d",
            "calibration_status": "not_assessed",
        })
        self.assertTrue(list(self.validator.iter_errors(report)))

    def test_imu_reference_requires_calibration_sync_and_defined_quantity(self):
        report = copy.deepcopy(self.example)
        ref = report["reference_standard"]
        ref.update({
            "type": "synchronized_imu_for_defined_quantity",
            "coordinate_space": "sensor_frame",
            "calibration_status": "passed",
            "synchronization_status": "not_assessed",
            "sensor_placement": "sacrum",
            "supported_quantities": ["segment_angular_velocity"],
        })
        self.assertTrue(list(self.validator.iter_errors(report)))

    def test_reference_none_is_not_implicitly_promoted(self):
        report = copy.deepcopy(self.example)
        report["reference_standard"].update({
            "type": "none",
            "coordinate_space": "not_applicable",
            "keypoint_schema_id": None,
        })
        self.assertEqual(list(self.validator.iter_errors(report)), [])

    def test_train_test_overlap_is_explicitly_counted(self):
        report = copy.deepcopy(self.example)
        report["sample_design"]["train_test_overlap_count"] = 1
        self.assertEqual(list(self.validator.iter_errors(report)), [])
        self.assertNotEqual(report["decision"]["status"], "passed")

    def test_sparse_stratum_is_not_rewritten_as_adequate(self):
        report = copy.deepcopy(self.example)
        report["sample_design"]["strata"][1]["status"] = "sparse"
        self.assertEqual(list(self.validator.iter_errors(report)), [])
        self.assertEqual(report["sample_design"]["strata"][1]["participant_count"], 3)


if __name__ == "__main__":
    unittest.main()
