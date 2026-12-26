# Annotation Protocol Architecture and Contract Boundaries

**Status:** Protocol architecture and target data contract. The schemas and tools in this repository have individual implementation and validation states; this document does not claim that every workflow or exporter is implemented.

## 1. Purpose

This repository defines the annotation methodology, CVAT label semantics and mappings, and framework-agnostic canonical research-data contracts used by TennisLabAI and related research workflows.

It is the authoritative source for:
- annotation taxonomy and annotation semantics;
- CVAT project templates and source-label mapping;
- canonical research-record JSON Schemas and examples;
- schema versioning, structural validation, and contract-level compatibility rules;
- protocol documentation for observations, phases, events, provenance, review, and source preservation.

It is not the runtime implementation of model training, model serving, inference scheduling, workflow orchestration, athlete analytics, or production release governance. Those responsibilities belong to consuming applications such as TennisLabAI.

## 2. Relationship to TennisLabAI

The repositories have complementary ownership:

| Concern | Annotation Protocol | TennisLabAI |
|---|---|---|
| Annotation taxonomy and CVAT semantics | Authoritative owner | Consumes through adapters |
| Canonical research-record schema | Authoritative owner | Pins and validates exact version |
| Schema examples and structural tests | Authoritative owner | Cross-repository integration tests |
| Video ingestion and preprocessing runtime | Contract requirements only | Application/runtime owner |
| Model training and inference | Out of scope | Application/runtime owner |
| Workflow orchestration and task scheduling | Out of scope | Application/runtime owner |
| Model registry and deployment lifecycle | Out of scope | Application/runtime owner |
| Scientific interpretation and athlete intelligence | Supplies source contracts only | Research framework owner |

The Protocol must remain framework-agnostic. It may define what a valid record means, but must not assume a particular model library, database, task queue, or serving platform.

TennisLabAI must pin the exact Protocol schema revision used by each adapter and integration test. A moving branch name is not a reproducible schema dependency.

## 3. Record granularity and canonical structure

The target canonical research record represents one serve attempt within a broader acquisition session. It preserves:
- stable record and session identifiers;
- separate video and optional sensor streams;
- stream-native timestamps and declared clock domains;
- serve windows for each included stream;
- observations with explicit source, coordinate space, visibility, epistemic status, and review state;
- interval phases and instantaneous events as different record types;
- calibration, synchronization, preprocessing, and provenance references;
- schema version and source metadata.

The record is an interchange contract. It does not imply that every field is populated by the current CVAT template or every adapter.

## 4. Acquisition tracks and modality policy

### Field acquisition

Ordinary player-submitted RGB video is a valid acquisition mode. One camera, unknown intrinsics, incomplete court visibility, variable frame rate, motion blur, camera motion, and missing sensor streams must be representable. Missing IMU is not an annotation failure.

### Controlled laboratory acquisition

Laboratory records may include multiple cameras, IMUs, calibration targets, or synchronization signals when actually available. Each stream retains its own identity, clock, calibration, uncertainty, and provenance.

IMU, EMG, force plates, high-speed cameras, and instrumented rackets are optional modalities. The schema must not imply that they are universally present or that any one modality is ground truth for every quantity.

## 5. Observation, annotation, and review semantics

The Protocol distinguishes:
- source/model proposal;
- original human annotation;
- human correction;
- expert adjudication;
- instrument-derived reference observation;
- interpolated or derived content.

These states are not interchangeable. Corrections link to prior observations and preserve history. A model prediction is not human-verified by default. Human agreement measures annotation reliability within a defined protocol; it does not establish absolute physical truth.

Visibility states such as visible, occluded, outside, uncertain, and not annotated must remain distinct. Missing coordinates must not be encoded as valid zero coordinates.

The Protocol does not define an unvalidated composite joint-reliability score. Model-human agreement, anatomical plausibility, image quality, and sensor availability remain separate evidence dimensions.

## 6. Temporal semantics

Serve phases are duration-bearing intervals. Events such as ball release, racket-ball contact, and ball-ground contact are instantaneous or point-timed observations. They must not be conflated.

When frame timing is variable, the record must preserve presentation timestamps or the declared source timebase. Synthetic/interpolated frames must be marked and must not silently increase claimed event-time precision.

## 7. Geometry, calibration, and uncertainty

Coordinates must declare their coordinate space and image dimensions where applicable. Court-plane homography is not a general 3D transform and cannot establish metric 3D coordinates for elevated body joints, racket, or ball.

Calibration records should preserve method, correspondences, transform direction, coordinate conventions, validity interval, residuals, and uncertainty. Moving-camera data must not be represented by one session-wide transform unless the evidence supports it.

Unknown uncertainty is not zero. Schema validity cannot establish calibration quality, reference eligibility, or scientific validity.

## 8. Schema and contract lifecycle

Each schema is versioned. Consumers must reject unsupported incompatible versions rather than silently reinterpret them. Examples are illustrative contract fixtures, not empirical validation evidence.

Structural schema tests establish only that records conform to the declared structure and constraints. They do not prove:
- annotation accuracy;
- annotator agreement;
- reference-standard qualification;
- measurement validity;
- model performance;
- scientific generalization;
- end-to-end exporter correctness in a live CVAT environment.

Contract changes should include updated examples, migration notes where required, compatibility tests, and a changelog entry.

## 9. Export and adapter policy

Export formats are interoperability targets, not a claim that every exporter exists. Every adapter must:
- declare source and target schema versions;
- preserve source labels and provenance where possible;
- document lossy mappings and omitted fields;
- distinguish visible zero coordinates from missing annotations;
- retain phase/event semantics;
- validate complete outputs against the pinned target schema;
- include regression tests for edge cases.

The canonical record remains the source-preserving representation. COCO, YOLO, or other training formats are derived views and may discard information.

## 10. Repository status and integration rule

The canonical record schema and associated research/evaluation contracts are versioned work in progress until their changes are merged and released. An open pull request, a passing schema test, or a draft example is not a released contract or a qualified dataset.

When a consuming repository integrates a Protocol change, record:
- exact Protocol commit or release;
- schema version;
- adapter version;
- integration-test result;
- known lossy mappings and limitations.

The Protocol owns the contract; the consuming application owns execution and application-level validation.
