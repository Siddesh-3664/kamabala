# South Kanara proportion studies v03/v04

Date: 2026-12-14  
Status: internal modeling studies only; rejected for production and Unity integration.

## Regional target and reference

The intended Kambala animal is the domestic South Kanara/Kanara buffalo (*Bubalus bubalis*). Kathiravan et al., “South Kanara buffaloes in India,” *Animal Genetic Resources Information* 43 (2008), pp. 73–77, describes a medium build, black skin, coat colors including black, long head and broad forehead, moderate dewlap, sloping shoulder, straight wide back, strong legs/hard hooves, and horns curving backward, sideward and downward. Its sampled adult-male means include body length 124.5 cm, withers height 119.0 cm, and horn length 51.0 cm. These sample statistics are not a universal standard. Source: [FAO paper](https://www.fao.org/4/i0390t/i0390t.pdf#page=78). Kambala context: [Karnataka Tourism](https://karnatakatourism.org/en/experiences/kambala/).

## Reproducible work

- Script v03: `tools/blender/custom_south_kanara_buffalo_v03.py`
- Output v03: `south_kanara_proportion_v03.blend`, `south_kanara_proportion_v03.png`, and `south-kanara-v03-build.log` in this directory.
- Script v04: `tools/blender/custom_south_kanara_buffalo_v04.py`
- Output v04: `south_kanara_proportion_v04.blend`, `south_kanara_proportion_v04.png`, and `south-kanara-v04-build.log` in this directory.
- Tool: Blender 5.1.1 headless on the existing Windows installation; no dependency installed.
- v03 process exit: 0. v04 process exit: 0. v04 log reports fused hide body 42,892 vertices / 42,886 polygons and successful `.blend` save and PNG render.
- v04 adjusted lens/framing, studio light energy and horn curve thickness. It did not change the underlying sphere-derived masses into production anatomy.

## Visual review and limits

v03 was visibly overexposed, cropped at the muzzle, had an exaggerated thick horn and mouth line, and read as a smooth toy-like model. v04 frames the whole animal and reduces the horn prominence, but the lower studio energy makes the hide too dark to inspect well. Both still show obvious disconnected rounded body/limb forms, oversized glossy eyes, simplified muzzle/nostrils, smooth cylindrical legs, and no convincing hide or muscle anatomy. These are not realistic South Kanara buffalo models and are not animation-quality assets.

There is no rig, animation, UV validation, Unity import, Android profiling, or local Kambala expert approval. A successful render proves only script execution. Keep the user’s open `bubalus_custom_blockout.blend` untouched. Next modeling gate: obtain licensed side/front/rear domestic South Kanara references and use those to guide a sculpting pass that joins the masses and fixes head, horn, leg, and hoof anatomy; then request visual review before rigging.

## Rights

The FAO article is used here as a linked research source. Its embedded figures/photos are not copied into the game or reference folder. The scripts and procedural output are project-generated internal prototypes; no external mesh, texture, paid asset, paid service, API, or credit was used for v03/v04.
