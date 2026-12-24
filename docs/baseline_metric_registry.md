# Baseline, Metric and Metric Result Registry

This document defines the EM-02 evaluation contracts. The registries are framework-agnostic and are separate from Experiment execution records.

## Entity boundaries

- **Baseline** is a versioned method definition: algorithm/model, exact implementation and weights, input/output contracts, preprocessing, applicability and known limitations. A model name alone is not a reproducible baseline.
- **Metric** is a versioned scientific measurement definition: formula, unit, direction, aggregation, required inputs/reference, validity conditions, missing-data policy and uncertainty policy.
- **Metric Result** is an immutable result for one exact Baseline and Metric version in one Trial, Dataset Snapshot and Split Manifest. It records sample accounting, reference provenance and computation provenance.

The contracts are maintained separately:
- [Baseline schema](../schema/baseline.schema.json)
- [Metric schema](../schema/metric.schema.json)
- [Metric Result schema](../schema/metric_result.schema.json)

Illustrative records are in [schema/examples](../schema/examples).

## Reproducibility rules

1. Baseline and Metric definitions are immutable once referenced by a completed Run. A change to weights, preprocessing, formula, validity conditions or missing-data policy creates a new version.
2. Every Metric Result identifies exact Baseline and Metric versions; mutable names or aliases are insufficient.
3. Every result is bound to an Experiment, Run, Trial, Dataset Snapshot and Split Manifest. A result cannot silently aggregate across folds or snapshots.
4. The evaluated sample unit and count are explicit. Keypoint observations, frames, serves and participants are not interchangeable sample units.
5. Valid and excluded observations are both reported. Exclusion reasons must remain inspectable; missing observations are not silently discarded.
6. Reference type and version are explicit. A 2D human-reviewed reference does not establish 3D accuracy; an IMU reference applies only to quantities supported by sensor placement, calibration and synchronization.
7. Confidence intervals and uncertainty summaries are recorded only when computed. Null is not a zero estimate.
8. A schema-valid Metric Result is not automatically scientifically valid or approved.

## Scientific interpretation safeguards

- 2D keypoint localization error is reported in image pixels (or a separately specified normalized unit); it is not MPJPE.
- MPJPE requires valid 3D reference coordinates, a declared coordinate frame and an explicit alignment policy.
- PCK/OKS require a versioned threshold and normalization/area definition.
- Temporal smoothness is a diagnostic, not proof of accuracy.
- ICC must identify its model, design and unit of analysis. Bland–Altman analysis assesses agreement, not correlation.
- Raw confidence values from different models are not directly comparable without calibration.
- Participant/serve clustering must be respected in uncertainty estimation; frames within a video are not independent experimental units by default.

## Validation boundary

JSON Schema checks each artifact independently. TennisLabAI performs cross-artifact checks for registry versions, Run/Trial/Snapshot/Split links, metric-reference compatibility, sample accounting, units, and status-dependent result requirements. Metric computation and scientific approval are separate responsibilities and are not implemented by these contracts alone.
