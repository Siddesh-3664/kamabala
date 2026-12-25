# Slate Water Buffalo

Stable ID: `ancient_east_water_buffalo`. One stylized adult female domestic water buffalo for an ancient East rural scene. Static and unrigged. GAME and HERO are alternative fidelity tiers of the same asset, not separate designs or an automatic LOD system.

## Authorship and source

This is a substantially reshaped CC0 derivative of Lyndon Daniels' bovine mesh from *Realtime Rancher's 3D Model Pack*. The starting mesh and inherited UV scaffold are third-party data. They are not claimed as wholly original, and the unmodified source cow is not counted as a delivered asset.

New work includes broad skull and muzzle proportions, low heavy neck, shoulder correction, drooping ears, connected swept buffalo horns, integrated orbital closure and inset eyes, actual divided-hoof sole grooves with connected heels, restrained neck folds and tail tuft shaping, original regional skin/keratin/eye surface authoring, runtime image bakes and two fidelity tiers. No original downloaded textures, materials, scripts, drivers, animation or rig are reused. See `LICENSE_PROVENANCE.txt`, `PROVENANCE.json` and `source/`.

## Use

Import one GLB into a compatible workflow, or open the corresponding editable Blender source. GLBs embed their maps. Final image-PBR Blender sources pack their images and also use relative `textures/` paths. All three runtime materials share one 2048² base-color map, one 2048² tangent-space normal map and one 2048² ORM map. The separate roughness PNG is an authoring intermediate, not an additional runtime image.

Units are metres. Blender +Y points toward the muzzle and +Z is up. glTF uses its normal Y-up axis conversion. The pivot is at the ground reference under the body; the sole surfaces sit 3 mm above that reference. Source scenes contain only the animal; presentation ground, cameras and lighting exist only in review renders.

GAME contains 76,142 triangles; HERO contains 166,924 triangles. Each has one continuous animal mesh and three materials. The overall bounds are approximately 1.834 m wide, 3.044 m long and 2.247 m tall including the horns.

Choose GAME for ordinary static scene use. HERO samples the same curved form more densely for close views. This animal has no skeleton, weights, facial controls, animation, collision, physics, distance LODs or target-engine certification. Rigging and deformation retopology require additional work before animation.

## Materials

The skin uses an authored graphite-slate field, warmer upper shoulder and darker underside. Fine cellular grain is confined to the moist muzzle; irregular directional relief is confined to neck/shoulder and small joint regions. The rest of the hide is deliberately calm. Warm keratin blends from the same skin color and roughness fields at the horn root, with darker tips, restrained growth relief and UV-aligned fibres. Inset brown irises and horizontal pupils sit on the integrated shallow ocular caps; a curved corneal normal and wet clearcoat produce reflections without adding protruding eye spheres.

Base color is an emission bake with no light baked into the color. Roughness includes regional hide, muzzle, tail and keratin differences. The +Y/OpenGL tangent normal is baked from the authored surface shaders. ORM is R=1 (neutral, not baked AO), G=linear roughness, B=0 (nonmetal). The shared UV atlas is not unique lightmap space; new cut-surface patches use the reserved lower strip.

The ocular clearcoat uses glTF's fixed 1.5 coat IOR. The GLB uses the KHR_materials_clearcoat extension; a viewer without this extension may simplify the eye response. No extra corneal image is added: the coat shares the normal atlas.

Three 2K maps cost 48 MiB as decoded RGBA8 base levels, approximately 64 MiB with full uncompressed mip chains. Actual engine formats, compression and GPU memory may differ.

## Rebuild and evidence

The source scaffold is sanitized literal mesh/face/UV JSON. Build scripts use the already installed Blender with automatic execution disabled. No network access, downloads, external scripts or paid services are needed to rebuild. `authoring/build_source.py` constructs each tier; `authoring/bake_export.py` bakes GAME's shared atlas and exports each tier. GAME must be baked before HERO export.

Final checks and image receipts are under `qa/`. Matched source and fresh GLB renders use the same camera, lights, image settings and seed. Exact source/GLB triangle matching and per-corner UV, normal, tangent, reconstructed bitangent and handedness checks are independent of the rendered comparison. The read-only `GAME_source_glb_tangent_frames.json` and `HERO_source_glb_tangent_frames.json` record full TBN numerical parity, the normal-map +Y convention and immutable source/GLB hashes. Per-face UV-derivative signs are diagnostic rather than a replacement for an averaged MikkTSpace frame: eight GAME corners and sixteen HERO corners have documented local derivative disagreements already present in the source. The source/GLB TBN and handedness agree; the diagnostic includes adjacent frames, UV conditions, embedded-map samples and projections into existing review images. See `qa/TBN_DIAGNOSTIC_REVIEW.md`. Technical verification does not constitute zoological, historical or animation-readiness certification.
