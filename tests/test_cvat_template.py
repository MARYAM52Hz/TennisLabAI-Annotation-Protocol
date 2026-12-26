"""Regression checks for the versioned CVAT label templates."""
import hashlib
import json
import pathlib
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
V1_PATH = ROOT / "cvat" / "project" / "labels.json"
V11_PATH = ROOT / "cvat" / "project" / "labels.v1.1.json"
WEBUI_22_PATH = ROOT / "cvat" / "project" / "labels.webui.operational.22.v1.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_name(labels):
    return {item["name"]: item for item in labels}


class CvatTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v1 = load(V1_PATH)
        cls.v11 = load(V11_PATH)
        cls.old = by_name(cls.v1)
        cls.new = by_name(cls.v11)

    def test_operational_22_point_profile_declares_exact_order(self):
        taxonomy = yaml.safe_load(
            (ROOT / "schema" / "label_schema.yaml").read_text(encoding="utf-8")
        )
        profile = taxonomy["active_annotation_profile"]
        declared = [
            name
            for group in profile["point_groups"].values()
            for name in group
        ]
        expected = [
            "left_elbow", "left_shoulder", "right_shoulder", "right_elbow",
            "left_wrist", "right_wrist", "left_hip", "right_hip",
            "left_knee", "right_knee", "left_ankle", "right_ankle",
            "left_heel", "right_heel", "left_foot_index", "right_foot_index",
            "top_spine", "bottom_spine", "left_index", "left_thumb",
            "right_index", "right_thumb",
        ]
        self.assertEqual(profile["id"], "tennislabai_cvat_player_22_operational_v1")
        self.assertEqual(profile["version"], "1.0.0")
        self.assertEqual(profile["status"], "active_operational_user_confirmed_snapshot_task_match_unverified")
        self.assertEqual(profile["point_count"], 22)
        self.assertEqual(declared, expected)
        self.assertFalse(any("eye" in name or "ear" in name or "mouth" in name or name == "nose"
                             for name in declared))
        self.assertIn("top_spine", declared)
        self.assertIn("bottom_spine", declared)

    def test_user_confirmed_webui_snapshot_matches_operational_22_point_profile(self):
        taxonomy = yaml.safe_load(
            (ROOT / "schema" / "label_schema.yaml").read_text(encoding="utf-8")
        )
        profile = taxonomy["active_annotation_profile"]
        labels = load(WEBUI_22_PATH)
        by_label = by_name(labels)
        actual = [point["name"] for point in by_label["P_player_skeleton"]["sublabels"]]
        declared = [
            name
            for group in profile["point_groups"].values()
            for name in group
        ]
        self.assertEqual(len(labels), 10)
        self.assertEqual(actual, declared)
        self.assertEqual(len(actual), 22)
        self.assertEqual(len(set(actual)), 22)
        self.assertEqual(profile["point_count"], 22)
        self.assertEqual(
            profile["source_config_ref"],
            "cvat/project/labels.webui.operational.22.v1.json",
        )
        self.assertEqual(
            profile["source_config_blob_sha1"],
            "449308093d6be8308c7edbc7f8cf9c1f411fc730",
        )
        raw_config = WEBUI_22_PATH.read_bytes()
        git_blob_payload = (
            b"blob " + str(len(raw_config)).encode("ascii") + b"\\0" + raw_config
        )
        self.assertEqual(
            hashlib.sha1(git_blob_payload).hexdigest(),
            profile["source_config_blob_sha1"],
        )
        self.assertEqual(by_label["R_racket_skeleton"]["type"], "skeleton")
        self.assertEqual(len(by_label["R_racket_skeleton"]["sublabels"]), 10)
        self.assertEqual(len(by_label["C_structured_court"]["sublabels"]), 20)
        # Preserve the full CVAT skeleton graph mapping, including sparse node IDs.
        svg_label_ids = set(
            __import__("re").findall(
                r'data-label-id="(\d+)"',
                by_label["P_player_skeleton"]["svg"],
            )
        )
        self.assertEqual(
            svg_label_ids,
            {str(point["id"]) for point in by_label["P_player_skeleton"]["sublabels"]},
        )

    def test_repository_33_point_template_matches_cvat_labels_exactly(self):
        taxonomy = yaml.safe_load(
            (ROOT / "schema" / "label_schema.yaml").read_text(encoding="utf-8")
        )
        profile = taxonomy["repository_template_profile"]
        actual = [point["name"] for point in self.old["P_player_skeleton"]["sublabels"]]
        declared = [
            name
            for group in profile["point_groups"].values()
            for name in group
        ]
        self.assertEqual(profile["id"], "tennislabai_cvat_player_33_repository_v1")
        self.assertEqual(profile["version"], "1.0.0")
        self.assertEqual(profile["point_count"], 33)
        self.assertEqual(len(actual), 33)
        self.assertEqual(len(set(actual)), 33)
        self.assertEqual(actual, declared)

    def test_v12_replaces_ambiguous_stage_tag_with_explicit_boundary_tags(self):
        v12 = by_name(load(ROOT / "cvat" / "project" / "labels.v1.2.json"))
        self.assertNotIn("E_serve_stage", v12)
        self.assertIn("E_serve_phase_start", v12)
        self.assertIn("E_serve_phase_end", v12)
        for label_name in ("E_serve_phase_start", "E_serve_phase_end"):
            self.assertEqual(v12[label_name]["type"], "tag")
            attrs = {a["name"]: a for a in v12[label_name]["attributes"]}
            self.assertEqual(attrs["phase_type"]["default_value"], "unknown")
            self.assertIn("finish", attrs["phase_type"]["values"])
            self.assertEqual(attrs["player_id"]["default_value"], "unknown")
        self.assertEqual(
            [p["name"] for p in v12["P_player_skeleton"]["sublabels"]],
            [p["name"] for p in self.new["P_player_skeleton"]["sublabels"]],
        )

    def test_v12_preserves_non_temporal_v11_labels(self):
        v12 = by_name(load(ROOT / "cvat" / "project" / "labels.v1.2.json"))
        for name in self.new:
            if name != "E_serve_stage":
                self.assertIn(name, v12)
        self.assertEqual(len(v12), len(self.new) + 1)

    def test_all_v12_label_and_attribute_ids_are_unique(self):
        labels = load(ROOT / "cvat" / "project" / "labels.v1.2.json")
        ids = []
        for label in labels:
            ids.append(label["id"])
            ids.extend(attribute["id"] for attribute in label.get("attributes", []))
            for sublabel in label.get("sublabels", []):
                ids.append(sublabel["id"])
                ids.extend(attribute["id"] for attribute in sublabel.get("attributes", []))
        self.assertEqual(len(ids), len(set(ids)))

    def test_v11_preserves_all_label_names(self):
        self.assertEqual(list(self.old), list(self.new))

    def test_v11_preserves_skeleton_point_names_and_order(self):
        for label_name in ("P_player_skeleton", "R_racket_skeleton", "C_structured_court"):
            old_points = [p["name"] for p in self.old[label_name]["sublabels"]]
            new_points = [p["name"] for p in self.new[label_name]["sublabels"]]
            self.assertEqual(old_points, new_points, label_name)

    def test_expected_landmark_counts(self):
        self.assertEqual(len(self.new["P_player_skeleton"]["sublabels"]), 33)
        self.assertEqual(len(self.new["R_racket_skeleton"]["sublabels"]), 10)
        self.assertEqual(len(self.new["C_structured_court"]["sublabels"]), 20)

    def test_identity_defaults_are_unknown(self):
        for label_name in ("P_player_skeleton", "R_racket_skeleton", "R_racket_face",
                           "B_contact_racket", "M_player_info", "E_serve_stage"):
            attr = next(a for a in self.new[label_name]["attributes"] if a["name"] == "player_id")
            self.assertEqual(attr["default_value"], "unknown")
            self.assertIn("unknown", attr["values"])

    def test_serve_specific_stroke_has_no_forehand_default(self):
        attr = next(a for a in self.new["B_contact_racket"]["attributes"] if a["name"] == "stroke_type")
        self.assertEqual(attr["default_value"], "unknown")
        self.assertEqual(set(attr["values"]), {"serve_flat", "serve_kick", "serve_slice", "unknown"})

    def test_stage_tag_has_unknown_default_and_remains_frame_level(self):
        stage_label = self.new["E_serve_stage"]
        self.assertEqual(stage_label["type"], "tag")
        attr = next(a for a in stage_label["attributes"] if a["name"] == "stage")
        self.assertEqual(attr["default_value"], "unknown")
        self.assertIn("unknown", attr["values"])

    def test_unmeasured_speed_is_not_encoded_as_zero(self):
        attrs = self.new["B_contact_racket"]["attributes"]
        self.assertNotIn("impact_speed_kmh", {a["name"] for a in attrs})

    def test_blur_is_three_valued(self):
        attr = next(a for a in self.new["B_ball"]["attributes"] if a["name"] == "blurred")
        self.assertEqual(attr["input_type"], "select")
        self.assertEqual(set(attr["values"]), {"yes", "no", "unknown"})
        self.assertEqual(attr["default_value"], "unknown")

    def test_exact_frame_is_not_the_default(self):
        for label_name in ("B_contact_racket", "B_contact_ground"):
            attr = next(a for a in self.new[label_name]["attributes"] if a["name"] == "frame_exact")
            self.assertEqual(attr["default_value"], "false")


if __name__ == "__main__":
    unittest.main()
