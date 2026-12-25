# Research Comparison Report Contract

A Comparison Report is a derived, versioned presentation artifact built from one computed Comparison and its exact Metric definition. It summarizes the declared contrast, metric direction and unit, uncertainty, adjusted statistical evidence, subgroup/overall accounting, and limitations.

## Interpretation safeguards

- The sign of an effect is interpreted only through the pinned Metric direction. For `minimize`, a negative candidate-minus-reference difference is directionally favorable to the candidate; for `maximize`, a positive difference is directionally favorable. This is not, by itself, evidence of statistical or scientific superiority.
- `target_range` and `descriptive` metrics do not receive a directional winner from the sign of a difference.
- Statistical evidence is reported separately from directional reading. Adjusted p-values take precedence when available; otherwise a computed confidence interval is described as including or excluding zero. Missing evidence is reported as unavailable.
- Practical significance is `not_assessed` unless a separately versioned and prespecified threshold assessment is supplied. Statistical significance must not be presented as practical importance.
- Every result carries matched/valid/failed/excluded/not-evaluated/invalid and unmatched counts plus the number of independent participants.
- A report never changes the Comparison's result status and never grants scientific approval. Human scientific review and dataset/release approval remain separate decisions.

## Stratified rows

The report preserves the Comparison's overall result and each declared stratum as separate rows. It does not collapse across joints, views, acquisition tracks or quality tiers. Sparse strata remain `not_estimable`; null strata remain visible as unclassified.

## Provenance

The report pins the Comparison and Metric versions and the report-generator repository/commit. The illustrative example is not evidence that a benchmark was executed.
