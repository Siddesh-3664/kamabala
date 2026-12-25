# S07 officials and race calls | 19 December 2026

[Starting line](start.png) · [Lane angle](lane.png) · [Judge](official.png) · [Caption proof](captions.png)

## Evidence and scope

[Mangalorean, rule changes](https://www.mangalorean.com/mangaluru-kambala-buffalo-racing-event-gets-new-rules-time-management-to-be-prioritized/) reports three start and two finish judges. [Mangalore Today, 12 October 2025](https://www.mangaloretoday.com/mainnewsprint/Karnataka-State-Kambala-Association-to-release-new-rules-flag-and-emblem-soon.html) describes proposed electronic start and finish sensors on a 125 m course. This prototype keeps its 150 m practice distance. Neither source establishes universal signalling colours, clothing or station dimensions. Amber staging, green start and independent finish lamps are visual game aids only. Line timing still uses team roots. Judges turn to watch teams. There is no false-start adjudication or official protest procedure.

The first starting-line study had incorrect judge orientation. The corrected Blender script asserts the viewing direction of all three judges. The preview uses a single visible team at a staged launch. It is not a Unity camera capture. The five runtime judges reuse one model. Check foot contact on banks, camera obstruction, light visibility in daylight, Android performance and repetition of faces. The spectator shader adds checks and stripes with distance filtering. These shader changes have not been rendered in Unity.

## Captions and recordings

Use Race captions below Select your team. English, Kannada, Tulu draft and Off are independent from the menu language. The default follows the menu until overridden. Training and replay suppress calls. The 12 cue names and draft text are in tools/localization/race_calls.json. Both Indian-language columns use Kannada script. The proof checks shaping only. The Tulu lines are provisional and both columns need local review.

Optional approved, project-owned or appropriately licensed speech takes belong under game/Assets/Resources/RaceVoices/kn, tcy or en, named for the cue key, e.g. Start.wav. Use clear, short nonmusical takes. Each change of cue stops the previous one. No voice clips are currently supplied. The core remains offline and captions work without recordings.

## Reproduction

Run from the game repository root. Output logs here. All final checks below returned 0.

- ./tools/build/test_commentary.ps1 initially failed before implementation, then caught a lead change suppressed by the cooldown. See red.log, lead-failure.log, lamp-red.log and green.log. Final 20 checks passed. ./tools/build/test_finish.ps1 passed 10 checks in finish.log.
- powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/localization/render_calls.ps1 produced the label set and proof (labels.log). Two broken Tulu conjuncts were revised and the output reviewed again. python tools/localization/check_calls.py verified the complete set and distinct asset IDs (assets.log).
- Blender 5.1.1 -b --factory-startup --disable-autoexec INPUT --python-exit-code 1 -P tools/blender/SCRIPT -- G:/Kamabala/kambala-legends/evidence/S07/officials13. Use evidence/S04/S04-T01/indian_jockey_rig_test.blend and line_judge.py for the official, then evidence/S07/venue12/Festival.blend and judges_review.py for the staged views. The actor FBX reimport checked height, UV and trim. The OS thumbnail cache refused a write but the saved blend loaded into the review. See judge.log and review.log.
- python evidence/S07/officials13/probe.py passed 14 Direct3D checks (probe.log). Unity-generated and mobile shader variants remain untested.
- Unity DotNetSdk dotnet.exe sdk/10.0.303/Roslyn/bincore/csc.dll from game with @Library/Bee/artifacts/ID.dag/Assembly-CSharp.rsp and -out:Logs/OfficialsID.dll -refout:Logs/OfficialsID.ref.dll. Include Assets/Scripts/{RacingFit,RailPavilion,RaceCalls,RaceCaptions,RaceOfficials}.cs separately if absent from the response file. Android 1300b0aP, Windows 1900b0aP and Editor 1300b0aE compiled with existing warnings. Editor scripts compiled using @Logs/officials-editor.rsp referencing Logs/Officials1300b0aE.ref.dll. See ID.log and Editor.log. No new APK or physical device run.
