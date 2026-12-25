# Paired stride verification - 19 December 2026

All commands below ran from the project root. Blender 5.1.1 used -b --factory-startup --disable-autoexec with the stated input and --python-exit-code 1 -P tools/blender/SCRIPT -- G:/Kamabala/kambala-legends/evidence/S07/stride11. Outputs are here. The Windows thumbnail cache denied a small thumbnail write. Both saved scenes reopened successfully.

| Script | Input | Evidence | Exit |
|---|---|---|---|
| paired_stride.py | evidence/S07/regalia/pair-fit.blend | build.log, contact.json, strain.json, pose5.png, pose10.png | 0 |
| export_racing_skin.py | PairedStride.blend | export.log, RacingSkin.fbx and RacingTack.bytes | 0 |
| check_racing_skin.py | factory scene | bind.log | 0 |
| runner_fit.py | PairedStride.blend | runner.log, runner.json, runner-side.png, runner-front.png, runner-chase.png | 0 |
| export_runner_grip.py | HaggaStride.blend | grip.log, RunnerGrip.fbx | 0 |
| render_paired_stride.py | PairedStride.blend then HaggaStride.blend | movie.log and team-review.log | 0 |
| check_team_stride.py | factory scene | verify.log, check14.png and check88.png | 0 |

The final TeamStride0001-0144.mp4 contains two half-speed angles, three loops each. Each view has 24 sampled poses. The geometry runs in place on a neutral surface. Use a fresh output directory to rerender changed poses because the video script caches existing frames. The static yoke pivot follows both head anchors. Sampled maximum anchor error was 0.055 mm and the lowest vertex was within 3.4 mm of the review plane at integer frames. Neither metric measures sliding or terrain contact. Shoulder folds, stiff waistband, grip detail, hard highlights and near-identical strides still need work. The camera crops the near foot in the rear still. The full side view is the primary leg reference.

Before export, 2135 skin vertices had weight totals outside the 0.002 tolerance. Normalization fixed the reimport assertion. Both FBX files were reimported in Blender. Buffalo rest transforms matched the old file. The runner changed 1464 of 24238 vertices in the hand region. Bone transforms and material order matched. The game uses the existing animations. Offline renders do not establish runtime equivalence.

C# compilation from game used Unity DotNetSdk dotnet.exe sdk/10.0.303/Roslyn/bincore/csc.dll @Library/Bee/artifacts/ID.dag/Assembly-CSharp.rsp Assets/Scripts/RacingFit.cs -out:Logs/StrideID.dll -refout:Logs/StrideID.ref.dll. Omit the extra source after Unity refreshes the response files. 1300b0aP, 1900b0aP and 1300b0aE each exited 0 with warnings. Editor used @Logs/stride-editor.rsp redirecting the runtime reference to Logs/Stride1300b0aE.ref.dll and exited 0. See the corresponding ID.log and Editor.log. The Unity editor checks were compiled only.

python evidence/S07/stride11/probe.py first exited 1 with the expected missing ShiftWater entry point. After implementation eight Direct3D probes exited 0. See pre-wake.log and probe.log. The shader changes only surface appearance and displacement. The wake does not affect traction. Android shaders and runtime visuals remain unverified. No new APK.
