# Buffalo anatomy, skin and water review, 19 December 2026

[Final wet hide study](WetRace.png) and [six second gait review](TeamStride0001-0144.mp4). The supplied photos guide shoulder and thigh contours, broken highlights, mud flecks and the wake behind the animals. No photo pixels were shipped. Both renders use Blender. The clip shows the isolated controls in the earlier studio material. The still uses the new RGB texture, a staged water surface and more droplets than Android. The rider and scenery remain provisional.

## Reproduction

Run from the repository root. D is evidence/S07/hide15. Use Blender 5.1.1 with -b --factory-startup --disable-autoexec INPUT --python-exit-code 1 -P tools/blender/SCRIPT.py -- ABSOLUTE_D. Omit INPUT for a factory scene. Use a fresh output folder for changed animation, as the encoder reuses frame PNGs.

- ./tools/build/test_impacts.ps1 exited 1 before implementation (red.log), then 0 (impact.log). Keep impact.log for the venue script. It supplies the sampled wave profiles. Checks cover 11 speeds, 101 ages and mirrored activation at 101 reach values.
- race_anatomy on evidence/S07/stride11/HaggaStride.blend exited 0 after the initial cross-side failure in failed-shapes.log. export_racing_skin on Anatomy.blend exited 0. Copied only RacingSkin.fbx into game/Assets/Resources, retaining the import metadata and previous.fbx here.
- check_racing_skin on a factory scene and check_anatomy on Anatomy.blend both exited 0. Bind delta 0, 9950 vertices, opposite-side displacement 0 for each shape. At 13 integer samples each animal's lowest point was within 3.4 mm of the studio floor. This does not test sliding.
- render_paired_stride on Anatomy.blend resumed after an interruption and exited 0 (resume.log). check_team_stride exited 0, confirming 144 frames at 24 fps and 896 by 560. Reviewed side and oblique frames.
- venue_review on Anatomy.blend wrote night.png, close.png and VenueStudy.blend before interruption. Thumbnail cache write failed. No day render claimed. hide_masks exited 0 on a factory scene. wet_race_review on the reopened VenueStudy.blend exited 0. Inspected WetRace.png after replacing the opaque ribbons in first-wet.png with dispersed drops.
- python evidence/S07/hide15/assets.py exited 0 for asset hashes and links. ./evidence/S07/hide15/compile.ps1 produced four exit codes of 0 with existing warnings using Unity's cached C# response files. No Unity shader compilation, live play, APK or device timing was verified. The previously recorded licensing issue is still open.

## Remaining checks

M3 remains open. Confirm shader import and mobile texture compression, compare shoulder response in a replay, inspect crown transparency and reset on pause, and profile the 21443-vertex track on a mid-range Android device. The twin wakes and speed-sensitive pooled sheets approximate displacement. No fluid solver or measured anatomical validation is implied. The head, hooves, individual animal variation, splash breakup and direct match to the supplied photographs need further review.
