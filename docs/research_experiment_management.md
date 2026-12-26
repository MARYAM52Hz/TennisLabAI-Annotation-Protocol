# Research Experiment Management

This document defines the versioned contracts for research experiment design and execution. It is intentionally framework-agnostic: the same contracts support model comparisons, camera calibration, measurement validation, annotator reliability and other non-ML studies.

## Entity boundaries

- **Research Project** groups related research work and is referenced by `research_project_id`.
- **Experiment** owns the stable identity, research question and high-level hypotheses.
- **Experiment Protocol** is a versioned, reviewable and potentially frozen specification of hypotheses, variables, outcomes, dataset policy, analysis plan and acceptance criteria.
- **Dataset Snapshot** identifies an immutable set of canonical records and exact annotation/quality versions.
- **Split Manifest** records the actual allocation of snapshot records to partitions and the leakage checks performed.
- **Run** records one concrete execution against one protocol version, snapshot and split.
- **Trial** records a repeat, fold, observer trial or experimental condition within a Run.
- **Artifacts** remain external, immutable outputs referenced by ID, type and optional checksum.

The contracts are in [research_experiment.schema.json](../schema/research_experiment.schema.json); illustrative records are in [schema/examples](../schema/examples).

## Scientific safeguards

1. A Run never changes the Experiment hypothesis or protocol outcomes.
2. Frozen protocols are immutable. Changes to hypotheses, primary outcomes, split policy or analysis plan require a new protocol version or an explicit amendment record.
3. Dataset Snapshots are immutable. Annotation changes create new snapshots.
4. A Split Manifest must refer to one exact Snapshot. Cross-artifact validation must confirm that every assigned record belongs to that snapshot and appears in exactly one partition.
5. A Run may reference multiple Split Manifests, which supports one manifest per cross-validation fold. Each Trial references the exact Split Manifest it uses; fold IDs must match. For participant-generalization studies, all views and serves from one participant remain grouped in one partition. For multi-view studies, streams from the same serve must not cross partitions.
6. Frames from the same video are not independent samples. Statistical inference should respect the participant/serve grouping and report the inferential unit.
7. Test data must not be used to select the best model, tune thresholds or change the confirmatory analysis plan.
8. A completed Run indicates computational completion only; it is not scientific approval.
9. Failed and retried Runs remain in the audit history. A retry references its predecessor.
10. Pseudonymous participant IDs are used; direct participant identity is not stored in these artifacts.

## Status semantics

Protocol lifecycle and Run execution lifecycle are separate. Protocol statuses are `draft`, `under_review`, `approved`, `frozen`, `superseded` and `archived`. Run statuses describe execution only: `queued`, `running`, `retry_wait`, `blocked`, `completed`, `failed` and `cancelled`. Scientific decisions are recorded separately.

## Validation boundary

JSON Schema validates each artifact's structure. It cannot establish that referenced experiments, protocols, snapshots, runs or artifacts actually exist, nor can it detect participant overlap across partitions by itself. Those checks belong to the executable cross-artifact validator in TennisLabAI.

A structurally valid manifest is not proof of data integrity, absence of leakage, reproducibility or scientific validity. Checksums, provenance, execution records and independent validation evidence are still required.
