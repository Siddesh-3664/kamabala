"""Create an internal rig/idle/walk proof on the free domestic buffalo GLB.

Usage: blender --background --python rig_domestic_buffalo_candidate.py -- input.glb output-dir
The source GLB is never overwritten. Automated nearest-bone weights are a proof,
not artist-approved production skinning.
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 2:
    raise SystemExit('expected input GLB and output directory')
source = Path(args[0]).resolve()
out_dir = Path(args[1]).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [o for o in scene.objects if o.type == 'MESH']
if len(meshes) != 1:
    raise RuntimeError(f'expected one source mesh, got {len(meshes)}')
mesh = meshes[0]

# GLB texture seams arrive as coincident but disconnected vertices. This breaks
# bone-heat skinning on the source mesh; weld only near-identical positions on
# this working copy. UVs live on face loops and are retained through BMesh.
bm = bmesh.new()
bm.from_mesh(mesh.data)
boundary_edges_before = sum(1 for edge in bm.edges if edge.is_boundary)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
bm.to_mesh(mesh.data)
mesh.data.update()
boundary_edges_after = sum(1 for edge in bm.edges if edge.is_boundary)
bm.free()

# Convert the imported GLB's axis convention to +X forward, Y lateral, Z up.
world_vertices = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
min_z = min(v.z for v in world_vertices)
cx = (min(v.x for v in world_vertices) + max(v.x for v in world_vertices)) * 0.5
cy = (min(v.y for v in world_vertices) + max(v.y for v in world_vertices)) * 0.5
for vert, p in zip(mesh.data.vertices, world_vertices):
    vert.co = Vector((-(p.y - cy), p.x - cx, p.z - min_z))
mesh.matrix_world.identity()
mesh.name = 'Domestic water buffalo | textured candidate'
mesh.data.name = 'Domestic water buffalo | source topology'
mesh['species_target'] = 'Bubalus bubalis (publisher-listed domestic water buffalo)'
mesh['prototype_status'] = 'INTERNAL RIGGING PROOF; AUTOMATIC WEIGHTS; NOT PRODUCTION APPROVED'
mesh['source_sha256'] = 'CD06C160EFA35A124B742BFCF824F031D8C9E99F826489ED31C9EE1F3F15E231'

# Local coordinate convention: X forward, Y left/right, Z up; animal length ~1.91 m.
specs = {
    'root': ((0, 0, 0.10), (0, 0, 0.62), None),
    'pelvis': ((-0.57, 0, 0.91), (-0.12, 0, 1.04), 'root'),
    'spine': ((-0.12, 0, 1.04), (0.44, 0, 1.11), 'pelvis'),
    'neck': ((0.44, 0, 1.11), (0.72, 0, 1.29), 'spine'),
    'head': ((0.72, 0, 1.29), (0.99, 0, 1.30), 'neck'),
    'tail_base': ((-0.56, 0, 0.99), (-0.72, 0, 0.76), 'pelvis'),
    'tail_mid': ((-0.72, 0, 0.76), (-0.82, 0, 0.53), 'tail_base'),
    'tail_tip': ((-0.82, 0, 0.53), (-0.91, 0, 0.31), 'tail_mid'),
}
for side, label in [(-1, 'L'), (1, 'R')]:
    specs[f'ear_{label}'] = ((0.80, side * 0.31, 1.35), (0.92, side * 0.50, 1.36), 'head')
    # Land the leg chains on the candidate's observed hoof centres: front x≈0.25,
    # hind x≈-0.74 after the +X-forward axis conversion.
    for limb, x, hip_z in [('front', 0.34, 0.91), ('hind', -0.38, 0.88)]:
        y = side * 0.28
        knee = (x + (-0.06 if limb == 'front' else -0.12), y, 0.49)
        ankle = (x + (-0.08 if limb == 'front' else -0.34), y, 0.14)
        hoof = (ankle[0] + (0.08 if limb == 'front' else 0.08), y, 0.07)
        upper = f'{limb}_{label}_upper'
        lower = f'{limb}_{label}_lower'
        foot = f'{limb}_{label}_hoof'
        specs[upper] = ((x, y, hip_z), knee, 'spine' if limb == 'front' else 'pelvis')
        specs[lower] = (knee, ankle, upper)
        specs[foot] = (ankle, hoof, lower)

arm_data = bpy.data.armatures.new('Bubalus quadruped candidate rig')
arm = bpy.data.objects.new('Bubalus_Rig_CANDIDATE_PROTO', arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name, (head, tail, parent) in specs.items():
    bone = arm_data.edit_bones.new(name)
    bone.head, bone.tail = head, tail
    if parent:
        bone.parent = arm_data.edit_bones[parent]
    if name == 'root' or name.startswith('ear_'):
        bone.use_deform = False
    bone.envelope_weight = 1.0
    if name in {'pelvis', 'spine'}:
        bone.envelope_distance = 0.34
    elif name in {'neck', 'head'}:
        bone.envelope_distance = 0.23
    elif name.endswith('_upper'):
        bone.envelope_distance = 0.16
    elif name.endswith('_lower'):
        bone.envelope_distance = 0.17
    elif name.endswith('_hoof'):
        bone.envelope_distance = 0.12
    else:
        bone.envelope_distance = 0.10
    if name.endswith('_upper') or name.endswith('_lower'):
        bone.align_roll(Vector((0, 1, 0)))
bpy.ops.object.mode_set(mode='OBJECT')
arm['prototype_status'] = 'INTERNAL ANIMATION PROOF; AUTOMATIC WEIGHTS; NOT PRODUCTION APPROVED'
arm['species_target'] = 'Bubalus bubalis'

# Try Blender's bone-heat solver with the corrected leg landmarks. If it still
# leaves most vertices unweighted, rebuild with envelopes as a documented fallback.
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
weight_result = bpy.ops.object.parent_set(type='ARMATURE_AUTO')
heat_unweighted = sum(1 for v in mesh.data.vertices if not v.groups)
weight_method = 'Blender bone heat'
if 'FINISHED' not in weight_result or mesh.parent != arm or heat_unweighted > len(mesh.data.vertices) * 0.25:
    if mesh.parent == arm:
        mesh.parent = None
    for existing in list(mesh.modifiers):
        if existing.type == 'ARMATURE':
            mesh.modifiers.remove(existing)
    for group in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(group)
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    weight_result = bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')
    weight_method = 'Blender bone envelopes'
if 'FINISHED' not in weight_result or mesh.parent != arm:
    raise RuntimeError(f'Blender automatic weights failed: {weight_result}')
modifier = next((m for m in mesh.modifiers if m.type == 'ARMATURE'), None)
if modifier is None:
    raise RuntimeError('automatic weights created no armature modifier')
modifier.name = 'Candidate automatic bone-heat skinning proof'
modifier.use_deform_preserve_volume = True
unweighted = sum(1 for v in mesh.data.vertices if not v.groups)
fallback_spine_vertices = 0
if unweighted:
    spine_group = mesh.vertex_groups.get('spine')
    for vert in mesh.data.vertices:
        if not vert.groups:
            spine_group.add([vert.index], 1.0, 'REPLACE')
            fallback_spine_vertices += 1
    unweighted = sum(1 for v in mesh.data.vertices if not v.groups)

def make_action(name, keyframes, pose_fn):
    arm.animation_data_create()
    arm.animation_data.action = None
    scene.frame_start, scene.frame_end = keyframes[0], keyframes[-1]
    for bone in arm.pose.bones:
        bone.rotation_mode = 'XYZ'
    for frame in keyframes:
        scene.frame_set(frame)
        for bone in arm.pose.bones:
            bone.rotation_euler = (0, 0, 0)
        pose_fn(frame)
        for bone in arm.pose.bones:
            bone.keyframe_insert(data_path='rotation_euler', frame=frame, group=bone.name)
    scene.frame_set(keyframes[0])
    action = arm.animation_data.action
    action.name = name
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, keyframes[0], action)
    strip.action_frame_start = keyframes[0]
    strip.action_frame_end = keyframes[-1]
    strip.blend_type = 'REPLACE'
    arm.animation_data.action = None
    return action

def idle_pose(frame):
    phase = (frame - 1) / 24.0 * 2.0 * math.pi
    arm.pose.bones['spine'].rotation_euler.x = 0.012 * math.sin(phase)
    arm.pose.bones['neck'].rotation_euler.y = 0.01 * math.sin(phase + 0.4)
    arm.pose.bones['head'].rotation_euler.y = 0.015 * math.sin(phase + 1.0)
    arm.pose.bones['tail_mid'].rotation_euler.x = 0.035 * math.sin(phase * 0.7)
    arm.pose.bones['ear_L'].rotation_euler.z = 0.035 * math.sin(phase * 1.4)
    arm.pose.bones['ear_R'].rotation_euler.z = -0.03 * math.sin(phase * 1.25 + 0.7)

def walk_pose(frame):
    phase = (frame - 1) / 24.0 * 2.0 * math.pi
    for label, side_phase in [('L', 0.0), ('R', math.pi)]:
        for limb, diagonal in [('front', 0.0), ('hind', math.pi)]:
            gait = phase + side_phase + diagonal
            upper = arm.pose.bones[f'{limb}_{label}_upper']
            lower = arm.pose.bones[f'{limb}_{label}_lower']
            hoof = arm.pose.bones[f'{limb}_{label}_hoof']
            upper.rotation_euler.z = 0.16 * math.sin(gait)
            lower.rotation_euler.z = max(0.0, 0.20 * math.sin(gait + 0.35))
            hoof.rotation_euler.z = -0.06 * math.sin(gait + 0.5)
    arm.pose.bones['spine'].rotation_euler.x = 0.02 * math.sin(phase * 2.0)
    arm.pose.bones['neck'].rotation_euler.y = 0.025 * math.sin(phase + 0.5)
    arm.pose.bones['head'].rotation_euler.y = 0.035 * math.sin(phase + 1.0)
    arm.pose.bones['tail_mid'].rotation_euler.x = 0.08 * math.sin(phase * 0.7)
    arm.pose.bones['tail_tip'].rotation_euler.x = 0.10 * math.sin(phase * 0.7 + 0.4)
    arm.pose.bones['ear_L'].rotation_euler.z = 0.04 * math.sin(phase * 1.4)
    arm.pose.bones['ear_R'].rotation_euler.z = -0.035 * math.sin(phase * 1.2 + 0.5)

idle = make_action('Idle_Breathing_CANDIDATE_PROTO', [1, 7, 13, 19, 25], idle_pose)
walk = make_action('Walk_Cycle_CANDIDATE_PROTO', [1, 7, 13, 19, 25], walk_pose)
scene.frame_end = 25

# Simple neutral studio for reproducible deformation review.
ground_mat = bpy.data.materials.new('Neutral review ground')
ground_mat.diffuse_color = (0.17, 0.18, 0.18, 1)
ground_mat.use_nodes = True
ground_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.17, 0.18, 0.18, 1)
ground_mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.015))
bpy.context.object.name = 'Review ground (not part of animal)'
bpy.context.object.data.materials.append(ground_mat)
world = bpy.data.worlds.new('Candidate rig studio')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.16, 0.17, 0.18, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
scene.world = world

def area(name, location, energy, size):
    bpy.ops.object.light_add(type='AREA', location=location)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy = energy
    lamp.data.shape = 'DISK'
    lamp.data.size = size
    lamp.rotation_euler = (Vector((0, 0, 0.8)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
area('Key', (2.5, -3.0, 4.0), 1150, 3.0)
area('Fill', (-2.5, -1.0, 2.5), 650, 2.8)
area('Rim', (0, 3.0, 3.0), 1000, 2.5)
bpy.ops.object.camera_add(location=(2.8, -3.6, 2.0))
camera = bpy.context.object
camera.name = 'Review camera'
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 3.5
camera.rotation_euler = (Vector((0, 0, 0.84)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = camera
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.resolution_percentage = 75
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.color_depth = '8'

scene.frame_set(1)
arm.animation_data.nla_tracks[0].mute = False
arm.animation_data.nla_tracks[1].mute = True
scene.render.filepath = str(out_dir / 'idle_frame_01.png')
bpy.ops.render.render(write_still=True)
# Switch NLA to the walk strip and render a diagonal-support moment.
arm.animation_data.nla_tracks[0].mute = True
arm.animation_data.nla_tracks[1].mute = False
scene.frame_set(7)
scene.render.filepath = str(out_dir / 'walk_frame_07.png')
bpy.ops.render.render(write_still=True)
for track in arm.animation_data.nla_tracks:
    track.mute = False
scene.frame_set(1)

blend_path = out_dir / 'domestic_water_buffalo_rig_proof.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
video_path = out_dir / 'walk_cycle_preview0001-0025.mp4'
scene.render.resolution_percentage = 50
scene.render.fps = 24
scene.render.image_settings.media_type = 'VIDEO'
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = str(out_dir / 'walk_cycle_preview')
arm.animation_data.nla_tracks[0].mute = True
arm.animation_data.nla_tracks[1].mute = False
bpy.ops.render.render(animation=True)
report = [
    f'source={source}',
    f'armature={arm.name}',
    f'bones={len(arm_data.bones)}',
    f'vertices={len(mesh.data.vertices)}',
    f'triangles={sum(len(p.vertices) - 2 for p in mesh.data.polygons)}',
    f'boundary_edges_before_weld={boundary_edges_before}',
    f'boundary_edges_after_weld={boundary_edges_after}',
    f'unweighted_vertices={unweighted}',
    f'spine_fallback_vertices={fallback_spine_vertices}',
    f'weight_method={weight_method}',
    f'actions={idle.name};{walk.name}',
    'clips=idle breathing 1-25; walk cycle 1-25',
    f'weighting={weight_method}; spine_fallback_vertices={fallback_spine_vertices}; artist cleanup required',
    'ik=not implemented',
    'hoof_contact=not implemented; visual foot contact review required',
    'status=INTERNAL ANIMATION PROOF ONLY; NOT PRODUCTION APPROVED',
    f'blend={blend_path}',
    f'idle_render={out_dir / "idle_frame_01.png"}',
    f'walk_render={out_dir / "walk_frame_07.png"}',
    f'walk_cycle_preview={video_path}',
]
(out_dir / 'rig-validation.txt').write_text('\n'.join(report) + '\n', encoding='utf-8')
print('\n'.join(report))
