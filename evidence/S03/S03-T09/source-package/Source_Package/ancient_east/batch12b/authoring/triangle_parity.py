import bpy,sys,json,struct,hashlib
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent;key,tier=sys.argv[sys.argv.index('--')+1:];src=R/f'{key}_{tier}.blend';glb=R/f'{key}_{tier}.glb';bpy.ops.wm.open_mainfile(filepath=str(src))
def require_single_identity_mesh_scene(g):
 # These diagnostics compare raw accessor positions. Enforce the exporter contract
 # so node transforms or duplicate instances cannot evade exact world-space checks.
 assert len(g.get('meshes',[]))==1, 'Expected exactly one joined exported mesh'
 assert len(g.get('nodes',[]))==1, 'Expected exactly one mesh node; extra instances are not allowed'
 node=g['nodes'][0]
 assert node.get('mesh')==0 and not node.get('children'), 'Expected one leaf node referencing mesh 0'
 assert node.get('translation',[0,0,0])==[0,0,0], 'Nonidentity node translation'
 assert node.get('scale',[1,1,1])==[1,1,1], 'Nonidentity node scale'
 rotation=node.get('rotation',[0,0,0,1])
 assert rotation in ([0,0,0,1],[0,0,0,-1]), 'Nonidentity node rotation'
 assert node.get('matrix',np.eye(4).reshape(-1).tolist())==np.eye(4).reshape(-1).tolist(), 'Nonidentity node matrix'
 assert len(g.get('scenes',[]))==1 and g.get('scene',0)==0 and g['scenes'][0].get('nodes')==[0], 'Unexpected scene roots or scene selection'
 assert all(p.get('mode',4)==4 for p in g['meshes'][0]['primitives']), 'Only triangle primitives are supported'
 return {'mesh_count':1,'node_count':1,'scene_count':1,'identity_node_transform':True,'no_duplicate_mesh_instances':True,'pass':True}
def signature(a):
 a=np.asarray(a,dtype=np.float32);a[a==0]=0
 # Canonical cyclic corner order preserves oriented winding, including opposed caps.
 c=[]
 for t in a:
  start=min(range(3),key=lambda j:tuple(float(v) for v in t[j]));c.append(t[[(start+j)%3 for j in range(3)]].reshape(9))
 flat=np.asarray(c,dtype=np.float32);order=np.lexsort(tuple(flat[:,i] for i in reversed(range(9))));ordered=flat[order];return hashlib.sha256(ordered.tobytes()).hexdigest(),len(ordered)

tri=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 for f in o.data.polygons:
  assert len(f.vertices)==3, 'Source mesh must already be triangulated: '+o.name
  ps=[o.matrix_world@o.data.vertices[i].co for i in f.vertices];tri.append([(p.x,p.z,-p.y) for p in ps])
a,na=signature(tri);raw=glb.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);blob=raw[28+n:];scene_contract=require_single_identity_mesh_scene(g)
def acc(i):
 q=g['accessors'][i];v=g['bufferViews'][q['bufferView']];dt=np.dtype({5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[q['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[q['type']];return np.ndarray((q['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+q.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
tri2=[]
for m in g['meshes']:
 for p in m['primitives']:tri2.extend(acc(p['attributes']['POSITION'])[acc(p['indices']).reshape(-1,3)])
b,nb=signature(tri2);r={'id':key,'tier':tier,'binary_scene_contract':scene_contract,'method':'Exact float32 triangle position multiset after standard Blender Z-up to GLB Y-up axis conversion. No tolerance, quantization or omitted components. Cyclic corner order preserves winding; normals, UVs and materials are additionally tested separately.','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'glb_sha256':hashlib.sha256(raw).hexdigest(),'source_triangle_count':na,'glb_triangle_count':nb,'source_geometry_signature':a,'glb_geometry_signature':b,'pass':a==b and na==nb};(R/'qa'/f'{tier}_exact_source_glb_triangles.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
