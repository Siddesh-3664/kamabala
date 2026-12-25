# Android pause build verification

- Unity command: `Unity.exe -batchmode -nographics -projectPath G:\Kamabala\kambala-legends\game -executeMethod PrototypeSetup.BuildAndroid -logFile G:\Kamabala\kambala-legends\evidence\M0\android-pause-build.log -quit`
- Unity result: `ANDROID_BUILD_RESULT=Succeeded; errors=0`
- Output APK: `game/Builds/Android/KambalaLegendsPrototype.apk`
- Size: 37,800,545 bytes
- SHA-256: `41147C0D2DF76928E295F01D5218B8DEC769F16E10520FEB5BDDE4BC1C3A5D9E`
- Manifest: `com.DefaultCompany.game`; min SDK 26; target SDK 36.
- Signature: Android debug signer; one signer; APK Signature Scheme v2 verified successfully.
- Device: `adb devices -l` reported no attached devices; install and on-device play were not verified.
- Race-flow check: 14 checks passed; see `race-flow-validation.log`.
- Budget: INR 0 additional spend; existing installed Unity/Android toolchain only.
