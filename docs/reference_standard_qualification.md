# Human 2D Reference Standard Qualification

## Purpose and scope

This artifact records whether a human-annotated 2D reference set is suitable for a declared tennis-serve evaluation scope. It is not a model benchmark result, a 3D validation, or a claim that the reference is universally ground truth.

Version 1.0.0 covers image-plane references in **original-image pixel coordinates**. A separate qualification protocol is required for 3D motion-capture references or IMU-defined quantities.

## Independent annotation design

- Select a representative subset across Side/Back views, Field/Laboratory acquisition, video quality, blur and occlusion. Combine a documented random component with targeted challenge cases; preserve the sampling manifest.
- At least two annotators independently annotate the same sampled units. They must not see each other's labels. If model assistance is used, record it and state whether annotators were blinded to model predictions.
- Record pseudonymous annotator IDs, training protocol versions, immutable annotation-set manifests, checksums and record counts.
- Do not let adjudication overwrite either original annotation set.

## Agreement is task-specific

For 2D keypoints, report coordinate disagreement in pixels per joint and view. A body-scale-normalized distance may be added, but its normalization denominator must be declared and it must not replace pixel-space results. For categorical visibility/occlusion labels, report raw agreement and an appropriate chance-corrected measure (for two raters, Cohen's kappa may be useful; interpret it alongside prevalence and the confusion matrix). For event timing, report absolute timestamp disagreement in milliseconds; for phase intervals, report boundary disagreement separately.

Do not use one global agreement number to hide joint-, view- or condition-specific failures. Report sample counts, missingness, uncertainty intervals where justified, and sparse strata. Frames and keypoints are nested observations; uncertainty estimates should respect the independent sampling unit (usually participant or serve, depending on the target population).

## Adjudication and unresolved observations

Adjudication is a separate, traceable layer. Record the adjudicator, method, count resolved, count unresolved and a decision-log manifest. Preserve original annotations and disagreement values. Unresolved observations may be excluded from the qualified reference, retained with explicit uncertainty, or cause the reference scope to remain unqualified. Never silently force a consensus coordinate.

## Qualification decision

Acceptance criteria must be declared before reviewing agreement results. Numeric thresholds must be justified by a pilot and the intended measurement use; this schema deliberately does not prescribe universal pixel or kappa cutoffs. The decision must state its qualified scope and limitations. A qualified reference for visible 2D joints does not automatically qualify occluded joints, ball-contact timing, 3D reconstruction or every acquisition condition.

The example is a synthetic schema fixture only. It is intentionally marked `not_assessed` and contains no empirical agreement result.
