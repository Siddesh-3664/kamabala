# Center ridge and shallow-water lane review — 19 December 2026

## Change and rendered result

Enabled the existing procedural center-ridge path in `CourseEdges.Build` and reshaped it as a 0.54 m wide, roughly 0.145 m raised earthen strip over the 150 m race plus staging and runout. The wet-mud shader now gives each channel a stronger shallow-water sheen and reduces puddling on the exposed ridge. This is original generated geometry and shader code; no external asset, media, license or paid service was added.

The first Windows player build compiled, but its [race screenshot](windows-playtest-20261219-131223/race.png) exposed a Unity development-console warning: `Raised earth between lanes` had NaN vertices. `pow(sin(pi), .70)` received a tiny negative value at the final cross-section. Clamping the sine before the power fixed the mesh. This failed capture is retained as evidence. The next [chase](windows-playtest-20261219-131439/race.png) and [side](windows-playtest-20261219-131439/SIDE.png) captures show the divider with no mesh warning.

After the water-lane shader pass, the [final day chase](windows-playtest-20261219-131700/race.png), [day side](windows-playtest-20261219-131700/SIDE.png), and [night chase](windows-playtest-20261219-131821/race.png) were inspected at 1280x720. Two wetter paths and the separating ridge are now visibly distinct. The water remains a shader approximation with too much pale, uniform sheen, no continuous wake, and limited depth cues. The buffalo, runner and crowd still do not satisfy the visual realism gate. The divider layout and dimensions are provisional pending local Hagga venue review.

## Verification

- Unity `OfflineCandidateBuild.Validate`: exit 0, `center-ridge-validate.log`.
- Unity `AnalyticGaitReviewBuild.Windows`: exit 0 after the NaN fix, `center-ridge-fixed-windows-build.log`; exit 0 after the shader pass, `water-lanes-windows-build.log`.
- `tools/build/run_windows_playtest.ps1 -Executable game/Builds/AnalyticGaitV2Review/KambalaLegendsAnalyticGaitV2Review.exe`: exit 0 after the fix in `windows-playtest-20261219-131439/`, and again after the water pass in `windows-playtest-20261219-131700/`. Both passed two Quick Races and replay. Final clean timing race: 992 frames, 59.89 FPS mean, 16.77 ms p95, 35.63 ms worst on RTX 2050.
- Same script with `-Night -TimeTrial`: exit 0 in `windows-playtest-20261219-131821/`; two solo trials and replay passed. Final clean timing race: 59.87 FPS mean, 35.46 ms worst. Player logs in both final runs contain `COURSE_CENTER_RIDGE=PASS` and no abnormal mesh, NaN or exception match.
- Unity `OfflineCandidateBuild.Windows` and `.Android`: exit 0, zero build errors in `water-lanes-offline-windows-build.log` and `water-lanes-offline-android-build.log`.
- `tools/build/verify_offline_candidate.ps1`: exit 0; [artifact report](../S05/offline-candidate-artifacts.json) confirms 48,110,294-byte Android APK, SHA-256 `2F34D59ADCA28A08AACBC0F65C9D02B614E8DC7AF2D9242875E2D87C0E066808`, package `com.kambalalegends.game`, ARM64, min SDK 26, target 36, debug signer and v2 signature. Windows executable is next to its data folder. `adb devices -l` listed no device.

These are short desktop samples. They do not establish realistic water behavior or Android frame rate, touch usability, thermals or sustained stability.
