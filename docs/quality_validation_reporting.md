# Dataset quality, scientific validation and research reporting

Status: draft implementation contract (v1.0.0). These contracts describe report artifacts; they do not imply that any dataset, model, annotation or biomechanical metric has passed scientific validation.

## Design boundary

The Canonical Research Record remains the source-linked record for one serve attempt. Quality assessments, validation results and research-report manifests are separate, versioned artifacts that reference records, streams, datasets and upstream artifacts by stable IDs and optional checksums. Do not embed large reports or derived trajectories into the canonical record.

The machine-readable sidecar contract is `schema/research_assessment.schema.json`. It accepts three report types: `dataset_quality`, `scientific_validation` and `research_report_manifest`.

## Dataset quality

Quality is assessed at asset, stream, record, participant, session, dataset or analysis scope. Dimensions are independent: acquisition, image, temporal, annotation, geometry, reconstruction, biomechanical, provenance and integrity.

Each dimension records a status, checks, reason codes, evidence references and limitations. Task eligibility is separate from dimension status and must be stated for a named analysis type. For example, a record may be eligible for 2D pose trajectories but ineligible for multi-view 3D reconstruction.

Do not calculate or publish a single composite quality score in v1. Missing modalities are not automatically failures: IMU absence is not a Field-acquisition defect. A quality engine reports evidence and eligibility; it does not edit annotations or infer scientific approval.

## Scientific validation

Validation scopes are separate: 2D pose, 3D pose, event timing, biomechanical metric, calibration, model benchmark and annotation reliability. Every report identifies the target, method/version, reference standard, sample unit and size, metrics, decision criteria, limitations and input artifacts.

A schema-valid report is not proof of scientific validity. A validation decision must be based on declared criteria and suitable reference evidence. If no independent reference exists, state that explicitly; do not relabel model output as ground truth. Report metric units and sample sizes, and include confidence intervals where available.

Dataset splits should be participant-disjoint when the research question requires generalization to unseen participants. State the split policy and whether participant separation was enforced.

## Research report manifest

The manifest is a reproducibility index, not an automatically generated manuscript. It records the research question, dataset snapshot, source-code commit, Protocol commit/schema version, model runs, preprocessing, calibration, quality and validation reports, inclusion/exclusion decisions and limitations.

Do not put participant names, contact details or other direct identifiers in report manifests. Use pseudonymous IDs and keep identity linkage under the study's access-control policy. A release status is metadata, not an authorization mechanism; actual publication requires the study's consent, privacy and governance checks.

## Status semantics

- `passed`: the declared check/validation criteria passed for the stated scope.
- `passed_with_limitations`: criteria passed only within explicitly recorded limitations.
- `pending`: assessment is planned or awaiting evidence.
- `failed`: criteria failed.
- `not_assessed`: no assessment was performed.
- `not_applicable`: the dimension or modality does not apply to this target.

Never convert `not_assessed` into `passed`. Keep automated review, human verification and scientific approval distinct.

## Compatibility

This is a sidecar contract. It does not change Canonical Research Record schema version 0.1.0 or the active CVAT labels. A future canonical-record link field should be introduced only with an explicit schema-version decision and migration tests.
