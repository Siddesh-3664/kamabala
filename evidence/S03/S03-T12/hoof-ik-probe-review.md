# Three-bone hoof IK probe — review

Date: 2026-12-15  
Status: failed art/contact gate; isolated experiment only, not a gameplay asset.

## Inputs and outputs

- Script: `tools/blender/probe_buffalo_hoof_ik.py`
- Input: preserved S03-T11 locomotion-bank blend with 22-bone automatic-weighted domestic buffalo candidate.
- Blender 5.1.1 background generation exited 0. The user's open Blender file was not read or changed.
- Outputs: `domestic_water_buffalo_hoof_ik_probe.blend`, four baked side preview renders (`walk_ik_review.png`, `trot_ik_review.png`, `gallop_ik_review.png`, `sprint_ik_review.png`), `hoof-ik-probe-report.json`, and `hoof-ik-probe-build.log`.
- The test authored separate 3-bone IK target clips and baked evaluated pose matrices to keyframes before muting constraints for preview. Maximum toe-target residuals were 0–0.013 m.

## Result

This did not pass. Both hind-hoof groups remained outside the 0.12 m near-ground threshold in every gait (0/48 samples each); their lowest weighted samples were approximately 0.18–0.20 m above the floor. Front-hoof fractions were 0.67–1.00, but the rendered front legs visibly cross and knot, so those figures do not prove a good gait. The mesh has automatic weights, not cleaned foot/limb deformation. IK target residual alone is not hoof contact proof.

## Disposition and next work

Keep this as diagnostic evidence only; do not export or import it into Unity. The failed output shows that procedural IK on this current bind pose is not enough. The next valid pipeline step is to repair the anatomy/topology and limb weights, confirm hoof pivots and ground baseline, then regenerate IK/gait clips and compare all four contacts in a full-speed render. The underlying model remains below the user's realism gate.
