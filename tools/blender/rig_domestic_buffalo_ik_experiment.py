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

# Bone heat is continuous, but the source mesh has broad shoulder/torso surfaces
# that it assigned to leg bones. Clip each leg influence to its measured limb
# segment and return removed weight to the adjacent body bone.
def smooth01(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)

def point_segment_distance(point, start, end):
    segment = end - start
    t = max(0.0, min(1.0, (point - start).dot(segment) / max(segment.length_squared, 1e-8)))
    return (point - (start + t * segment)).length

saved_weights = []
original_group_names = [group.name for group in mesh.vertex_groups]
for vertex in mesh.data.vertices:
    saved_weights.append({original_group_names[item.group]: item.weight for item in vertex.groups})
for group in list(mesh.vertex_groups):
    mesh.vertex_groups.remove(group)
groups = {name: mesh.vertex_groups.new(name=name) for name in original_group_names}
weight_masked_vertices = 0
for vertex, original in zip(mesh.data.vertices, saved_weights):
    point = vertex.co
    weights = dict(original)
    redistributed = 0.0
    for name, weight in list(original.items()):
        if name.startswith(('front_', 'hind_')):
            _, label, part = name.split('_')
            start, end, _parent = specs[name]
            distance = point_segment_distance(point, Vector(start), Vector(end))
            if part == 'upper':
                radius, fade = 0.24, 0.12
            elif part == 'lower':
                radius, fade = 0.16, 0.09
            else:
                radius, fade = 0.14, 0.06
            mask = 1.0 - smooth01((distance - radius) / fade)
            kept = weight * mask
            redistributed += weight - kept
            weights[name] = kept
    if redistributed > 1e-5:
        weight_masked_vertices += 1
        # Front limb roots blend into the ribcage; hind limbs blend into pelvis.
        body_name = 'spine' if point.x >= 0 else 'pelvis'
        weights[body_name] = weights.get(body_name, 0.0) + redistributed
    total = sum(weights.values())
    if total <= 0:
        groups['spine'].add([vertex.index], 1.0, 'REPLACE')
    else:
        for name, weight in weights.items():
            if weight > 1e-5:
                groups[name].add([vertex.index], weight / total, 'REPLACE')

# World-space ankle targets and local pole controls for a two-bone IK chain.
foot_targets = {}
foot_rest = {}
for label, side in [('L', -1), ('R', 1)]:
    for limb in ('front', 'hind'):
        lower = f'{limb}_{label}_lower'
        ankle = Vector(specs[lower][1])
        bpy.ops.object.empty_add(type='SPHERE', location=ankle)
        target = bpy.context.object
        target.name = f'IK_Foot_{limb}_{label}'
        target.empty_display_size = 0.035
        target.hide_render = True
        foot_targets[(limb, label)] = target
        foot_rest[(limb, label)] = ankle.copy()

        knee = Vector(specs[lower][0])
        pole = bpy.data.objects.new(f'IK_Pole_{limb}_{label}', None)
        scene.collection.objects.link(pole)
        pole.empty_display_type = 'SPHERE'
        pole.empty_display_size = 0.045
        pole.hide_render = True
        pole.parent = arm
        # Keep the neutral pole close to the source knee so IK preserves the
        # measured standing pose instead of folding the leg at rest.
        bend_sign = -1.0 if limb == 'front' else 1.0
        pole.location = Vector((knee.x + bend_sign * 0.05, knee.y, knee.z))

        ik = arm.pose.bones[lower].constraints.new('IK')
        ik.name = f'Hoof target IK | {limb} {label}'
        ik.target = target
        ik.pole_target = pole
        ik.chain_count = 2
        ik.iterations = 64
        ik.use_stretch = False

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
        arm.keyframe_insert(data_path='location', frame=frame, group='Root motion')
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
    arm.location = (0, 0, 0)
    for key, target in foot_targets.items():
        target.location = foot_rest[key]
        target.keyframe_insert(data_path='location', frame=frame, group='Idle foot targets')
    arm.pose.bones['spine'].rotation_euler.x = 0.012 * math.sin(phase)
    arm.pose.bones['neck'].rotation_euler.y = 0.01 * math.sin(phase + 0.4)
    arm.pose.bones['head'].rotation_euler.y = 0.015 * math.sin(phase + 1.0)
    arm.pose.bones['tail_mid'].rotation_euler.x = 0.035 * math.sin(phase * 0.7)
    arm.pose.bones['ear_L'].rotation_euler.z = 0.035 * math.sin(phase * 1.4)
    arm.pose.bones['ear_R'].rotation_euler.z = -0.03 * math.sin(phase * 1.25 + 0.7)

def walk_pose(frame):
    base_phase = (frame - 1) / 24.0
    phase = base_phase * 2.0 * math.pi
    stride, stance, lift = 0.48, 0.62, 0.11
    arm.location = (stride * base_phase, 0, 0)
    for label, side_phase in [('L', 0.0), ('R', 0.5)]:
        for limb in ('front', 'hind'):
            offset = side_phase if limb == 'front' else 0.5 - side_phase
            cycle = base_phase + offset
            cycle_index = math.floor(cycle)
            p = cycle - cycle_index
            rest = foot_rest[(limb, label)]
            plant_start = rest.x + cycle_index * stride + stride * stance * 0.5
            if p < stance:
                world_x = plant_start
                height = rest.z
            else:
                u = (p - stance) / (1.0 - stance)
                eased = u * u * (3.0 - 2.0 * u)
                plant_end = rest.x + (cycle_index + 1) * stride + stride * stance * 0.5
                world_x = plant_start + (plant_end - plant_start) * eased
                height = rest.z + lift * math.sin(math.pi * u)
            target = foot_targets[(limb, label)]
            target.location = (world_x, rest.y, height)
            target.keyframe_insert(data_path='location', frame=frame, group='Walk foot targets')
    arm.pose.bones['spine'].rotation_euler.x = 0.02 * math.sin(phase * 2.0)
    arm.pose.bones['neck'].rotation_euler.y = 0.025 * math.sin(phase + 0.5)
    arm.pose.bones['head'].rotation_euler.y = 0.035 * math.sin(phase + 1.0)
    arm.pose.bones['tail_mid'].rotation_euler.x = 0.08 * math.sin(phase * 0.7)
    arm.pose.bones['tail_tip'].rotation_euler.x = 0.10 * math.sin(phase * 0.7 + 0.4)
    arm.pose.bones['ear_L'].rotation_euler.z = 0.04 * math.sin(phase * 1.4)
    arm.pose.bones['ear_R'].rotation_euler.z = -0.035 * math.sin(phase * 1.2 + 0.5)

idle = make_action('Idle_Breathing_CANDIDATE_PROTO', [1, 7, 13, 19, 25], idle_pose)
target_idle_actions = {}
for key, target in foot_targets.items():
    if target.animation_data is None or target.animation_data.action is None:
        raise RuntimeError(f'idle IK target action missing for {key}')
    target_idle_actions[key] = target.animation_data.action
    target_idle_actions[key].name = f'Idle_IK_Target_{key[0]}_{key[1]}_PROTO'
    target.animation_data.action = None
walk = make_action('Walk_Cycle_CANDIDATE_PROTO', [1, 7, 13, 19, 25], walk_pose)
target_walk_actions = {}
for key, target in foot_targets.items():
    if target.animation_data is None or target.animation_data.action is None:
        raise RuntimeError(f'walk IK target action missing for {key}')
    target_walk_actions[key] = target.animation_data.action
    target_walk_actions[key].name = f'Walk_IK_Target_{key[0]}_{key[1]}_PROTO'
    target.animation_data.action = None
    for clip_name, action in [('Idle', target_idle_actions[key]), ('Walk', target_walk_actions[key])]:
        track = target.animation_data.nla_tracks.new()
        track.name = clip_name
        strip = track.strips.new(action.name, 1, action)
        strip.action_frame_start = 1
        strip.action_frame_end = 25
        strip.blend_type = 'REPLACE'
scene.frame_end = 25

def select_clip(clip_name):
    for track in arm.animation_data.nla_tracks:
        track.mute = track.name != clip_name
    for target in foot_targets.values():
        for track in target.animation_data.nla_tracks:
            track.mute = track.name != clip_name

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

select_clip('Idle')
scene.frame_set(1)
scene.render.filepath = str(out_dir / 'idle_frame_01.png')
bpy.ops.render.render(write_still=True)
# Switch armature and ankle controllers together for a stance/swing preview.
select_clip('Walk')
scene.frame_set(7)
scene.render.filepath = str(out_dir / 'walk_frame_07.png')
bpy.ops.render.render(write_still=True)
select_clip('Idle')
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
select_clip('Walk')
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
    f'weight_masked_vertices={weight_masked_vertices}',
    f'actions={idle.name};{walk.name}',
    'clips=idle breathing 1-25; walk cycle 1-25',
    f'weighting={weight_method} plus measured limb segment masks; spine_fallback_vertices={fallback_spine_vertices}; artist cleanup required',
    'ik=4 two-bone ankle constraints with animated foot targets and pole controls',
    'hoof_contact=ankle targets stay world-stationary during 62% stance; swing lift=0.11m; test preview only',
    'status=INTERNAL ANIMATION PROOF ONLY; NOT PRODUCTION APPROVED',
    f'blend={blend_path}',
    f'idle_render={out_dir / "idle_frame_01.png"}',
    f'walk_render={out_dir / "walk_frame_07.png"}',
    f'walk_cycle_preview={video_path}',
]
(out_dir / 'rig-validation.txt').write_text('\n'.join(report) + '\n', encoding='utf-8')
print('\n'.join(report))
