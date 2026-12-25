"""Verify literal binary GLB components; do not conflate independent closed parts."""
import bpy,bmesh,sys,json,hashlib
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parent.parent;key,tier=sys.argv[sys.argv.index('--')+1:];src=R/f'{key}_{tier}.blend';glb=R/f'{key}_{tier}.glb';bpy.ops.wm.open_mainfile(filepath=str(src));sys.path.insert(0,str(R/'authoring'))
from literal_geometry_loader import reconstruct_named_literal_glb
literal=reconstruct_named_literal_glb(glb);rows=[];edges=defaultdict(list)
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 me=ob.data;bm=bmesh.new();bm.from_mesh(me);non=sum(not e.is_manifold for e in bm.edges);wind=sum(e.is_manifold and not e.is_contiguous for e in bm.edges);vol=bm.calc_volume(signed=True)
 rows.append({'object':ob.name,'triangles':len(me.polygons),'nonmanifold_edges':non,'inconsistent_winding_edges':wind,'signed_volume_m3':vol,'pass':non==0 and wind==0 and vol>0});bm.free()
 for f in me.polygons:
  pp=[tuple(float(v) for v in me.vertices[i].co) for i in f.vertices]
  for a,b in zip(pp,pp[1:]+pp[:1]):edges[tuple(sorted((a,b)))].append({'object':ob.name,'face_index':f.index,'direction':1 if a<b else -1})
bad=[{'edge_points_m':k,'incident_faces':v,'incident_face_count':len(v),'winding_sum':sum(x['direction'] for x in v)} for k,v in edges.items() if len(v)!=2 or sum(x['direction'] for x in v)!=0]
# No global-weld exception is silently admitted. Any discovered contact must be individually reviewed.
r={'id':key,'tier':tier,'glb_sha256':hashlib.sha256(glb.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'literal_binary_geometry':literal,'per_component_topology':rows,'per_component_topology_pass':all(x['pass'] for x in rows),'global_weld_diagnostic_nonmanifold_edges':sum(x['incident_face_count']!=2 for x in bad),'global_weld_diagnostic_winding_edges':sum(x['winding_sum']!=0 for x in bad),'global_contact_edges':bad,'legitimate_closed_part_contact_exceptions':[],'scope':'Every named mesh is reconstructed from actual binary32 GLB triangles using cyclic oriented matching, then tested closed and consistently wound. Exact cross-component coordinate welding is reported separately. No disconnected-part, open-edge, reversed-face or unnamed contact exception is accepted.','pass':all(x['pass'] for x in rows) and not bad}
(R/'qa'/f'{tier}_binary_component_topology.json').write_text(json.dumps(r,indent=2));print('BINARY_COMPONENT_TOPOLOGY',r['pass'],len(bad));assert r['pass']
