# Canonical research data contract (draft 0.1.0)

## Purpose

This document defines the shared research record consumed by TennisLabAI and produced by annotation/acquisition workflows. It is a versioned interchange contract, not a claim that every field is already populated by the current CVAT project or processing pipeline.

The machine-readable contract is in [`canonical_research_record.schema.json`](../schema/canonical_research_record.schema.json); a minimal field-acquisition example is in [`canonical_research_record.example.json`](../schema/canonical_research_record.example.json).

## Record granularity

One canonical record represents one serve attempt. The acquisition session groups multiple serves from the same capture session; each record has a stable `record_id` and an explicit `serve_windows` interval for every included video stream. Timestamps remain relative to the source stream's declared timebase. If an input clip contains several serves, create one record per serve while retaining the shared session and media references.

## Acquisition modes

- **Field:** ordinary user-submitted footage. One camera, unknown camera parameters, no IMU and incomplete court visibility are valid conditions. Missing modalities must be represented as absent, not fabricated or treated as automatic failure.
- **Laboratory:** controlled capture may include multiple cameras, IMUs, calibration targets and synchronization signals. Sensor streams remain independent records with their own clocks, calibration and uncertainty.

Both modes use the same annotation/event vocabulary. Acquisition mode and stream provenance remain explicit.

## Observation and provenance rules

1. Original media is immutable. Preprocessed media is a derivative linked by hashes, operation parameters and coordinate transforms.
2. Image coordinates refer to the original image unless the coordinate space explicitly says otherwise. Store image dimensions with pixel coordinates.
3. Every observation carries its own source and review state. A model prediction, human annotation, correction, interpolation and rule-based estimate are not interchangeable.
4. Corrections link to the observation they supersede. Preserve the earlier observation and record the edit in provenance history.
5. Distinguish `visible`, `occluded`, `outside`, `uncertain` and `not_annotated`. A missing point is not automatically (0,0).
6. Confidence is optional and must identify its semantics. Do not equate model confidence with annotation correctness or inter-rater reliability.
7. IMU is a separate time series. Record sensor identity, body segment, sampling rate, clock relationship, synchronization method and uncertainty. Do not require IMU for Field records.
8. Events are instantaneous or point-timed observations (e.g. racket-ball contact); phases are intervals. Contact is not a phase.
9. Court calibration records distinguish observed correspondences from geometrically inferred and unresolved evidence. A failed or ambiguous calibration is a valid result.
10. A homography maps points on the court plane only. It must not be used to claim metric 3D coordinates for elevated body joints, racket or ball.
11. Player-keypoint observations retain an explicit `annotation_profile_id` in CVAT source metadata. The record-level `annotation_profiles` registry pins the profile ID/version, CVAT configuration path, Git blob SHA-1 and source commit. The exporter requires the caller to identify the profile; it must not infer one from the number or names of observed points.
12. The currently confirmed operational CVAT Web UI player profile is a 22-point profile: 18 core body/foot/spine points plus four hand points, with no facial landmarks. Its ordered names and annotation semantics are documented in [CVAT mapping](cvat_mapping.md) and [the anatomy-informed pose policy](anatomy_informed_pose_annotation.md). A user-provided snapshot of the current Web UI configuration is now committed and pinned by Git blob SHA-1 in `schema/label_schema.yaml`. This establishes provenance for the supplied snapshot, but not independent equality with a live CVAT task configuration. An importer may use the pinned snapshot as the registered source profile only when the task-level configuration is separately retrieved and matched; otherwise task-config match status remains unverified. The checked-in `cvat/project/labels.json` and the existing 33-point example profile describe a separate repository template snapshot; they are not evidence that the operational Web UI currently uses 33 points. Historical exports and derived projections must retain distinct profile IDs and source lineage.

## Calibration and uncertainty

Store calibration per video stream and per validity interval. Where available, retain camera intrinsics, distortion coefficients and extrinsics alongside the image-to-court homography. For moving cameras, a single session-wide homography is not assumed. Preserve the estimated image-to-court transform, correspondences, reprojection errors and uncertainty. If a valid transform cannot be supported by evidence, set status to `failed` or `provisional`; do not emit deceptively precise world coordinates.

## Compatibility and migration

The existing `gold_record.example.json` is retained as a historical prototype. It is not silently reinterpreted as a complete canonical record. Existing CVAT labels and legacy pickle exports remain source-specific formats until explicit adapters map them to this contract.

The protocol's current CVAT configuration and the TennisLabAI serve-reel parser are not yet fully aligned: the CVAT skeleton includes 33 keypoints, while the current downstream parser uses an 18-joint subset. This draft contract does not erase that mismatch; adapter tests must make the selected subset and any dropped fields explicit.

## Versioning

- Patch: editorial clarifications with no structural change.
- Minor: backward-compatible optional fields or enum extensions.
- Major: incompatible changes to required fields, semantics or coordinate conventions.

A record must declare `schema_version`. Consumers must reject unsupported major versions rather than silently reinterpret them.

## Validation

The example record is checked against the JSON Schema in the repository's automated test suite. A schema-valid record is structurally valid; it is not, by itself, evidence that the underlying annotation or measurement is scientifically correct.


### Ordered keypoint profile contract

Each registered player annotation profile declares both `point_count` and an ordered, unique `keypoint_names` array copied from the exact CVAT skeleton configuration. Consumers must verify that the count matches the array length, reject unknown names, and preserve the declared order. Missing points in an individual frame remain valid and are not synthesized. The profile's configuration blob SHA-1 must be explicitly supplied by the importer and match the registered profile; the parser must not infer a profile from a partial set of observed points.


## Anatomy-informed pose and difficult joints

The project permits approximate anatomy-informed placement of `top_spine` and `bottom_spine`; these points represent a sparse trunk/spinal axis and do not require vertebra-by-vertebra annotation. Shoulder and hip landmarks may be partially or fully occluded during complex serve motion. Their location may be estimated only when supported by declared image, temporal, anatomical, multi-model, additional-view, or valid laboratory-sensor evidence. Direct observation, human estimate, model estimate, temporal interpolation, derived biomechanical quantity, and human correction must remain distinct in provenance. Model disagreement is a review signal; automatic coordinate averaging is not the default. If no defensible location exists, retain an unresolved/not-identifiable state rather than fabricate precision. See [Anatomy-informed pose annotation and joint review policy](anatomy_informed_pose_annotation.md) for the complete workflow and validation requirements.