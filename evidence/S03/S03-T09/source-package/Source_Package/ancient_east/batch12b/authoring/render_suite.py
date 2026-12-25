import sys,runpy
from pathlib import Path
p=Path(__file__).resolve().parent/'render_final.py'
for tier in ['GAME','HERO']:
 for view in ['overall','head']:
  for kind in ['source','glb']:
   sys.argv=[str(p),'--',tier,kind,view];runpy.run_path(str(p),run_name='__main__')
for view in ['back','underside','hoof','shoulder']:
 sys.argv=[str(p),'--','GAME','glb',view];runpy.run_path(str(p),run_name='__main__')
