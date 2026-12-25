# Green field and coconut palm candidate validation

Date: 2026-12-14. All work remained within the INR 0 budget and project/tool dependencies remained on G:.

## Asset and Unity checks

- Source licenses and SHA-256 values are recorded in `asset-provenance.md`; no paid asset or service was used.
- Blender 5.1.1 imported the 15.28 m coconut palm and generated LOD meshes at 82,904 / 37,768 / 17,630 triangles. The generated FBX SHA-256 is `619ACBA763FC2A5B52A5610FF9B4CAFF3CC2BBA33ABA83816DD09C7298168881`.
- Unity 6000.7.0f1 import validation passed: 16 meshes, 8 materials, 8 albedo textures, 8 reconstructed PBR materials; 4 renderers per LOD; bounds 8.86 x 15.28 x 8.57 m. See `unity-coconut-palm-import.log`.
- The separate Windows candidate build succeeded, and visual runtime review observed 20 palm LODGroup instances through a completed 15.260 s race. The observed scene still has broad flat/tiling terrain and insufficient environmental density; the buffalo art and gait remain prototype quality. No production realism approval is claimed.

## Android status

- ARM64 IL2CPP candidate build target: `game/Builds/Android/CoconutPalmReview/KambalaLegendsCoconutPalmReview.apk`.
- Build log: `unity-coconut-palm-android-build.log`.
- Build completed with `COCONUT_PALM_REVIEW_ANDROID_BUILD=Succeeded; errors=0` in the Unity log.
- APK: 54,073,585 bytes; SHA-256 `DB222E6C7BA8E3DB5D8F940FD125B0CC5DB11B6E119D37AA6266A814D5C59DCC`.
- `aapt dump badging`: package `com.DefaultCompany.game`, min SDK 26, target SDK 36, native ABI `arm64-v8a`.
- `apksigner verify --verbose --print-certs`: v2 signature verified; one Android debug signer.
- `adb devices -l` returned an empty device list. The APK package/signature are validated, but on-device rendering and performance cannot be verified here.

## Reproduction

- Blender scripts: `tools/blender/review_free_coconut_palm.py`, `tools/blender/create_coconut_palm_lods.py`.
- Unity import: `CoconutPalmPipeline.ImportValidateAndCreatePrefab`.
- Windows review build: `PrototypeSetup.BuildWindowsCoconutPalmReview`.
- Android review build: `PrototypeSetup.BuildAndroidCoconutPalmReview`.
- Android build log: `unity-coconut-palm-android-build.log`.
