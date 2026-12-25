# Domestic Buffalo Locomotion Pipeline — Validation Record

Date: 2026-12-14  
Budget: INR 0; no paid services, assets, plugins, or APIs used.

## Preserved authoring source and outputs

- Blender automation: `tools/blender/author_buffalo_locomotion_bank.py`
- Source: preserved domestic water buffalo mesh and automatic 22-bone rig from `evidence/S03/S03-T00/domestic-rig-proof-v15/`.
- New review file: `domestic_water_buffalo_locomotion_bank.blend`.
- Authored actions: walk contact, trot, run gallop, sprint gallop, acceleration and deceleration; all names carry `CANDIDATE_PROTO` in the exported Unity asset.
- Four Blender frame renders and a weighted lower-envelope report are present beside this record. The probe is diagnostic only and is not a planted-hoof/no-skate test.
- Unity FBX: `game/Assets/Art/Buffalo/DomesticCandidate/DomesticWaterBuffalo_CandidatePrototype.fbx`, 2,710,828 bytes, SHA-256 `E9276CC7C5F20BA312C6FF72755B4519C3260A2CDC3C214CDB9AFB64CFBCD8D8`.

## Unity checks

Unity 6000.7.0f1 imported eight clips and created the candidate prefab/controller. The imported skinned asset reports 13,681 vertices and 19,900 triangles. Walk, trot, run, sprint produced maximum baked-mesh deltas of 0.12071m, 0.10640m, 0.22150m, and 0.31180m; maximum bone rotation deltas from idle were 9.24, 14.10, 19.91, and 23.00 degrees. Acceleration and deceleration trigger states entered and returned to locomotion. These are deformation/state checks, not visual or biological gait approval.

The saved runner pair passed a Resources validation: two buffalo animators, one jockey animator, three animators total, five renderers and two persisted rope meshes. Details are in `unity-runner-resource-validation.log`.

## Builds

- Windows standalone development build succeeded with zero Unity build errors. Output: `game/Builds/Windows/BuffaloLocomotionPreview/KambalaLegendsBuffaloLocomotionPreview.exe`; 575,488 bytes; SHA-256 `729E4487C655A72B64E6C69E5BBACC3B61FC2B672497017D4F0B624D585EB3AB`. Unity log: `unity-windows-preview-build.log`. The build was not launched for runtime review.
- Android ARM64 IL2CPP development APK succeeded with zero Unity build errors. Output: `game/Builds/Android/BuffaloLocomotionPreview/KambalaLegendsBuffaloLocomotionPreview.apk`; 54,059,213 bytes; SHA-256 `6B127E01AFCE080109CF2F259BBD6607C43358A976F357179356327536760AC2`. `apksigner` verified APK Signature Scheme v2; `aapt dump badging` reported `com.DefaultCompany.game`, min SDK 26, target SDK 36, native ABI `arm64-v8a`. Unity log: `unity-android-preview-build.log`. No Android device is attached, so install, runtime and performance checks remain open.

## Known failures and remaining quality gates

The Unity screenshot harness produced blank/ground-only captures. The generated `unity/buffalo-unity-*.png` files are retained to make that failure traceable but are explicitly invalid evidence; no successful Unity render or in-game gait review is claimed. The Blender stills show the candidate model, but they are not an approval of its look or motion. The rig uses uncleaned automatic weights; the fast-gait hind hoof envelope rises by roughly 0.15–0.21m in some sampled frames. Foot locking, hoof contact, body weight transfer, pair phase/synchronization, jockey coordination, head/neck, tail/ear secondary motion, authentic Kambala motion reference review and Android device performance still need work. The buffalo mesh remains visibly provisional and has not passed the user's realistic-art requirement. Existing playable builds were preserved in separate output folders; no paid dependency was introduced.
