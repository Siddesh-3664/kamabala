"""Direct GLB geometry, UV and normal tangent audit; no Blender import assumptions."""
import json,struct,io,math
import numpy as np
from PIL import Image

def audit(path):
 data=open(path,'rb').read();n,_=struct.unpack_from('<II',data,12);g=json.loads(data[20:20+n]);offset=20+n+8
 def accessor(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dtype=np.dtype({5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.ndarray((a['count'],c),dtype=dtype,buffer=data,offset=offset+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dtype.itemsize),dtype.itemsize)).copy()
 ims=[]
 for i,im in enumerate(g.get('images',[])):
  v=g['bufferViews'][im['bufferView']];pic=Image.open(io.BytesIO(data[offset+v.get('byteOffset',0):offset+v.get('byteOffset',0)+v['byteLength']]));w,h=pic.size;ims.append({'index':i,'name':im.get('name'),'dimensions_px':[w,h],'native_decode_bytes':w*h*len(pic.getbands()),'RGBA8_bytes':w*h*4,'RGBA8_mips_bytes':sum(max(1,w>>k)*max(1,h>>k)*4 for k in range(1+int(math.log2(max(w,h)))))})
 rows=[]
 for mesh in g.get('meshes',[]):
  for p in mesh['primitives']:
   attrs=p['attributes'];pos=accessor(attrs['POSITION']).astype(float);ix=accessor(p['indices']).reshape(-1,3);pp=pos[ix];wa=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)/2;mat=g['materials'][p['material']];nt=mat.get('normalTexture');r={'mesh':mesh.get('name'),'material':mat.get('name'),'triangles':len(ix),'vertices':len(pos),'world_surface_area_m2':float(wa.sum()),'exact_zero_world_area_triangles':int((wa==0).sum()),'near_zero_world_area_triangles_at_or_below_1e_14_m2':int((wa<=1e-14).sum()),'positive_microscopic_world_area_triangles_between_1e_14_and_1e_12_m2':int(((wa>1e-14)&(wa<=1e-12)).sum()),'minimum_positive_world_triangle_area_m2':float(wa[wa>0].min()) if (wa>0).any() else None,'normal_texcoord':nt.get('texCoord',0) if nt else None,'uv':{}}
   for label,tex in [('basecolor',mat.get('pbrMetallicRoughness',{}).get('baseColorTexture')),('normal',nt),('roughness_metallic',mat.get('pbrMetallicRoughness',{}).get('metallicRoughnessTexture'))]:
    if not tex:continue
    coord=tex.get('texCoord',0);uv=accessor(attrs['TEXCOORD_'+str(coord)]).astype(float);uu=uv[ix];d1=uu[:,1]-uu[:,0];d2=uu[:,2]-uu[:,0];det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];ua=np.abs(det)/2;resxy=ims[g['textures'][tex['index']]['source']]['dimensions_px'];res=math.sqrt(resxy[0]*resxy[1]);density=res*np.sqrt(np.maximum(0,ua)/np.maximum(wa,1e-30));r['uv'][label]={'texcoord':coord,'resolution_px':resxy,'density_measure':'Equivalent pixels per metre from actual UV pixel area (width times height), including non-square atlases.','zero_uv_area_triangles':int((ua<=1e-14).sum()),'zero_uv_face_world_area_m2':float(wa[ua<=1e-14].sum()),'area_weighted_density_px_per_m':float((density*wa).sum()/wa.sum()),'minimum_density_px_per_m':float(density.min())}
    if label=='normal' and 'TANGENT' in attrs:
     normal=accessor(attrs['NORMAL']).astype(float);tan=accessor(attrs['TANGENT']).astype(float);valid=np.abs(det)>1e-12;dp1=pp[:,1]-pp[:,0];dp2=pp[:,2]-pp[:,0];raw=(dp1[valid]*d2[valid,1,None]-dp2[valid]*d1[valid,1,None])/det[valid,None];nn=normal[ix[valid]];projected=raw[:,None,:]-nn*np.sum(raw[:,None,:]*nn,axis=2)[:,:,None];projected/=np.maximum(1e-12,np.linalg.norm(projected,axis=2))[:,:,None];dot=np.sum(projected*tan[ix[valid],:3],axis=2);r['tangents']={'zero_length_vertices':int((np.linalg.norm(tan[:,:3],axis=1)<.5).sum()),'length_min_max':[float(np.linalg.norm(tan[:,:3],axis=1).min()),float(np.linalg.norm(tan[:,:3],axis=1).max())],'max_normal_dot_tangent':float(np.abs(np.sum(normal*tan[:,:3],axis=1)).max()),'normal_UV_derivative_alignment_quantiles_1_5_50_95':np.quantile(dot,[.01,.05,.5,.95]).tolist()}
   rows.append(r)
 return {'path':str(path),'bytes':len(data),'skins':len(g.get('skins',[])),'animations':len(g.get('animations',[])),'primitives':rows,'embedded_images':ims,'estimated_uncompressed_RGBA8_bytes':sum(i['RGBA8_bytes'] for i in ims),'estimated_RGBA8_mipchain_bytes':sum(i['RGBA8_mips_bytes'] for i in ims),'scope':'Direct GLB accessors. UV derivative tangent alignment is diagnostic; vertex averaging on curved triangles can differ. Native mesh positions assume no nonunit node scales; transforms are recorded.','node_transforms':[{'name':n.get('name'),'scale':n.get('scale',[1,1,1]),'matrix':n.get('matrix')} for n in g.get('nodes',[])]}
if __name__=='__main__':
 import sys
 r=audit(sys.argv[1]);text=json.dumps(r,indent=2);open(sys.argv[2],'w').write(text) if len(sys.argv)>2 else print(text)
