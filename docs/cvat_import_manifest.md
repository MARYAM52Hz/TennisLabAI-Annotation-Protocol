# CVAT Import Manifest contract

## Purpose

A CVAT XML export does not contain enough information to prove which project/task configuration produced it. The import manifest is a separate, versioned provenance artifact that binds the exported annotation file to the CVAT resource identity, the retrieved task configuration, the registered annotation profile, source media and importer build.

The manifest is not a substitute for the Canonical Research Record, and it does not change the active CVAT labels or keypoint taxonomy.

## Required evidence

- `project_id` and `task_id` identify the source CVAT resources; `job_ids` are optional.
- `annotation_export.sha256` is the SHA-256 of the exact XML export bytes.
- `task_configuration.sha256` is the SHA-256 of the exact configuration payload retrieved from CVAT. It is not the Git blob SHA-1 of the checked-in template.
- `annotation_profile.registered_config_blob_sha1` pins the registered template configuration already declared by the Protocol profile registry.
- `task_config_match` records how the importer established that the retrieved task configuration corresponds to the registered profile. `unverified` is representable for audit but must never authorize canonical player-skeleton export.
- `source_media.sha256` is nullable when the original media is unavailable; absence is explicit, not a match.
- `importer.source_commit` pins the importer code. The environment reference may point to a separately retained lockfile/container digest.

## Integrity and lifecycle

A manifest is immutable after acceptance. Corrections, re-exports, changed task configuration, or a new importer build produce a new manifest ID and a new artifact; do not overwrite the historical manifest. Keep the XML checksum, task-configuration checksum and registered-template Git blob SHA-1 as distinct values.

The importer must retrieve the configuration from the actual CVAT task/project API or a project backup. It must not infer the configuration from visible skeleton points or from the XML export. For normalized equivalence, the normalization algorithm and version must be pinned, and the importer must compare the complete relevant label/attribute/skeleton structure, including the exact ordered 33 player keypoints. The 22-point legacy export, 18-joint reconstruction subset and COCO-17 projection are separate profiles and cannot be relabelled as the 33-point profile.

## Validation boundary

JSON Schema validates shape, required identifiers and checksum syntax. It cannot verify that IDs exist in a live CVAT instance, that bytes were actually retrieved from CVAT, that a checksum matches an artifact, or that normalized configuration equivalence is true. Those checks belong in the importer and its integration tests. A schema-valid manifest is not proof of annotation quality or scientific validity.

The example is synthetic and uses illustrative IDs/checksums only; it is not evidence of an actual CVAT task or export.
