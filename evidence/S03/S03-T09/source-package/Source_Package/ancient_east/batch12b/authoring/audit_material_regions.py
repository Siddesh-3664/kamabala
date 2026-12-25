"""Sample embedded images at actual binary GLB triangle UVs, grouped by surface."""
import json,struct,io,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent.parent;tier=sys.argv[1];p=R/f'ancient_east_water_buffalo_{tier}.glb';raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);blob=raw[28+n:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
ims={};payloads={}
for i,im in enumerate(g['images']):
 v=g['bufferViews'][im['bufferView']];pay=blob[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];ims[i]=np.asarray(Image.open(io.BytesIO(pay)).convert('RGB'));payloads[i]=hashlib.sha256(pay).hexdigest()
rows=[]
for mesh in g['meshes']:
 for p in mesh['primitives']:
  mat=g['materials'][p['material']];ix=acc(p['indices']).reshape(-1,3);uv=acc(p['attributes']['TEXCOORD_0'])[ix];points=np.concatenate([uv.mean(1),uv[:,0]*.6+uv[:,1]*.2+uv[:,2]*.2,uv[:,0]*.2+uv[:,1]*.6+uv[:,2]*.2],0);data={}
  for key,tex in [('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),('normal',mat['normalTexture']),('orm',mat['pbrMetallicRoughness']['metallicRoughnessTexture'])]:
   ii=g['textures'][tex['index']]['source'];a=ims[ii];xy=np.floor(points*[a.shape[1],a.shape[0]]).astype(int);xy[:,0]=np.clip(xy[:,0],0,a.shape[1]-1);xy[:,1]=np.clip(xy[:,1],0,a.shape[0]-1);values=a[xy[:,1],xy[:,0]].astype(float);data[key]={'image_sha256':payloads[ii],'sample_count':len(values),'RGB_byte_min':values.min(0).tolist(),'RGB_byte_max':values.max(0).tolist(),'RGB_byte_std':values.std(0).tolist()}
   if key=='normal':
    normal=values/127.5-1;data[key]['minimum_tangent_Z']=float(normal[:,2].min());data[key]['maximum_quantized_unit_length_error']=float(np.abs(np.linalg.norm(normal,axis=1)-1).max());data[key]['distinct_XY_vectors']=len(np.unique(values[:,:2],axis=0))
  eye='eyes' in mat['name'];normalok=data['normal']['minimum_tangent_Z']>0 and data['normal']['maximum_quantized_unit_length_error']<.008
  textureok=eye or data['normal']['distinct_XY_vectors']>=4 and min(data['normal']['RGB_byte_std'][:2])>.15 and data['orm']['RGB_byte_max'][1]-data['orm']['RGB_byte_min'][1]>=3
  rows.append({'material':mat['name'],'triangles':len(ix),'samples':data,'eye_exemption':'Smooth dark wet eyes intentionally have no hide/keratin fibre requirement' if eye else None,'pass':normalok and textureok})
r={'tier':tier,'glb_sha256':hashlib.sha256(raw).hexdigest(),'method':'Decode embedded image bytes and actual binary TEXCOORD_0/index accessors. Three barycentric interior samples per triangle, grouped by semantic material. Check positive tangent Z, quantized normal unit lengths, XY relief variation and roughness variation on hide and keratin. Smooth eyes are deliberately exempt from fibre variation.','materials':rows,'pass':len(rows)==3 and all(x['pass'] for x in rows)};(R/'qa'/f'{tier}_actual_material_samples.json').write_text(json.dumps(r,indent=2));print('ACTUAL_MATERIAL_SAMPLES',tier,r['pass']);assert r['pass']
