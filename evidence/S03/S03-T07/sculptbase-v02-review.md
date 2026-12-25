# Custom Bubalus sculpt base v02 — review

Date: 2026-12-14

## Artifact and reproducibility

- Script: `tools/blender/custom_bubalus_sculptbase_v02.py`
- Blender: 5.1.1; headless command used the existing Blender installation. No dependencies were installed.
- Output: `bubalus_sculptbase_v02.blend` and `bubalus_sculptbase_v02.png` in this folder.
- Build log: `sculptbase-v02-build.log`; process exit code 0.
- Reported fused-body mesh: 31,186 vertices / 31,180 polygons, before the unapplied preview subdivision modifier.
- The prior `bubalus_custom_blockout.blend` and its render were not overwritten. The user's open Blender session was left untouched.

## Modeling pass

The X-axis faces forward. Blender joins and voxel-remeshes the barrel, chest, shoulder rise, neck, head, muzzle and upper limbs at 0.022 m before smoothing. Separate details include lateral sweeping horn curves, ears, eyes, nostrils, tail, lower cannons and paired hoof lobes. A node-based noise/color material adds modest hide variation and bump. The local CC0 Indian-water-buffalo photo at `evidence/S03/S03-T01/references/` was consulted only as a broad anatomy reference; its source record identifies it as an Assam/Kaziranga wild-range animal and therefore it does not establish Kambala-breed proportions.

## Visual gate result

The v02 render is easier to read as one continuous buffalo form than v01's visibly intersecting ellipsoids. It still looks synthetic and blockout-like: eye scale, muzzle/face forms, limb transitions, surface variation, horn proportions and overall species/breed-specific anatomy need substantial human-guided work. This is not a realistic production model and is not acceptable as a replacement in the playable game. It has no armature, skin weights, animation, Unity import, or Android profiling. Do not represent the rendering as proof of realism. A new CC BY 2.0 close frontal domestic Asian water buffalo photo by Mike Prince was added as anatomy reference at `evidence/S03/S03-T01/references/`; it improves access to facial proportions and surface detail, but not Kambala-specific body shape.

The current open-license asset search also failed to produce a new accepted candidate: the Sketchfab kenchoo lead is described as Asian buffalo and marked CC Attribution, but direct page and API fetches returned HTTP 403; the Mint CC0 meshes were previously reviewed and rejected for final art. See `../S03-T09/candidate-license-review.md`.

## Next work

1. Obtain a locally inspectable, properly licensed domestic Indian water buffalo reference set showing front, side, rear, horn profile, hoof and head detail. Avoid treating the current wild-range photo as a breed reference.
2. Refine the fused mesh with a Blender viewport sculpt pass or reproducible shape/curve control points and verify silhouette from orthographic views before rigging.
3. Add rigging and animation only after the base anatomy is approved; validate planted hoof contact and pair synchronization.
4. Export to Unity only after visual/art and license gates pass.
