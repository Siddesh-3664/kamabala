# Mud course prototype verification

Date: 2026-12-14  
Budget: INR 0; deterministic local Unity Editor generation only.

## Generated assets

- `game/Assets/Editor/MudTrackPipeline.cs`: seeded procedural base-color, normal, and smoothness texture generator plus the render-preview entry point.
- `game/Assets/Art/Environment/Kambala_Mud_BaseColor.png`
- `game/Assets/Art/Environment/Kambala_Mud_Normal.png`
- `game/Assets/Art/Environment/Kambala_Mud_MetallicSmoothness.png`
- `game/Assets/Resources/PrototypeMaterials/MudCourse.mat`
- `game/Assets/Scripts/PrototypeRace.cs`: replaces the flat course cube with a generated 150 m surface mesh with two shallow ruts.

## Observed verification

- Unity log `android-mud-course-final-build.log`: `MUD_TRACK_GENERATION=PASS`; Android IL2CPP/Gradle `ANDROID_BUILD_RESULT=Succeeded; errors=0`.
- Unity log `mud-course-preview-final.log`: course mesh contains 3,775 vertices and 7,200 triangles; preview content check passed. Image: `mud-course-preview.png`.
- Visual review of the rendered image confirms the textured surface, procedural palm meshes, and imported candidate buffalo render. It also shows clear prototype limitations: repeated terrain pattern, sparse schematic palms, primitive jockey and yoke, no crowd or surrounding ground, and a distant rear camera angle. This is not realistic final environment art.
- APK archive scan found `Kambala_Mud_BaseColor`, `Kambala_Mud_Normal`, `Kambala_Mud_MetallicSmoothness`, `MudCourse`, `PrototypeBuffaloCandidate`, and `Walk_Cycle_CANDIDATE_PROTO` in Unity data files.
- APK: `game/Builds/Android/KambalaLegendsPrototype.apk`; 37,769,158 bytes; SHA-256 `6C99A2E352414CBA3B251F47D3E9B1D0366469511EE69958F1F9F9918AE62FBA`.
- `aapt dump badging`: package `com.DefaultCompany.game`, min SDK 26, target SDK 36. `apksigner verify --verbose`: v2 signature valid, one signer.
- Follow-up rematch build (`android-rematch-build.log`) includes the on-screen replay button: 37,768,575 bytes; SHA-256 `D29AC8851679766ED8281A682AA1182B1EA4A754B495289C9380524770F5C2A2`; `apksigner` v2 verification passed.
- Latest procedural-palm build (`android-procedural-palms-build.log`) includes the generated palm meshes and rematch control: 37,768,468 bytes; SHA-256 `EDC03BBDEE29C53884F905208DBB268B5BF45F806506E043F510A4A37E55B3D7`; `apksigner` v2 verification passed; zero Unity build errors.

## Not verified

No Android device is connected. This evidence does not establish installability on a particular handset, real-device visuals or performance, finished gameplay, realistic jockey/equipment/environment art, production-quality buffalo animation, or release readiness. The screenshot is a Unity batch-rendered prototype preview, not a screenshot captured from an Android device.
