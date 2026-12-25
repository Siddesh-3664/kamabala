# Android APK verification

Date: 2026-12-14

## Artifact

- Output: `game/Builds/Android/KambalaLegendsPrototype.apk`
- Size: 23,908,476 bytes
- SHA-256: `DD96CFFB6B70BABF11A4593C7E4CEC11387EFE2C54F24759F53BD63A7D5436C7`
- Package: `com.DefaultCompany.game`
- Version: 1.0 (version code 1)
- Minimum SDK: 26
- Target / compile SDK: 36

## Checks performed

- `aapt dump badging` successfully read package, version, and SDK metadata.
- Unity Android SDK `apksigner verify --verbose` exited 0; APK Signature Scheme v2 verified; one signer.
- The copied output's size and SHA-256 were read from disk.

## Limits

The source artifact was produced under Unity's generated Gradle launcher output at `game/Library/Bee/Android/Prj/IL2CPP/Gradle/launcher/build/outputs/apk/debug/launcher-debug.apk`. Unity's batch process was stopped after its timeout while waiting at the Gradle stage, so the Unity wrapper did not report a clean end-to-end build result even though Gradle emitted this APK. No Android device installation, launch, or gameplay session was performed. This proves a signed, parseable debug APK exists; it does not prove device compatibility or release readiness.
