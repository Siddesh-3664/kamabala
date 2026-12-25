# Domestic buffalo rig proof v9 — visual review

Date: 2026-12-14; Blender 5.1.1.

- Source: `../domestic-water-buffalo.glb` (unchanged).
- Reproducible generator: `tools/blender/rig_domestic_buffalo_candidate.py`.
- Scene/render: `domestic_water_buffalo_rig_proof.blend`, `idle_frame_01.png`, and `walk_frame_07.png`.
- Skeleton/actions: 22 bones; idle/breathing and walk clips, 25 frames each.
- Skin: Blender bone-heat weights still fail to solve one or more bones. The script falls back to bone envelopes and a pelvis/spine fallback for 2,388 of 14,206 vertices. Leg envelope coverage now includes lower-leg and hoof groups after adjusting the limb landmarks to match measured hoof positions in the imported mesh.

## Result

The updated rig produces a visible walk pose, but the review render still has sharp deformation artifacts around the near-side shoulder/chest and the feet. That review led to a topology inspection: coincident seam vertices were disconnected, leaving 7,748 boundary edges. The v11 rigging-copy weld resolved the boundaries and made the bone-heat solver work; see the [v11 review](../domestic-rig-proof-v11/visual-review.md). v9 remains an archived failing diagnostic.

Counts from the saved v9 `.blend` at a 0.1 group-weight threshold: front upper 485/487 vertices, front lower 1,329/1,346, front hoof 897/918; hind upper 411/394, hind lower 1,309/1,376, hind hoof 961/1,029. Counts show influence coverage only; they do not measure correct anatomy or weight quality.
