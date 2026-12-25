# Model inspection, 25 December 2026

Blender 5.1.1 exported the two model candidates using the existing rig sources. Run from the project root with the project path substituted for PROJECT.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b evidence/S07/hide15/Anatomy.blend --python-exit-code 1 -t 4 -P tools/blender/racing_sculpt17.py -- PROJECT/evidence/S07/buffalo17
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b evidence/S07/stride11/HaggaStride.blend --python-exit-code 1 -t 4 -P tools/blender/runner_sculpt17.py -- PROJECT/evidence/S07/runner17
```

The runner script expects the original live FBX when checking its backup. After installation, rerun in an isolated checkout with the original FBX. Keep both previous.fbx files for restoration. Both final runs exited 0. Original and installed files matched their respective backup and export hashes. No Unity meta files changed.

| Asset | Previous SHA-256 | Installed SHA-256 |
| --- | --- | --- |
| RacingSkin.fbx | 338987116831f4b0df84fc32599c9e7d640b9f2cd44abdee83122b613b8f18d5 | 82904b394247000f7572bf413e6324fab715b9426cfc1b86c02faead52e0b805 |
| RunnerGrip.fbx | 9300059202475a64601eeebad54d8212e2f49058cee93cf5dedfd23ac47d438a | 946892575bc72171d1f19f363d868755023db5e7720e6e4a97a07820ba26a562 |

RacingSkin retains 9,950 vertices. Of these, 3,365 moved by over 2 mm on Racer 1. The largest displacement was 36.5 mm. Both staged animals passed the ground-contact check over frames 1–13. The exported FBX retained bone bindings, weights, UV coordinates and all four contraction deltas. The additional racing tack export was left in evidence only.

WetRace.png shows the sculpted buffaloes and original staged runner in Blender. The studio scene lacks the Jets object required by the full wet course script, so the final render used its material and camera sections only. It does not demonstrate spray or Unity rendering.

The runner changed at the back, chest, shoulders, calves, hair, shorts and bands. An early render showed fabric poking through the waistband, corrected by fading the folds before the overlap. The final [comparison](../runner17/comparison.png) shows previous front, revised front, previous back and revised back. See [validation](../runner17/validation.json) for mesh and binding checks. Human facial detail, hair, moving cloth, grip and realism need further work and gameplay inspection.
