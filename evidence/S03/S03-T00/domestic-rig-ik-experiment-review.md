# IK experiment review — rejected

Date: 2026-12-14; Blender 5.1.1.

The experimental generator is preserved as `tools/blender/rig_domestic_buffalo_ik_experiment.py`. Rendered variants are under `domestic-rig-proof-v12/`, `v13/`, and `v14/`.

- v12: IK pole controls folded the legs and distorted the neutral pose.
- v13: pole targets moved near the measured knee landmarks; pose-bone ankle endpoints matched the targets in the neutral frame, but the rendered mesh still had severe chest/leg distortion.
- v14: segment-distance weight masking further introduced sharp bands and seams. Reject this weight strategy.

Conclusion: matching IK targets to bone endpoints is not sufficient. The current imported mesh's heat weights and topology do not support this IK chain without visible damage. The no-IK v15 scene remains the animation baseline. IK output is not exported to Unity. Next rig work needs artist-reviewed limb weights/topology or a better-structured production mesh, followed by a fresh contact test.
