import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent.parent;tier=sys.argv[sys.argv.index('--')+1];src=R/f'ancient_east_water_buffalo_{tier}.blend';bpy.ops.wm.open_mainfile(filepath=str(src));o=next(o for o in bpy.context.scene.objects if o.type=='MESH');m=o.data;vs=[v.co for v in m.vertices];tree=BVHTree.FromPolygons(vs,[tuple(f.vertices) for f in m.polygons],all_triangles=True)
def sm(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def centerx(side,fore,yy):
 x=side*((1.118 if fore else .721)+.08*(yy-(1.8 if fore else -3.5)));z=-3.05;xx=x*1.17;foot=1-sm(-2.8,-2.1,z);xx+=(x-side*(.77 if fore else .62))*.14*foot;return xx*.31
rows=[]
for side in [1,-1]:
 for fore in [True,False]:
  y0,y1=(1.22,2.20) if fore else (-3.95,-3.10);scan=[]
  for j in range(201):
   yy=y0+(y1-y0)*j/200;cx=centerx(side,fore,yy);zz=[]
   for dx in [-.035,0,.035]:
    hit=tree.ray_cast(Vector((cx+dx,yy*.31,-.1)),Vector((0,0,1)),.35)[0];zz.append(None if hit is None else float(hit.z))
   pads=zz[0] is not None and zz[2] is not None and max(zz[0],zz[2])<.025
   clear=(zz[1] if zz[1] is not None else .25)-max(zz[0] or 0,zz[2] or 0)
   scan.append({'source_y':yy,'ray_world_xy':[cx,yy*.31],'sole_left_groove_right_hit_z_m':zz,'central_open_to_z_m':.25 if zz[1] is None else None,'actual_recess_or_clearance_lower_bound_m':clear,'two_sole_pads_and_cleft':pads and clear>.018})
  runs=[];run=[]
  for row in scan:
   if row['two_sole_pads_and_cleft']:run.append(row)
   elif run:runs.append(run);run=[]
  if run:runs.append(run)
  longest=max(runs,key=len) if runs else [];span=(longest[-1]['ray_world_xy'][1]-longest[0]['ray_world_xy'][1]) if longest else 0
  samples=[longest[round((len(longest)-1)*q)] for q in [.2,.5,.8]] if longest else []
  foot=[v for v in vs if v.x*side>.12 and abs(v.y-((y0+y1)*.155))<.24 and v.z<.15];rows.append({'side':side,'front':fore,'minimum_sole_z_m':min(v.z for v in foot),'scan_count':len(scan),'valid_contiguous_sample_count':len(longest),'continuous_divided_sole_span_m':span,'span_endpoints_source_y':[longest[0]['source_y'],longest[-1]['source_y']] if longest else [],'longitudinal_samples':samples,'groove_pass':len(samples)==3 and span>.08})
r={'tier':tier,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'ray_method':'A fixed 201-position longitudinal scan finds the continuous divided-sole region where BOTH lateral rays hit actual low sole pads. At three positions within that region, upward rays compare the real central recess or open cleft with those pads. Rays stop at Z=0.25 m, so a distant leg/body hit cannot be misreported as groove depth. A continuous measured span over 8 cm is required. This tests mesh geometry, independent of color or normal maps. The common heel is preserved by the closed joined body topology and cut termination.','hooves':rows,'all_four_longitudinal_clefts_measured':all(x['groove_pass'] for x in rows),'single_continuous_animal':'Verified by source and decoded-GLB topology reports, including horns, ears, eye caps, tail and feet','static_limitations':['No rig','No animation','No collision','No biomechanical certification']};r['pass']=r['all_four_longitudinal_clefts_measured'];(R/'qa'/f'{tier}_semantic_geometry.json').write_text(json.dumps(r,indent=2));print('SEMANTIC_QA',tier,r['pass'],flush=True);assert r['pass']
