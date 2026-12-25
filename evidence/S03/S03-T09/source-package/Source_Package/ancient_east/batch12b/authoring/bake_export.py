import bpy,bmesh,sys,json,hashlib,math,runpy
from pathlib import Path
R=Path(__file__).resolve().parent.parent;args=sys.argv[sys.argv.index('--')+1:];tier=args[0];bake=tier=='GAME' and '--reuse-maps' not in args;key='ancient_east_water_buffalo';src=R/'authoring'/f'{key}_{tier}_PROCEDURAL.blend';bpy.ops.wm.open_mainfile(filepath=str(src));o=next(o for o in bpy.context.scene.objects if o.type=='MESH');bpy.context.view_layer.objects.active=o;o.select_set(True);m=o.data
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY');bm.to_mesh(m);bm.free();m.update()
sys.path.insert(0,str(R/'authoring'));from stabilize_uv import stabilize
uv_stabilized=stabilize(m);(R/'qa'/f'{tier}_float32_UV_stabilization.json').write_text(json.dumps({'tier':tier,'repaired_triangles':uv_stabilized,'geometry_changes':False,'pass':True},indent=2))
# Validate literal float32 UVs before any material baking. No discarded UV-degenerate faces.
uv=m.uv_layers.active;bad=[]
for f in m.polygons:
 a,b,c=[uv.data[i].uv for i in f.loop_indices];det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
 if abs(det)<2e-14:bad.append(f.index)
assert not bad, f'UV-degenerate triangles: {bad[:20]}'
materials=list(m.materials);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.bake.margin=12;s.render.bake.use_clear=True;s.render.bake.use_selected_to_active=False
paths={'BaseColor':R/'textures/buffalo_basecolor_2k.png','Normal':R/'textures/buffalo_normal_2k.png','Roughness':R/'textures/buffalo_roughness_2k.png','ORM':R/'textures/buffalo_orm_2k.png'}
if bake:
 bake_nodes={}
 for ma in materials:
  n=ma.node_tree.nodes.new('ShaderNodeTexImage');n.name='Active 2K bake target';ma.node_tree.nodes.active=n;bake_nodes[ma]=n
 def target(name,data):
  im=bpy.data.images.new(name,2048,2048,alpha=False,float_buffer=False,is_data=data);im.colorspace_settings.name='Non-Color' if data else 'sRGB'
  for ma,n in bake_nodes.items():n.image=im;ma.node_tree.nodes.active=n
  return im
 for name,field,data in [('BaseColor','Base Color',False),('Roughness','Roughness',True)]:
  im=target('Buffalo_'+name,data);restore=[]
  for ma in materials:
   ns=ma.node_tree.nodes;ls=ma.node_tree.links;out=next(n for n in ns if n.type=='OUTPUT_MATERIAL');old=out.inputs['Surface'].links[0].from_socket;bs=ns.get('Principled BSDF');em=ns.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1
   inp=bs.inputs[field]
   if inp.is_linked:ls.new(inp.links[0].from_socket,em.inputs['Color'])
   else:
    val=inp.default_value;em.inputs['Color'].default_value=tuple(val) if field=='Base Color' else (val,val,val,1)
   ls.new(em.outputs[0],out.inputs['Surface']);restore.append((ma,out,old,em))
  print('BAKE_START',name,flush=True);bpy.ops.object.bake(type='EMIT');im.filepath_raw=str(paths[name]);im.file_format='PNG';im.save();print('BAKE_SAVED',name,flush=True)
  for ma,out,old,em in restore:ma.node_tree.links.new(old,out.inputs['Surface']);ma.node_tree.nodes.remove(em)
 im=target('Buffalo_Normal',True);s.render.bake.normal_space='TANGENT';s.render.bake.normal_r='POS_X';s.render.bake.normal_g='POS_Y';s.render.bake.normal_b='POS_Z';print('BAKE_START Normal',flush=True);bpy.ops.object.bake(type='NORMAL');im.filepath_raw=str(paths['Normal']);im.file_format='PNG';im.save();print('BAKE_SAVED Normal',flush=True)
 # Pack the actual linear roughness result into the standard glTF G channel.
 rough=bpy.data.images.load(str(paths['Roughness']),check_existing=False);rough.colorspace_settings.name='Non-Color'
 import numpy as np
 vals=np.array(rough.pixels[:],dtype=np.float32).reshape(-1,4);px=np.ones_like(vals);px[:,1]=vals[:,0];px[:,2]=0
 orm=bpy.data.images.new('Buffalo_ORM',2048,2048,alpha=False,float_buffer=False,is_data=True);orm.colorspace_settings.name='Non-Color';orm.pixels.foreach_set(px.ravel());orm.filepath_raw=str(paths['ORM']);orm.file_format='PNG';orm.save()
 (R/'qa/bake_receipt.json').write_text(json.dumps({'resolution_px':[2048,2048],'maps':{k:p.name for k,p in paths.items()},'source':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'basecolor':'Emission-baked authored anatomical vertex field, no lighting baked into color','roughness':'Emission-baked regional hide/muzzle/tail/horn/hoof roughness plus restrained grain','normal':'Cycles tangent-space bake of actual procedural hide/keratin normal shader, +X +Y +Z','ORM_channels':{'R':'neutral 1, no baked occlusion claim','G':'actual linear roughness bake','B':'0, all biological surfaces nonmetallic'},'samples':4,'threads':2,'third_party_texture_reuse':False},indent=2))
# Renormalize the decoded tangent vectors after bake filtering, then quantize once to RGB8.
# This preserves direction and avoids treating filtered short vectors as malformed runtime normals.
if bake or '--normalize-existing-normal' in args:
 import numpy as np
 im=bpy.data.images.load(str(paths['Normal']),check_existing=False);im.colorspace_settings.name='Non-Color';px=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(px);px=px.reshape(-1,4);v=px[:,:3]*2-1;length=np.linalg.norm(v,axis=1);assert np.all(length>.1) and np.all(v[:,2]>0);v/=length[:,None];px[:,:3]=v*.5+.5;im.pixels.foreach_set(px.ravel());im.filepath_raw=str(paths['Normal']);im.file_format='PNG';im.save()
 receipt=json.loads((R/'qa/bake_receipt.json').read_text());receipt['normal_postprocess']='Normalize decoded tangent XYZ after bake filtering; preserve direction, quantize once to RGB8';receipt['pre_normalization_length_min_max']=[float(length.min()),float(length.max())];(R/'qa/bake_receipt.json').write_text(json.dumps(receipt,indent=2))
# Replace procedural nodes with native image PBR; shared atlas is used by three semantic materials.
images={}
for label in ['BaseColor','Normal','ORM']:
 im=bpy.data.images.load(str(paths[label]),check_existing=False);im.name='Buffalo_'+label+'_2K';im.colorspace_settings.name='sRGB' if label=='BaseColor' else 'Non-Color';im.pack();im.filepath='//textures/'+paths[label].name;images[label]=im
newm=[]
for idx,name in enumerate(['Buffalo slate hide','Buffalo keratin horns and split hooves','Buffalo inset wet eyes']):
 ma=bpy.data.materials.new(name);ma.use_nodes=True;n=ma.node_tree.nodes;l=ma.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Metallic'].default_value=0;bs.inputs['Specular IOR Level'].default_value=.5
 if idx==2:
  bs.inputs['IOR'].default_value=1.5;bs.inputs['Coat Weight'].default_value=.70;bs.inputs['Coat Roughness'].default_value=.065;bs.inputs['Coat IOR'].default_value=1.5 # glTF clearcoat's fixed dielectric IOR
 tex={}
 for label,im in images.items():q=n.new('ShaderNodeTexImage');q.image=im;q.name=label+' image';q.interpolation='Linear';tex[label]=q
 l.new(tex['BaseColor'].outputs['Color'],bs.inputs['Base Color']);sep=n.new('ShaderNodeSeparateColor');sep.mode='RGB';l.new(tex['ORM'].outputs['Color'],sep.inputs[0]);l.new(sep.outputs['Green'],bs.inputs['Roughness']);l.new(sep.outputs['Blue'],bs.inputs['Metallic']);normal=n.new('ShaderNodeNormalMap');normal.space='TANGENT';normal.inputs['Strength'].default_value=1;l.new(tex['Normal'].outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],bs.inputs['Normal']);newm.append(ma)
 if idx==2:l.new(normal.outputs['Normal'],bs.inputs['Coat Normal'])
for i,ma in enumerate(newm):m.materials[i]=ma
for name in [a.name for a in m.color_attributes]:m.color_attributes.remove(m.color_attributes[name])
for name in ['HornT','HornKind','HideRoughness','TailMask','bevel_weight_edge','SurfaceMuzzle','SurfaceNeck','SurfaceJoint','SurfaceRoughness','EyeLens']:
 a=m.attributes.get(name)
 if a:m.attributes.remove(a)
for ma in list(bpy.data.materials):
 if ma not in newm:bpy.data.materials.remove(ma)
for im in list(bpy.data.images):
 if im not in images.values():bpy.data.images.remove(im)
m.update();m.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(m);non=sum(not e.is_manifold for e in bm.edges);wind=sum(e.is_manifold and not e.is_contiguous for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free();assert non==0 and wind==0 and vol>0
vs=[v.co for v in m.vertices];bounds=[[min(v[a] for v in vs) for a in range(3)],[max(v[a] for v in vs) for a in range(3)]]
meta={'id':key,'tier':tier,'triangles':len(m.polygons),'vertices':len(m.vertices),'materials':3,'image_resolution':[2048,2048],'shared_images':3,'bounds_m':bounds,'dimensions_m':[bounds[1][a]-bounds[0][a] for a in range(3)],'nonmanifold_edges':non,'inconsistent_winding_edges':wind,'signed_volume_m3':vol,'sex':'adult female','rig':False,'animations':False,'collision':False,'distance_lods':False,'provenance':'Substantially reshaped CC0 cow scaffold by Lyndon Daniels; original buffalo anatomy changes, surface authoring and new actual split-hoof grooves. Not wholly original starting topology.','tier_detail':'Higher smooth curvature sampling, then curvature-aware reduction to budget' if tier=='HERO' else 'Full detail recommended static game mesh'}
(R/'qa'/f'{tier}_metadata.json').write_text(json.dumps(meta,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(R/f'{key}_{tier}.blend'),compress=True,relative_remap=False)
assert all(Path(bpy.path.abspath(im.filepath)).is_file() for im in images.values())
bpy.ops.export_scene.gltf(filepath=str(R/f'{key}_{tier}.glb'),export_format='GLB',use_selection=True,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_animations=False)
runpy.run_path(str(R/'authoring/repair_tangents.py'))['repair'](R/f'{key}_{tier}.glb',R/'qa'/f'{tier}_export_tangent_repair.json')
print('EXPORT_DONE',tier,len(m.polygons),flush=True)
