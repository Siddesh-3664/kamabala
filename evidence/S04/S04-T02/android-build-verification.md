# Android Hagga pair build verification

- Unity command: `Unity.exe -batchmode -nographics -projectPath G:\Kamabala\kambala-legends\game -executeMethod PrototypeSetup.BuildAndroid -logFile evidence\S04\S04-T02\android-hagga-build.log -quit`
- Unity result: `ANDROID_BUILD_RESULT=Succeeded; errors=0`.
- Build log lists `PrototypeHaggaPairCandidate.prefab`, `Hagga_PairTie.asset`, `Hagga_JockeyLead.asset`, `HaggaRope.mat`, and `HaggaPairEquipment.cs` in the player data build.
- APK: `game/Builds/Android/KambalaLegendsPrototype.apk`, 37,805,806 bytes.
- SHA-256: `A44A11DDABE3CF8142901A59D4B6D26A4DC310D03AFBE2CC2C6E8E8E1FFC8392`.
- Package: `com.DefaultCompany.game`; min SDK 26; target SDK 36.
- `apksigner` v2 verification succeeded; one Android debug signer.
- `adb devices -l` returned no attached device. Android installation, touch use, visual appearance and performance remain unverified.
- Development spend: INR 0.
