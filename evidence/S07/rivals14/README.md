# Rival teams and championship verification

Run from the project root. These checks ran on 19 December 2026.

- Initial standalone test failed before TeamPace existed (red.log). The first tuning run exposed a hold-only route through two cups (first.log). The first compile also caught an unqualified SystemException in the extracted store, now fixed.
- `./tools/build/test_rivals.ps1` exited 0 with 369 assertions in rivals.log. Each of nine heats was replayed at 30, 50, 60, 90 and 120 simulated frames per second with a 60 Hz clock. Tested all 24 three-round win/loss sequences and a manually constructed legacy cup. Unity persistence still needs a live round trip.
- `./tools/build/test_commentary.ps1` and `./tools/build/test_finish.ps1` exited 0. See commentary.log and finish.log.
- `./evidence/S07/rivals14/compile.ps1` reproduces four successful Roslyn checks against local cached Unity response files, including the editor assembly. See the four target logs. Existing warnings remain. This only checks C#.
- `blender -b --factory-startup --disable-autoexec evidence/S07/stride11/HaggaStride.blend --python-exit-code 1 -P tools/blender/rival_review.py -- "$PWD/evidence/S07/rivals14"` exited 0 with Blender 5.1.1. `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/build/rival_sheet.ps1` exited 0. Inspected Rivals.png. Wrap colours read clearly. The mesh, face and underlying gait are shared, and the studio hide colours approximate Unity. No new third-party assets.

Times are gameplay measurements over 150 m with automated steering and a timed launch. Default hold-only time was 17.648 s, consistently late good taps 15.544 s and perfect taps 14.653 s. Each of the 12 distinct pair and jockey combinations with 94% starting energy beat the Legends final under precise inputs. This does not establish touchscreen difficulty or real-world timing accuracy.

M3 remains open. Check Quick selection, save migration, tied reruns, promotion, title defence, replay, training HUD, mobile text fit, translated rival labels and performance in Unity and on a phone. No APK generated.
