"""Author a reusable prototype Bubalus locomotion bank from the preserved v15 rig.

Usage:
  blender --background domestic_water_buffalo_rig_proof.blend \
    --python author_buffalo_locomotion_bank.py -- output_dir

Uses only the existing CC0 mesh/texture and the already built 22-bone rig.
Procedural bone-heat weights are still provisional; foot-envelope output is a
diagnostic, not proof of authored hoof contact or a production gait.
"""
import bpy
import json
import math
import sys
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 1:
    raise SystemExit('expected one output directory')
out_dir = Path(args[0]).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
mesh = bpy.data.objects.get('Domestic water buffalo | textured candidate')
arm = bpy.data.objects.get('Bubalus_Rig_CANDIDATE_PROTO')
if not mesh or mesh.type != 'MESH' or not arm or arm.type != 'ARMATURE':
    raise RuntimeError('the preserved v15 domestic buffalo mesh/armature is missing')
required_bones = {'pelvis', 'spine', 'neck', 'head', 'tail_mid', 'tail_tip'}
required_bones.update(f'{limb}_{side}_{part}' for side in ('L', 'R')
                      for limb in ('front', 'hind') for part in ('upper', 'lower', 'hoof'))
missing = required_bones - set(arm.data.bones.keys())
if missing:
    raise RuntimeError('required quadruped bones missing: ' + ', '.join(sorted(missing)))

fps = 24
scene.render.fps = fps
scene.unit_settings.system = 'METRIC'
arm.animation_data_create()
for track in arm.animation_data.nla_tracks:
    track.mute = True
for bone in arm.pose.bones:
    bone.rotation_mode = 'XYZ'


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


PROFILES = {
    'Walk_Contact': {
        'duration_frames': 25, 'duty': .66, 'stride': .17,
        'knee': .18, 'spine': .012, 'bounce': .007,
        'offsets': {'hind_L': 0.0, 'front_L': .25, 'hind_R': .5, 'front_R': .75},
        'gallop': False,
    },
    'Trot_Cycle': {
        'duration_frames': 17, 'duty': .56, 'stride': .25,
        'knee': .25, 'spine': .025, 'bounce': .018,
        'offsets': {'front_L': 0.0, 'hind_R': 0.0, 'front_R': .5, 'hind_L': .5},
        'gallop': False,
    },
    'Run_Gallop': {
        'duration_frames': 13, 'duty': .42, 'stride': .34,
        'knee': .37, 'spine': .050, 'bounce': .036,
        'offsets': {'hind_L': 0.0, 'hind_R': .10, 'front_L': .48, 'front_R': .59},
        'gallop': True,
    },
    'Sprint_Gallop': {
        'duration_frames': 10, 'duty': .34, 'stride': .41,
        'knee': .43, 'spine': .068, 'bounce': .047,
        'offsets': {'hind_L': 0.0, 'hind_R': .085, 'front_L': .47, 'front_R': .56},
        'gallop': True,
    },
}


def apply_gait(t, profile, pitch=0.0):
    phase = t * 2.0 * math.pi
    upper_angles = {}
    lower_angles = {}
    for limb_side, offset in profile['offsets'].items():
        limb, side = limb_side.split('_')
        local = (t - offset) % 1.0
        duty = profile['duty']
        if local < duty:
            q = smooth(local / duty)
            sweep = -1.0 + 2.0 * q
            flex = 0.0
        else:
            q = (local - duty) / (1.0 - duty)
            swing = smooth(q)
            sweep = 1.0 - 2.0 * swing
            flex = profile['knee'] * math.sin(math.pi * q) ** 1.15
        upper = profile['stride'] * sweep
        # Hooves roll back toward a level sole as the lower limb folds forward.
        lower = flex + (profile['stride'] * .17 if local < duty else 0.0)
        hoof = -upper * .32 - lower * .52
        arm.pose.bones[f'{limb}_{side}_upper'].rotation_euler.z = upper
        arm.pose.bones[f'{limb}_{side}_lower'].rotation_euler.z = lower
        arm.pose.bones[f'{limb}_{side}_hoof'].rotation_euler.z = hoof
        upper_angles[limb_side] = upper
        lower_angles[limb_side] = lower

    # Small torso counter-rotation and head stabilization preserve a heavy,
    # forward-driving silhouette without the high bounce of a light horse.
    pelvis = arm.pose.bones['pelvis']
    spine = arm.pose.bones['spine']
    neck = arm.pose.bones['neck']
    head = arm.pose.bones['head']
    pelvis.rotation_euler.x = profile['bounce'] * .20 * math.sin(phase * 2.0 + .25)
    spine.rotation_euler.x = profile['spine'] * math.sin(phase * 2.0)
    spine.rotation_euler.y = pitch + profile['spine'] * .30 * math.cos(phase)
    neck.rotation_euler.y = -.45 * pitch + .018 * math.sin(phase + .45)
    head.rotation_euler.y = -.35 * pitch + .023 * math.sin(phase + .85)
    arm.pose.bones['tail_mid'].rotation_euler.x = .055 * math.sin(phase * .6 + .2)
    arm.pose.bones['tail_tip'].rotation_euler.x = .09 * math.sin(phase * .6 + .65)
    arm.pose.bones['ear_L'].rotation_euler.z = .025 * math.sin(phase * 1.2)
    arm.pose.bones['ear_R'].rotation_euler.z = -.022 * math.sin(phase * 1.15 + .5)
    return upper_angles, lower_angles


def create_action(name, frame_count, evaluator, loop=True):
    if bpy.data.actions.get(name):
        bpy.data.actions.remove(bpy.data.actions[name])
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    arm.animation_data.action = action
    for frame in range(1, frame_count + 1):
        scene.frame_set(frame)
        for bone in arm.pose.bones:
            bone.rotation_euler = (0.0, 0.0, 0.0)
        t = (frame - 1) / float(frame_count - 1)
        evaluator(t)
        for bone in arm.pose.bones:
            bone.keyframe_insert(data_path='rotation_euler', frame=frame, group=bone.name)
    arm.animation_data.action = None
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.action_frame_start = 1
    strip.action_frame_end = frame_count
    strip.blend_type = 'REPLACE'
    strip.extrapolation = 'NOTHING'
    strip.use_animated_time = False
    track.mute = True
    return action, track, (frame_count - 1) / float(fps)


clips = {}
for name, profile in PROFILES.items():
    action_name = name + '_CANDIDATE_PROTO'
    clips[name] = create_action(
        action_name, profile['duration_frames'],
        lambda t, p=profile: apply_gait(t, p), loop=True)

# One-shot variable-cadence transitions change limb timing as well as torso
# posture; locomotion blend remains the authoritative steady-state motion.
def transition_pose(t, accelerating):
    ramp = smooth(t)
    walk, sprint = PROFILES['Walk_Contact'], PROFILES['Sprint_Gallop']
    if accelerating:
        cycles = t * (1.0 + 1.35 * t)
        pitch = .025 * ramp
    else:
        cycles = t * (2.35 - 1.35 * t)
        pitch = .025 * (1.0 - ramp)
    profile = dict(sprint)
    profile['stride'] = walk['stride'] * (1-ramp) + sprint['stride'] * ramp
    profile['knee'] = walk['knee'] * (1-ramp) + sprint['knee'] * ramp
    profile['duty'] = walk['duty'] * (1-ramp) + sprint['duty'] * ramp
    profile['spine'] = walk['spine'] * (1-ramp) + sprint['spine'] * ramp
    profile['bounce'] = walk['bounce'] * (1-ramp) + sprint['bounce'] * ramp
    phase_t = cycles % 1.0
    apply_gait(phase_t, profile, pitch=pitch)

clips['Acceleration'] = create_action(
    'Acceleration_Transition_CANDIDATE_PROTO', 19,
    lambda t: transition_pose(t, True), loop=False)
clips['Deceleration'] = create_action(
    'Deceleration_Transition_CANDIDATE_PROTO', 16,
    lambda t: transition_pose(t, False), loop=False)


def group_vertex_indices(group_name, min_weight=.25):
    group = mesh.vertex_groups.get(group_name)
    if not group:
        raise RuntimeError('missing foot vertex group: ' + group_name)
    result = []
    for vertex in mesh.data.vertices:
        for assignment in vertex.groups:
            if assignment.group == group.index and assignment.weight >= min_weight:
                result.append(vertex.index)
                break
    if len(result) < 8:
        raise RuntimeError(f'foot group has too few weighted vertices for a probe: {group_name} ({len(result)})')
    return result


foot_indices = {key: group_vertex_indices(key + '_hoof')
                for key in ('front_L', 'front_R', 'hind_L', 'hind_R')}


def sample_contact(action_key, action_track, sample_count=24):
    for track in arm.animation_data.nla_tracks:
        track.mute = track != action_track
    action_track.mute = False
    action_name = clips[action_key][0].name
    frame_start, frame_end = clips[action_key][0].frame_range
    samples = {foot: [] for foot in foot_indices}
    for sample in range(sample_count):
        frame = frame_start + (frame_end - frame_start) * sample / sample_count
        scene.frame_set(round(frame))
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = mesh.evaluated_get(depsgraph)
        evaluated_mesh = evaluated.to_mesh()
        try:
            for foot, indices in foot_indices.items():
                z_values = [(evaluated.matrix_world @ evaluated_mesh.vertices[index].co).z for index in indices]
                samples[foot].append(min(z_values))
        finally:
            evaluated.to_mesh_clear()
    for track in arm.animation_data.nla_tracks:
        track.mute = True
    summary = {}
    for foot, values in samples.items():
        near = [value for value in values if value <= .12]
        summary[foot] = {
            'weightedVertexCount': len(foot_indices[foot]),
            'minZ': min(values), 'maxZ': max(values),
            'nearGroundSamples': len(near), 'totalSamples': len(values),
            'nearGroundFraction': len(near) / float(len(values)),
            'interpretation': 'coarse lower-envelope diagnostic only; not proof of planted contact or no skating',
        }
    return summary


contact = {name: sample_contact(name, clips[name][1])
           for name in ('Walk_Contact', 'Trot_Cycle', 'Run_Gallop', 'Sprint_Gallop')}

# Capture a comparable four-angle neutral study plus the same locomotion gait
# from the saved, textured model. These are internal review frames only.
camera = scene.camera
if camera is None:
    raise RuntimeError('review camera missing from the v15 source scene')
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.resolution_percentage = 75
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.color_depth = '8'
for name in ('Walk_Contact', 'Trot_Cycle', 'Run_Gallop', 'Sprint_Gallop'):
    for track in arm.animation_data.nla_tracks:
        track.mute = track != clips[name][1]
    scene.frame_set(max(1, int(clips[name][0].frame_range[1] * .55)))
    scene.render.filepath = str(out_dir / (name.lower() + '_review.png'))
    bpy.ops.render.render(write_still=True)

for track in arm.animation_data.nla_tracks:
    track.mute = True
scene.frame_set(1)
scene.frame_start = 1
scene.frame_end = max(int(action.frame_range[1]) for action, _, _ in clips.values())
blend_path = out_dir / 'domestic_water_buffalo_locomotion_bank.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

report = {
    'status': 'INTERNAL LOCOMOTION PIPELINE PROOF; NOT PRODUCTION-APPROVED',
    'blender': bpy.app.version_string,
    'sourceBlend': bpy.data.filepath,
    'sourceMesh': mesh.name,
    'sourceVertices': len(mesh.data.vertices),
    'sourceTriangles': sum(len(poly.vertices) - 2 for poly in mesh.data.polygons),
    'armature': arm.name,
    'boneCount': len(arm.data.bones),
    'weighting': 'preserved v15 Blender bone-heat; automatic, not artist-cleaned',
    'actions': {
        name: {
            'name': action.name, 'frameRange': list(action.frame_range),
            'durationSeconds': duration, 'loop': name not in ('Acceleration', 'Deceleration'),
        } for name, (action, _, duration) in clips.items()
    },
    'footEnvelopeProbe': contact,
    'contactLimit': 'Near-ground samples are not a contact/stance/no-skate pass; visual and local expert review required.',
    'poc': 'Kambala running gait is only a first approximation; inspect with reference footage before production approval.',
    'blend': str(blend_path),
    'previews': {name: str(out_dir / (name.lower() + '_review.png'))
                 for name in ('Walk_Contact', 'Trot_Cycle', 'Run_Gallop', 'Sprint_Gallop')},
}
(out_dir / 'locomotion-bank-validation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
(out_dir / 'locomotion-bank-validation.txt').write_text(
    'status=' + report['status'] + '\n' +
    f"mesh={report['sourceVertices']} vertices/{report['sourceTriangles']} triangles; bones={report['boneCount']}\n" +
    'clips=' + ';'.join(f"{key}:{data['durationSeconds']:.3f}s" for key, data in report['actions'].items()) + '\n' +
    'foot_contact=diagnostic only; see JSON near-ground sampling ratios and limitations\n' +
    f'blend={blend_path}\n', encoding='utf-8')
print((out_dir / 'locomotion-bank-validation.txt').read_text(encoding='utf-8'))
