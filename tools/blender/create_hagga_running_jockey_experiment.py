"""Create and render a separate Hagga jockey lean/run + leg IK trial.

Input is the preserved first rig proof. This script does not overwrite or approve
the in-game candidate; the exported FBX remains under evidence/S04/S04-T03.
"""
import bpy, hashlib, json, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) != 3:
    raise SystemExit('usage: blender --background --python create_hagga_running_jockey_experiment.py -- input.blend output_dir report.json')
source, outdir, report_path = map(os.path.abspath, args)
os.makedirs(outdir, exist_ok=True)

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=source)
scene = bpy.context.scene
arm = bpy.data.objects.get('Kambala_Jockey_Rig')
if arm is None or arm.type != 'ARMATURE':
    raise RuntimeError('Preserved 18-bone Kambala jockey armature not found.')
body = next((obj for obj in bpy.context.scene.objects if obj.type == 'MESH' and any(m.type == 'ARMATURE' for m in obj.modifiers)), None)
if body is None:
    raise RuntimeError('Skinned jockey mesh with armature modifier not found.')

# The character faces Blender -Y. These remain trial values until Kambala
# footage and a local reviewer can validate the actual event posture.
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.render.resolution_x = 960
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.camera.data.type = 'ORTHO'
scene.camera.data.ortho_scale = 2.1

if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = None
for pose_bone in arm.pose.bones:
    pose_bone.rotation_mode = 'XYZ'
    pose_bone.rotation_euler = (0.0, 0.0, 0.0)
    pose_bone.location = (0.0, 0.0, 0.0)

# World-space foot ankle targets and knee poles. IK is applied to each lower leg
# with a two-bone chain; FBX export bakes the evaluated pose into the action.
targets = {}
for side, sign in [('L', 1.0), ('R', -1.0)]:
    target = bpy.data.objects.new('IK_Target_Foot_' + side, None)
    scene.collection.objects.link(target)
    target.empty_display_type = 'SPHERE'
    target.empty_display_size = .035
    target.location = (sign * .13, -.2, .13)
    pole = bpy.data.objects.new('IK_Pole_Knee_' + side, None)
    scene.collection.objects.link(pole)
    pole.empty_display_type = 'CIRCLE'
    pole.empty_display_size = .055
    # Keep each knee pole close to its hip and ahead of the runner so the leg
    # bends through the sagittal plane instead of bowing sideways.
    pole.location = (sign * .15, -.75, .52)
    constraint = arm.pose.bones['LowerLeg_' + side].constraints.new('IK')
    constraint.name = 'Run foot contact IK ' + side
    constraint.target = target
    constraint.pole_target = pole
    constraint.chain_count = 2
    constraint.use_tail = True
    constraint.use_stretch = False
    constraint.influence = 1.0
    targets[side] = target

action = bpy.data.actions.new('Hagga_Run_Contact_Trial')
arm.animation_data.action = action
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 13  # 12-frame / 0.5s full stride loop

def smoothstep(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)

def foot_path(phase):
    # Rolling run cycle: planted phase travels backward under the body; swing
    # lifts and recovers forward. World ground height is represented by ankle
    # target z=0.13m, with the modeled sole extending below the ankle.
    phase = phase % 1.0
    stance = .58
    if phase < stance:
        amount = phase / stance
        y = -.42 + .66 * amount
        z = .13
    else:
        amount = (phase - stance) / (1.0 - stance)
        y = .24 - .66 * smoothstep(amount)
        z = .13 + .19 * math.sin(math.pi * amount)
    return y, z

def set_run_pose(frame):
    phase = (frame - 1) / 12.0
    scene.frame_set(frame)
    # Lean from the hips and counter-balance the head so gaze stays forward.
    arm.pose.bones['Hips'].rotation_euler.x = .08
    arm.pose.bones['Spine'].rotation_euler.x = .25
    arm.pose.bones['Chest'].rotation_euler.x = .11
    arm.pose.bones['Head'].rotation_euler.x = -.13
    arm.pose.bones['Spine'].rotation_euler.y = .025 * math.sin(phase * math.tau)
    arm.pose.bones['Chest'].rotation_euler.y = -.018 * math.sin(phase * math.tau)
    arm.pose.bones['Root'].location.z = .018 + .018 * (1.0 - math.cos(phase * math.tau))

    # Keep the model's clasped hands together around a single rope hold while
    # the shoulders absorb small impacts; this cannot create a grip-separated pose.
    arm.pose.bones['UpperArm_L'].rotation_euler.x = .025 + .035 * math.sin(phase * math.tau)
    arm.pose.bones['UpperArm_R'].rotation_euler.x = .025 - .035 * math.sin(phase * math.tau)
    arm.pose.bones['UpperArm_L'].rotation_euler.z = .018
    arm.pose.bones['UpperArm_R'].rotation_euler.z = -.018
    arm.pose.bones['LowerArm_L'].rotation_euler.x = -.025
    arm.pose.bones['LowerArm_R'].rotation_euler.x = -.025

    for side, offset in [('L', 0.0), ('R', .5)]:
        y, z = foot_path(phase + offset)
        sign = 1.0 if side == 'L' else -1.0
        targets[side].location = (sign * .13, y, z)
        targets[side].keyframe_insert(data_path='location', frame=frame, group='Foot IK ' + side)

    for pose_bone in arm.pose.bones:
        pose_bone.keyframe_insert(data_path='rotation_euler', frame=frame, group=pose_bone.name)
    arm.pose.bones['Root'].keyframe_insert(data_path='location', frame=frame, group='Root')

for frame in range(scene.frame_start, scene.frame_end + 1):
    set_run_pose(frame)

# Unity loop settings are applied during import. Dense 1-frame key samples keep
# the nonlinear foot path and body bounce reproducible in the baked FBX. Blender
# 5.1 stores keys in layered actions rather than the legacy Action.fcurves API.

def evaluated_vertices(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = body.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    points = [body.matrix_world @ vertex.co for vertex in mesh.vertices]
    evaluated.to_mesh_clear()
    return points

bind = evaluated_vertices(1)
pose_metrics = {}
max_delta = 0.0
for frame in (1, 4, 7, 10, 13):
    points = evaluated_vertices(frame)
    if len(points) != len(bind):
        raise RuntimeError('Skinned vertex count changed during run trial.')
    delta = max((a - b).length for a, b in zip(points, bind))
    max_delta = max(max_delta, delta)
    zmin = min(point.z for point in points)
    zmax = max(point.z for point in points)
    pose_metrics[str(frame)] = {'max_bind_delta_m': round(delta, 5), 'mesh_min_z_m': round(zmin, 4), 'mesh_height_m': round(zmax - zmin, 4)}

if not (1.0 < min(v['mesh_height_m'] for v in pose_metrics.values()) < 2.2):
    raise RuntimeError('Jockey run pose has invalid character bounds: ' + json.dumps(pose_metrics))
if max_delta < .15:
    raise RuntimeError(f'Run action deforms too little to be useful: {max_delta:.5f}m')

def render(name, location, target):
    camera = scene.camera
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(outdir, name)
    bpy.ops.render.render(write_still=True)

# Reuse the saved studio floor and lights; move the actor through the cycle and
# render neutral, opposite-leg, and profile views for direct deformation review.
scene.frame_set(1)
render('hagga-jockey-run-frame01-threequarter.png', (2.8, -4.2, 2.1), (0, 0, .85))
scene.frame_set(7)
render('hagga-jockey-run-frame07-threequarter.png', (2.8, -4.2, 2.1), (0, 0, .85))
scene.frame_set(4)
render('hagga-jockey-run-frame04-profile.png', (3.7, -.5, 1.65), (0, -.1, .85))

blend_path = os.path.join(outdir, 'hagga_jockey_run_experiment.blend')
fbx_path = os.path.join(outdir, 'hagga_jockey_run_experiment.fbx')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True, apply_unit_scale=True,
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False,
    bake_anim_use_nla_strips=False, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
    axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True)

report = {
    'status': 'experimental pose only; not integrated or approved',
    'input_blend': source,
    'input_sha256': sha256(source),
    'source_action_replaced_in_copy': 'Jockey_Brace_Test -> Hagga_Run_Contact_Trial',
    'action_frames': [scene.frame_start, scene.frame_end],
    'duration_seconds': round((scene.frame_end - scene.frame_start) / scene.render.fps, 4),
    'fps': scene.render.fps,
    'cycles_per_second_at_speed_1': round(scene.render.fps / (scene.frame_end - scene.frame_start), 4),
    'bones': len(arm.data.bones),
    'mesh_vertices': len(body.data.vertices),
    'mesh_triangles': sum(max(0, len(poly.vertices) - 2) for poly in body.data.polygons),
    'max_pose_delta_m': round(max_delta, 5),
    'pose_samples': pose_metrics,
    'ik': {'legs': ['L', 'R'], 'chain_count': 2, 'ankle_contact_height_m': .13, 'swing_lift_m': .19, 'foot_trajectory_samples': 13},
    'outputs': [blend_path, fbx_path,
        'hagga-jockey-run-frame01-threequarter.png', 'hagga-jockey-run-frame07-threequarter.png', 'hagga-jockey-run-frame04-profile.png'],
    'warnings': [
        'Only an IK-driven pose experiment: no local Kambala expert or movement-capture review.',
        'Source scan still has casual shirt/trousers/sandals and clasped hands; not final attire or separately articulated grip.',
        'Generated rig weights are nearest-segment estimates; deformation/intersections require visual review.',
        'Ankle targets are procedural and do not prove plant stability or zero foot sliding in Unity.',
        'The experiment is deliberately separate from the Android/Windows game assets until review.'
    ]
}
with open(report_path, 'w', encoding='utf-8') as stream:
    json.dump(report, stream, indent=2)
    stream.write('\n')
print('HAGGA_JOCKEY_RUN_EXPERIMENT=' + json.dumps(report, separators=(',', ':')))
