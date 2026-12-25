# Regional PBR bake — review only

Blender 5.1.1 completed three 1024px UV bakes on the preserved CC0 domestic buffalo candidate: sRGB base color, linear roughness and tangent normal. The script uses approximate spatial masks for horns, hooves and muzzle; the source is a single connected 9,950-vertex shell, so island selection cannot isolate them. The original mesh and user's open Blender session were preserved.

The baked maps were loaded into a fresh PBR material and rendered on the mesh in `baked_three_quarter.png`, `baked_side.png` and `baked_front.png`. The darker hide and some color separation carry through the bake. The side/front review still shows malformed feet, closed-looking eyes, overly broad bright highlights and horn shape that needs regional review. The masks are approximations; the bake does not repair anatomy or animation. No Unity integration or production approval is claimed.

Reproduce with `tools/blender/bake_buffalo_regional_pbr.py` followed by `tools/blender/render_buffalo_baked_pbr_review.py` on the v15 source blend. The bake and render logs both ended successfully. `buffalo_regional_pbr_review.blend` contains the packed maps and a resting review rig. The texture maps are intended for the original UV layout; verify UVs and normal conventions after FBX import before use.
