# Jockey asset candidates and terms

Checked: 2026-12-14. No purchase, subscription, paid AI service, or credit service was used.

## Imported Indian male figure

- Source: [Mint — Realistic Young Indian Man](https://mint.gg/free-3d-models/realistic-young-indian-man)
- File: `realistic-young-indian-man.glb` (1,399,260 bytes)
- SHA-256: `E0574A9A7080F70B8B1F149EFA9C18691344DF473CD6C7AEF93FEDF12C5B85A2`
- Publisher lists CC0 1.0 Universal, commercial use and modification allowed without attribution; the page covers the embedded textures. Publisher describes the asset as a static, single-mesh young Indian man with shirt, trousers and sandals, 19,896 triangles, 3 textures, no rig or animation.
- This is a humanoid visual/rigger candidate, not a Kambala jockey asset: the hands are clasped at the waist, the clothes are casual, the pose is a standing figure, and no racing references were used to change it.

## Rigged base mesh investigated

- Source: [Innerscene — Human base mesh with editable 53-bone rig](https://www.innerscene.com/tools/library/3d-parts/human-base-mesh-with-editable-53-bone-rig-8e7c8ab1)
- File: `human-base-rigged.glb` (4,994,820 bytes)
- SHA-256: `F3CD655E44AF0A79786B1B4349C4ACF1AE342FE6BD0D5FC714E68470DEA1B429`
- Publisher lists CC0/public domain, commercial use, modification and redistribution allowed without credit. The publisher says it is built from MakeHuman/MPFB CC0 assets, has a 53-bone skin rig, and is a neutral gray anatomical base.
- Blender inspection found 70,985 body vertices, 107,024 triangles, 53 vertex groups, an armature modifier, and a separate unweighted 42-vertex Icosphere utility object. It is retained as a rigging reference only; its gray mannequin appearance is not final art.

## Derived review export

- `jockey_rigging_candidate.fbx` is a separate Blender-derived mesh from the Innerscene asset. The exporter removes the utility object, adds provisional skin/shirt/trouser material regions, and reduces the body to 16,319 vertices / 19,264 triangles while retaining 53 vertex groups and the original armature.
- Preview screenshots: `jockey-base-front.png`, `jockey-base-threequarter.png`.
- The material regions are flat surface coloring, not tailored clothing. The figure remains a neutral A-pose and is not promoted to game use.

## Rigging experiment on the Indian male model

- `indian_jockey_rig_test.fbx` is derived separately from the Mint figure: 12,828 vertices, 19,896 triangles, 18-bone custom skeleton, and deterministic nearest-segment skin weights.
- Blender bone-heat automatic weights emitted a failure warning and left all 12,828 vertices unweighted. The script detected this and replaced them with custom weights: zero unweighted vertices; 17 deform-bone groups all have assigned vertices. The brace-pose sample moved the evaluated skinned mesh by up to 0.11255 m.
- This technical result is not enough for production approval. The weights and pose need review; the figure still has casual clothing and clasped hands. It is integrated only as a prototype candidate, and it has not been installed or visually checked on an Android device.

## Unity import and playable prototype integration

- `tools/blender/bind_static_jockey_candidate.py` generated `indian_jockey_rig_test.fbx`, frame sequence 1–46 action `Jockey_Brace_Test`, and front/brace review images. Unity import emitted `Kambala_Jockey_Rig|Jockey_Brace_Test`, created a Generic avatar, and measured a 0.10787 m baked-mesh deformation. Detailed result: `unity-jockey-validation.txt`.
- Blender’s FBX embed did not preserve usable PBR texture assignments in Unity. `tools/blender/extract_glb_pbr_maps.py` extracted the three source images and converted glTF ORM channels (blue metallic, inverse green roughness) into Unity Standard metallic-red/smoothness-alpha packing. Unity generated `IndianJockey_PBR.mat`; material render is visible in `jockey-unity-brace-preview.png`.
- The Unity Editor pipeline created `Assets/Resources/PrototypeJockeyCandidate.prefab`, and `PrototypeRace.BuildPair` loads it. The Unity composition preview log records `JOCKEY_RUNTIME_RESOURCE=FOUND; animators=1; skinnedRenderers=1`; screenshot: `race-pair-jockey-preview.png`.
- Latest Android build log: `android-jockey-candidate-build.log`, `ANDROID_BUILD_RESULT=Succeeded; errors=0`. APK: `game/Builds/Android/KambalaLegendsPrototype.apk`, 37,800,545 bytes, SHA-256 `040ECF90C94EEE1163BD340F36650C177408B67B6A14C494725EB43E63C7C543`. Archive scan found `PrototypeJockeyCandidate`, `Jockey_Brace_Test`, and all three extracted PBR maps. APK v2 signature verified, one signer.
- No Android device is connected; no physical install, on-device touch/play, frame-rate profiling, or visual acceptance has been performed. The Unity preview is an Editor-rendered assembly, not a runtime screenshot.
- Production limitations remain: casual clothes and sandals, clasped hands, standing pose, no Kambala-specific board/reins, unreviewed nearest-bone weights, no pose/attire review by a local Kambala expert. Keep the candidate marked prototype-only.
