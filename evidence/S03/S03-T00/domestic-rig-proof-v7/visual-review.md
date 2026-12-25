# Domestic buffalo rig proof — visual review

Date: 2026-12-14; Blender 5.1.1.

- Generator: `tools/blender/rig_domestic_buffalo_candidate.py`
- Scene: `domestic_water_buffalo_rig_proof.blend`
- Preview frames: `idle_frame_01.png`, `walk_frame_07.png`
- Structure: 22 bones; 14,206 vertices; 19,900 triangles; idle/breathing and walk actions; zero vertices left without a group.
- Skinning: Blender envelope weights plus spine fallback on 7,578 vertices. The built-in bone-heat attempt failed to solve one or more bones on this imported shell. Initial nearest-bone weights visibly tore the torso; envelope radii reduced the gross tearing but did not produce release-quality deformation.

## Result

The idle frame preserves the static source silhouette. The walk frame shows a first pass of leg/head/tail articulation but remains too subtle and has visible deformation artifacts around the lower chest/shoulders. The walk clip has no IK, ground-contact solver, stride-speed validation, or animation review across the full cycle. This proves Blender can create and render a rigged candidate scene; it does **not** prove realistic locomotion or suitable production skinning. Keep the original GLB unchanged and keep this `.blend` internal/prototype-only.

This was the best visual test at the time it was rendered. Later v9/v11 scenes correct limb landmarks after measuring the source mesh; v11 also welds duplicate seam vertices and successfully uses bone-heat weights. See the current [v11 visual review](../domestic-rig-proof-v11/visual-review.md). Earlier failed experiments remain in `../domestic-rig-proof/` and `../domestic-rig-proof-v2/`; v3/v4 bone-heat attempts failed and v5 needed broad vertex fallback.
