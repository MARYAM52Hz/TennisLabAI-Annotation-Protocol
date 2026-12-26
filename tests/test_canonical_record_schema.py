"""Validate the canonical example against the published JSON Schema."""
import copy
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
        self.assertEqual(errors, [], "\n".join(error.message for error in errors))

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

    def test_annotation_profile_provenance_is_validated(self):
        record = copy.deepcopy(self.example)
        profile = record["annotation_profiles"][0]
        self.assertEqual(profile["profile_id"], "tennislabai_cvat_player_33_v1")
        self.assertEqual(profile["version"], "1.0.0")
        self.assertEqual(profile["point_count"], 33)
        self.assertEqual(len(profile["keypoint_names"]), profile["point_count"])
        self.assertEqual(len(profile["keypoint_names"]), len(set(profile["keypoint_names"])))
        self.assertEqual(len(profile["source_config_blob_sha1"]), 40)
        self.assertEqual(len(profile["source_commit"]), 40)
        errors = list(Draft202012Validator(self.schema).iter_errors(record))
        self.assertEqual(errors, [], "\\n".join(error.message for error in errors))

        record["annotation_profiles"][0]["source_config_blob_sha1"] = "not-a-git-blob"
        errors = list(Draft202012Validator(self.schema).iter_errors(record))
        self.assertTrue(errors)

    def test_cvat_source_metadata_is_optional_and_preserved(self):
        record = copy.deepcopy(self.example)
        observation = record["annotations"][0]
        observation["source"]["kind"] = "imported"
        observation["source"]["tool"] = "CVAT"
        observation["review_status"] = "unreviewed"
        observation["source_metadata"] = {
            "format": "CVAT for video 1.1",
            "label": "P_player_skeleton",
            "shape_type": "skeleton",
            "annotation_profile_id": "tennislabai_cvat_player_33_v1",
            "track_attributes": {"player_id": "unknown"},
            "shape_attributes": {"occluded": "1", "outside": "0", "keyframe": "1"}
        }
        errors = list(Draft202012Validator(self.schema).iter_errors(record))
        self.assertEqual(errors, [], "\\n".join(error.message for error in errors))
        self.assertEqual(observation["source_metadata"]["track_attributes"]["player_id"], "unknown")
        self.assertEqual(observation["source_metadata"]["shape_attributes"]["occluded"], "1")
        self.assertEqual(observation["review_status"], "unreviewed")

    def test_cvat_source_metadata_rejects_unmodeled_top_level_fields(self):
        record = copy.deepcopy(self.example)
        record["annotations"][0]["source_metadata"] = {
            "format": "CVAT for video 1.1",
            "untracked_field": "must not silently pass"
        }
        errors = list(Draft202012Validator(self.schema).iter_errors(record))
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
