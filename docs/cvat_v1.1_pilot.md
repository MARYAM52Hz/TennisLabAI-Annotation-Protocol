# CVAT v1.1 pilot and acceptance checklist

## Purpose

Validate the proposed `cvat/project/labels.v1.1.json` in a separate CVAT project before using it for production annotation. This pilot is designed to detect import/export and attribute-serialization issues; it is not a model-accuracy or inter-annotator-reliability study.

## Safety and version isolation

- Do not modify the active project or overwrite its labels.
- Create a new, clearly named project, e.g. `Tennis Serve — Protocol v1.1 Pilot`.
- Import `cvat/project/labels.v1.1.json` as the project's label configuration.
- Record CVAT server version, project creation date, template file SHA/commit, and the original video file checksum.
- Use a short copy or a dedicated test clip. Do not use the only copy of a production video.
- Export the task before and after annotation; retain both the project configuration and exported CVAT XML/ZIP.

## Minimum pilot coverage

The test task should include at least:
1. One player skeleton with all 33 keypoints represented in the task configuration.
2. One racket skeleton with 10 keypoints and one racket-face ellipse.
3. At least one ball ellipse and one ball-centre point.
4. One racket-contact point and one ground-contact point.
5. One court skeleton with 20 keypoints.
6. Player metadata and at least two frame-level serve-stage tags; verify the stage selector defaults to `unknown`. These tags label individual frames and do not define interval boundaries.
7. Attribute values explicitly set to both a known value and `unknown`.
8. A visible, occluded, outside, and intentionally unannotated keypoint example where the CVAT UI/export supports the distinction.

## Import checks

- CVAT accepts the JSON without manual edits.
- All 10 label names appear exactly once.
- Skeletons expose the expected point names and order: player 33, racket 10, court 20.
- Attribute controls expose the intended choices, including `unknown` as the default for the `E_serve_stage.stage` selector.
- `E_serve_stage` is treated as a frame-level tag; the pilot must not interpret a single tag as a canonical phase interval.
- Neutral defaults are displayed as `unknown` for player identity, skill/handedness, grip, spin, serve type, ball state, blur and contact-zone fields.
- Numeric impact speed is not offered as an annotation attribute in v1.1.
- The contact frame exactness default is false.

## Export checks

After creating the pilot annotations, export CVAT for video 1.1 and inspect the XML:
- Label names and skeleton point names survive round-trip.
- Attribute values survive exactly, including `unknown`.
- `frame_exact=false` is serialized as false, not omitted or inverted.
- Ball blur uses the selected three-valued state consistently.
- Track IDs, frame numbers, and timestamps are retained.
- Visible/occluded/outside flags remain distinguishable.
- No v1.1 attribute is silently replaced by a v1 default.
- Parser import does not silently discard the new `unknown` values.

## Acceptance criteria

Accept v1.1 for a controlled rollout only if:
- CVAT import succeeds without editing the JSON by hand.
- All label and keypoint names/counts match the versioned file.
- Attribute options/defaults are correct in the UI.
- Export preserves the expected values and geometry.
- The TennisLabAI parser reads the export without exceptions and preserves unknown/visibility states.
- A human reviewer confirms the exported XML matches the annotations shown in CVAT.

If any check fails, keep v1.1 as a proposal, fix the template or parser, increment the template version if semantics change, and repeat the pilot. Do not replace v1 or migrate existing projects until acceptance is documented.

## What this pilot does not establish

A successful round-trip does not establish annotation accuracy, biomechanical validity, inter-rater reliability, moving-camera calibration, or IMU synchronization. Those require separate validation protocols.
