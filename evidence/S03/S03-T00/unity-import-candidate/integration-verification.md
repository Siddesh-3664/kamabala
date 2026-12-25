# Water buffalo candidate: Unity and Android integration

Date: 2026-12-14

## Reproducible source and license

- Source: Mint Domestic Water Buffalo, CC0 1.0 per its publisher. Exact GLB hash and license record are in `../domestic-water-buffalo-license.md`.
- Blender source proof: `../domestic-rig-proof-v15/domestic_water_buffalo_rig_proof.blend`.
- Export command: Blender 5.1.1 background run of `tools/blender/export_domestic_buffalo_unity_candidate.py` into `evidence/S03/S03-T00/unity-import-candidate/` (exit 0).
- The FBX retains 19,900 triangles and the 22-bone prototype rig; Unity expands seam vertices to 13,681. Unity imports both one-second clips and the 2K diffuse, normal, and packed metallic/smoothness textures.

## Unity import and animation checks

- `unity-import.log`: Unity 6000.7.0f1 import validator exited 0. It created `Assets/Resources/PrototypeBuffaloCandidate.prefab`, PBR material and Idle/Walk controller.
- `unity-preview-render.log`: Unity render/animation validator exited 0. Animator parameter transitions passed `Idle -> Walk -> Idle`; the walk sample deformed the baked skinned mesh by a measured maximum 0.14119 m.
- `buffalo-unity-idle.png`: rendered Unity import preview, not a gameplay screenshot.
- Standalone runtime `Player.log` excerpt is copied to `standalone-runtime-resource-check.txt`. `BUFFALO_RUNTIME_PREFAB_RENDERERS=1; animators=1` is logged only in the `buffaloPrefab != null` branch, proving the standalone player resolved the Resources prefab.

## Android build

- Command: Unity 6000.7.0f1 batch mode, `-executeMethod PrototypeSetup.BuildAndroid`; exit 0, `ANDROID_BUILD_RESULT=Succeeded; errors=0` in `evidence/M0/android-buffalo-candidate-build.log`.
- APK: `game/Builds/Android/KambalaLegendsPrototype.apk`, 37,764,342 bytes.
- SHA-256: `9951AE5761F5A6AD3D34F9744032E202B22B0450EB0DDA04144CD250F61BDCD4`.
- `apksigner verify --verbose`: exit 0, APK Signature Scheme v2 verified, one signer.
- `aapt dump badging`: package `com.DefaultCompany.game`, min SDK 26, target/compile SDK 36.
- Inspected the APK's `assets/bin/Data/*` entries and found the candidate prefab/material markers, Idle and Walk clip names, and diffuse, normal, and metallic/smoothness texture markers. This confirms the candidate data is packaged; it does not replace an on-device run.
- `adb devices -l` returned no attached devices. Android installation, touch ergonomics, and frame-rate performance remain unverified.

## Scope and quality limits

This is a prototype integration of the licensed candidate, not accepted production art. The rig uses automatic weights; gait remains mild and lacks hoof locking, ground-reaction weight transfer, and full speed variants. No local expert has approved Kambala anatomy/equipment. The jockey, yoke, track banks, vegetation, and festival setting remain prototype geometry; the Unity game has not met the final realistic-world gate. No Android gameplay screenshot or performance profile was produced.
