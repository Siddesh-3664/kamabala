# S06-T02 / T06 — Grass and soil field validation

Date: 2026-12-14  
Budget: INR 0; no paid assets, services, plugins, or APIs.

## Implementation

- Added the Poly Haven `Grass Ground` CC0 maps (2K albedo, DirectX normal, roughness) to `game/Assets/Resources/PrototypeTextures/GrassGround/`. Source/license and SHA-256 hashes: `asset-provenance.md`.
- `PrototypeSetup.CreatePrototypeMaterials()` configures color space, normal-map import, repeat wrapping, mipmaps, 2K cap, and texture compression. It derives a smoothness alpha texture from the source roughness map and assigns the albedo, normal, and smoothness maps to a serialized Standard PBR material. Import settings avoid forced re-import when already correct.
- `PrototypeRace.BuildGrassGroundField()` creates a collision-free 260 m x 270 m gently undulating mesh beneath the 150 m muddy race lane; UVs repeat using the source's 2.5 m scale. The existing mud lane is unchanged.
- Asset register row: `S06-T02-POLYHAVEN-GRASS-GROUND`; CSV parsed with 11 columns per row.

## Validation

- Unity Editor: 6000.7.0f1 on G:.
- Windows player: `game/Builds/Windows/GrassGroundPreview/KambalaLegendsGrassGroundPreview.exe`; Unity reported `Build Finished, Result: Success`, `errors=0`. SHA-256 `729E4487C655A72B64E6C69E5BBACC3B61FC2B672497017D4F0B624D585EB3AB`.
- Windows runtime log reports `GRASS_GROUND_FIELD=PASS; vertices=2695; triangles=5184; size=260x270m; textureUV=2.5m-repeat`; no exception, missing-reference, or missing-shader match in the reviewed player-log lines. Runtime screenshot: `windows-grass-ground-runtime-review.jpeg`.
- Android ARM64 IL2CPP/Gradle player: `game/Builds/Android/GrassGroundPreview/KambalaLegendsGrassGroundPreview.apk`; Unity reported success with zero build errors. 40,160,193 bytes; SHA-256 `0D664E8AEDD5DA34FF19C264D33AAD96F1A1A22013B57015A8DD587CEE00BD2F`. Package `com.DefaultCompany.game`, min SDK 26, target SDK 36. APK archive opens and includes ARM64 native libraries; Android APK Signature Scheme v2 verified with one Android debug signer.
- `adb devices -l` returned no attached devices. Android install, visual appearance, touch controls, and performance are not verified.
- Build logs: `unity-windows-build.log`, `unity-android-build.log`. Windows log records an obsolete scripting-backend API warning from the earlier editor-script revision; the source was updated to the current `NamedBuildTarget` overload before the final Android build, which completed without C# warnings.

## Visual review and limits

The Windows runtime view confirms the former bare gray surroundings now show a continuous textured field around the existing muddy lane. The saved screenshot also contains a Windows Firewall permission dialog triggered by launching the separate preview executable; no action was taken on that system prompt. It can be dismissed/handled by the user; this prototype does not need network access for this offline race.

This texture does not establish an authentic coastal Karnataka paddy landscape. Texture tiling remains visible; palms and surrounding vegetation remain schematic. The buffalo and jockey visual/animation quality still fails the user's realism target, and no production buffalo asset or realistic hoof-contact animation is approved. S06-T06 and broader environment/animal realism acceptance remain open.
