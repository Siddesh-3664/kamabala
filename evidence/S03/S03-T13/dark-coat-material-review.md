# Dark-hide material study — further work required

Date: 2026-12-15  
Source: preserved CC0 domestic water buffalo rig proof v15; no source asset was overwritten.  
Tool: Blender 5.1.1, background render.

## What was generated

- Script: `tools/blender/create_buffalo_dark_coat_variant.py`.
- Derived review file: `domestic_buffalo_dark_coat_variant.blend`.
- Latest comparison renders: `grain_hide_value_012.png` and `grain_hide_value_004.png`; the saved review material uses value 0.08. Earlier `darkcoat_value_*` and `nonmetal_hide_value_*` renders are superseded experiments.
- Mesh retained at 9,950 vertices / 19,900 triangles with the existing 22-bone rig and embedded albedo, normal and ORM maps.
- Blender exited 0; details are in `dark-coat-build.log` and `dark-coat-material-report.json`.

## Review result

The first albedo-only attempts remained pale. Removing the source metallic connection, reducing specular response, and then adding variable roughness and fine grain produced a visibly darker, textured review render. The changes were made together, so their individual contributions have not been measured. The latest result still has a bright, fairly uniform sheen, poor separation of hooves and hide, and unresolved anatomy and eye detail. It is a material study, not a production-art pass. No Android or Unity import was attempted.

Separate hide, horns, muzzle and hooves with region-specific materials or masks; reduce and vary the sheen under neutral and race lighting. The procedural Blender noise and roughness nodes will need baked texture maps or a matching Unity shader before export. Review the resulting textures in Unity and on Android only after visual review. The underlying mesh's regional anatomy and animation/contact remain unapproved.

The user's already-open Blender window and file were not touched. The isolated `.blend` is retained for repeatable review only.
