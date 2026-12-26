# Anatomy-informed pose annotation and joint review policy

Status: protocol design decision for the TennisLabAI serve workflow. This document defines annotation and estimation semantics; it does not claim that a multi-model estimator, sensor-fusion pipeline, or automatic adjudicator is already implemented or validated.

## 1. Scope and operational player profile

The currently confirmed operational CVAT Web UI player skeleton contains 22 ordered landmarks:

`left_elbow`, `left_shoulder`, `right_shoulder`, `right_elbow`, `left_wrist`, `right_wrist`, `left_hip`, `right_hip`, `left_knee`, `right_knee`, `left_ankle`, `right_ankle`, `left_heel`, `right_heel`, `left_foot_index`, `right_foot_index`, `top_spine`, `bottom_spine`, `left_index`, `left_thumb`, `right_index`, `right_thumb`.

Facial landmarks are out of scope for the current serve-analysis profile. Do not add nose, eye, ear, or mouth points to this operational skeleton merely to match a generic pose format.

The checked-in `cvat/project/labels.json` currently describes a different 33-point player skeleton, including 11 facial points. It must not be silently treated as the user's current Web UI configuration. The 22-point operational profile and 33-point checked-in repository template remain distinct, versioned profiles. A user-provided snapshot of the current 22-point Web UI configuration is pinned at `cvat/project/labels.webui.operational.22.v1.json`; independent equality with a live task configuration remains unverified. Do not edit the checked-in CVAT configuration or migrate existing annotations as part of this documentation decision. A canonical import manifest must pin the exact configuration artifact actually used for each task; no profile may be inferred only from the observed number of points.

## 2. Landmark interpretation

The purpose of the player skeleton is biomechanical motion analysis, not facial analysis or merely reproducing a generic benchmark skeleton.

- Limb landmarks represent the project-defined anatomical joint/segment landmarks. Their image locations are not assumed to be perfectly visible in every frame.
- `top_spine` and `bottom_spine` are retained as approximate points along the upper and lower trunk/spinal axis. They are not replaced by a rectangle or a line inferred only from the two shoulders and two hips.
- These two spine points need not represent individually visible vertebrae. A reasonable anatomy-informed approximation is acceptable when direct visual localization is not possible, provided its estimated status and evidence are retained.
- The spine-axis estimate is a sparse representation of trunk orientation, not a reconstruction of every vertebra and not a clinical measurement.
- Shoulder and hip landmarks must use the project's operational landmark definition consistently. A visible skin contour, clothing boundary, or generic model keypoint is not automatically identical to the anatomical joint centre.

## 3. Evidence classes and provenance

Every point used by downstream analysis must remain distinguishable by how it was obtained:

1. **Direct visual observation** — the landmark is sufficiently supported by the image in the relevant frame.
2. **Human anatomy-informed estimate** — the landmark is not directly localizable, but an annotator places an approximate position using visible body configuration and anatomical context.
3. **Model estimate** — a pose model proposes a location. Preserve model identity, version, input preprocessing, coordinate space, and available confidence/heatmap information.
4. **Temporal estimate or interpolation** — the point is inferred from neighboring frames or a temporal model. Preserve the source frames, method, and temporal span.
5. **Derived biomechanical quantity** — a value such as trunk axis, segment orientation, or joint angle is calculated from explicitly identified input observations/estimates. It is not a new directly observed landmark.
6. **Human-corrected estimate** — a reviewer changes a model or prior estimate. Preserve the original proposal, correction, reviewer identity/role, timestamp, and reason.

Do not collapse these classes into a single unqualified coordinate. In particular, a plausible anatomical estimate is not ground truth simply because it looks smooth or anatomically reasonable.

The current CVAT player skeleton does not provide per-keypoint provenance or confidence attributes. Until a versioned CVAT template explicitly supports them, keep these distinctions in the canonical review/provenance layer or an associated annotation-review artifact. Do not claim that the present CVAT XML alone captures them.

## 4. Occluded and difficult shoulder/hip landmarks

Shoulder and hip localization during a tennis serve is a high-difficulty annotation case. Trunk rotation, arm elevation, self-occlusion, clothing, camera viewpoint, motion blur, and fast transitions can make even expert human localization ambiguous.

Annotators and estimators must not be forced to provide a falsely precise point. For each difficult joint:

- Use visible anatomical and kinematic evidence where available; do not substitute a bounding-box centre or a generic torso rectangle.
- Inspect adjacent frames and the motion sequence when the target frame alone is ambiguous.
- Compare independent pose-model proposals when available. Model disagreement is a review signal, not a reason to average coordinates automatically.
- Use the other view only when it depicts the same event with known identity and defensible temporal synchronization. A second view can add evidence but does not automatically provide calibrated 3D ground truth.
- Use IMU or other laboratory streams only when sensor placement, segment association, calibration, clock relationship, synchronization uncertainty, and the target quantity are documented. IMU is optional and is not a general per-joint ground-truth source.
- Use racket, court, and serve-phase context as supporting evidence about the movement sequence, not as direct proof of a hidden joint's pixel location.
- If the evidence supports only a region or broad approximation, retain that uncertainty rather than inventing pixel precision.
- If no defensible location can be inferred, mark the point unresolved/not identifiable for that frame. Do not fabricate a coordinate to complete the skeleton.

A model or annotator may propose an anatomy-informed estimate for a partially or fully occluded joint when the evidence is adequate. The record must say that it is estimated rather than directly observed.

## 5. Multi-evidence pose estimation

The target system should be model-agnostic and capable of combining complementary evidence sources:

- **Multiple image-based pose models:** independent architectures/checkpoints and, where useful, different input resolutions or crops.
- **Image evidence:** local appearance, body silhouette, limb boundaries, clothing/body contours, and spatial context.
- **Temporal evidence:** neighboring frames, track continuity, motion direction, and temporally coherent pose hypotheses.
- **Anatomical/kinematic evidence:** plausible segment connectivity, joint limits used as soft review constraints, trunk/limb relationships, and task-specific serve-phase context.
- **Additional camera views:** side/back or other views when available, with explicit synchronization and camera-calibration status.
- **Optional laboratory sensors:** IMU and other modalities only within their documented measurement scope and uncertainty.

These sources are complementary, not interchangeable. The system must retain the origin of each contribution and must not imply that all evidence sources are available in Field footage.

### 5.1 Per-joint and per-frame selection

Model selection is performed at the joint/frame level, not by declaring one model the winner for an entire video. The system may select a model proposal, combine proposals only when a validated fusion method supports doing so, request human review, or abstain.

Do not use a simple mean of conflicting model coordinates as the default fusion rule. A mean can fall at a location supported by no model and can be anatomically misleading. Any fusion method must be specified, evaluated against an independent reference, and versioned.

### 5.2 Uncertainty and disagreement

Retain, where available:

- model-specific coordinates and confidence/heatmap evidence;
- calibrated uncertainty or a spatial candidate region;
- inter-model disagreement;
- visibility/occlusion and image-quality context;
- temporal consistency diagnostics;
- anatomical constraint diagnostics;
- supporting sensor/view evidence and its validity;
- human review decision and rationale.

Raw model confidence is not automatically a calibrated probability of correctness. Model agreement is not proof of correctness. Anatomical plausibility is a review cue, not permission to override contradictory image evidence.

## 6. Human review and scientific supervision

The human reviewer remains the final authority for approving reference annotations and adjudicating scientifically consequential ambiguity. The system should prioritize review using risk signals such as model disagreement, occlusion, blur, temporal instability, unusual anatomy-constraint residuals, and disagreement between views or modalities.

The review interface should show the original frame, neighboring frames, available views, model-specific proposals, uncertainty/disagreement, and provenance. Reviewers must be able to accept, correct, mark unresolved, or request additional evidence.

Human corrections and expert-coach feedback may later support model improvement, but they must be stored as attributable feedback with versioned provenance. They do not automatically become ground truth or authorize automatic model deployment.

Operational automation may increase as performance is independently evaluated. Scientific authority, reference qualification, and release approval remain human-governed.

## 7. Validation requirements before claiming reliability

Before a joint estimator or fusion strategy is described as reliable:

- evaluate on an independently annotated reference set with qualified, task-specific reference procedures;
- report results by joint, camera view, serve phase, occlusion, blur, video quality, and acquisition track;
- report localization error and uncertainty calibration separately;
- include difficult and unresolved cases in accounting rather than silently dropping them;
- evaluate temporal stability without rewarding smooth but systematically misplaced trajectories;
- compare each model and fusion method against the same reference and split;
- assess Field and Laboratory tracks separately before claiming cross-domain generalization;
- state the exact target: 2D image landmark, 3D anatomical joint centre, segment orientation, or derived biomechanical quantity.

A successful schema test, plausible overlay, model agreement, or low training loss is not evidence of scientific reliability.

## 8. Non-goals and safeguards

This protocol does not define clinical diagnosis, injury-risk diagnosis, or treatment recommendations. Biomechanical constraints must not force unusual but genuine individual movement into population-average ranges. An unresolved or not-identifiable result is scientifically preferable to fabricated precision.
