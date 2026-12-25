import bpy, json, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(r'G:\Kamabala\kambala-legends')
OUT = ROOT / 'evidence' / 'S03' / 'S03-T10'
ASSET = OUT / 'polyfork-water-buffalo-animation-prototype.glb'
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ASSET))
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=32
scene.render.resolution_x=960
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('REVIEW_world')
scene.world=world
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.11,0.13,0.15,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.45

mesh_objs=[o for o in scene.objects if o.type=='MESH']
arm=next((o for o in scene.objects if o.type=='ARMATURE'),None)
if arm is None or not mesh_objs: raise RuntimeError('Imported GLB is missing its mesh or armature')
skinned_meshes=[o for o in mesh_objs if any(mod.type=='ARMATURE' and mod.object==arm for mod in o.modifiers)]
if not skinned_meshes: raise RuntimeError('Imported GLB has no mesh bound to its armature')
primary_mesh=skinned_meshes[0]
verts=sum(len(o.data.vertices) for o in mesh_objs)
tris=sum(len(p.vertices)-2 for o in mesh_objs for p in o.data.polygons)
# Calculate world bounds across the imported mesh.
pts=[o.matrix_world @ v.co for o in skinned_meshes for v in o.data.vertices]
lo=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
hi=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
center=(lo+hi)*0.5
floor_z=lo.z
span=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z)

# Ground plane and studio lighting are review aids, not exported game assets.
bpy.ops.mesh.primitive_plane_add(size=max(10.0,span*5), location=(center.x,center.y,floor_z-0.015))
ground=bpy.context.object; ground.name='REVIEW_ONLY_ground'
gmat=bpy.data.materials.new('Review neutral ground'); gmat.diffuse_color=(0.12,0.15,0.13,1); ground.data.materials.append(gmat)

def area(name, loc, power, size, color):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.data.color=color
    l.rotation_euler=(center-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('REVIEW_key', center+Vector((4,-4,5)), 950, 4.5, (1.0,.82,.67))
area('REVIEW_fill', center+Vector((-4,-2,2)), 600, 5.0, (.62,.76,1.0))
area('REVIEW_rim', center+Vector((0,4,3)), 1100, 3.0, (1.0,.93,.78))

bpy.ops.object.camera_add(location=center+Vector((span*1.3,-span*2.0,span*.7)))
cam=bpy.context.object; cam.name='REVIEW_camera'; cam.data.type='ORTHO'; cam.data.ortho_scale=span*1.75
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
scene.render.image_settings.color_mode='RGBA'

report={'source':str(ASSET.relative_to(ROOT)),'sha256':'EED165D340F8E369F394726462C42659B0591AE40370BC0162FAEC962386C8CA','blender':bpy.app.version_string,'verts':verts,'triangles':tris,'armature':arm.name,'bones':len(arm.data.bones),'actions':[],'status':'INTERNAL_ANIMATION_REFERENCE_ONLY','production_art_accepted':False,'game_project_imported':False}

def evaluated_mesh_positions():
    depsgraph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for obj in mesh_objs:
        evaluated=obj.evaluated_get(depsgraph)
        evaluated_mesh=evaluated.to_mesh()
        points.extend(evaluated.matrix_world @ v.co for v in evaluated_mesh.vertices)
        evaluated.to_mesh_clear()
    return points

arm.animation_data_create(); arm.animation_data.action=None
scene.frame_set(0); bpy.context.view_layer.update()
rest_positions=evaluated_mesh_positions()
foot_names=['LeftFrontFoot','RightFrontFoot','LeftHindFoot','RightHindFoot']
groups={name:next((g for g in primary_mesh.vertex_groups if g.name==name),None) for name in foot_names}
foot_vertices={name:({v.index for v in primary_mesh.data.vertices if any(e.group==group.index and e.weight>0.25 for e in v.groups)} if group else set()) for name,group in groups.items()}
ground_z=floor_z
report['hoof_contact_probe']={'method':'approximate skinned hoof-group lower-envelope probe; not a physics/contact solver','ground_reference_z_m':ground_z,'height_tolerance_m':0.007,'max_vertical_step_per_frame_m':0.012,'vertex_weight_threshold':0.25}
for action_name in ['Idle','Walk','Run']:
    action=bpy.data.actions.get(action_name)
    if action is None: raise RuntimeError('Missing source action '+action_name)
    arm.animation_data_create(); arm.animation_data.action=action
    if len(action.slots): arm.animation_data.action_slot=action.slots[0]
    start,end=action.frame_range
    frame=int(round(start+(end-start)*0.28))
    scene.frame_set(frame)
    # Force depsgraph evaluation before render.
    bpy.context.view_layer.update()
    pose_deltas=[]
    for bone in arm.pose.bones:
        basis=bone.matrix_basis
        pose_deltas.append((bone.name,basis.translation.length,basis.to_quaternion().angle))
    max_translation=max((x[1] for x in pose_deltas),default=0.0)
    max_rotation=max((x[2] for x in pose_deltas),default=0.0)
    max_rotation_bone=max(pose_deltas,key=lambda x:x[2])[0] if pose_deltas else ''
    posed_positions=evaluated_mesh_positions()
    if len(posed_positions)!=len(rest_positions): raise RuntimeError('Evaluated skinned vertex count changed')
    max_mesh_delta=max((a-b).length for a,b in zip(posed_positions,rest_positions))
    if max_rotation < 0.02 or max_mesh_delta < 0.001: raise RuntimeError(f'{action_name} did not produce measurable pose/mesh movement')
    contact_track={name:[] for name in foot_names}
    first,last=int(math.floor(start)),int(math.ceil(end))
    for sample_frame in range(first,last+1):
        scene.frame_set(sample_frame); bpy.context.view_layer.update()
        depsgraph=bpy.context.evaluated_depsgraph_get()
        for name in foot_names:
            obj=primary_mesh; evaluated=obj.evaluated_get(depsgraph); evaluated_mesh=evaluated.to_mesh()
            ids=foot_vertices[name]
            min_z=min(((evaluated.matrix_world @ evaluated_mesh.vertices[i].co).z for i in ids if i<len(evaluated_mesh.vertices)),default=ground_z+999)
            evaluated.to_mesh_clear()
            contact_track[name].append((sample_frame,min_z))
    contact_summary={}
    for name,samples in contact_track.items():
        frames=[]
        for index,(sample_frame,height) in enumerate(samples):
            delta=abs(height-samples[index-1][1]) if index else 0.0
            if abs(height-ground_z)<=0.007 and delta<=0.012: frames.append(sample_frame)
        intervals=[]
        for sample_frame in frames:
            if not intervals or sample_frame>intervals[-1][1]+1: intervals.append([sample_frame,sample_frame])
            else: intervals[-1][1]=sample_frame
        contact_summary[name]={'intervals':intervals,'sample_count':len(samples),'contact_frame_count':len(frames),'contact_ratio':len(frames)/len(samples) if samples else 0.0}
    scene.render.filepath=str(OUT/f'polyfork-buffalo-{action_name.lower()}-review.png')
    bpy.ops.render.render(write_still=True)
    report['actions'].append({'name':action_name,'frame_range':[float(start),float(end)],'preview_frame':frame,'preview_file':Path(scene.render.filepath).name,'animated_bones':len(pose_deltas),'max_local_translation_m':max_translation,'max_local_rotation_rad':max_rotation,'max_rotation_bone':max_rotation_bone,'max_skinned_vertex_delta_from_rest_m':max_mesh_delta,'approximate_hoof_contact':contact_summary})

# Save an isolated review scene; never write into the user's active Blender file or Unity assets.
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'polyfork-buffalo-animation-review.blend'))
(OUT/'polyfork-animation-review-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('POLYFORK_ANIMATION_REVIEW_PASS',json.dumps(report,sort_keys=True))

