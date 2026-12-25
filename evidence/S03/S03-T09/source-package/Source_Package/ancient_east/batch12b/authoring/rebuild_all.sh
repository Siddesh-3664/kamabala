#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=2
BLENDER=${BLENDER:-blender}
for tier in GAME HERO; do "$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/build_source.py -- "$tier" >"qa/${tier}_build_source.log" 2>&1; done
"$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/preflight_sources.py >qa/preflight_sources.log 2>&1
for tier in GAME HERO; do "$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/bake_export.py -- "$tier" >"qa/${tier}_bake_export.log" 2>&1; done
"$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/audit_suite.py >qa/audit_suite.log 2>&1
for tier in GAME HERO; do
 python authoring/audit_glb.py "ancient_east_water_buffalo_${tier}.glb"
 python authoring/audit_material_regions.py "$tier"
 for kind in source glb; do
  for view in overall head; do "$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/render_final.py -- "$tier" "$kind" "$view" >"qa/${tier}_${kind}_${view}.log" 2>&1; done
 done
done
for view in back underside hoof shoulder; do "$BLENDER" --factory-startup --disable-autoexec -b -t 2 --python-exit-code 1 --python authoring/render_final.py -- GAME glb "$view" >"qa/GAME_glb_${view}.log" 2>&1; done
python authoring/compare_renders.py
for tier in GAME HERO; do python authoring/tangent_derivative_diagnostics.py "$tier"; done
python authoring/seal_package.py
