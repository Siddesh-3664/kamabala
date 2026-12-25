# Offline race records — build and validation evidence

Date: 2026-12-14. Additional spend: INR 0.

## Feature

- Every new race increments `racesStarted` and immediately saves a versioned local record with `PlayerPrefs`.
- A valid finish updates finish count, win count, last time, and best time. Invalid/nonpositive/nonfinite times are rejected. A faster loss can still set a personal best.
- The finish screen shows the race outcome/time, new PB or saved PB, and race/win totals.
- Persistence is local and offline. No account, backend, package or paid service was introduced.

## Verification

- Unity Editor 6000.7.0f1 batch validation: exit 0; `RACE_RECORDS_VALIDATION_PASS checks=13`.
- Covered start/finish/win accounting, PB improvements, faster loss, invalid time rejection, JSON round-trip, corrupt/unknown-schema fallback and actual `PlayerPrefs` save/load. The test saved and restored/deleted the original key in `finally`; log reports `originalPlayerPrefsRestored=true`.
- Log: `evidence/M0/race-records-validation.log`.
- Windows development build: `Succeeded`, zero Unity build errors; log `evidence/M0/race-records-windows-build.log`. The produced player assembly contains the new storage key, result log and PB UI strings.
- Android ARM64 IL2CPP development build: `Succeeded`, zero Unity build errors; log `evidence/M0/race-records-android-build.log`.
- APK: `game/Builds/Android/KambalaLegendsPrototype.apk`, 37,816,842 bytes, SHA-256 `C8F23429DF44645D621FA064AB6E75EBB2E508442F7986868608AD8AC72CD5B5`.
- APK signer: `apksigner verify --verbose` passed; v2 signature valid, one Android debug signer. `aapt dump badging` reports package `com.DefaultCompany.game`, min SDK 26, target SDK 36.
- No Android device was connected; on-device behavior and performance remain unverified. The results display was not visually reviewed in a live player this pass.

## Source

`game/Assets/Scripts/RaceRecordBook.cs`, `RaceRecordStore.cs`, `PrototypeRace.cs`, and editor check `game/Assets/Editor/RaceRecordsValidation.cs`.
