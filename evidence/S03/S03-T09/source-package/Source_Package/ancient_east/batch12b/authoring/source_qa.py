import bpy,bmesh,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent.parent;key,tier=sys.argv[sys.argv.index('--')+1:];out=R;p=out/f'{key}_{tier}.blend';bpy.ops.wm.open_mainfile(filepath=str(p));dg=bpy.context.evaluated_depsgraph_get();report={'id':key,'tier':tier,'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'stages':{},'images':[{'path':im.filepath,'exists':Path(bpy.path.abspath(im.filepath)).is_file(),'relative':im.filepath.startswith('//')} for im in bpy.data.images if im.source=='FILE']}
for stage in ['raw_saved','evaluated_saved']:
 rows=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  me=o.data if stage=='raw_saved' else bpy.data.meshes.new_from_object(o.evaluated_get(dg));bm=bmesh.new();bm.from_mesh(me);me.calc_loop_triangles();uv=me.uv_layers.active;bad=[];zero=0;uvzero=0;neg=0;mina=1.;minuv=1.;mindot=1.
  for t in me.loop_triangles:
   a,b,c=[me.vertices[i].co for i in t.vertices];cross=(b-a).cross(c-a);area=cross.length/2;mina=min(mina,area);zero+=area==0
   ua,ub,uc=[uv.data[i].uv for i in t.loops];uvarea=abs((ub-ua).cross(uc-ua))/2;minuv=min(minuv,uvarea);uvzero+=uvarea==0
   gn=cross.normalized();dots=[gn.dot(me.corner_normals[li].vector) for li in t.loops];mindot=min(mindot,*dots)
   if min(dots)<-.00001:neg+=1;bad.append({'triangle':t.index,'center':list((a+b+c)/3),'area_m2':area,'minimum_corner_dot':min(dots)})
  me.calc_tangents(uvmap=uv.name); tzero=sum(l.tangent.length<1e-6 for l in me.loops); nbad=sum(not all(math.isfinite(x) for x in n.vector) or abs(n.vector.length-1)>.002 for n in me.corner_normals)
  parent=list(range(len(me.vertices)))
  def root(i):
   while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
   return i
  for e in me.edges:
   a,b=e.vertices;ra,rb=root(a),root(b)
   if ra!=rb:parent[rb]=ra
  volumes={};origins={}
  for t in me.loop_triangles:
   ri=root(t.vertices[0]);origins.setdefault(ri,tuple(me.vertices[t.vertices[0]].co));origin=origins[ri];a,b,c=[tuple(float(me.vertices[i].co[k])-origin[k] for k in range(3)) for i in t.vertices];det=a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]);volumes[ri]=volumes.get(ri,0)+det/6
  rows.append({'connected_island_count':len(volumes),'nonpositive_closed_islands':sum(v<=0 for v in volumes.values()),'minimum_island_signed_volume_m3':min(volumes.values()),'name':o.name,'invalid_corner_normal_count':nbad,'generated_zero_MikkTSpace_tangent_corners':tzero,'float32_safe_microcap_uv_patches':int(o.get('float32_safe_microcap_uv_patches',0)),'triangles':len(me.loop_triangles),'nonmanifold_edges':sum(len(e.link_faces)!=2 for e in bm.edges),'inconsistent_winding_edges':sum(e.is_manifold and not e.is_contiguous for e in bm.edges),'exact_zero_area_triangles':zero,'zero_UV_triangles':uvzero,'minimum_area_m2':mina,'minimum_UV_area':minuv,'negative_corner_faces':neg,'minimum_corner_dot':mindot,'negative_corner_area_m2':sum(x['area_m2'] for x in bad),'negative_corner_locations':bad[:16],'signed_volume_m3':bm.calc_volume(signed=True)});bm.free()
  if stage!='raw_saved':bpy.data.meshes.remove(me)
 report['stages'][stage]={'components':len(rows),'triangles':sum(r['triangles'] for r in rows),'component_checks':rows,'nonmanifold_edges':sum(r['nonmanifold_edges'] for r in rows),'inconsistent_winding_edges':sum(r['inconsistent_winding_edges'] for r in rows),'exact_zero_area_triangles':sum(r['exact_zero_area_triangles'] for r in rows),'zero_UV_triangles':sum(r['zero_UV_triangles'] for r in rows),'nonpositive_closed_volume_components':sum(r['nonpositive_closed_islands'] for r in rows),'invalid_corner_normal_count':sum(r['invalid_corner_normal_count'] for r in rows),'generated_zero_MikkTSpace_tangent_corners':sum(r['generated_zero_MikkTSpace_tangent_corners'] for r in rows)}
report['tangent_scope']='Blender tangents are generated, not stored in these editable mesh sources. Generated zero MikkTSpace corners are reported diagnostically. bake_export.py applies the documented face-UV-derivative reconstruction to any such zero export tangents; the actual GLB must independently pass unit, finite and orthogonal tangent checks. Geometry and positive caps remain intact.'
report['pass']=all(v[k]==0 for v in report['stages'].values() for k in ['nonmanifold_edges','inconsistent_winding_edges','exact_zero_area_triangles','zero_UV_triangles','nonpositive_closed_volume_components','invalid_corner_normal_count']) and all(x['exists'] and x['relative'] for x in report['images']);(out/'qa'/f'{tier}_saved_source_geometry.json').write_text(json.dumps(report,indent=2));print('SOURCE_QA',report['pass']);print(json.dumps([r for r in report['stages']['raw_saved']['component_checks'] if r['exact_zero_area_triangles'] or r['zero_UV_triangles'] or r['nonmanifold_edges']],indent=2))
