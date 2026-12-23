# Pipeline — extended notes

This document supplements Section 3 of the main [README](../README.md) with implementation-level notes for each pipeline stage.

## Stage 1 — Automatic pose estimation

- Input: raw serve video, ideally ≥ 50 fps to resolve the acceleration phase (Stage 5 of the serve model) without excessive motion blur.
- Any COCO-compatible 2D pose model can be used as the initial predictor (RTMPose, MediaPipe BlazePose, OpenPose). The protocol does not depend on which one is chosen — swapping the predictor only changes Stage 1, not the schema.
- Output per frame: keypoint `(x, y, confidence)` for each of the 17 COCO joints, plus a rendered skeleton overlay for the reviewer's visual context in CVAT.

## Stage 2 — CVAT human review

- Import both the video and the Stage-1 JSON as a pre-annotated CVAT task.
- Reviewers correct joint positions, add/remove points, and set the per-joint `visibility` attribute — see [`schema/label_schema.yaml`](../schema/label_schema.yaml).
- The original Stage-1 prediction is retained (Layer 1) alongside the reviewer's edit (Layer 2); nothing is overwritten in place.

## Stage 3 — Annotation analyzer

- For every joint, compute Euclidean pixel distance between Layer 1 (automatic) and Layer 2 (human).
- Aggregate into a per-joint error heatmap across the dataset to identify which joints/poses the automatic model struggles with most (useful for targeted re-training or reviewer QA).

## Stage 4 — IMU synchronization

- Requires a shared clock or a synchronization event (e.g. a clap, flash, or hardware trigger) between the video capture and the IMU logger.
- Match rule: a frame is linked to the IMU sample whose timestamp is closest, but only if within half the sensor's sampling interval (see Rule 9.6 / README Section 9).

## Stage 5 — Biomechanical validation

- At the three key points of interest (Trophy Position, Racket Low Point, Ball Impact), compare the derived joint angle against the reference ranges in README Section 5.1.
- Large deviations from the reference range do not automatically mean an annotation error — they flag the frame for a closer look, since elite players show real inter-individual variability.

## Stage 6 — Gold Standard record

- The target data contract is a session-level Canonical Research Record with separate video streams, optional IMU streams, time-stamped observations, interval phases, instantaneous events, calibration, preprocessing and provenance. See [the draft schema](../schema/canonical_research_record.schema.json). The older [frame-level Gold Record example](../schema/gold_record.example.json) is retained as a historical prototype, not a complete implementation.

## Stage 7 — Export

- Exporters must be derived from the canonical record and must declare which fields they discard. The complete set of target formats is a design goal; each exporter must be implemented and tested before it is described as available.
