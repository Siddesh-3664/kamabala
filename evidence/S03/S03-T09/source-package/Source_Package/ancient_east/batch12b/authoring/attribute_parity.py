"""Compare per-corner attributes using exact source/GLB triangle positions as keys."""
import bpy,sys,json,struct,hashlib,collections
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent;key,tier=sys.argv[sys.argv.index('--')+1:];src=R/f'{key}_{tier}.blend';glb=R/f'{key}_{tier}.glb';bpy.ops.wm.open_mainfile(filepath=str(src));bank=collections.defaultdict(list)
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 me=o.data;uv=me.uv_layers.active
 for f in me.polygons:
  points=[];attrs=[]
  for li in f.loop_indices:
   p=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;u=uv.data[li].uv;points.append((float(p.x),float(p.z),float(-p.y)));attrs.append((float(u.x),float(np.float32(1-u.y)),float(n.x),float(n.z),float(-n.y)))
  start=min(range(3),key=lambda i:points[i]);order=[start,(start+1)%3,(start+2)%3];bank[tuple(points[i] for i in order)].append((o.name,np.asarray([attrs[i] for i in order])))
raw=glb.read_bytes();ln=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+ln]);blob=raw[28+ln:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
uvmax=0;normalmax=0;mindot=1;matched=0;bad=[];uvbad=[]
for m in g['meshes']:
 for p in m['primitives']:
  at=p['attributes'];xyz=acc(at['POSITION']);uv=acc(at['TEXCOORD_0']);nn=acc(at['NORMAL']);ix=acc(p['indices']).reshape(-1,3)
  for tri in ix:
   pts=[tuple(float(v) for v in xyz[i]) for i in tri];start=min(range(3),key=lambda i:pts[i]);order=[start,(start+1)%3,(start+2)%3];k=tuple(pts[i] for i in order);assert bank[k], 'Unmatched exact triangle';name,source=bank[k].pop();ii=tri[order];actual=np.concatenate([uv[ii],nn[ii]],axis=1).astype(float);ue=float(np.abs(source[:,:2]-actual[:,:2]).max());ne=float(np.abs(source[:,2:]-actual[:,2:]).max());dots=np.sum(source[:,2:]*actual[:,2:],axis=1);dot=float(dots.min());uvmax=max(uvmax,ue);normalmax=max(normalmax,ne);mindot=min(mindot,dot);matched+=1
   if ue>1e-6:uvbad.append({'object':name,'maximum_UV_error':ue})
   if ne>2e-4 or dot<.99999:bad.append({'object':name,'maximum_normal_component_error':ne,'minimum_dot':dot})
report={'id':key,'tier':tier,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'glb_sha256':hashlib.sha256(raw).hexdigest(),'exact_triangle_matches':matched,'unmatched_source_triangles':sum(len(v) for v in bank.values()),'maximum_UV_component_error':uvmax,'maximum_normal_component_error':normalmax,'minimum_source_export_corner_normal_dot':mindot,'UV_tolerance':1e-6,'normal_component_tolerance':2e-4,'normal_dot_minimum':.99999,'UV_failures':uvbad[:20],'normal_failures':bad[:20],'normal_failure_triangle_count':len(bad),'method':'Match every triangle by exact binary32 positions, use the lexicographically first cyclic corner order to retain winding, then compare actual UVs and split normals after standard axis/V conversions. No rounding-bucket comparison, omitted components or render-only proxy.','pass':not bad and not uvbad and not any(bank.values())};(R/'qa'/f'{tier}_source_glb_attributes.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['pass']
