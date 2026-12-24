"""Validate Research Experiment Management contracts and examples."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "research_experiment.schema.json"
EXAMPLES_DIR = ROOT / "schema" / "examples"
EXAMPLE_NAMES = [
    "experiment.example.json",
    "experiment_protocol.example.json",
    "dataset_snapshot.example.json",
    "split_manifest.example.json",
    "run.example.json",
    "trial.example.json",
]


class ResearchExperimentSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)
        cls.examples = [
            json.loads((EXAMPLES_DIR / name).read_text(encoding="utf-8"))
            for name in EXAMPLE_NAMES
        ]

    def test_all_examples_validate(self):
        for example in self.examples:
            with self.subTest(artifact_type=example["artifact_type"]):
                errors = list(self.validator.iter_errors(example))
                self.assertEqual(errors, [], "\\n".join(error.message for error in errors))

    def test_rejects_unknown_top_level_fields(self):
        for example in self.examples:
            candidate = copy.deepcopy(example)
            candidate["untracked_field"] = True
            with self.subTest(artifact_type=example["artifact_type"]):
                self.assertTrue(list(self.validator.iter_errors(candidate)))

    def test_primary_outcome_is_required(self):
        protocol = copy.deepcopy(self.examples[1])
        protocol["outcomes"]["primary"] = []
        self.assertTrue(list(self.validator.iter_errors(protocol)))

    def test_snapshot_requires_content_digest(self):
        snapshot = copy.deepcopy(self.examples[2])
        del snapshot["content_manifest_sha256"]
        self.assertTrue(list(self.validator.iter_errors(snapshot)))

    def test_split_requires_at_least_two_partitions(self):
        split = copy.deepcopy(self.examples[3])
        split["partitions"] = split["partitions"][:1]
        self.assertTrue(list(self.validator.iter_errors(split)))

    def test_run_requires_explicit_code_commit(self):
        run = copy.deepcopy(self.examples[4])
        del run["environment"]["code_commit"]
        self.assertTrue(list(self.validator.iter_errors(run)))

    def test_trial_requires_parent_run_id(self):
        trial = copy.deepcopy(self.examples[5])
        del trial["run_id"]
        self.assertTrue(list(self.validator.iter_errors(trial)))


if __name__ == "__main__":
    unittest.main()
