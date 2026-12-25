# Metric Observation Set Contract (EM-02D)

## Why this artifact exists

A Metric Result is a Trial-level summary. Its aggregate value, counts and sample-set digest are insufficient to calculate paired differences, cluster-aware uncertainty or joint/view/phase strata. The Metric Observation Set preserves the underlying sample-level values and identities without inflating the Metric Result into a large data container.

## Manifest and data payload

The JSON manifest records:
- exact Metric and Baseline versions;
- Experiment, Run, Trial, Dataset Snapshot and Split Manifest provenance;
- sample unit, observation count and canonical sample-set digest;
- identity fields used for deterministic matching;
- the value and status columns;
- immutable payload URI, format and SHA-256 checksum;
- reference and computation provenance.

The row-level payload should normally be Parquet. JSONL or CSV are permitted for small or interoperability-focused artifacts. The manifest is versioned independently from the payload schema.

## Required row semantics

Each row represents one expected evaluation sample, not merely one successful prediction. It contains:
- all declared identity fields;
- a numeric metric value when the sample is valid;
- an explicit status such as `valid`, `excluded`, `not_evaluated`, `inference_failed` or `invalid`;
- an optional failure/exclusion reason.

A failed prediction must remain represented by its identity and status with a null value. It must not disappear from the observation set. This permits fair accounting and prevents complete-case filtering from silently favoring a method.

## Sample-set digest

The digest identifies the canonical set of expected sample identities, not the set of successful values. It should be computed from a deterministic serialization after sorting normalized identity tuples. The execution engine must still verify actual keys and duplicate handling; a digest alone is not proof of correct pairing.

For a paired comparison, every arm must refer to compatible observation sets with the same expected sample identity universe, or the declared policy must explicitly report unmatched identities. The Comparison engine must not infer identity from array order or frame index alone.

## Relationship to Metric Result and Comparison

- A Metric Result may carry an optional versioned `observation_set_ref`; older aggregate-only results remain valid for non-paired descriptive reporting.
- A Comparison arm identifies the observation sets corresponding to its Metric Results.
- Cross-artifact validation must check that Metric Result and Observation Set agree on Baseline, Metric, Trial, Split, Snapshot, reference version, sample count and sample-set digest.
- The manifest does not replace Metric Result; it provides the sample-level evidence needed for pairing and stratified analysis.

## Validation boundary

The JSON Schema validates the manifest structure. It does not inspect Parquet rows, verify the checksum against stored bytes, recompute the digest, or prove that the declared identities and values are scientifically correct. Those checks belong to the TennisLabAI execution layer.
