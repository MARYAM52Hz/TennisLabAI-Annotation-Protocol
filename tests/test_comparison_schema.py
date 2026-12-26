"""Schema tests for the EM-02D Comparison contract."""
import copy
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema" / "comparison.schema.json").read_text(encoding="utf-8"))
EXAMPLE = json.loads((ROOT / "schema" / "examples" / "comparison.example.json").read_text(encoding="utf-8"))


class ComparisonSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Draft202012Validator.check_schema(SCHEMA)
        cls.validator = Draft202012Validator(SCHEMA)

    def errors(self, candidate):
        return list(self.validator.iter_errors(candidate))

    def test_planned_example_is_valid(self):
        self.assertEqual(self.errors(EXAMPLE), [])

    def test_rejects_unknown_top_level_fields(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["untracked"] = True
        self.assertTrue(self.errors(candidate))

    def test_requires_at_least_two_arms(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["arms"] = candidate["arms"][:1]
        self.assertTrue(self.errors(candidate))

    def test_requires_exactly_one_reference_arm(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["arms"][1]["role"] = "reference"
        self.assertTrue(self.errors(candidate))
        candidate["arms"][1]["role"] = "candidate"
        candidate["arms"][0]["role"] = "candidate"
        self.assertTrue(self.errors(candidate))

    def test_planned_comparison_cannot_contain_results(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["results"] = [{"status": "computed"}]
        self.assertTrue(self.errors(candidate))

    def test_computed_comparison_requires_results_and_provenance(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["status"] = "computed"
        candidate["results"] = []
        candidate["computation"] = {
            "code_repository": "MARYAM52Hz/TennisLabAI",
            "code_commit": "a" * 40,
            "computed_at": "2026-12-25T00:00:00Z"
        }
        self.assertTrue(self.errors(candidate))
        candidate["results"] = [{
            "reference_arm_id": "vitpose",
            "candidate_arm_id": "joint_fusion",
            "stratum": {},
            "matched_sample_count": 10,
            "valid_pair_count": 10,
            "excluded_reference_count": 0,
            "excluded_candidate_count": 0,
            "not_evaluated_reference_count": 0,
            "not_evaluated_candidate_count": 0,
            "invalid_reference_count": 0,
            "invalid_candidate_count": 0,
            "unmatched_reference_count": 0,
            "unmatched_candidate_count": 0,
            "failed_reference_count": 0,
            "failed_candidate_count": 0,
            "participant_count": 2,
            "effect_estimate": 0.1,
            "uncertainty": {"method": "cluster_bootstrap", "confidence_level": 0.95, "lower": 0.0, "upper": 0.2},
            "p_value": 0.04,
            "adjusted_p_value": 0.08,
            "effect_size": 0.3,
            "status": "computed"
        }]
        self.assertEqual(self.errors(candidate), [])

    def test_pairing_keys_must_be_unique(self):
        candidate = copy.deepcopy(EXAMPLE)
        candidate["pairing"]["key_fields"].append("joint_id")
        self.assertTrue(self.errors(candidate))

    def test_failure_policy_must_be_explicit(self):
        candidate = copy.deepcopy(EXAMPLE)
        del candidate["pairing"]["failed_prediction_policy"]
        self.assertTrue(self.errors(candidate))


if __name__ == "__main__":
    unittest.main()
