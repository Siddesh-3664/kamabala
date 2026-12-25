# Rhythm input and Android build verification

Date: 2026-12-14

## Implemented

- `game/Assets/Scripts/RaceRhythm.cs`: repeatable cadence phase and Perfect/Good/Miss timing classification.
- `game/Assets/Scripts/PrototypeRace.cs`: J/right-click/touch rhythm input, visual cue and feedback, limited streak bonus and stamina response.
- `game/Assets/Editor/RhythmValidation.cs`: dependency-free deterministic editor check entry point.

## Test and build evidence

- Unity 6000.7.0f1 command `Unity.exe -batchmode -nographics -quit -projectPath game -executeMethod RhythmValidation.Run`: exit code 0; `evidence/M0/rhythm-validation-final.log` emitted `RHYTHM_VALIDATION_PASS checks=7` (beat center, next-beat center, perfect window, good window, miss window, pre-next-beat window, and phase repeat).
- Android build log: `evidence/M0/android-rhythm-build.log`; Unity returned exit code 0 and logged `ANDROID_BUILD_RESULT=Succeeded; errors=0`.
- `apksigner verify --verbose game/Builds/Android/KambalaLegendsPrototype.apk`: exited 0; APK Signature Scheme v2 verified; one signer.
- `aapt dump badging`: package `com.DefaultCompany.game`, version 1.0/code 1, min SDK 26, target/compile SDK 36.

## Artifact

- Path: `game/Builds/Android/KambalaLegendsPrototype.apk`
- Size: 23,916,200 bytes
- SHA-256: `AE83E78C1B3B7CC657845D03A0F6488240833DFE6C1917E61F94F638703111CD`

## Limits

This validates deterministic timing rules and a successful signed debug APK build. No Android device was connected, so APK installation, touch ergonomics, frame rate, and a complete race on hardware remain unverified. All animals and environment in the Unity APK remain explicitly prototype geometry; the separate Blender buffalo candidate/rig has not been imported into this Unity scene.
