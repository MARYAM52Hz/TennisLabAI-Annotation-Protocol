# CVAT-to-research taxonomy mapping

This mapping describes the current checked-in CVAT project configuration in [`cvat/project/labels.json`](../cvat/project/labels.json). It is an implementation inventory, not a claim that every field is already consumed by the analysis pipeline.

## Player keypoints

The currently confirmed operational CVAT Web UI profile is a 22-point player skeleton. Its exact ordered names are:

`left_elbow`, `left_shoulder`, `right_shoulder`, `right_elbow`, `left_wrist`, `right_wrist`, `left_hip`, `right_hip`, `left_knee`, `right_knee`, `left_ankle`, `right_ankle`, `left_heel`, `right_heel`, `left_foot_index`, `right_foot_index`, `top_spine`, `bottom_spine`, `left_index`, `left_thumb`, `right_index`, `right_thumb`.

This is 18 core body/foot/spine points plus four hand points. Facial landmarks are not required for the current tennis-serve task and must not be added merely to match a generic pose-estimation format.

**Repository/Web UI configuration boundary:** the checked-in `cvat/project/labels.json` still contains a separate 33-point skeleton (the same 22 body/hand points plus 11 facial points). The checked-in file is not proof of the current operational Web UI configuration. Treat the 22-point operational profile and 33-point repository template as distinct versioned profiles. A user-provided 22-point Web UI configuration snapshot is now pinned at `cvat/project/labels.webui.operational.22.v1.json`; equality with a live task configuration remains unverified until that task's configuration is retrieved and compared. Do not silently change the checked-in file or relabel historical annotations. CVAT numeric label IDs may differ between projects/tasks; use stable label and sublabel names, types, and order for semantic comparison, while preserving the complete configuration artifact and its checksum for provenance.

The 22-point profile includes `top_spine` and `bottom_spine`. These are approximate landmarks along the upper and lower trunk/spinal axis; they are not replaced by a torso rectangle or by a line inferred only from shoulder and hip points. An anatomy-informed approximation is acceptable when the spine is not directly visible, but its estimated provenance and uncertainty must remain explicit in the review/canonical layer.

The operational skeleton is intended for serve biomechanics, not facial analysis. Shoulder and hip points can be difficult to localize under trunk rotation, arm elevation, self-occlusion, clothing, blur, and fast motion. Do not force false precision or treat a generic model's surface landmark as an exact anatomical joint centre. See [Anatomy-informed pose annotation and joint review policy](anatomy_informed_pose_annotation.md) for the evidence, provenance, uncertainty, and review rules.

### Explicit COCO-17 projection

The following projection is name-based and can be used to derive a COCO-17 view without discarding the richer source annotation:

| COCO-17 index | Canonical keypoint | CVAT sublabel |
|---:|---|---|
| 0 | nose | nose |
| 1 | left_eye | left_eye |
| 2 | right_eye | right_eye |
| 3 | left_ear | left_ear |
| 4 | right_ear | right_ear |
| 5 | left_shoulder | left_shoulder |
| 6 | right_shoulder | right_shoulder |
| 7 | left_elbow | left_elbow |
| 8 | right_elbow | right_elbow |
| 9 | left_wrist | left_wrist |
| 10 | right_wrist | right_wrist |
| 11 | left_hip | left_hip |
| 12 | right_hip | right_hip |
| 13 | left_knee | left_knee |
| 14 | right_knee | right_knee |
| 15 | left_ankle | left_ankle |
| 16 | right_ankle | right_ankle |

The eye centre labels are the COCO projection. The inner/outer eye points, spine points, heel/foot-index points, mouth corners and hand points remain available in the source taxonomy but are not part of COCO-17.

### Current TennisLabAI reconstruction subset

The current legacy 3D lift uses 18 points: the 16 bilateral body/foot points listed above, plus top_spine and bottom_spine. It does not consume all points in the 22-point operational profile or the 33-point checked-in repository template. A complete COCO-17 projection requires face points absent from the operational 22-point profile; incomplete samples must be marked incomplete rather than padded with guessed coordinates. A COCO-17 export and the 18-point biomechanics subset are therefore two different projections and must not be conflated.

The CVAT schema's left/right labels refer to the participant's anatomical left/right, not image-left/image-right. Horizontal mirroring must swap the anatomical names and preserve the original source coordinates and transform metadata.

## Racket, ball and contact geometry

- `R_racket_skeleton`: 10 named points — tip, head_left, head_right, string_bed_center, throat_left, throat_right, yoke_center, shaft, handle_top, butt_cap.
- `R_racket_face`: a separate ellipse. It is not a polygon segmentation.
- `B_ball`: ellipse observations, with blurred and ball_state track attributes.
- `B_ball_center`: a separate point track. It must not be silently replaced by the ellipse centre when both are available.
- `B_contact_racket` and `B_contact_ground`: point annotations representing events, not object classes or serve phases.

The current CVAT labels include racket/player IDs and grip attributes. Their defaults must be reviewed during annotation; a default value of player_id=1 is not proof that the object belongs to player 1.

## Court geometry

`C_structured_court` contains 20 named court keypoints: baseline and service-line landmarks, net-region landmarks, centre marks and court corners. This is a useful sparse geometric representation. The TennisLabAI legacy parser currently uses court points from frame 0 only, so it is not a temporal calibration solution for moving cameras.

Court evidence should distinguish observed image points from geometrically inferred correspondences and unresolved hypotheses. A court homography applies to the court plane, not elevated body joints, racket or ball.

## Temporal labels

The legacy `E_serve_stage` label is a frame-level tag with seven stage values. It records a stage at one frame, not both boundaries of a duration-bearing phase. It remains supported for historical annotation review but is not accepted as a direct canonical phase source.

The proposed CVAT v1.2 template replaces that ambiguous tag with two explicit frame tags:

- `E_serve_phase_start`: annotate the first frame belonging to a phase.
- `E_serve_phase_end`: annotate the first frame after that phase.

Both carry `phase_type` (start, release, loading, cocking, acceleration, deceleration or finish) and `player_id`. The two tags must match on both attributes. `player_id=unknown` is not accepted for canonical export. The exporter resolves a known CVAT player ID against the `player_id` attribute on `P_player_skeleton` tracks, then requires an explicit caller-supplied `participant_id_by_track` mapping. The resolved canonical `participant_id` is stored on the phase; CVAT's local ID is never treated as a canonical identity by itself. The canonical interval is half-open, `[start_timestamp_s, end_timestamp_s)`, using the actual presentation timestamps of the marked frames. This avoids treating the last annotated frame's timestamp as an inclusive duration endpoint and avoids deriving duration from nominal FPS.

The exporter rejects missing, duplicate, unmatched, out-of-order, zero-duration, or conflicting boundary pairs. It does not infer missing boundaries from adjacent stages or from first/last occurrences of legacy `E_serve_stage`. The canonical `phases` contract requires explicit start and end timestamps. The point-timed `B_contact_racket` annotation remains a separate event; contact must not be encoded as a duration-bearing phase.

The active `labels.json` and proposed v1.1 template remain unchanged. v1.2 is a separate proposal pending CVAT UI import/export pilot validation.

## Review and confidence metadata

The current CVAT `P_player_skeleton` parent label has a `player_id` track attribute, but its point sublabels do not define explicit `visibility`, `confidence`, `human_corrected` or `review_status` attributes. CVAT's native per-shape `occluded` and `outside` flags are available and are preserved by the TennisLabAI parser; an explicit `uncertain` state and reviewer/correction history are not represented in the current label file.

The conceptual `label_schema.yaml` describes a richer target vocabulary than the current CVAT configuration. It must not be described as a byte-for-byte CVAT template until these fields are added or a documented import/review workflow supplies them.

The current TennisLabAI branch contains a CVAT-to-Canonical-Research-Record exporter. It maps explicit phase-boundary pairs and serve-context attributes, and validates generated records against the pinned Protocol JSON Schema in CI. This is synthetic-fixture validation; a live CVAT UI round-trip remains outstanding.

The current CVAT configuration also has no top-level `serve_type` tag. Some serve classification information is carried by `B_contact_racket.stroke_type` and `spin`. The companion TennisLabAI adapter now applies this explicit mapping:

| CVAT track attribute | Canonical field | Mapping |
|---|---|---|
| `stroke_type=serve_flat` | `serve_context.serve_type` | `flat` |
| `stroke_type=serve_kick` | `serve_context.serve_type` | `kick` |
| `stroke_type=serve_slice` | `serve_context.serve_type` | `slice` |
| `stroke_type=unknown` | `serve_context.serve_type` | `unknown` |
| `spin` | `serve_context.spin` | Exact vocabulary match (`topspin`, `backspin`, `flat`, `unknown`) |

Raw CVAT attributes remain preserved in observation `source_metadata`. Unrecognized values map to canonical `unknown`, not to a guessed class. Conflicting values across racket-contact tracks, or conflicts with caller-supplied canonical serve context, cause the adapter to fail rather than selecting one silently. Other attributes such as `grip_type`, `impact_zone`, `frame_exact`, and ground-contact `bounce_type` remain preserved as source metadata pending explicit canonical mappings.

## Canonical source metadata mapping

Each imported observation may carry an optional `source_metadata` object alongside its canonical fields:

- `format`: source format identifier (currently `CVAT for video 1.1`).
- `label`: exact CVAT parent/track label, such as `P_player_skeleton`, `R_racket_skeleton`, or `B_ball`.
- `shape_type`: original CVAT shape family (skeleton, points, ellipse, and so on).
- `track_attributes`: original CVAT track-level attribute names and serialized string values.
- `shape_attributes`: original per-shape attributes such as `occluded`, `outside`, `keyframe`, `z_order`, or `rotation`, when present.

The canonical fields remain authoritative for interpretation: `geometry` stores normalized geometry, `visibility` stores the mapped visibility state, `source.kind` records how the record entered the canonical system, and `review_status` records its review state. Raw source attributes are retained for audit and future remapping; they must not be used to infer human authorship, approval, or confidence.

For CVAT XML imports, use `source.kind = imported`, `source.tool = CVAT`, and `review_status = unreviewed` unless independent evidence establishes a different workflow state. A CVAT track attribute such as `player_id` or `stroke_type` must be preserved verbatim in `track_attributes`; mapping it to a canonical semantic field is a separate, explicit transformation. Unknown or ambiguous values must remain unknown rather than being replaced with a convenient default.

Frame index and timestamp remain canonical top-level fields. Timestamps must come from the video's presentation timestamps or an explicitly identified timing derivation; do not infer them from nominal FPS when a reliable timestamp source is available.

## IMU

The current CVAT project labels do not contain an IMU stream or per-frame IMU validation label. This is intentional for the canonical model: IMU samples belong in a separate, time-stamped sensor stream with sensor identity, body segment, calibration, clock relationship and synchronization uncertainty. Field records may omit IMU entirely.

## Known integration boundary

The current TennisLabAI parser preserves CVAT point visibility states, track IDs, all player keypoints, all ball tracks and the separate ball-centre point. Its legacy analysis arrays remain single-player and 18-joint oriented; the preparation stage rejects multiple player tracks rather than silently selecting one. The new canonical exporter is separate from the legacy `labels.pkl` path and does not imply that court calibration, IMU synchronization, or live CVAT validation are implemented.
