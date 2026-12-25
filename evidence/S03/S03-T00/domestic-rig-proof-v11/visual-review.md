# Domestic buffalo rig proof v11 — visual review

Date: 2026-12-14; Blender 5.1.1.

- Generator: `tools/blender/rig_domestic_buffalo_candidate.py`.
- Saved scene: `domestic_water_buffalo_rig_proof.blend`.
- Still frames: `idle_frame_01.png`, `walk_frame_07.png`.
- Full-cycle preview: `walk_cycle_preview0001-0025.mp4` (1.04 seconds, 480×360, 24 fps, no audio).
- Rig: 22 bones; 25-frame idle/breathing and walk actions.
- Mesh cleanup: weld coincident seam vertices within 0.00005 m on this derived working copy. Boundary edges went from 7,748 to 0; resulting mesh has 9,950 vertices and 19,900 triangles. Face-loop UVs retained.
- Skinning: Blender bone-heat weights succeeded after the weld; all vertices assigned, no spine fallback.

## Review result

The walk clip shows alternating leg movement without the major torso tearing from the previous envelope-weight experiments. Nine sampled frames across the clip show the cycle continuing, but the gait is mild and some hooves lift or drift without a contact lock. There is no root travel or body weight transfer, and the full requested gait set, pair synchronization, jockey coordination, and IK are not implemented. The source's pale coat and broad horn presentation also still need a species/anatomy and Kambala art review. This is an early rigging proof only; it is not accepted final art and must not be treated as release-ready.
