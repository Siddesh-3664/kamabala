# Build and install Kambala Legends

The current outputs are review builds. The realistic art and device performance gates remain open, so these builds are not a release candidate.

## Windows

Open `game/Builds/CareerReview/KambalaLegendsCareerReview.exe`. Keep the accompanying `KambalaLegendsCareerReview_Data` folder and DLLs beside the executable. Select a mode on the title screen. Use Space to surge, J to tap the rhythm, and A or D to balance. Escape pauses the race.

## Android

The review APK is `game/Builds/CareerReview/KambalaLegendsCareerReview.apk`. It targets ARM64 devices with Android 8.0 or later. Copy it to the device and open it using the device's normal APK installer. Installation may require allowing the file manager to install apps. Alternatively, with a connected device authorized for USB debugging, run the installed Android SDK's `adb install -r` command with the APK path. The review package uses a debug signature.

## Rebuild

Open the project with Unity 6000.7.0f1 from `game/`. The existing build script expects the Unity installation under `G:\Kamabala\Toolchain\Unity\6000.7.0f1`. From the repository root run `powershell -ExecutionPolicy Bypass -File .\tools\build\build_career_review.ps1`. It runs Editor validation followed by Windows and Android builds. Logs are written under `evidence/S05/`. The script overwrites the review builds in `game/Builds/CareerReview/`.

The game uses local saves. Android touch controls appear during a race. Use Settings to adjust sound, balance sensitivity, rhythm assistance and night lighting.

## Performance capture

From the title screen select `START FPS CAPTURE`, play races and return to the title screen to select `SAVE FPS CAPTURE`. Capture stops automatically after 15 minutes of running gameplay. Reports are saved under the application's persistent data directory in `Performance/`. The player log prints the full path. Android reports can be retrieved with an authorized device and `adb run-as` when the installed build permits it, or through an appropriate development file export. The report contains device identifiers such as model and graphics device, so review it before sharing. It measures frame intervals and end-of-capture Unity allocated memory. It does not measure GPU time, peak memory or thermal state.

## Automated verification

After building, run `tools/build/run_windows_playtest.ps1` from PowerShell to launch a visible Windows test player. It completes two simulated races, returns to the menu, closes automatically and saves screenshots, a log and a short performance report under `evidence/S07/`. It skips saving player progress. Run `tools/build/verify_review_artifacts.ps1` to verify the APK signature and manifest and record artifact hashes. See [quality report](QUALITY_REPORT.md) for the current limits.

## Current offline candidate

Open `game/Builds/OfflineCandidate/KambalaLegends.exe` on Windows and keep its adjacent data directory and DLLs. The Android sideload package is `game/Builds/OfflineCandidate/KambalaLegends.apk`. It targets ARM64 and Android 8 or later. It uses the local default Android signing key. The application ID is `com.kambalalegends.game` and the version is 0.9.0.

Use Unity 6000.7.0f1 at `G:\Kamabala\Toolchain\Unity\6000.7.0f1\Editor\Unity.exe` with the project at `game/`. Invoke `OfflineCandidateBuild.Validate`, then `OfflineCandidateBuild.Windows` and `OfflineCandidateBuild.Android` in separate batch sessions. These methods write the offline candidate without development build instrumentation. The Android build uses IL2CPP. For automated Windows input and screenshots, build `AnalyticGaitReviewBuild.Windows` and run `tools/build/run_windows_playtest.ps1` with the resulting executable path. The automated input is compiled only into development builds.

For a rendered solo night review, run `tools/build/run_windows_playtest.ps1 -Executable 'G:\Kamabala\kambala-legends\game\Builds\AnalyticGaitV2Review\KambalaLegendsAnalyticGaitV2Review.exe' -TimeTrial -Night -TouchPreview`. This development harness simulates input and saves screenshots and logs under `evidence/S07/`; it is not a physical touch or Android performance test. The latest verified offline APK is recorded in `evidence/S05/offline-candidate-artifacts.json`.

## Camera and replay controls

Use C or the CAM button while running to cycle through chase, side, low and wide views. The lens widens with speed. The start and results have dedicated shots. Use V or WATCH REPLAY on the result screen to watch the race again. During playback use C or CAM for manual override, then Escape or EXIT REPLAY to return to results. The R key still starts another race where applicable.

The in-memory replay samples both teams at the 60 Hz simulation rate and holds up to 180 seconds. Animators and droplets run again from sampled speeds. Individual limb poses and particles can differ from the original race. Playback does not simulate scoring. The next race replaces the recording.

Run tools/build/verify_offline_candidate.ps1 after rebuilding both offline packages. Automated screenshot capture uses the AnalyticGaitReviewBuild.Windows development player.

## Timing and race mechanics

In an ordinary race, keep the balance marker in the green region by tapping A or D, using the arrow keys, or holding the corresponding touch control. At speed, the team pulls sideways at different positions along the course. The HUD prompts for a correction toward the center. Severe imbalance progressively reduces speed. A beat can award speed, recovery and training credit once. The next beat becomes eligible independently.

The AnalyticGaitV2Review Windows playtest now writes performance-with-captures.json for the screenshot race and performance.json for a second race with the same camera sequence and no screenshots. The first race collects stance samples too. The second starts after replay with warmed resources. Both start with full stamina under automated input only. Run tools/build/compare_race_timing.ps1 -RunDirectory followed by the evidence directory to regenerate comparison.json. New runs invoke this automatically.

The slow frame threshold is twice the target frame interval. Reports include the worst frame and up to 64 slow frame records, camera, race clock, distance, frames since a screenshot request and cumulative collection count. These correlations cannot identify a cause by themselves.
