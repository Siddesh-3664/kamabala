"""Check saved source and freshly imported GLB shader wiring and real image data."""
import bpy,sys,json,hashlib
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent;key,tier,kind=sys.argv[sys.argv.index('--')+1:];asset=R/f'{key}_{tier}.{ "blend" if kind=="source" else "glb"}'
bpy.ops.wm.read_factory_settings(use_empty=True)
if kind=='source':bpy.ops.wm.open_mainfile(filepath=str(asset))
else:bpy.ops.import_scene.gltf(filepath=str(asset))
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.reload()
expected={n:hashlib.sha256((R/'textures'/f'buffalo_{n}_2k.png').read_bytes()).hexdigest() for n in ['basecolor','normal','orm']}
def incoming(socket):
 return socket.links[0] if len(socket.links)==1 else None
def image_check(node,name):
 if not node or node.type!='TEX_IMAGE' or not node.image:return {'pass':False,'error':'Expected direct image texture'}
 im=node.image;path=Path(bpy.path.abspath(im.filepath)) if im.filepath else None;payload=bytes(im.packed_file.data) if im.packed_file else path.read_bytes();sha=hashlib.sha256(payload).hexdigest();space=im.colorspace_settings.name;want='sRGB' if name=='basecolor' else 'Non-Color';r={'image':im.name,'color_space':space,'required_color_space':want,'encoded_payload_sha256':sha,'exact_authored_payload_match':sha==expected[name],'dimensions_px':list(im.size),'packed':bool(im.packed_file),'interpolation':node.interpolation,'extension':node.extension,'default_UV_mapping':not node.inputs['Vector'].is_linked}
 if name=='normal':
  data=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(data);v=data.reshape(-1,4)[:,:3]*2-1;length=np.linalg.norm(v,axis=-1);r['loaded_noncolor_decoded_vector_lengths_min_max']=[float(length.min()),float(length.max())];r['all_positive_Z']=bool(np.all(v[:,2]>0));r['maximum_quantized_unit_length_error']=float(np.max(np.abs(length-1)))
 r['pass']=space==want and r['exact_authored_payload_match'] and r['default_UV_mapping'] and (name!='normal' or r['all_positive_Z'] and r['maximum_quantized_unit_length_error']<.007)
 return r
rows=[]
for m in bpy.data.materials:
 if not m.use_nodes:continue
 ps=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
 if not ps:continue
 p=ps[0];bc=incoming(p.inputs['Base Color']);nl=incoming(p.inputs['Normal']);nm=nl.from_node if nl else None;nc=incoming(nm.inputs['Color']) if nm and nm.type=='NORMAL_MAP' else None;rough=incoming(p.inputs['Roughness']);metal=incoming(p.inputs['Metallic']);sep=rough.from_node if rough else None;om=incoming(sep.inputs[0]) if sep and sep.type in ['SEPARATE_COLOR','SEPRGB'] else None
 channels_ok=bool(rough and metal and rough.from_node==metal.from_node and rough.from_socket.name in ['Green','G'] and metal.from_socket.name in ['Blue','B'])
 r={'material':m.name,'basecolor':image_check(bc.from_node if bc else None,'basecolor'),'normal':image_check(nc.from_node if nc else None,'normal'),'orm':image_check(om.from_node if om else None,'orm'),'normal_space':nm.space if nm and nm.type=='NORMAL_MAP' else None,'normal_strength':float(nm.inputs['Strength'].default_value) if nm and nm.type=='NORMAL_MAP' else None,'roughness_from_green_metallic_from_blue':channels_ok}
 eye='eyes' in m.name
 r['eye_clearcoat']={'weight':float(p.inputs['Coat Weight'].default_value),'roughness':float(p.inputs['Coat Roughness'].default_value),'IOR':float(p.inputs['Coat IOR'].default_value),'base_IOR':float(p.inputs['IOR'].default_value),'specular_IOR_level':float(p.inputs['Specular IOR Level'].default_value),'corneal_normal_linked':bool(p.inputs['Coat Normal'].is_linked)} if eye else None
 coatok=not eye or (abs(r['eye_clearcoat']['weight']-.7)<1e-5 and abs(r['eye_clearcoat']['roughness']-.065)<1e-5 and abs(r['eye_clearcoat']['IOR']-1.5)<1e-5 and abs(r['eye_clearcoat']['base_IOR']-1.5)<1e-5 and abs(r['eye_clearcoat']['specular_IOR_level']-.5)<1e-5 and r['eye_clearcoat']['corneal_normal_linked'])
 r['pass']=coatok and all(r[n]['pass'] for n in ['basecolor','normal','orm']) and r['normal_space']=='TANGENT' and abs(r['normal_strength']-1)<1e-6 and channels_ok;rows.append(r)
report={'tier':tier,'kind':kind,'asset':asset.name,'asset_sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'map_sha256':expected,'materials':rows,'scope':'Actual saved-source or fresh-import material graph. Direct image links, sRGB/Non-Color spaces, normal tangent convention and strength, ORM channels, exact packed/file payloads and decoded unit-vector quantization are checked. The normal map was baked directly by Blender Cycles in tangent space with +X/+Y/+Z settings; no hand-coded channel conversion.','pass':len(rows)==3 and all(r['pass'] for r in rows)}
(R/'qa'/f'{tier}_{kind}_pbr_wiring.json').write_text(json.dumps(report,indent=2)+'\n');print('PBR_WIRING',tier,kind,report['pass']);assert report['pass']
