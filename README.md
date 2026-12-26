# TennisLabAI Annotation Protocol

**A Multi-Modal Human-in-the-Loop Annotation Protocol for Tennis Serve Biomechanics**

[![Protocol Version](https://img.shields.io/badge/protocol-v1.0-2E5395)](./CHANGELOG.md)
[![License](https://img.shields.io/badge/license-CC--BY--4.0-blue)](./LICENSE)
[![Schema](https://img.shields.io/badge/label--schema-YAML-orange)](./schema/label_schema.yaml)

> This repository documents the annotation protocol, label taxonomy, and evolving data contract for a research-grade tennis-serve dataset. Automatic predictions, human annotations/corrections and optional wearable IMU streams are distinct sources; any reference-standard qualification is scope-limited and requires independent review and validation evidence. The protocol is designed to be **model-agnostic**: adaptable to YOLO-Pose, RTMPose, MMPose, OpenPose, or COCO-compatible keypoint models.

---

## Table of contents

1. [Motivation](#1-motivation)
2. [Related work](#2-related-work)
3. [System architecture](#3-system-architecture)
4. [Annotation hierarchy](#4-annotation-hierarchy)
5. [Temporal annotation — 8-stage serve model](#5-temporal-annotation--8-stage-serve-model)
6. [Geometry annotation](#6-geometry-annotation)
7. [Validation layers](#7-validation-layers)
8. [Label schema](#8-label-schema)
9. [Annotation rules](#9-annotation-rules)
10. [Export formats](#10-export-formats)
11. [Repository structure](#11-repository-structure)
12. [References](#12-references)
13. [Citing this protocol](#13-citing-this-protocol)

---

## 1. Motivation

Robust computer-vision models for sports biomechanics need large, accurately annotated datasets. Purely manual annotation is slow and inconsistent between raters; purely automatic annotation carries systematic model bias. The protocol is designed to preserve automatic predictions, human annotations/corrections and optional wearable-sensor measurements as distinct, non-destructive sources. IMU is an independent time series when available, not a required field on every video frame.

Design goals:

- **Model-agnostic** — not tied to any single pose-estimation backbone or export format.
- **Non-destructive** — automatic predictions are never overwritten; human corrections are stored as an additional layer.
- **Multi-modal when available** — video observations, human review and optional sensor streams retain separate identities, clocks and provenance.
- **Biomechanically grounded** — the temporal taxonomy follows a peer-reviewed 8-stage serve model, and reference joint-angle ranges come from a published meta-analysis (Section 5.1).
- **Research-grade** — designed to be published as a supplementary dataset artifact (thesis appendix / benchmark release), not just an internal labeling tool.

## 2. Related work

| Area | Source used |
|---|---|
| Temporal phase model of the serve | Kovacs & Ellenbecker (2011), *Sports Health* — 8-stage model [[1]](#12-references) |
| Reference joint-angle ranges | Jacquier-Bret & Gorce (2024) systematic review + meta-analysis of 27 studies, *Frontiers in Sports and Active Living* [[2]](#12-references) |
| Biomechanical event/gap analysis | Brito et al. (2024) scoping review, *Journal of Science and Medicine in Sport* [[3]](#12-references) |
| Keypoint taxonomy | Microsoft COCO Keypoints [[4]](#12-references) |
| Target training architectures | RTMPose / MMPose [[5]](#12-references)[[6]](#12-references) |
| Annotation tool | CVAT [[7]](#12-references) |
| Court geometry | ITF Rules of Tennis [[8]](#12-references) |
| IMU hardware reference | Noraxon Ultium myoMOTION [[9]](#12-references) |

## 3. System architecture

The pipeline has eight stages. No stage overwrites the output of a previous one — automatic predictions, human corrections, and IMU readings are all preserved as distinct, queryable layers of the same frame record.

```mermaid
flowchart TD
    A["Stage 0 — Raw tennis serve video<br/>(RGB; preserve native frame timing and quality)"] --> B
    A --> S["Optional laboratory sensor streams<br/>(e.g. IMU, with independent timing and calibration)"]

    B["Stage 1 — Automatic pose estimation<br/>(RTMPose / MediaPipe / OpenPose)"] --> B1["Visual skeleton overlay"]
    B --> B2["Pose JSON<br/>(keypoints + confidence)"]

    B1 --> C
    B2 --> C

    C["Stage 2 — CVAT human review & correction<br/>Layer 1: automatic prediction (frozen)<br/>Layer 2: human correction"] --> D

    D["Stage 3 — Annotation analyzer<br/>AI ↔ human pixel-distance & error heatmap"] --> E

    S --> E
    E["Stage 4 — Optional sensor alignment<br/>only when valid streams and synchronization evidence exist"] --> F

    F["Stage 5 — Quality review<br/>independent diagnostics; reference ranges are review cues"] --> G

    G["Stage 6 — Canonical research record<br/>separate observations, sensor streams, provenance and uncertainty"] --> H

    H["Stage 7 — Dataset export<br/>YOLO-Pose · COCO · RTMPose · MMPose · OpenPose · custom JSON"] --> I

    I["Model training / fine-tuning"]
```

### Design principles

- **Preservation** — the raw automatic-model output is never deleted or overwritten.
- **Model-agnostic** — independent of the source pose-estimation model and the target training architecture.
- **Traceability** — each observation and sensor stream carries its own source, timing and review state; derived values retain links to their inputs.
- **Multi-format export** — one source-preserving canonical record can support multiple explicitly derived training exports.

## 4. Annotation hierarchy

```mermaid
graph TD
    P["Project: TennisLabAI"] --> G[Geometry Annotation]
    P --> T[Temporal Annotation]
    P --> BE[Biomechanical Events]
    P --> HR[Human Review Layer]
    P --> IV[IMU Validation Layer]
    P --> GS[Canonical Research Dataset]

    G --> G1["Human Skeleton (Graph)"]
    G1 --> G1a["Current CVAT template — 33 named points"]
    G1 --> G1b["Explicit derived projections — e.g. COCO-17 / legacy 18-point subset"]
    G --> G2["Tennis Racket (segmentation, part hierarchy)"]
    G --> G3["Tennis Ball (segmentation + center point)"]
    G --> G4["Court (polygon + line elements)"]
    G --> G5["Net (polygon)"]

    T --> T1["Serve phase intervals and point-timed events"]
    T --> T2["Serve Type — attribute"]
    T --> T3["Match Context — side / outcome"]
```

## 5. Temporal annotation — serve phases and events

The literature describes an eight-stage serve model [[1]](#12-references). For annotation storage, the seven time-extended phases are represented as intervals; instantaneous events such as racket-ball contact are stored separately and are not represented as phase intervals.

| Literature stage | Name | Category | Description |
|---|---|---|---|
| 1 | Start | Preparation | Initial stance; reflects individual style; low shoulder/scapular muscle activation. |
| 2 | Release | Preparation | The instant the ball leaves the non-dominant hand. |
| 3 | Loading | Preparation | Weight transfer and knee flexion; kinetic-chain loading begins. |
| 4 | Cocking | Preparation | From initiation of shoulder external rotation to maximum external rotation (Trophy Position). |
| 5 | Acceleration | Acceleration | From racket low point to ball contact — rapid arm/wrist acceleration. |
| 6 | Contact | Event | Ball–string bed impact; stored as an instantaneous event, not a phase interval. |
| 7 | Deceleration | Follow-Through | Rapid arm deceleration; peak shoulder/elbow joint loading. |
| 8 | Finish | Follow-Through | End of motion; return to a balanced/ready position. |

**Instantaneous events (separate from phases):** ball release, racket-ball contact, and ball-ground contact. The racket-ball contact timestamp anchors the serve timeline but is not a duration-bearing phase.

### 5.1 Reference kinematic ranges (for quality validation)

Values below are pooled means (± SD) from a meta-analysis of 27 independent studies [[2]](#12-references). They are **contextual quality-review references**, not ground truth and not automatic rejection thresholds.

| Key point | Parameter | Reference value | Source |
|---|---|---|---|
| Trophy Position | Trunk inclination | 25.0° ± 7.1° | [[2]](#12-references) |
| Trophy Position | Front knee flexion | 64.5° ± 9.7° | [[2]](#12-references) |
| Racket Low Point | Shoulder external (lateral) rotation | 130.1° ± 26.5° | [[2]](#12-references) |
| Ball Impact | Shoulder elevation | 110.7° ± 16.9° | [[2]](#12-references) |
| Ball Impact | Elbow flexion | 30.1° ± 15.9° | [[2]](#12-references) |

### 5.2 Serve type & context attributes

- **Serve Type**: `flat` · `slice` · `kick` · `topspin` · `american_twist` · `unknown`
- **Serve Side**: `deuce_court` · `ad_court`
- **Serve Outcome**: `in` · `out` · `net` · `fault` · `ace` · `service_winner`

### 5.3 Biomechanical events (instantaneous tags)

Informed by the evidence-gap map in [[3]](#12-references):

`max_knee_flexion` · `max_shoulder_external_rotation` · `max_trunk_rotation` · `racket_lowest_point` · `peak_racket_velocity` · `ball_contact` · `peak_follow_through_velocity`

## 6. Geometry annotation

### 6.1 Player keypoints and explicit projections

The checked-in CVAT project configuration contains **33 named player points**: 18 core body/foot/spine points, 11 face points and four hand points. The older TennisLabAI side-view sample export contains 22 points (the 18 core points plus four hand points) and does not contain the 11 face points. The current legacy reconstruction path consumes an 18-point subset. These are distinct source/projection definitions, not two interchangeable skeletons.

A name-based COCO-17 projection is documented in [the CVAT mapping](docs/cvat_mapping.md). It can be derived only when the required source points exist. Missing facial landmarks in a 22-point legacy sample must remain missing; they must not be fabricated. The 18-point reconstruction subset is not COCO-17.

The active CVAT configuration, legacy sample exports, canonical keypoint definitions and derived training projections must be versioned and mapped explicitly. The mapping document is the authoritative inventory of current label names and known compatibility gaps.

**Important metadata boundary:** the current CVAT player keypoint sublabels do not define per-point `visibility`, `confidence`, `human_corrected` or `review_status` attributes. CVAT native `occluded` and `outside` shape flags are preserved where present. Confidence belongs to model outputs and must identify its model/calibration semantics. Human correction and adjudication belong in the versioned review/provenance record, not an inferred boolean on a point.

IMU is a separate optional stream with its own sensor, clock, calibration, synchronization and uncertainty records. It is not a per-joint availability flag. The Protocol does not define a validated composite `joint_reliability` score; image quality, model-human agreement, anatomical plausibility and sensor evidence remain separate dimensions.

### 6.2 Tennis racket (segmentation)

The racket is segmented into biomechanically meaningful parts, rather than one bounding box, because impact occurs on the string bed and racket-face orientation matters for stroke-quality analysis:

`racket_head` (frame) · `string_bed` · `racket_throat` · `racket_shaft` · `racket_handle` · `racket_grip`

### 6.3 Tennis ball

| Attribute | Type | Notes |
|---|---|---|
| Ball mask | polygon / ellipse | Precise trajectory & speed estimation |
| Ball center | point | Trajectory tracking |
| `motion_blur` | `none` / `low` / `high` | Confidence weighting for speed estimates |
| `visibility` | `visible` / `occluded` | e.g. behind the body, or out of frame |

### 6.4 Court & net

`baseline`, `service_line`, `center_line`, `sideline` (polylines), `net` (polygon) — naming and dimensions follow the ITF Rules of Tennis [[8]](#12-references).

## 7. Validation layers

### 7.1 Human review attributes

| Attribute | Type | Values |
|---|---|---|
| `reviewer_role` | enum | `expert` / `coach` / `student` |
| `correction_level` | enum | `none` / `minor` / `medium` / `major` |
| `correction_reason` | enum | `occlusion` / `blur` / `wrong_prediction` / `missing_joint` / `tracking_error` |
| `occlusion` | enum | `no` / `partial` / `full` |

### 7.2 IMU validation attributes

| Attribute | Type | Notes |
|---|---|---|
| `timestamp` | float (ms) | For frame synchronization |
| `orientation` | quaternion `[x,y,z,w]` | Segment 3D orientation |
| `angular_velocity` | vector3 (°/s) | |
| `linear_acceleration` | vector3 (m/s²) | |
| `sync_quality` | `good` / `acceptable` / `poor` | Temporal alignment quality |

### 7.3 Quality diagnostics (composite score not yet validated)

The current protocol does **not** define a validated composite Joint Reliability score. The following signals must remain separate:

1. Pixel distance between a model prediction and a reviewed human annotation (agreement, not necessarily true error).
2. Anatomical or literature-range checks (review prompts; unusual values may be genuine individual movement).
3. IMU availability, synchronization quality and sensor-specific uncertainty (independent evidence, not a prerequisite for Field footage).

Do not combine these into `high` / `medium` / `low` until the formula, normalization, missing-modality behavior and thresholds have been specified and validated against an independent reference. Missing IMU must be represented as unavailable, not as evidence of a poor visual annotation.

## 8. Label schema

Conceptual label schema: [`schema/label_schema.yaml`](./schema/label_schema.yaml)
Current CVAT labels: [`cvat/project/labels.json`](./cvat/project/labels.json)
CVAT-to-research mapping: [`docs/cvat_mapping.md`](./docs/cvat_mapping.md)
Canonical record contract (draft 0.1.0): [`schema/canonical_research_record.schema.json`](./schema/canonical_research_record.schema.json)
Canonical Field example: [`schema/canonical_research_record.example.json`](./schema/canonical_research_record.example.json)
Canonical Laboratory example: [`schema/canonical_research_record.laboratory.example.json`](./schema/canonical_research_record.laboratory.example.json)
Historical frame-level prototype: [`schema/gold_record.example.json`](./schema/gold_record.example.json)

## 9. Annotation rules

1. **Preservation rule** — automatic Layer 1 output is never overwritten; corrections are always stored as Layer 2.
2. **Occlusion rule** — preserve the observed state as `occluded` or `outside`. If an interpolated estimate is added for downstream processing, store it as a separate `interpolated` source with provenance; never overwrite the original observation.
3. **Prediction triage** — high-confidence predictions may be prioritized for a faster review only after model-specific confidence calibration; confidence alone never converts a prediction into an approved annotation.
4. **Correction-level thresholds** — `minor` < 5 px, `medium` 5–20 px, `major` > 20 px or a visibility-state change (calibrate to project video resolution).
5. **Inter-rater agreement** — at least 10% of frames should be double-reviewed; report agreement via COCO-style Object Keypoint Similarity (OKS) or Percentage of Correct Keypoints (PCK).
6. **IMU sync rule** — link a frame to an IMU sample only when the timestamp gap is within the declared matching tolerance and clock/synchronization uncertainty is accounted for. If no valid match exists, preserve the video annotation and mark the sensor association unavailable; do not attach an `imu_available` flag to each keypoint.

## 10. Export formats

The formats below are target interoperability formats. Their listing is not a claim that exporters for all of them are currently implemented; each adapter must be added and tested against the canonical record before being treated as available.

| Format | File type | Use case |
|---|---|---|
| COCO Keypoints | JSON | Standard research benchmark, OKS evaluation |
| YOLO-Pose | normalized TXT | Direct fine-tuning of YOLO-Pose models |
| RTMPose / MMPose | MMPose JSON | OpenMMLab ecosystem training |
| OpenPose | JSON | Motion-analysis tools built on OpenPose |
| Canonical research record | JSON (draft schema) | Source-preserving research record; adapters and exporters are being integrated |

## 11. Repository structure

```
.
├── README.md
├── CHANGELOG.md
├── LICENSE
├── CITATION.cff
├── cvat/
│   ├── README.md
│   └── project/labels.json       ← checked-in CVAT label configuration
├── docs/
│   ├── architecture.md
│   ├── canonical_data_contract.md
│   └── cvat_mapping.md
├── schema/
│   ├── label_schema.yaml
│   ├── canonical_research_record.schema.json
│   ├── canonical_research_record.example.json
│   ├── canonical_research_record.laboratory.example.json
│   └── gold_record.example.json  ← historical frame-level prototype
├── tests/
│   └── test_canonical_record_schema.py
└── .github/workflows/
    └── schema-tests.yml
```

## 12. References

1. Kovacs, M., & Ellenbecker, T. (2011). *An 8-Stage Model for Evaluating the Tennis Serve: Implications for Performance Enhancement and Injury Prevention.* Sports Health, 3(6), 504–513. https://doi.org/10.1177/1941738111414175
2. Jacquier-Bret, J., & Gorce, P. (2024). *Kinematics characteristics of key point of interest during tennis serve among tennis players: a systematic review and meta-analysis.* Frontiers in Sports and Active Living, 6, 1432030. https://doi.org/10.3389/fspor.2024.1432030
3. Brito, A. V., Afonso, J., Silva, G., Fernandez-Fernandez, J., & Fernandes, R. J. (2024). *Biophysical characterization of the tennis serve: A systematic scoping review with evidence gap map.* Journal of Science and Medicine in Sport, 27(2), 125. https://doi.org/10.1016/j.jsams.2023.10.018
4. Lin, T.-Y., et al. (2014). *Microsoft COCO: Common Objects in Context.* ECCV, 740–755.
5. Jiang, T., et al. (2023). *RTMPose: Real-Time Multi-Person Pose Estimation based on MMPose.* arXiv:2303.07399.
6. OpenMMLab. *MMPose: OpenMMLab Pose Estimation Toolbox and Benchmark.* https://github.com/open-mmlab/mmpose
7. CVAT.ai. *Computer Vision Annotation Tool — Official Documentation.* https://docs.cvat.ai
8. International Tennis Federation (ITF). *Rules of Tennis — Court Dimensions and Equipment Specifications.* https://www.itftennis.com
9. Noraxon USA Inc. *Ultium myoMOTION — Wearable Inertial Measurement System, Technical Documentation.* https://www.noraxon.com

## 13. Citing this protocol

If you use this protocol or the resulting dataset, please cite it via [`CITATION.cff`](./CITATION.cff), and cite the primary biomechanics sources ([1], [2], [3]) that the temporal taxonomy and reference kinematic ranges are drawn from.

---

*A formal, print-ready version of this protocol (with the same content, formatted for committee presentation / thesis appendix) is available as a Word document alongside this repository.*


## Dataset quality and scientific validation

Versioned sidecar contracts for dataset-quality assessments, task-specific eligibility, scientific validation and reproducible research-report manifests are defined in [docs/quality_validation_reporting.md](docs/quality_validation_reporting.md) and [schema/research_assessment.schema.json](schema/research_assessment.schema.json). These contracts do not claim that any model or measurement is scientifically validated.


## Research experiment management

Framework-agnostic contracts for experiment definitions, versioned protocols, immutable dataset snapshots, split manifests, execution runs and trials are documented in [docs/research_experiment_management.md](docs/research_experiment_management.md) and defined in [schema/research_experiment.schema.json](schema/research_experiment.schema.json). These contracts record research design and execution provenance; they do not imply scientific approval.


## Research experiment and evaluation contracts

The repository also defines versioned, framework-agnostic research records:

- [Research Experiment Management](./docs/research_experiment_management.md) — Experiment, Protocol, Dataset Snapshot, Split Manifest, Run and Trial.
- [Baseline, Metric and Metric Result Registry](./docs/baseline_metric_registry.md) — reproducible method definitions, scientific metric definitions and immutable evaluation results.

These contracts describe data and validation boundaries; they do not imply that model execution, metric computation or scientific approval has been automated.


## Research comparison reports

The versioned [Research Comparison Report contract](./docs/comparison_report.md) and [JSON Schema](./schema/comparison_report.schema.json) define a reproducible presentation artifact derived from a computed Comparison and its exact Metric version. Reports preserve overall and stratified results, uncertainty, adjusted statistical evidence, participant/sample failure accounting, and limitations. Directional metric interpretation is kept separate from statistical evidence and practical significance; report generation never grants scientific approval.


## Scientific benchmark validation

The dedicated [Benchmark Validation contract](./docs/benchmark_validation.md) and [JSON Schema](./schema/benchmark_validation.schema.json) assess whether a model comparison is scientifically interpretable under its exact Metric, reference standard, split, sample design and baseline applicability. Reference scope is explicit: human-reviewed 2D annotations do not validate 3D pose, and synchronized IMU supports only declared quantities under documented calibration and synchronization. Passing benchmark suitability is not model superiority or release approval.


## Human Reference Standard Qualification

The versioned [Reference Standard Qualification contract](./docs/reference_standard_qualification.md) records independent annotation sets, stratified inter-annotator agreement, adjudication, uncertainty and an explicit scope-limited qualification decision. Its example is deliberately marked `not_assessed`; no empirical reference quality is implied.


## Repository responsibility and integration boundary

This repository is the authoritative source for annotation semantics, CVAT mappings/templates, and framework-agnostic canonical research-record schemas. It does not implement TennisLabAI's model registry, model serving, workflow engine, training runtime, or deployment governance. Those belong to the consuming research application.

TennisLabAI must pin the exact Protocol schema revision used by each adapter and integration test. Open pull requests and draft schemas remain pending until merged/released. Schema validation establishes structural conformance only; it does not establish annotation quality, reference qualification, measurement validity, model performance, or scientific approval.

See [Protocol Architecture](docs/architecture.md) and [Canonical Data Contract](docs/canonical_data_contract.md) for the authoritative ownership and data semantics.
