# South Kanara continuous-surface study v05

Date: 2026-12-15  
Status: internal proportion/surface study; not production art and not Unity-integrated.

## Build evidence

- Automation: `tools/blender/custom_south_kanara_buffalo_v05.py`
- Review automation: `tools/blender/review_south_kanara_v05.py`
- Blender 5.1.1 headless build exited 0. Log: `south-kanara-v05-build.log`.
- Saved scene: `south_kanara_surface_v05.blend`.
- Three-view renders: `south_kanara_surface_v05_side.png`, `_front.png`, and `_rear.png`.
- Structure report: `south-kanara-v05-structure.json`.
- The primary fused body reports 81,218 vertices and 81,216 faces after the 9 mm voxel remesh; this is an early sculpt base and exceeds the eventual mobile budget before retopology/LOD.
- Saved `.blend` SHA-256: `B92FF65616F120797DE24ED5BA8DCD29378986F3C8E7BF854144AB469A84BD33`.

## Change from v04

Replaced the round torso/neck/head mass construction with a longitudinal lofted torso, swept loft neck and skull/muzzle profile, and tapered limb lofts, then fused the principal hide meshes. The model follows the domestic South Kanara target constraints documented in `south-kanara-v03-review.md`; the new licensed Kambala photos in `../S03-T01/references/` are race/context and motion references only.

## Manual visual review

The side/front/rear renders show a continuous fused torso without the former torso-sphere intersections. They also reveal that the model still fails the realism bar: trunk proportions are too rectangular, head and muzzle remain simplified, horns/eye details read as separate stylized ornaments, legs have abrupt hip/shoulder transitions, stance is stiff, hooves are rounded, and surface/skin detail is insufficient. The front view reads particularly toy-like. This version is neither rigged nor animated, has no reviewed UVs or authored texture maps, and has no local breed expert approval. Do not import or substitute it in the playable game.

## Next asset action

Use the newly recorded race photographs for pair spacing, running posture, rope routing, wet-track context and jockey coordination. They do not establish breed-specific anatomy. Continue the buffalo mesh from licensed South Kanara side/front/rear imagery and anatomical references; use a conventional sculpt/retopology workflow (or a qualified human sculpt pass) for muscle groups, joint landmarks, muzzle planes, horn roots/shape and hoof anatomy. The current procedural loft is a base-mesh experiment, not a replacement for that work. Do not add animation until the neutral mesh is accepted.

## Rights and provenance

No external geometry or textures were used to generate v05. The CC BY-SA Kambala photos are stored as reference-only files with individual attribution/license notes. They are not game textures and are not packaged into Unity. Any direct adaptation of those photos must comply with the applicable share-alike license and be recorded before use.
