# Changelog

This changelog records protocol artifacts and schema milestones. It does not imply that every planned processing or validation component is implemented.

## Unreleased — canonical record draft 0.1.0 / CVAT template v1.1 proposal

- Add a versioned Canonical Research Record JSON Schema.
- Add illustrative Field and Laboratory records.
- Add optional, typed per-observation CVAT source metadata to preserve original labels, shape types, track attributes, and shape attributes without conflating them with canonical semantics.
- Add regression tests for imported/unreviewed defaults and strict source-metadata validation.
- Separate interval serve phases from instantaneous events.
- Clarify that CVAT video tags are frame-level and do not encode phase intervals; preserve raw frame tags and require an explicit interval-mapping policy.
- Document CVAT taxonomy differences and legacy export mappings.
- Clarify that IMU is optional for Field acquisition and represented as an independent sensor stream.
- Add `cvat/project/labels.v1.1.json` as a proposed versioned template.
- Preserve all v1 label names and skeleton landmark names/order in v1.1.
- Replace misleading attribute defaults with neutral `unknown` values where appropriate, including the `E_serve_stage.stage` frame-tag selector.
- Restrict serve `stroke_type` options to serve categories.
- Remove the ambiguous numeric-zero impact-speed field from the v1.1 template; measured speed belongs in a separately specified measurement field with units and provenance.
- Add regression tests for v1-to-v1.1 structural compatibility and neutral-default semantics.
- Add `cvat/project/labels.v1.2.json` as a separate proposal replacing the ambiguous frame-level `E_serve_stage` tag with paired `E_serve_phase_start` and `E_serve_phase_end` tags.
- Define half-open phase intervals from actual presentation timestamps and reject incomplete, duplicate, overlapping or out-of-order boundary pairs.
- The active `labels.json` and v1.1 proposal remain unchanged; v1.2 is not yet validated through a live CVAT import/export cycle.

## Unreleased — annotation profile provenance

- Add a record-level `annotation_profiles` registry with immutable profile ID/version, CVAT configuration path, Git blob SHA-1 and source commit.
- Add optional `source_metadata.annotation_profile_id` to link each imported player-keypoint observation to its declared profile.
- Preserve the checked-in 33-point CVAT repository template as `tennislabai_cvat_player_33_repository_v1` version `1.0.0`; it is not the currently confirmed operational Web UI profile. The operational profile is separately documented as 22 points pending capture and checksum registration of the exact Web UI configuration.
- Preserve backward compatibility for existing records that do not yet carry annotation-profile provenance.

## 1.0 — initial protocol prototype

- Add the conceptual annotation taxonomy.
- Add the CVAT project label configuration.
- Add the frame-level Gold Record prototype and initial architecture documentation.

## Unreleased — research assessment contracts

- Add a versioned sidecar JSON Schema for dataset quality reports, scientific validation reports and reproducible research-report manifests.
- Add illustrative examples and schema tests for all three artifact types.
- Define task-specific eligibility separately from quality dimensions; missing or not-assessed evidence is never treated as a pass.
- Explicitly avoid a composite dataset-quality score and keep schema conformance distinct from scientific validity.
- Preserve the Canonical Research Record v0.1.0 and active CVAT labels unchanged; the new reports are linked sidecar artifacts.


## Unreleased — research experiment management contracts

- Add a framework-agnostic schema covering Experiment, Experiment Protocol, Dataset Snapshot, Split Manifest, Run and Trial.
- Add six illustrative examples, strict schema tests and documentation.
- Separate immutable dataset identity from split allocation and separate computational Run status from scientific approval.


## Unreleased — baseline, metric and metric-result contracts (EM-02)

- Add independent, versioned schemas for Baseline definitions, Metric definitions and provenance-linked Metric Results.
- Add illustrative pose-estimation Baseline, 2D keypoint localization Metric and explicitly not-assessed Metric Result examples.
- Require exact registry versions and explicit Trial, Dataset Snapshot, Split Manifest and reference provenance in Metric Results.
- Document scientific interpretation safeguards and distinguish schema validity from scientific validity.

## Unreleased — research comparison contract (EM-02D-01)

- Add a versioned Comparison artifact for two or more Baselines, with exactly one computational reference arm and one or more candidate arms.
- Pin exact Metric, Baseline, Run, Trial, Metric Result, Dataset Snapshot, Split and partition references.
- Declare pairing identity, unmatched-sample policy, failed-prediction policy, estimand, aggregation unit, statistical method, resampling unit and multiple-comparison policy.
- Support stratified comparisons by joint, view, serve phase, video quality, acquisition track and camera status.
- Add an illustrative planned comparison, documentation and schema regression tests.
- The schema defines a contract only; it does not calculate statistics, validate scientific assumptions or approve conclusions.

- Add a Metric Observation Set manifest for immutable sample-level values and identity keys, normally backed by Parquet.
- Allow Metric Results to link an exact Metric Observation Set version; require Comparison arms to declare the corresponding observation-set IDs.
- Preserve failed and unevaluated samples as explicit rows so paired comparisons cannot silently become complete-case comparisons.

- Add a versioned Research Comparison Report schema, illustrative example and regression tests; separate metric-direction reading, statistical evidence, practical significance and human scientific approval.

- Add a dedicated Scientific Benchmark Validation schema, example, documentation and tests covering reference scope, 2D/3D coordinate requirements, IMU calibration/synchronization, split leakage, independent sample units and sparse strata.


## Unreleased — human reference standard qualification

- Add a versioned Reference Standard Qualification schema for human 2D reference data in original-image pixel coordinates.
- Record independent, blinded annotation sets, sampling strata, annotator training provenance, agreement measures, adjudication, unresolved observations and uncertainty assessment.
- Require predeclared acceptance criteria and an explicit, scope-limited qualification decision; no universal numeric agreement thresholds are imposed.
- Add an intentionally `not_assessed` schema fixture and regression tests. This is a data contract, not evidence that any project reference set has been qualified.


## Unreleased — architecture alignment

- Clarify that this repository owns annotation semantics, CVAT mappings, and framework-agnostic canonical research-record contracts.
- Separate Protocol contract ownership from TennisLabAI runtime responsibilities such as model lifecycle, inference, and workflow orchestration.
- Document field/laboratory modality boundaries, observation and review semantics, phase/event distinctions, calibration limits, and structural-validation claims boundaries.


## Unreleased — anatomy-informed pose annotation and operational profile clarification

- Record the user-confirmed operational CVAT Web UI player skeleton as an ordered 22-point profile with 18 core body/foot/spine points and four hand points; facial landmarks are out of scope for the current serve task.
- Distinguish the operational 22-point profile from the checked-in 33-point repository template. The checked-in `cvat/project/labels.json` is not silently rewritten. The user-provided 22-point Web UI configuration snapshot is preserved as `cvat/project/labels.webui.operational.22.v1.json` and pinned by Git blob SHA-1; equality with a live task configuration remains unverified.
- Preserve `top_spine` and `bottom_spine` as approximate upper/lower trunk-axis landmarks; permit anatomy-informed estimates with explicit provenance and uncertainty.
- Define evidence and review semantics for difficult/occluded shoulder and hip landmarks, including multi-model proposals, image evidence, temporal context, anatomical constraints, optional synchronized views/sensors, human adjudication, and abstention when not identifiable.
- Require per-joint/per-frame model selection or validated fusion; model disagreement triggers review and is not resolved by default coordinate averaging.
- Distinguish direct observations, human estimates, model estimates, temporal interpolation, derived biomechanical quantities, and human-corrected estimates.
- Add validation requirements for independent reference data, uncertainty calibration, difficult-condition strata, and explicit target-measurement scope.
- These are protocol requirements and design boundaries; they do not claim that the multi-evidence estimator or sensor-fusion implementation is already available or validated.
