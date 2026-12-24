# CVAT v1.2 phase-boundary pilot

## Additional v1.2 phase-boundary pilot

Run this as a separate test project; do not overwrite v1.1 or an active project.

1. Import `cvat/project/labels.v1.2.json`.
2. Confirm `E_serve_phase_start` and `E_serve_phase_end` appear as frame tags.
3. For one test serve, add matching start/end tags for at least two phases, using the same `phase_type` and `player_id` on each pair.
4. Export the video task as CVAT XML and verify that each tag retains its label, frame index, `phase_type`, and `player_id`. Do not leave `player_id=unknown` on a phase marker. Confirm the corresponding `P_player_skeleton` track has the same local `player_id`.
5. Confirm the start tag is placed on the first frame belonging to the phase and the end tag on the first frame after it.
6. Confirm the end marker is later than the start marker and that adjacent phases do not overlap.
7. Run the TennisLabAI canonical exporter with presentation timestamps and an explicit `participant_id_by_track` mapping. Verify that each generated phase has the expected canonical `participant_id`, uses the paired frame PTS values, and validates against the pinned Protocol JSON Schema.
8. Test missing, duplicate, mismatched, and out-of-order boundary tags; each must be rejected rather than silently repaired.

A successful JSON import alone is not sufficient. Record the CVAT version, project/task settings, exported XML, and round-trip result. Until this pilot passes, v1.2 remains a proposal and must not replace the active template.
