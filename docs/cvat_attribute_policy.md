# CVAT attribute policy and legacy-export audit

## Scope

This document describes the defaults in the current `cvat/project/labels.json` and how to interpret exported annotations. The file is used by existing CVAT projects, so its values must not be changed casually: changing a repository JSON file does not automatically migrate labels or already-exported annotations in a CVAT project.

## Current defaults that require explicit review

| Label / attribute | Current default | Why it is unsafe to treat as observed data |
|---|---|---|
| `P_player_skeleton.player_id` | `1` | May silently assign a track to player 1. Confirm identity when more than one person is present. |
| `R_racket_skeleton.player_id`, `R_racket_face.player_id` | `1` | Must agree with the player holding the racket. |
| `R_racket_skeleton.grip_type` | `Continental` | Grip cannot be assumed from a generic default; visual evidence may also be insufficient. |
| `B_ball.blurred` | `false` | A fast or low-resolution ball may be blurred even if the default remains false. |
| `B_ball.ball_state` | `in_play` | A ball track may include a stationary/toss/other state; verify the intended interval and semantics. |
| `B_contact_racket.player_id` | `1` | Must refer to the serving player. |
| `B_contact_racket.frame_exact` | `true` | Selecting a frame does not establish that the true physical contact time is resolved to that frame. |
| `B_contact_racket.impact_speed_kmh` | `0` | Zero is a numeric value, not “not measured”. Do not use it as a missing-value code. |
| `B_contact_racket.spin` | `flat` | Spin type must not be inferred from the default. |
| `B_contact_racket.stroke_type` | `forehand_topspin` | This is especially misleading in a serve dataset; it is not a serve label. |
| `B_contact_racket.grip_type` | `Continental` | Must not be treated as a measured grip. |
| `B_contact_racket.impact_zone` | `sweet_spot` | Contact-zone classification needs evidence and may be indeterminate from video. |
| `B_contact_ground.bounce_type` | `normal` | Bounce classification must be reviewed, not assumed. |
| `B_contact_ground.side` | `near` | Court side depends on camera/court orientation and must be checked. |
| `B_contact_ground.frame_exact` | `true` | A selected frame may only approximate the physical bounce instant. |
| `M_player_info.WTN` | `Beginner` | Skill level is participant metadata; do not infer it from a default. |
| `M_player_info.dominant_hand` | `right` | Confirm from participant information or reliable observation. |
| `E_serve_stage.player_id` | `1` | Must match the player performing the serve. |
| `E_serve_stage.stage` | `start` | Each tag must be deliberately assigned to its intended phase interval. |

## Evidence from the checked-in example export

The checked-in `IMG_7122_side_annotations.xml` export contains serialized attribute values matching several defaults, including:

- `stroke_type=forehand_topspin`
- `spin=flat`
- `impact_speed_kmh=0`
- `frame_exact=true`
- `impact_zone=sweet_spot`
- `grip_type=Continental`
- `ball_state=in_play`

This proves that default-looking values are present in an exported annotation file. It does **not** prove whether an annotator intentionally selected each value or left the default unchanged. The XML alone cannot recover that distinction.

Consequently, do not automatically rewrite these values in historical exports. Flag them for review against the source video, participant metadata, and annotator records. In particular, interpret `impact_speed_kmh=0` as “value requires verification”, not as a valid measured serve speed.

## Recommended policy for ongoing annotation

1. Treat every defaulted attribute as **unverified until explicitly reviewed**.
2. Record unknown/unavailable values as missing or through a dedicated `unknown`/ `not_assessed` option in a future versioned template. Do not overload valid categories or numeric zero.
3. Only mark `frame_exact=true` when the source video genuinely supports frame-level contact/bounce localization. Otherwise set false.
4. For serve records, select a serve-specific `stroke_type` (`serve_flat`, `serve_kick`, or `serve_slice`) only when supported; do not leave `forehand_topspin` as a default.
5. Keep player identity consistent across player skeleton, racket, racket face, contact point, and phase tags.
6. Separate measured metadata (e.g. radar speed, participant-reported handedness) from visual estimates and annotator judgements.
7. For existing CVAT projects, retain the exact template version used. Do not replace `labels.json` in place without a migration plan and a test export.

## Proposed next template revision

A future versioned CVAT template should:
- add neutral `unknown` or `not_assessed` values where semantically appropriate;
- remove misleading defaults such as `forehand_topspin`, `Beginner`, `right`, `Continental`, `flat`, `normal`, `sweet_spot`, and `frame_exact=true`;
- represent unavailable numeric speed as missing, not zero;
- clarify whether `player_id` is a track identity or participant identity;
- keep the current template unchanged for existing tasks until their migration/export compatibility is verified.

A proposed v1.1 template is now checked in at `cvat/project/labels.v1.1.json`. It preserves the v1 label names and skeleton point names/order while introducing neutral defaults and serve-specific stroke values. It remains a proposal until a separate CVAT test project has successfully imported it and produced a validated export. The active `labels.json` has not been replaced.
