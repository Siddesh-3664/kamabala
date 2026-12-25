import sys,runpy
from pathlib import Path
R=Path(__file__).resolve().parent
tiers=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['GAME','HERO']
for tier in tiers:
 for name in ['source_qa.py','triangle_parity.py','attribute_parity.py','tangent_frame_parity.py','audit_binary_components.py']:
  sys.argv=[str(R/name),'--','ancient_east_water_buffalo',tier];print('AUDIT_START',name,tier,flush=True);runpy.run_path(str(R/name),run_name='__main__')
 for kind in ['source','glb']:
  sys.argv=[str(R/'audit_self_intersections.py'),'--','ancient_east_water_buffalo',tier,kind];runpy.run_path(str(R/'audit_self_intersections.py'),run_name='__main__')

 for kind in ['source','glb']:
  sys.argv=[str(R/'audit_pbr_wiring.py'),'--','ancient_east_water_buffalo',tier,kind];runpy.run_path(str(R/'audit_pbr_wiring.py'),run_name='__main__')
 sys.argv=[str(R/'semantic_qa.py'),'--',tier];runpy.run_path(str(R/'semantic_qa.py'),run_name='__main__')
