"""Create a Blender rigging test for a licensed static Indian male model."""
import bpy, json, math, os, sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=3: raise SystemExit('usage: blender --background --python bind_static_jockey_candidate.py -- source.glb output_dir report.json')
source,outdir,report_path=map(os.path.abspath,args);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=source)
body=next((o for o in bpy.context.scene.objects if o.type=='MESH'),None)
if body is None: raise RuntimeError('Static human mesh not found')
# Normalize to 1.70 m while preserving proportions.
bpy.context.view_layer.update();scale=1.70/body.dimensions.z;body.scale*=scale
bpy.context.view_layer.objects.active=body;body.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bpy.context.view_layer.update()
minz=min((body.matrix_world@v.co).z for v in body.data.vertices);body.location.z-=minz
bpy.context.view_layer.update()
# The model faces toward -Y in Blender's Z-up scene. Joint locations approximate
# its visible neutral standing pose; automatic skinning must still be reviewed.
armdata=bpy.data.armatures.new('Kambala_Jockey_Rig');arm=bpy.data.objects.new('Kambala_Jockey_Rig',armdata);bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);body.select_set(False);bpy.ops.object.mode_set(mode='EDIT')
spec={
 'Root':((0,0,0),(0,0,.91),None),
 'Hips':((0,0,.91),(0,0,1.00),'Root'),
 'Spine':((0,0,1.00),(0,0,1.25),'Hips'),
 'Chest':((0,0,1.25),(0,0,1.40),'Spine'),
 'Neck':((0,0,1.40),(0,0,1.51),'Chest'),
 'Head':((0,0,1.51),(0,0,1.69),'Neck'),
}
for side,sign in [('L',1),('R',-1)]:
 spec[f'UpperArm_{side}']=((sign*.18,0,1.37),(sign*.30,-.015,1.10),'Chest')
 spec[f'LowerArm_{side}']=((sign*.30,-.015,1.10),(sign*.10,-.18,.98),f'UpperArm_{side}')
 spec[f'Hand_{side}']=((sign*.10,-.18,.98),(0,-.28,.96),f'LowerArm_{side}')
 spec[f'UpperLeg_{side}']=((sign*.12,0,.94),(sign*.13,-.015,.52),'Hips')
 spec[f'LowerLeg_{side}']=((sign*.13,-.015,.52),(sign*.13,-.015,.13),f'UpperLeg_{side}')
 spec[f'Foot_{side}']=((sign*.13,-.015,.13),(sign*.13,-.21,.075),f'LowerLeg_{side}')
bones={}
for name,(head,tail,parent) in spec.items():
 b=armdata.edit_bones.new(name);b.head=head;b.tail=tail
 if name=='Root':b.use_deform=False
 bones[name]=b
for name,(head,tail,parent) in spec.items():
 if parent:bones[name].parent=bones[parent]
bpy.ops.object.mode_set(mode='OBJECT');arm.show_in_front=True
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=arm
try:bpy.ops.object.parent_set(type='ARMATURE_AUTO')
except Exception as exc:raise RuntimeError('Blender automatic bone-heat weights failed: '+str(exc))
modifier=next((m for m in body.modifiers if m.type=='ARMATURE'),None)
if modifier is None:raise RuntimeError('Automatic weights did not add an armature modifier')
# Heat weighting can report success while leaving all vertices unassigned on
# this closed, clothed scan. Replace empty groups with deterministic local
# nearest-segment weights, blended across the three closest deform bones.
body.vertex_groups.clear()
groups={name:body.vertex_groups.new(name=name) for name in spec if name!='Root'}
segments={name:(Vector(head),Vector(tail)) for name,(head,tail,parent) in spec.items() if name!='Root'}
def segment_distance(point, segment):
 a,b=segment;ab=b-a
 t=max(0.0,min(1.0,(point-a).dot(ab)/max(ab.length_squared,1e-10)))
 return (point-(a+t*ab)).length
for index,vertex in enumerate(body.data.vertices):
 point=arm.matrix_world.inverted()@body.matrix_world@vertex.co
 nearest=sorted(((segment_distance(point,segment),name) for name,segment in segments.items()))[:3]
 d0=nearest[0][0]
 raw=[math.exp(-((distance-d0)/.075)**2) for distance,name in nearest]
 total=sum(raw)
 for (distance,name),weight in zip(nearest,raw):groups[name].add([index],weight/total,'REPLACE')
if len(body.vertex_groups)<len(spec)-1:raise RuntimeError('Custom nearest-bone weighting created too few groups')

scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.render.resolution_x=960;scene.render.resolution_y=960
scene.world=bpy.data.worlds.new('Jockey rig test world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25
mat=bpy.data.materials.new('Review_Ground');mat.diffuse_color=(.08,.075,.07,1);mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.08,.075,.07,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.92
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));bpy.context.object.data.materials.append(mat)
def light(name,loc,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat('-Z','Y').to_euler()
light('Key',(3,-4,5),500,3);light('Fill',(-4,-2,2.4),260,3);light('Rim',(0,3,3.5),380,2.5)
cd=bpy.data.cameras.new('Jockey camera');cam=bpy.data.objects.new('Jockey camera',cd);scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=2.15
def render(name,loc,target):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(outdir,name);bpy.ops.render.render(write_still=True)
# A subtle reusable skeletal stance loop for technical evaluation. It is not
# approved racing choreography: the model retains clasped hands and casual wear.
for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
arm.animation_data_create();action=bpy.data.actions.new('Jockey_Brace_Test');arm.animation_data.action=action
scene.frame_start=1;scene.frame_end=46
def key_pose(frame, brace, sway=0.0):
 scene.frame_set(frame)
 for pb in arm.pose.bones:pb.rotation_euler=(0,0,0)
 arm.pose.bones['Root'].location=(0,0,.012*brace)
 arm.pose.bones['Spine'].rotation_euler.x=.08*brace+sway
 arm.pose.bones['Chest'].rotation_euler.x=.12*brace+sway*.5
 arm.pose.bones['Head'].rotation_euler.x=-.05*brace-sway*.35
 for side in ('L','R'):
  sign=1 if side=='L' else -1
  arm.pose.bones[f'UpperLeg_{side}'].rotation_euler.x=-.10*brace
  arm.pose.bones[f'LowerLeg_{side}'].rotation_euler.x=.18*brace
  arm.pose.bones[f'UpperArm_{side}'].rotation_euler.x=.03*brace
  arm.pose.bones[f'UpperArm_{side}'].rotation_euler.z=.025*sign*brace
  arm.pose.bones[f'LowerArm_{side}'].rotation_euler.x=-.04*brace
 for pb in arm.pose.bones:
  pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=pb.name)
 arm.pose.bones['Root'].keyframe_insert(data_path='location',frame=frame,group='Root')
key_pose(1,0);key_pose(16,1);key_pose(31,.18,-.025);key_pose(46,0)
scene.frame_set(1);render('indian-jockey-rig-neutral.png',(2.8,-4.2,2.1),(0,0,.85))
# Capture the evaluated bind-pose vertices for a deformation measurement.
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();evaluated=body.evaluated_get(deps);evalmesh=evaluated.to_mesh()
bind_vertices=[v.co.copy() for v in evalmesh.vertices];evaluated.to_mesh_clear()
scene.frame_set(16);render('indian-jockey-rig-brace-trial.png',(2.8,-4.2,2.1),(0,0,.85))
deps=bpy.context.evaluated_depsgraph_get();evaluated=body.evaluated_get(deps);evalmesh=evaluated.to_mesh()
coords=[body.matrix_world@v.co for v in evalmesh.vertices]
max_delta=max((a-b.co).length for a,b in zip(bind_vertices,evalmesh.vertices)) if len(bind_vertices)==len(evalmesh.vertices) else -1
height=max(v.z for v in coords)-min(v.z for v in coords);evaluated.to_mesh_clear()
if not (.9<height<2.4):raise RuntimeError(f'Rigged mesh bounds invalid after pose: height={height}')
group_usage={g.name:0 for g in body.vertex_groups};unweighted=0
for vertex in body.data.vertices:
 if not vertex.groups:unweighted+=1
 for assignment in vertex.groups:
  if assignment.weight>.001:group_usage[body.vertex_groups[assignment.group].name]+=1
report={'source':source,'license':'CC0 1.0 per Mint asset page; commercial use permitted, no attribution required',
 'mesh':{'vertices':len(body.data.vertices),'triangles':sum(len(p.vertices)-2 for p in body.data.polygons),'height_m':round(body.dimensions.z,4),'vertex_groups':len(body.vertex_groups),'bones':len(armdata.bones),'armature_modifier':modifier.name},
 'weighting':'Bone heat produced no assignments; replaced with deterministic nearest-segment weights blended over three closest bones; visual review still required',
 'animation':{'action':action.name,'frames':[1,46],'loop':'same stance at first and last key; set Unity clip to loop after import'},
 'pose_bounds_height_m':round(height,4),'max_pose_vertex_delta_m':round(max_delta,5),'group_vertex_counts':group_usage,'unweighted_vertices':unweighted,'renders':['indian-jockey-rig-neutral.png','indian-jockey-rig-brace-trial.png'],
 'warnings':['Imported source has casual shirt/trousers/sandals and clasped hands; not Kambala clothing or racing stance.','Custom joint positions and bone-heat weights require skinning review.','No gameplay integration performed.']}
with open(report_path,'w',encoding='utf-8') as f:json.dump(report,f,indent=2)
blend=os.path.join(outdir,'indian_jockey_rig_test.blend');fbx=os.path.join(outdir,'indian_jockey_rig_test.fbx')
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,apply_unit_scale=True,add_leaf_bones=False,bake_anim=True,
                         bake_anim_use_all_actions=True,bake_anim_use_nla_strips=True,bake_anim_step=1.0,
                         bake_anim_simplify_factor=0.0,axis_forward='-Z',axis_up='Y',path_mode='COPY',embed_textures=True)
print('INDIAN_JOCKEY_RIG_TEST='+json.dumps(report,separators=(',',':')))
