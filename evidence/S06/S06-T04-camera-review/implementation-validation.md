# S06-T08 — Camera and race-course composition review

Date: 2026-12-14

## Changes

- `PrototypeRace` exposes gameplay camera FOV and follow/look offsets as serialized settings. Prototype defaults: FOV 48°, position offset `(-3.5, 3.6, -6.2)`, look offset `(0, 1.1, 3.8)`.
- Palm stations are generated at 10 m intervals for the 150 m course (15 stations, two sides per station).
- Development builds support F12 screenshot capture to this evidence directory.

## Verification

- Windows: Unity batch build marker `RACE_COMPOSITION_WINDOWS_BUILD=Succeeded; errors=0` in `unity-race-composition-build.log`.
- Windows runtime: launched `KambalaLegendsRaceCompositionReview.exe`, observed the active race HUD at 47/150 m with the player pair and controls visible, pressed F12, and verified `windows-race-composition-runtime.png` (1920 × 1080, 2,707,188 bytes). Player log contains `RUNTIME_REVIEW_SCREENSHOT_REQUESTED` for the expected G: path.
- Android: Unity batch build marker `RACE_COMPOSITION_ANDROID_BUILD=Succeeded; errors=0` in `unity-race-composition-android-build.log`. APK: 57,881,081 bytes; SHA-256 `B7F7D9DD180D3A08744F73C5A4574130E9C79B1FE97ED7675DDC9E778DE2870D`; package `com.DefaultCompany.game`; min SDK 26; target SDK 36; ARM64 (`arm64-v8a`). `apksigner` verified APK Signature Scheme v2. Signing certificate SHA-256: `62bfd5d800c0b233805edc877ed7d5e8b50125e16be39dfaec36264870b1bb51`.
- Device check: SDK `adb devices -l` listed no attached devices. No Android runtime, GPU, memory, or frame-time test was performed.
- Review race incremented local career state; a temporary Unity Editor restore action returned it to the prior baseline (8 starts, 8 finishes, 1 win, PB 14.121 s, last 15.260 s). See `restore-camera-review-records.log`. Temporary source was removed after restoration.

## Visual review and limitations

The player pair is larger than in the previous camera review and HUD/control areas do not cover the center of the racing lane. The image still shows sparse surroundings, no crowd/barriers, visibly simple buffalo meshes and jockey, and a small distant opposing pair. Palms and camera framing do not make the game production-realistic. The user's realism bar remains unmet; continue the custom or verified realistic Bubalus model and animation work, then repeat a full composition review. Wet-track water/splash detail and Android device validation also remain open.
