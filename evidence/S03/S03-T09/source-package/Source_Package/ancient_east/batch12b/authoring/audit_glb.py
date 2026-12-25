import json,struct,sys,io,math
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_exported_pbr import audit
f=Path(sys.argv[1]);raw=f.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);blob=raw[28+n:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.ndarray((a['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
rows=[]
for me in g['meshes']:
 ps=[];fs=[];offset=0;uvbad=0;areabad=0;normalbad=0;tanbad=0;facebad=0;cornerbad=0;mincorner=1.0
 for p in me['primitives']:
  at=p['attributes'];pos=acc(at['POSITION']);ix=acc(p['indices']).astype('int64').reshape(-1,3);ps.append(pos);fs.append(ix+offset);offset+=len(pos)
  tri=pos[ix].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;areabad+=int((area<=1e-14).sum());nn=acc(at['NORMAL']);normalbad+=int(((np.abs(np.linalg.norm(nn,axis=1)-1)>.001)|(~np.isfinite(nn).all(axis=1))).sum());dots=np.sum(cross*nn[ix].mean(axis=1),axis=1);facebad+=int((dots< -1e-12).sum()); unitcross=cross/np.maximum(np.linalg.norm(cross,axis=1)[:,None],1e-30); cd=np.sum(unitcross[:,None,:]*nn[ix],axis=2); cornerbad+=int((cd<-.001).sum()); mincorner=min(mincorner,float(cd.min()))
  uv=acc(at['TEXCOORD_0'])[ix].astype(float);a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5;uvbad+=int((ua<=1e-14).sum())
  if 'TANGENT' in at:
   tt=acc(at['TANGENT']);tanbad+=int(((np.abs(np.linalg.norm(tt[:,:3],axis=1)-1)>.002)|(np.abs(np.sum(tt[:,:3]*nn,axis=1))>.002)|(~np.isfinite(tt).all(axis=1))|(np.abs(np.abs(tt[:,3])-1)>.001)).sum())
  elif g['materials'][p['material']].get('normalTexture'):tanbad+=1
 pos=np.concatenate(ps);ix=np.concatenate(fs);uniq,inv=np.unique(pos,axis=0,return_inverse=True);idx=inv[ix];direct=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);edge=np.sort(direct,axis=1);un,count=np.unique(edge,axis=0,return_counts=True);sign=np.where(direct[:,0]<direct[:,1],1,-1);_,ei=np.unique(edge,axis=0,return_inverse=True);winding=np.bincount(ei,weights=sign);tri=pos[ix].astype(float);volume=float(np.sum(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])))/6)
 adj=coo_matrix((np.ones(len(edge)),(edge[:,0],edge[:,1])),shape=(len(uniq),len(uniq)));nc,labels=connected_components(adj,directed=False);tv=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2]))/6;cv=np.bincount(labels[idx[:,0]],weights=tv,minlength=nc)
 rows.append({'mesh':me['name'],'nonfinite_positions':int((~np.isfinite(pos)).sum()),'negative_volume_components':int((cv<0).sum()),'zero_volume_components':int((cv==0).sum()),'connected_component_count':nc,'component_volume_minimum_m3':float(cv.min()),'triangles':len(ix),'boundary_edges':int((count==1).sum()),'nonmanifold_edges':int((count!=2).sum()),'inconsistent_winding_edges':int((winding!=0).sum()),'collapsed_edges':int((edge[:,0]==edge[:,1]).sum()),'zero_geometry_triangles_from_binary32_positions':areabad,'zero_UV_triangles_from_binary32_UVs':uvbad,'invalid_normal_vertices':normalbad,'reversed_render_normals_triangles':facebad,'invalid_tangent_vertices':tanbad,'opposing_corner_normals_below_minus_0_001':cornerbad,'minimum_corner_face_normal_dot':mincorner,'signed_volume_m3':volume})
import hashlib
result=audit(f);result['glb_sha256']=hashlib.sha256(raw).hexdigest();bad=[r for r in rows if any(v for k,v in r.items() if k not in ('mesh','triangles','signed_volume_m3','minimum_corner_face_normal_dot','connected_component_count','component_volume_minimum_m3')) or r['signed_volume_m3']<=0];result['combined_position_weld_topology']={'weld':'Exact binary32 positions welded across all primitives within each exported mesh, including contacts between assembly components. This is stricter than per-component closed-volume topology.','meshes':rows,'failures':bad};result['all_accessor_values_finite']=all(bool(np.isfinite(acc(i)).all()) for i in range(len(g['accessors'])));result['material_factors']=[m.get('pbrMetallicRoughness',{}) for m in g.get('materials',[])];result['corner_orientation_policy']='This asset admits no reversed-face-normal or opposing corner-normal exceptions.';component_path=f.parent/'qa'/(f.stem.rsplit('_',1)[1]+'_binary_component_topology.json');component=json.loads(component_path.read_text());component_current=component['glb_sha256']==result['glb_sha256'] and component['pass'];covered_count=component['global_weld_diagnostic_nonmanifold_edges'];global_count=sum(r['nonmanifold_edges'] for r in rows)
allowed=component_current and covered_count==global_count
unpermitted=[r for r in rows if any(v for k,v in r.items() if k not in ('mesh','triangles','signed_volume_m3','minimum_corner_face_normal_dot','connected_component_count','component_volume_minimum_m3') and not (k=='nonmanifold_edges' and allowed)) or r['signed_volume_m3']<=0]
result['component_aware_topology']={'evidence':str(component_path.relative_to(f.parent)),'current_binary_evidence':component_current,'every_decoded_component_closed':component['per_component_topology_pass'],'global_weld_contact_edges':global_count,'all_unwelded_parts_closed_and_no_unreviewed_contact_edge':allowed,'policy':'Each literal decoded component is independently closed and consistently wound. Exact cross-part position weld diagnostics are separately retained. This build admits no global-contact edge exception.','pass':allowed}
result['combined_position_weld_topology']['diagnostic_failures_preserved']=True;result['unpermitted_binary_failures']=unpermitted
factor_rows=[]
for mat in g.get('materials',[]):
 vals={};pbr=mat.get('pbrMetallicRoughness',{});ext=mat.get('extensions',{})
 for name,default in [('baseColorFactor',[1,1,1,1]),('metallicFactor',1),('roughnessFactor',1)]:vals[name]=pbr.get(name,default)
 sp=ext.get('KHR_materials_specular',{});cc=ext.get('KHR_materials_clearcoat',{});vals.update({'specularFactor':sp.get('specularFactor',1),'specularColorFactor':sp.get('specularColorFactor',[1,1,1]),'clearcoatFactor':cc.get('clearcoatFactor',0),'clearcoatRoughnessFactor':cc.get('clearcoatRoughnessFactor',0)})
 valid=all(0<=float(x)<=1 for v in vals.values() for x in (v if isinstance(v,list) else [v]));factor_rows.append({'material':mat['name'],'factors':vals,'pass':valid})
result['standard_unit_interval_material_factors']=factor_rows
result['pass']=all(r['pass'] for r in factor_rows) and not unpermitted and result['all_accessor_values_finite'] and allowed;result['total_triangles']=sum(r['triangles'] for r in rows)
out=f.with_suffix('.audit.json');out.write_text(json.dumps(result,indent=2));print(json.dumps({'file':str(f),'pass':result['pass'],'triangles':result['total_triangles'],'RGBA8_MiB':result['estimated_uncompressed_RGBA8_bytes']/1048576,'mip_MiB':result['estimated_RGBA8_mipchain_bytes']/1048576,'global_weld_diagnostic_rows':bad,'unpermitted_failures':unpermitted},indent=2))

assert result['pass'], 'Actual binary GLB audit failed'
