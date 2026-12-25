"""Read-only diagnostic of face-derivative signs versus averaged Mikk frames.
This diagnostic does not replace source/export frame parity and modifies no asset.
"""
import json, struct, hashlib, sys, io
from PIL import Image
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent;tier=sys.argv[-1];p=R/f'ancient_east_water_buffalo_{tier}.glb';raw=p.read_bytes();ln=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+ln]);blob=raw[28+ln:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],c),dtype=dt,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize)).copy()
def normalize(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
rows=[];tri_offset=0
for mesh in g['meshes']:
 for prim_i,prim in enumerate(mesh['primitives']):
  at=prim['attributes'];pos=acc(at['POSITION']).astype(float);uv=acc(at['TEXCOORD_0']).astype(float);n=acc(at['NORMAL']).astype(float);t=acc(at['TANGENT']).astype(float);ix=acc(prim['indices']).reshape(-1,3);pp=pos[ix];uu=uv[ix];nn=n[ix];tt=t[ix];e1=pp[:,1]-pp[:,0];e2=pp[:,2]-pp[:,0];d1=uu[:,1]-uu[:,0];d2=uu[:,2]-uu[:,0];det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];Tu=(e1*d2[:,1,None]-e2*d1[:,1,None])/det[:,None];Bup=-(e2*d1[:,0,None]-e1*d2[:,0,None])/det[:,None];B=np.cross(nn,tt[:,:,:3])*tt[:,:,3,None];derivsign=np.where(np.sum(np.cross(nn,tt[:,:,:3])*Bup[:,None,:],axis=2)<0,-1,1);mismatch=derivsign!=tt[:,:,3];FN=normalize(np.cross(e1,e2));wa=np.linalg.norm(np.cross(e1,e2),axis=1)/2
  for ti,corner in np.argwhere(mismatch):
   vi=ix[ti,corner];neighbor=np.argwhere(ix==vi);adj=[];weighted=np.zeros(3);weight_total=0
   for fi,ci in neighbor:
    normal=n[vi];U=Tu[fi]-normal*np.dot(Tu[fi],normal);BU=Bup[fi]-normal*np.dot(Bup[fi],normal);U=normalize(U);BU=normalize(BU);ea=pp[fi,(ci+1)%3]-pp[fi,ci];eb=pp[fi,(ci+2)%3]-pp[fi,ci];angle=float(np.arctan2(np.linalg.norm(np.cross(ea,eb)),np.dot(ea,eb)));weighted+=angle*U;weight_total+=angle
    adj.append({'global_triangle':int(tri_offset+fi),'corner':int(ci),'corner_angle_radians':angle,'UV_determinant':float(det[fi]),'UV_jacobian_condition_number':float(np.linalg.cond(np.stack([d1[fi],d2[fi]]))),'world_area_m2':float(wa[fi]),'surface_parameterization_condition_number':float(np.linalg.cond(np.stack([Tu[fi],Bup[fi]],axis=1))),'projected_face_U_dot_plus_Y':float(np.dot(U,BU)),'export_T_dot_projected_face_dPdu':float(np.dot(normalize(t[vi,:3]),U)),'export_B_dot_projected_face_plus_Y':float(np.dot(normalize(B[fi,ci]),BU)),'derivative_handedness':int(derivsign[fi,ci]),'stored_mikk_handedness':float(t[vi,3]),'corner_normal_dot_face_normal':float(np.dot(normalize(normal),FN[fi]))})
   normal=n[vi];weighted=normalize(weighted);mname=g['materials'][prim['material']]['name'];uvcond=float(np.linalg.cond(np.stack([d1[ti],d2[ti]])))
   rows.append({'primitive':prim_i,'material':mname,'global_triangle':int(tri_offset+ti),'corner':int(corner),'vertex_index_in_primitive':int(vi),'position_gltf_xyz_m':pos[vi].tolist(),'position_blender_xyz_m':[float(pos[vi,0]),float(-pos[vi,2]),float(pos[vi,1])],'triangle_centroid_blender_xyz_m':[float(pp[ti,:,0].mean()),float(-pp[ti,:,2].mean()),float(pp[ti,:,1].mean())],'actual_glb_triangle_UVs':uu[ti].tolist(),'world_area_m2':float(wa[ti]),'UV_determinant':float(det[ti]),'UV_jacobian_condition_number':uvcond,'angle_weighted_projected_neighbor_T_dot_export_T':float(np.dot(weighted,normalize(t[vi,:3]))),'same_export_vertex_incident_triangles':adj})
  tri_offset+=len(ix)
r={'id':'ancient_east_water_buffalo','tier':tier,'glb_sha256':hashlib.sha256(raw).hexdigest(),'read_only':True,'triangles_tested':tri_offset,'diagnostic_mismatch_corners':len(rows),'unique_affected_vertices':len(set((r['primitive'],r['vertex_index_in_primitive']) for r in rows)),'rows':rows,'interpretation':'Per-face Jacobian derivatives are compared to an angle-weighted per-corner MikkTSpace frame, not to that face alone. A derivative sign is diagnostic: strong UV shear and adjacent directional spread can make one face derivative lie across an averaged tangent half-plane. Source/export per-corner TBN and W parity are the separate correctness gate.','diagnostic_only':True}


# Enrich each diagnostic with actual embedded-map samples and projected positions
# in the already saved review images. This does not create or modify any image.
image_cache = {}
for row in rows:
    prim = g['meshes'][0]['primitives'][row['primitive']]
    material = g['materials'][prim['material']]
    image_index = g['textures'][material['normalTexture']['index']]['source']
    if image_index not in image_cache:
        bv = g['bufferViews'][g['images'][image_index]['bufferView']]
        image_bytes = blob[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        image_cache[image_index] = np.asarray(Image.open(io.BytesIO(image_bytes)).convert('RGB'), float) / 255
    atlas = image_cache[image_index]
    uv_tri = np.asarray(row['actual_glb_triangle_UVs'])
    samples = np.concatenate([uv_tri, uv_tri.mean(axis=0, keepdims=True), (uv_tri + np.roll(uv_tri, 1, axis=0)) * .5])
    normals = []
    for u, v in samples:
        x, y = u * atlas.shape[1] - .5, v * atlas.shape[0] - .5
        x0, y0 = int(np.floor(x)), int(np.floor(y))
        fx, fy = x - x0, y - y0
        color = sum(atlas[(y0 + dy) % atlas.shape[0], (x0 + dx) % atlas.shape[1]] * (fy if dy else 1-fy) * (fx if dx else 1-fx) for dx in [0, 1] for dy in [0, 1])
        normals.append(normalize(2 * color - 1))
    row['actual_embedded_normal_map_samples'] = {
        'sample_count': 7,
        'sampling': 'Bilinear actual embedded normal PNG at 3 corners, 3 edge midpoints and centroid; raw GLB UV uses image top-left origin.',
        'max_tangent_XY_magnitude': float(np.linalg.norm(np.asarray(normals)[:, :2], axis=1).max()),
        'normal_vectors': np.asarray(normals).tolist()
    }
    projections = []
    views = ['head', 'overall', 'underside', 'back'] if tier == 'GAME' else ['head', 'overall']
    for view in views:
        receipt = R / f'qa/{tier}_glb_{view}_render.json'
        if not receipt.exists():
            continue
        q = json.loads(receipt.read_text())
        pic = R / f'previews/{tier}_glb_{view}.png'
        assert q['input_sha256'] == r['glb_sha256']
        assert q['render_sha256'] == hashlib.sha256(pic.read_bytes()).hexdigest()
        camera, target = np.asarray(q['camera_m'], float), np.asarray(q['target_m'], float)
        forward = normalize(target - camera)
        right = normalize(np.cross(forward, [0, 0, 1]))
        up = np.cross(right, forward)
        delta = np.asarray(row['position_blender_xyz_m']) - target
        width, height = q['resolution']
        scale = q['ortho_scale_m']
        px = width * .5 + np.dot(delta, right) * width / scale
        py = height * .5 - np.dot(delta, up) * width / scale
        projections.append({'image': pic.relative_to(R).as_posix(), 'image_sha256': q['render_sha256'], 'pixel_x': float(px), 'pixel_y': float(py), 'within_image': bool(0 <= px < width and 0 <= py < height), 'occlusion': 'Projection only; no visibility or ray-cast assertion.'})
    row['existing_render_projections'] = projections
(R / 'qa' / f'{tier}_tangent_derivative_diagnostics.json').write_text(json.dumps(r, indent=2) + '\n')
print(json.dumps({'tier': tier, 'diagnostic_mismatch_corners': len(rows), 'unique_affected_vertices': r['unique_affected_vertices'], 'maximum_sampled_tangent_normal_XY_magnitude': max((row['actual_embedded_normal_map_samples']['max_tangent_XY_magnitude'] for row in rows), default=0)}, indent=2))
