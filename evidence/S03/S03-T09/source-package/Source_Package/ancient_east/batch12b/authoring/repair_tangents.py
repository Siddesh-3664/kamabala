"""Reconstruct only zero exported tangents from the actual float32 face UV Jacobian.

Positive geometry and UV caps remain untouched. Tiny far-corner angles can round
to zero inside float32 angle-weighted tangent generation. Use atan2 in float64,
then Gram-Schmidt against the exported corner normal, retaining correct UV
handedness. This is a deterministic export repair, not a mesh deletion/filter.
"""
import json,struct,hashlib,sys
from pathlib import Path
import numpy as np

def repair(path,reportpath):
 path=Path(path);raw=bytearray(path.read_bytes());before=hashlib.sha256(raw).hexdigest();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bo=28+n
 def ac(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  return np.ndarray((a['count'],c),dtype=dt,buffer=raw,offset=bo+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize))
 rows=[]
 for mi,m in enumerate(g['meshes']):
  for pi,p in enumerate(m['primitives']):
   at=p['attributes'];ts=ac(at['TANGENT']);ns=ac(at['NORMAL']).astype(float);pos=ac(at['POSITION']).astype(float);uv=ac(at['TEXCOORD_0']).astype(float);ix=ac(p['indices']).reshape(-1,3)
   for vi in np.where(np.linalg.norm(ts[:,:3],axis=1)<1e-6)[0]:
    ids=np.where(np.any(ix==vi,axis=1))[0];T=np.zeros(3);B=np.zeros(3);angles=[];dets=[]
    for ti in ids:
     tri=ix[ti];ps=pos[tri];us=uv[tri];e1,e2=ps[1]-ps[0],ps[2]-ps[0];du,dv=us[1]-us[0],us[2]-us[0];det=du[0]*dv[1]-du[1]*dv[0];assert det!=0 and np.linalg.norm(np.cross(e1,e2))>0
     t=(e1*dv[1]-e2*du[1])/det;b=(e2*du[0]-e1*dv[0])/det;c=int(np.where(tri==vi)[0][0]);a=ps[(c+1)%3]-ps[c];bb=ps[(c+2)%3]-ps[c];ang=np.arctan2(np.linalg.norm(np.cross(a,bb)),np.dot(a,bb));assert ang>0
     T+=ang*t;B+=ang*b;angles.append(float(ang));dets.append(float(det))
    normal=ns[vi]/np.linalg.norm(ns[vi]);T-=normal*np.dot(normal,T);assert np.linalg.norm(T)>1e-16;T/=np.linalg.norm(T);hand=-1. if np.dot(np.cross(normal,T),B)<0 else 1.;old=ts[vi].tolist();ts[vi]=[*T,hand]
    rows.append({'mesh_index':mi,'primitive_index':pi,'material':g['materials'][p['material']]['name'],'vertex_index':int(vi),'position_glb_m':pos[vi].tolist(),'triangle_indices':ids.tolist(),'source_corner_angles_radians':angles,'actual_float32_UV_determinants':dets,'before_tangent':old,'after_tangent':ts[vi].tolist(),'unit_length_error_after_float32':float(abs(np.linalg.norm(ts[vi,:3].astype(float))-1)),'normal_dot_after_float32':float(np.dot(ns[vi],ts[vi,:3]))})
 if rows:path.write_bytes(raw)
 report={'method':'Only zero exported tangent vectors are reconstructed from actual binary float32 position/UV face derivatives, float64 atan2 angle weighting, and exported corner normals; UV handedness is derived from the bitangent. No position, UV, index, normal, material or image bytes are modified. Positive small caps are retained.','file':path.name,'sha256_before':before,'sha256_after':hashlib.sha256(raw).hexdigest(),'zero_tangents_reconstructed':len(rows),'repairs':rows,'pass':all(r['unit_length_error_after_float32']<1e-6 and abs(r['normal_dot_after_float32'])<1e-6 for r in rows)}
 Path(reportpath).write_text(json.dumps(report,indent=2));return report
if __name__=='__main__':print(json.dumps(repair(sys.argv[1],sys.argv[2]),indent=2))
