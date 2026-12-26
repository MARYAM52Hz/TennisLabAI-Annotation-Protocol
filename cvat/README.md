# CVAT Configuration

This directory contains versioned CVAT label definitions for the TennisLabAI annotation workflow.

## Available templates

- `project/labels.json`: legacy/current v1 template. Preserve this for existing CVAT projects and historical exports.
- `project/labels.v1.1.json`: proposed v1.1 template with neutral defaults. It preserves all label names and skeleton landmark names/order from v1 while changing selected attribute semantics.
- `project/labels.v1.2.json`: proposed v1.2 template that replaces the ambiguous frame-level `E_serve_stage` tag with explicit `E_serve_phase_start` and `E_serve_phase_end` boundary tags. It preserves all non-temporal v1.1 labels and skeleton landmarks.

## Migration warning

Do not replace the active template in an existing CVAT project without exporting a backup and testing the import/export cycle. A repository JSON file does not automatically update an already-created CVAT project. Create a separate test project/task for each proposed template version. Do not migrate active projects or historical annotations in place.

The v1.1 pilot checklist is in [`docs/cvat_v1.1_pilot.md`](../docs/cvat_v1.1_pilot.md); the v1.2 phase-boundary checklist is in [`docs/cvat_v1.2_phase_boundary_pilot.md`](../docs/cvat_v1.2_phase_boundary_pilot.md).

The conceptual taxonomy is documented in [`schema/label_schema.yaml`](../schema/label_schema.yaml). The CVAT-to-research mapping and known differences are documented in [`docs/cvat_mapping.md`](../docs/cvat_mapping.md). Attribute semantics and historical-default caveats are documented in [`docs/cvat_attribute_policy.md`](../docs/cvat_attribute_policy.md).
