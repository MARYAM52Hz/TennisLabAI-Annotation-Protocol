# Scientific Benchmark Validation (EM-02D-05)

## Purpose

A Benchmark Validation record evaluates whether a comparison is scientifically interpretable under its declared metric, reference standard, sample design, split, and method applicability. It is not a model score and does not establish that a candidate is better.

## Reference-standard scope

Reference types must match the Metric's accepted reference types and the quantity being evaluated:
- `human_verified_2d` / `adjudicated_2d`: original-image 2D coordinates with an explicit keypoint schema and review/adjudication status. This supports 2D localization only.
- `motion_capture_3d` / `validated_3d_reference`: calibrated 3D coordinates in a declared world frame. This may support 3D accuracy only within the reference's validated scope.
- `synchronized_imu_for_defined_quantity`: sensor calibration, placement and synchronization must be documented, and the metric quantity must be explicitly listed in `supported_quantities`. It is not a universal 3D pose reference.
- A reference marked `none` cannot pass a Metric that requires a reference standard.

## Sample design and leakage

The independent unit is distinct from the number of frames or keypoint observations. For claims about generalization to unseen players, participant-disjoint splitting is expected. The split manifest must be bound to the exact Dataset Snapshot and its leakage checks must pass. Temporal or serve-disjoint splits answer different generalization questions and must be described accordingly.

## Applicability and metric validity

Every arm must be checked against its Baseline applicability (view, serve phase, acquisition track and camera status) and every Metric Result must use the exact Metric/Baseline versions, reference version, Snapshot, Split and Trial declared by the Comparison. A model that does not support a view or recording condition must not be silently included in that stratum.

## Stratified evidence

Report participant counts as well as observation counts. A stratum with many frames but few independent participants is not automatically adequate. Sparse and unclassified strata remain visible and cannot be promoted to confirmatory claims without a prespecified, defensible sample design.

## Decision semantics

Critical failed checks block interpretation. Missing critical checks yield `pending` or `not_assessed`, never an implicit pass. Warnings require explicit limitations. Passing this gate establishes benchmark suitability only; scientific superiority, practical significance and dataset-release approval remain separate human decisions.

## Example

The accompanying example is illustrative. It deliberately contains a sparse subgroup and an unassessed applicability check; it is not an empirical validation.


## Joint-level and robustness coverage

For keypoint-level pose benchmarks, comparisons should preserve the overall model-level estimate and stratified estimates by both joint and view. Recording-condition robustness should be declared separately through available dimensions such as video quality tier, blur level, occlusion level, acquisition track and camera status. These strata answer different questions and should not be collapsed into one aggregate robustness score. Sparse or unclassified groups remain visible; absence of a declared dimension is a limitation, not evidence that the method is robust to that condition.
