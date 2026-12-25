# Polyfork water buffalo — internal animation pipeline proof

Date: 2026-12-14

## Source and rights

- Asset: [Water buffalo](https://polyfork.dev/asset/water-buffalo-base) by Lucas Martinic / Polyfork.
- Page describes adult water buffalo anatomy, downloadable GLB, flat-shaded vertex-color material, and separately articulated 26-joint quadruped hierarchy.
- Page states commercial use in games is allowed without attribution. It also states redistribution/resale of the mesh file itself is CC BY 4.0 and requires attribution. Project keeps the downloaded GLB only in evidence and does not redistribute it as a standalone asset.
- Download URL: `https://polyfork.dev/cdn/water-buffalo-base.glb`
- Local file: `polyfork-water-buffalo-animation-prototype.glb`
- SHA256: `EED165D340F8E369F394726462C42659B0591AE40370BC0162FAEC962386C8CA`
- File size: 1,540,672 bytes.

## Blender automation

Reproducible script: `tools/blender/create_polyfork_buffalo_animation_review.py`

Command used:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' -b -t 6 --python tools\blender\create_polyfork_buffalo_animation_review.py
```

Blender 5.1.1 returned exit code 0. It imported the GLB, assigned each embedded action, evaluated the skinned mesh, rendered one pose per action, saved an isolated review scene, and emitted `polyfork-animation-review-report.json`.

| Clip | Frames | Animated bones | Max local rotation at review frame | Max skinned vertex delta from no-action pose |
|---|---:|---:|---:|---:|
| Idle | 0–144 | 26 | 0.417 rad | 0.384 m |
| Walk | 0–36 | 26 | 0.869 rad | 0.179 m |
| Run | 0–19.2 | 26 | 0.833 rad | 0.327 m |

The deltas prove that Blender evaluates skinning and the action channels affect the mesh; they do not measure accuracy or quality of gait. A coarse lower-envelope probe on foot-weighted mesh vertices found ground-near samples in the walk (65–70% of sampled frames per foot) and run (29–38%); idle stayed ground-near for all samples. This is only an approximate diagnostic: the imported clips have no authored contact markers, the probe does not solve contacts, and the percentages do not establish believable stance, no-skating or load transfer. Pair synchronization, Kambala cadence, jockey coupling, Unity import, Android performance and gameplay integration are not verified.

## Visual/production decision

Rendered files: `polyfork-buffalo-idle-review.png`, `polyfork-buffalo-walk-review.png`, `polyfork-buffalo-run-review.png`.

The model is visibly flat-shaded/faceted at 2,942 triangles. **Animation-only internal reference; rejected as production art** under the no-low-poly requirement. The `.blend` is an isolated review scene and was not saved over the user’s open Blender file. The GLB was not imported into the Unity game and does not change the current playable build.
