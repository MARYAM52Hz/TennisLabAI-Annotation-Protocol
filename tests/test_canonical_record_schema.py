"""Validate the canonical example against the published JSON Schema."""
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "canonical_research_record.schema.json"
EXAMPLE_PATH = ROOT / "schema" / "canonical_research_record.example.json"
LAB_EXAMPLE_PATH = ROOT / "schema" / "canonical_research_record.laboratory.example.json"


class CanonicalRecordSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.example = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        cls.lab_example = json.loads(LAB_EXAMPLE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)

    def test_example_validates(self):
        errors = sorted(
            Draft202012Validator(self.schema).iter_errors(self.example),
            key=lambda error: list(error.absolute_path),
        )
        self.assertEqual(
            errors, [],
            "\n".join(error.message for error in errors),
        )

    def test_laboratory_example_validates(self):
        errors = sorted(
            Draft202012Validator(self.schema).iter_errors(self.lab_example),
            key=lambda error: list(error.absolute_path),
        )
        self.assertEqual(errors, [], "\\n".join(error.message for error in errors))

    def test_field_record_does_not_require_imu(self):
        self.assertEqual(self.example["acquisition_session"]["acquisition_mode"], "field")
        self.assertNotIn("imu_streams", self.example)

    def test_laboratory_record_has_independent_video_and_imu_streams(self):
        self.assertEqual(self.lab_example["acquisition_session"]["acquisition_mode"], "laboratory")
        self.assertEqual(len(self.lab_example["video_streams"]), 2)
        self.assertEqual(len(self.lab_example["imu_streams"]), 1)
        self.assertEqual(self.lab_example["video_streams"][0]["timing"]["synchronization_group_id"], "lab-sync-002")

    def test_contact_is_an_event_not_a_phase(self):
        self.assertEqual(self.example["events"][0]["event_type"], "racket_ball_contact")
        self.assertNotEqual(self.example["phases"][0]["phase_type"], "contact")


if __name__ == "__main__":
    unittest.main()
