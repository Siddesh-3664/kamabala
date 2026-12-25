# Domestic buffalo rig proof v15 — current no-IK baseline

Date: 2026-12-14; Blender 5.1.1.

- Generator: `tools/blender/rig_domestic_buffalo_candidate.py`.
- Output: `domestic_water_buffalo_rig_proof.blend`; 25-frame MP4 and still renders in this folder.
- Rig: 22 bones, idle/breathing and walk actions.
- Source mesh copy: 7,748 coincident seam boundary edges welded to 0; 9,950 vertices and 19,900 triangles; bone-heat weighting succeeded with zero fallback vertices.
- Visual review: neutral frame preserves the source pose; walk frame shows modest leg movement without the severe torso tearing of the IK experiments. The animal does not lock its hooves to ground and does not travel or transfer body weight.

This is the best current reproducible animation baseline, but it remains a prototype. It has no IK/contact solution, no gait-speed suite, no Unity export/import, and no approval of the pale source coat or proportions for Kambala racing. Do not ship it.
