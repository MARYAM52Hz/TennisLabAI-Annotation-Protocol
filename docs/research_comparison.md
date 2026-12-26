# Research Comparison Contract (EM-02D)

## Purpose

A Comparison is a versioned analysis artifact that relates two or more Baselines through their exact Trial-specific Metric Results. It is not a Metric Result and does not imply scientific approval.

## Core rules

- Every arm pins a versioned Baseline, Run, Trial set and exact Metric Result IDs.
- Exactly one arm is designated `reference`; all other arms are `candidate`. This is a computational contrast reference, **not** a ground-truth reference standard.
- All arms in one comparison must use the same Experiment, Dataset Snapshot, Metric definition/version, evaluation partition and compatible Split Manifest/fold context.
- A paired comparison requires identity-level matching on the declared sample keys. Frame index alone is not a sufficient identity when streams have different clocks, frame rates or temporal origins.
- The engine must not silently discard unmatched observations or failed predictions. Counts remain visible in the result accounting.
- The Comparison declares its estimand, aggregation unit, effect direction, statistical method, resampling unit and multiplicity policy before results are computed.
- For tennis pose comparisons, observations are nested (keypoints within frames, frames within streams/serves, serves within participants). Frame-wise independent inference is not acceptable when it ignores this clustering.
- Confirmatory and exploratory analyses remain explicitly distinct. Validation data may guide model selection; the held-out test partition is reserved for the prespecified final evaluation.

## Artifact lifecycle

- `planned`: analysis contract exists; results must be empty and computation provenance null.
- `computed`: at least one result and code/commit/time provenance are present.
- `invalid`: the comparison could not be completed under its declared contract; the reason should be recorded by the execution/reporting layer.

## Arms and multi-method comparisons

The `arms` array supports two or more Baselines. Exactly one arm has role `reference`; every other arm is compared against it. This supports a reference model against multiple candidate models and joint-level fusion without changing the schema.

## Pairing and missingness

`key_fields` define the observation identity. Typical pose-level keys include participant, serve, stream, view, presentation timestamp and joint. The precise fields depend on the sample unit and must be validated against the source Metric Results.

`unmatched_policy` determines whether unmatched samples invalidate the comparison or are retained in explicit unmatched counts. `failed_prediction_policy` prevents model failures from disappearing through complete-case filtering. A policy may follow the Metric's predefined missing-data semantics, but it must not be chosen after inspecting which choice favors a method.

## Statistical interpretation

The declared estimand determines the aggregation target. For example, a typical-participant estimand gives participants equal inferential standing; it is not equivalent to pooling every keypoint observation. Cluster bootstrap should resample at the declared independent cluster (normally participant), preserving lower-level nesting.

The schema records the statistical plan and result fields; it does not select a valid test automatically, calculate p-values, validate assumptions, or establish scientific significance. Those responsibilities belong to the execution engine and scientific review.

Effect estimates use the declared `effect_definition`. Interpretation of favorable direction must follow the referenced Metric's direction; the Comparison schema does not guess whether higher or lower is better.

## Multiplicity and stratification

Strata such as joint, view, serve phase, video quality, acquisition track and camera status are declared explicitly. Secondary comparisons should define their family and correction policy (for example Holm or Benjamini-Hochberg). A correction is meaningful only when the family of hypotheses is clearly specified.

## Validation boundary

JSON Schema validation checks structure only. Cross-artifact validation must additionally verify arm references, common snapshot/metric/partition, compatible split/fold membership, sample-key identity, reference versions, completed Runs/Trials and computation provenance. Passing those checks is not scientific approval.

## Sample-level evidence requirement

Paired and stratified comparisons cannot be computed from aggregate Metric Results alone. Each Comparison arm therefore references one or more Metric Observation Sets. A Metric Result may carry an exact `observation_set_ref`; the comparison execution layer verifies the links and checks the actual sample identities.

See [Metric Observation Set Contract](./metric_observation_set.md) for the manifest, Parquet payload and failure-row semantics.
