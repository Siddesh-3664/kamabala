# South Kanara anatomy study v06 — review

Date: 2026-12-15  
Status: rejected internal study; not production art and not Unity-integrated.

## Reproducible output

- Generator: `tools/blender/custom_south_kanara_buffalo_v06.py`
- Blender: 5.1.1, background process; exit code 0. No application window was opened and the user's open Blender document was not loaded or saved.
- Scene: `south_kanara_anatomy_v06.blend`
- Three renders: `south_kanara_v06_side.png`, `south_kanara_v06_front.png`, and `south_kanara_v06_rear.png`
- Build log: `south-kanara-v06-build.log`
- Fused main mesh: 172,650 vertices / 172,648 faces after a 6 mm voxel remesh.

## Reference use

The side silhouette was informed by the documented South Kanara breed description/morphometry and the licensed Kambala action photo; facial details were informed by the licensed close-up domestic buffalo photo. The photos do not provide orthographic side/front/rear views of a South Kanara animal. Their licenses and attribution records remain in `evidence/S03/S03-T01/references/`. They are guidance only and are not textures or geometry in the generated file.

## Visual gate: FAIL

The side render remains visibly stylized. The torso and limbs read as separate swollen forms despite the fuse pass; transitions show broad bands and abrupt shoulder/hip changes. Eye, muzzle pad and hooves remain toy-like. The hide is uniformly gray/soft rather than convincing wet black hair/skin. Horns lack convincing roots and keratin surface detail. The mesh is not retopologized and already has 172k faces before the remaining details; it is not suitable for Android. No armature, weights, animation, Unity import, or expert review was completed. This is no realism approval and must not replace the live-game animal.

## Disposition

Preserve v06 only as a negative prototype study. Continue the zero-budget asset search and obtain better reference coverage or a human-guided sculpt pass. A production candidate needs accepted South Kanara anatomy, coherent topology, mobile LODs, rigging and gait/contact validation before Unity integration. Do not mistake successful script execution or a dense voxel mesh for quality.
