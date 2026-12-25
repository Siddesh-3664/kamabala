import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent.parent;args=sys.argv[sys.argv.index('--')+1:];tier,kind,view=args[:3];key='ancient_east_water_buffalo';src=R/f'{key}_{tier}.{ "blend" if kind=="source" else "glb" }';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(src)
assert json.loads((R/f'{key}_{tier}.audit.json').read_text())['pass'], 'Binary audit must pass before final rendering'
if kind=='source':bpy.ops.wm.open_mainfile(filepath=str(src))
else:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
models=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(models)==1 and not any(o.hide_render for o in models)
configs={'overall':((-5,6,3.2),(0,.05,1.05),3.9,900,720),'head':((-3,6,3.1),(0,1.15,1.45),1.65,900,720),'back':((4,-5,2.5),(0,-.5,1.02),3.30,800,800),'underside':((-3,-4,-2.4),(0,-.1,.73),3.45,800,800),'hoof':((.8,.9,-2.2),(.42,.50,.055),.65,720,720),'shoulder':((-4,.8,3.2),(-.25,.16,1.46),1.82,800,720)}
pos,targ,scale,w,h=configs[view];s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=96 if view=='head' else (64 if view=='overall' else 48);s.cycles.seed=11;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.world=bpy.data.worlds.new('Review world');s.world.color=(.22,.22,.22)
if pos[2]>0:
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005));floor=bpy.context.object;floor.name='Presentation floor only';ma=bpy.data.materials.new('Presentation neutral gray');ma.use_nodes=True;bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.24,.255,.25,1);bs.inputs['Roughness'].default_value=.85;floor.data.materials.append(ma)
for loc,power,size in [((-3,4,6),700,4),((4,1,3),350,3),((0,-4,4),550,3)]:
 loc=(loc[0],loc[1],loc[2]*(-1 if pos[2]<0 else 1));bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=power;ob.data.size=size;ob.rotation_euler=(Vector(targ)-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=pos);cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.rotation_euler=(Vector(targ)-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
output=R/'previews'/f'{tier}_{kind}_{view}.png';s.render.filepath=str(output);bpy.ops.render.render(write_still=True);assert sha(src)==before
r={'asset':key,'render_script_sha256':sha(Path(__file__)),'tier':tier,'input_kind':kind,'file':src.name,'input_sha256':before,'render_sha256':sha(output),'camera_m':pos,'target_m':targ,'ortho_scale_m':scale,'resolution':[w,h],'samples':s.cycles.samples,'seed':11,'color_transform':'AgX','mesh_objects_rendered':[o.name for o in models],'hidden_asset_components':[],'review_floor':pos[2]>0,'view':view,'fresh_glb_import':kind=='glb'};(R/'qa'/f'{tier}_{kind}_{view}_render.json').write_text(json.dumps(r,indent=2));print('RENDER_DONE',tier,kind,view,flush=True)
