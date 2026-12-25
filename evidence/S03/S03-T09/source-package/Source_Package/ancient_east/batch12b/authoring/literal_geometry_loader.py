"""Reconstruct named source groups from exact actual GLB triangles for semantic BVH QA.
Names/properties come from source; every triangle coordinate used by QA comes from the GLB.
The mapping refuses approximate or missing geometry.
"""
import bpy,json,struct,hashlib
from collections import defaultdict
import numpy as np

def reconstruct_named_literal_glb(path):
 raw=path.read_bytes();ln=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+ln]);blob=raw[28+ln:]
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
 def oriented_key(points):
  return min(tuple(points[i:]+points[:i]) for i in range(3))
 bank=defaultdict(list);total=0
 for m in g['meshes']:
  for p in m['primitives']:
   xyz=acc(p['attributes']['POSITION']);xyz=np.stack((xyz[:,0],-xyz[:,2],xyz[:,1]),1)
   for tri in xyz[acc(p['indices']).reshape(-1,3)]:
    points=tuple(tuple(float(v) for v in pt) for pt in tri);bank[oriented_key(list(points))].append(points);total+=1
 matched=0
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH':continue
  ob.data.calc_loop_triangles();points=[tuple(float(x) for x in np.asarray((ob.matrix_world@v.co)[:],dtype=np.float32)) for v in ob.data.vertices];verts=[];faces=[];idx={}
  for tri in ob.data.loop_triangles:
   key=oriented_key([points[j] for j in tri.vertices]);assert key in bank and bank[key], 'Source triangle absent in actual binary GLB: '+ob.name
   actual=bank[key].pop();face=[]
   for pt in actual:
    if pt not in idx:idx[pt]=len(verts);verts.append(pt)
    face.append(idx[pt])
   faces.append(tuple(face));matched+=1
  me=bpy.data.meshes.new(ob.name+' | literal binary32 GLB');me.from_pydata(verts,[],faces);me.update();ob.data=me;ob.matrix_world.identity()
 assert matched==total and not any(bank.values()), 'Unmatched GLB triangles remain'
 return {'glb_sha256':hashlib.sha256(raw).hexdigest(),'triangle_count':total,'exact_source_group_mapping':True,'triangle_winding_retained_in_matching_key':True,'coordinate_source':'Literal binary32 GLB POSITION accessors, restored from glTF Y-up; source names only label exact-matched groups.'}
