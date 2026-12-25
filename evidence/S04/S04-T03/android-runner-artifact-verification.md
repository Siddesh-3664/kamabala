# S04-T03 runner build verification

Date: 2026-12-14. Additional spend: INR 0.

## Editor and asset checks

- Unity Editor: 6000.7.0f1.
- `JockeyRunExperimentPipeline.ImportValidateAndRender`: exit 0. Imported 0.500s clip, 190 transform curves, valid avatar, 0.61821m max baked-mesh displacement; Resources prefab written. Unity frame capture was skipped in batchmode because the graphics device is Null.
- `HaggaPairPipeline.BuildRunnerAndPreview`: exit 0. Separate pair prefab contains 2 buffaloes, 3 Animators, 5 renderers, 2 serialized rope meshes, 2,304 rope triangles; runtime rope lead responded 0.0306m to a moved hand anchor. `Resources.Load` resolved both runner resources.

## Builds

- Windows development player: `PrototypeSetup.BuildWindows`, exit 0, `Succeeded`, 0 Unity build errors. Log: `windows-runner-build.log`.
- Android ARM64 IL2CPP development APK: `PrototypeSetup.BuildAndroid`, exit 0, `Succeeded`, 0 Unity build errors. Log: `android-runner-build.log`.
- APK: `game/Builds/Android/KambalaLegendsPrototype.apk`, 37,806,370 bytes.
- Package: `com.DefaultCompany.game`; min SDK 26; target SDK 36.
- `apksigner verify --verbose --print-certs`: exit 0; v2 signature valid; one Android debug signer.
- SHA-256: `99296773E323F8B97186B793DBC1DBBCE5C8DC1DC4ED7D3DA315149FAEA08A20`.
- `adb devices -l`: no Android device attached. No installation or device gameplay is claimed.

## Visual acceptance limits

Blender pose renders exist in this folder. No assembled runner-pair screenshot was generated: Unity batchmode used a Null graphics device. The jockey remains casually dressed with clasped hands and custom nearest-bone weights; hoof contact and the buffalo gait remain unapproved. This is not a realistic-art or animation acceptance pass.
