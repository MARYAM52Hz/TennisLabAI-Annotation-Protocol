"""Tests for the CVAT import-manifest contract."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "cvat_import_manifest.schema.json"
EXAMPLE = ROOT / "schema" / "cvat_import_manifest.example.json"


class CVATImportManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_synthetic_example_validates(self):
        self.assertEqual(list(self.validator.iter_errors(self.example)), [])

    def test_rejects_missing_task_identity(self):
        manifest = copy.deepcopy(self.example)
        del manifest["task_id"]
        self.assertTrue(list(self.validator.iter_errors(manifest)))

    def test_rejects_malformed_export_checksum(self):
        manifest = copy.deepcopy(self.example)
        manifest["annotation_export"]["sha256"] = "not-a-sha256"
        self.assertTrue(list(self.validator.iter_errors(manifest)))

    def test_rejects_malformed_task_configuration_checksum(self):
        manifest = copy.deepcopy(self.example)
        manifest["task_configuration"]["sha256"] = "0" * 40
        self.assertTrue(list(self.validator.iter_errors(manifest)))

    def test_rejects_mismatched_registered_profile_fingerprint_shape(self):
        manifest = copy.deepcopy(self.example)
        manifest["annotation_profile"]["registered_config_blob_sha1"] = "bad"
        self.assertTrue(list(self.validator.iter_errors(manifest)))

    def test_unverified_profile_binding_is_structurally_valid_but_not_accepted(self):
        manifest = copy.deepcopy(self.example)
        manifest["annotation_profile"]["task_config_match"] = "unverified"
        self.assertEqual(list(self.validator.iter_errors(manifest)), [])
        self.assertEqual(manifest["annotation_profile"]["task_config_match"], "unverified")

    def test_rejects_unknown_top_level_fields(self):
        manifest = copy.deepcopy(self.example)
        manifest["invented_provenance"] = True
        self.assertTrue(list(self.validator.iter_errors(manifest)))


if __name__ == "__main__":
    unittest.main()
