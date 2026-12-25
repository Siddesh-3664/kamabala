"""Study a two-link, sagittal-plane hoof solver on a preserved buffalo copy.

Run on the v15 blend. Output is a separate review file, diagnostics and renders.
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Quaternion, Vector
import numpy as np

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
body = bpy.data.objects["Domestic water buffalo | textured candidate"]
for track in arm.animation_data.nla_tracks:
    track.mute = True
arm.animation_data.action = None
legs = ("front_L", "front_R", "hind_L", "hind_R")
rest = {}
for leg in legs:
    upper, lower, hoof = (arm.data.bones[leg + "_" + p] for p in ("upper", "lower", "hoof"))
    hip, knee, ankle = upper.head_local.copy(), lower.head_local.copy(), hoof.head_local.copy()
    axis = (ankle - hip).normalized()
    bend = knee - (hip + axis * (knee - hip).dot(axis))
    rest[leg] = (hip, knee, ankle, bend.normalized(),
                 (knee - hip).length, (ankle - knee).length)

def smooth(t):
    t = max(0, min(1, t))
    return t*t*(3-2*t)

# Smooth the source's irregular lower feet and shape a shallow cleft into
# each toe. The continuous source surface keeps its UVs and skin topology.
coords = np.array([tuple(v.co) for v in body.data.vertices], dtype=np.float64)
edges = np.array([tuple(e.vertices) for e in body.data.edges], dtype=np.int32)
original = coords.copy()
degree = np.bincount(edges.ravel(), minlength=len(coords)).clip(1)
for _ in range(20):
    sums = np.zeros_like(coords)
    np.add.at(sums, edges[:, 0], coords[edges[:, 1]])
    np.add.at(sums, edges[:, 1], coords[edges[:, 0]])
    avg = sums / degree[:, None]
    t = np.clip((.34 - original[:, 2]) / .16, 0, 1)
    amount = (t*t*(3-2*t) * .72)[:, None]
    coords += (avg - coords) * amount
for front in (False, True):
    for positive in (False, True):
        mask = ((original[:, 0] > 0) == front) & ((original[:, 1] > 0) == positive)
        sole = mask & (original[:, 2] < .12)
        cx = (original[sole, 0].min() + original[sole, 0].max()) / 2
        cy = (original[sole, 1].min() + original[sole, 1].max()) / 2
        for i in np.where(mask & (original[:, 2] < .30))[0]:
            x, y, z = coords[i]
            blend = 1 - smooth((original[i, 2] - .10) / .20)
            x = cx + (x-cx) * (1-.24*blend)
            y = cy + (y-cy) * (1-.14*blend)
            cleft = math.exp(-((y-cy)/.015)**2) * smooth((x-cx)/.065)
            x -= .027 * cleft * (1-smooth(z/.12))
            z += .009 * cleft * (1-smooth(z/.055))
            coords[i] = (x, y, max(0, z))
for v, co in zip(body.data.vertices, coords):
    v.co = co
body.data.update()

mask = body.data.attributes.new("HoofBlend", "FLOAT", "POINT")
for v in body.data.vertices:
    p = v.co
    center_x = .168 if p.x > 0 else -.738
    front = smooth((p.x - center_x + .04) / .13)
    top = .065 + .035 * front
    mask.data[v.index].value = (1 - smooth((p.z - top + .012) / .024)) if abs(p.y) > .10 else 0
mat = body.data.materials[0].copy()
mat.name = "Buffalo_Hide_And_Keratin_Study"
body.data.materials[0] = mat
tree = mat.node_tree
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
base = shader.inputs["Base Color"]
old = base.links[0].from_socket if base.links else None
for link in list(base.links):
    tree.links.remove(link)
attribute = tree.nodes.new("ShaderNodeAttribute")
attribute.attribute_name = "HoofBlend"
mix = tree.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = base.default_value
mix.inputs[2].default_value = (.022, .018, .014, 1)
if old:
    tree.links.new(old, mix.inputs[1])
tree.links.new(attribute.outputs["Fac"], mix.inputs[0])
tree.links.new(mix.outputs["Color"], base)

# Clean the lower-leg weights by anatomical side and limb. The transition
# into the original shoulder/hip weights is confined to the upper leg.
groups = {g.index: g for g in body.vertex_groups}
foot_ids = {leg: [] for leg in legs}
for vertex in body.data.vertices:
    p = vertex.co
    leg = ("front" if p.x > 0 else "hind") + ("_L" if p.y < 0 else "_R")
    if p.z < .12 and abs(p.y) > .15:
        foot_ids[leg].append(vertex.index)
    amount = (1 - smooth((p.z - .48) / .20)) * smooth((abs(p.y) - .10) / .10)
    if amount < .001:
        continue
    old = [(groups[g.group], g.weight) for g in vertex.groups]
    for group, weight in old:
        group.add([vertex.index], weight * (1 - amount), "REPLACE")
    lower = smooth((.57 - p.z) / .16)
    hoof = smooth((.22 - p.z) / .10)
    for name, weight in (("upper", 1-lower), ("lower", lower*(1-hoof)), ("hoof", lower*hoof)):
        body.vertex_groups[leg + "_" + name].add([vertex.index], amount * weight, "ADD")

# Diffuse weights over connected surface edges near the shoulder and hip.
# Retain rigid hoof weighting at the sole and preserve the rest of the body.
group_list = list(body.vertex_groups)
group_index = {g.index: i for i, g in enumerate(group_list)}
matrix = np.zeros((len(body.data.vertices), len(group_list)), dtype=np.float64)
for v in body.data.vertices:
    for g in v.groups:
        matrix[v.index, group_index[g.group]] = g.weight
blend = (np.clip((original[:,2] - .22) / .20, 0, 1)
         * np.clip((1.30 - original[:,2]) / .40, 0, 1) * .85)[:, None]
for _ in range(55):
    sums = np.zeros_like(matrix)
    np.add.at(sums, edges[:,0], matrix[edges[:,1]])
    np.add.at(sums, edges[:,1], matrix[edges[:,0]])
    matrix += (sums / degree[:,None] - matrix) * blend
for v in body.data.vertices:
    if blend[v.index,0] < .001:
        continue
    values = matrix[v.index]
    keep = np.argsort(values)[-4:]
    total = sum(values[i] for i in keep)
    for group in group_list:
        group.remove([v.index])
    if total > 0:
        for i in keep:
            group_list[i].add([v.index], float(values[i]/total), "REPLACE")

def set_rotation(name, rotation):
    pose = arm.pose.bones[name]
    bone = arm.data.bones[name]
    base = bone.matrix_local
    if pose.parent:
        base = pose.parent.matrix @ pose.parent.bone.matrix_local.inverted() @ base
    pose.rotation_mode = "QUATERNION"
    pose.rotation_quaternion = base.to_quaternion().inverted() @ rotation
    bpy.context.view_layer.update()

def aim(name, direction):
    pose = arm.pose.bones[name]
    current = (pose.tail - pose.head).normalized()
    delta = current.rotation_difference(direction.normalized())
    set_rotation(name, delta @ pose.matrix.to_quaternion())

def rotate_local_world(name, axis, radians):
    pose = arm.pose.bones[name]
    rest_rotation = arm.data.bones[name].matrix_local.to_quaternion()
    pose.rotation_quaternion = (rest_rotation.inverted()
        @ Quaternion(Vector(axis), radians) @ rest_rotation)

profiles = {
    "Walk_Contact": (25, .66, .16, .08, (0,.75,.5,.25)),
    "Trot_Cycle": (17, .56, .25, .13, (0,.5,.5,0)),
    "Run_Gallop": (13, .42, .72, .18, (.48,.59,0,.10)),
    "Sprint_Gallop": (10, .34, .80, .22, (.47,.56,0,.085)),
}
reports, actions = {}, {}
for name, (frames, duty, stride, lift, offsets) in profiles.items():
    action = bpy.data.actions.new(name + "_ANALYTIC_STUDY")
    action.use_fake_user = True
    arm.animation_data.action = action
    clamped = 0
    for frame in range(1, frames + 1):
        scene.frame_set(frame)
        for bone in arm.pose.bones:
            bone.rotation_mode = "QUATERNION"
            bone.rotation_quaternion = Quaternion()
            bone.location = (0, 0, 0)
        phase = (frame-1)/(frames-1)
        pelvis = arm.pose.bones["pelvis"]
        pelvis.location = arm.data.bones["pelvis"].matrix_local.to_quaternion().inverted() @ Vector(
            (0, 0, -.080 + .009 * math.sin(phase * math.tau * 2)))
        motion = .025 if name in ("Run_Gallop", "Sprint_Gallop") else .009
        rotate_local_world("spine", (0,1,0), motion * math.sin(phase * math.tau))
        rotate_local_world("neck", (0,1,0), -motion * .6 * math.sin(phase * math.tau))
        rotate_local_world("head", (0,1,0), -motion * .4 * math.sin(phase * math.tau))
        rotate_local_world("tail_mid", (1,0,0), .06 * math.sin(phase * math.tau))
        rotate_local_world("tail_tip", (1,0,0), .09 * math.sin(phase * math.tau - .5))
        rotate_local_world("ear_L", (0,0,1), .035 * math.sin(phase * math.tau))
        rotate_local_world("ear_R", (0,0,1), -.035 * math.sin(phase * math.tau + .4))
        bpy.context.view_layer.update()
        for leg, offset in zip(legs, offsets):
            hip0, knee0, ankle0, bend, a, b = rest[leg]
            local = (phase - offset) % 1
            if local < duty:
                q = local / duty
                dx, dz, tilt = stride * (.5-q), 0, 0
            else:
                q = (local-duty)/(1-duty)
                dx = stride * (smooth(q)-.5)
                dz = lift * math.sin(math.pi*q)
                tilt = math.radians(18) * math.sin(math.tau*q) * math.sin(math.pi*q)
            hip = arm.pose.bones[leg + "_upper"].head.copy()
            center = ankle0.copy()
            if name in ("Run_Gallop", "Sprint_Gallop"):
                center.x = hip0.x + (ankle0.x - hip0.x) * .15
            goal = center + Vector((dx, 0, dz))
            axis = goal - hip
            distance = axis.length
            if distance > a+b-.0005:
                distance = a+b-.0005
                clamped += 1
            axis.normalize()
            bend_dir = (bend - axis * bend.dot(axis)).normalized()
            along = (a*a - b*b + distance*distance)/(2*distance)
            height = math.sqrt(max(0, a*a-along*along))
            knee = hip + axis*along + bend_dir*height
            ankle = hip + axis*distance
            aim(leg + "_upper", knee-hip)
            aim(leg + "_lower", ankle-arm.pose.bones[leg + "_lower"].head)
            rest_rot = arm.data.bones[leg + "_hoof"].matrix_local.to_quaternion()
            set_rotation(leg + "_hoof", Quaternion(Vector((0,1,0)), tilt) @ rest_rot)
        for bone in arm.pose.bones:
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
            bone.keyframe_insert(data_path="location", frame=frame, group=bone.name)
    arm.animation_data.action = None
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.action_frame_end = frames
    strip.extrapolation = "NOTHING"
    track.mute = True
    actions[name] = (track, frames)
    reports[name] = {"clampedTargets": clamped, "feet": {}}

for name, (track, frames) in actions.items():
    for other, _ in actions.values():
        other.mute = other != track
    samples = {leg: [] for leg in legs}
    for frame in range(1, frames):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        evaluated_mesh = evaluated.to_mesh()
        for leg in legs:
            samples[leg].append(min(evaluated_mesh.vertices[i].co.z for i in foot_ids[leg]))
        evaluated.to_mesh_clear()
    for leg, values in samples.items():
        reports[name]["feet"][leg] = {
            "minZ": min(values), "maxZ": max(values),
            "nearGroundFraction": sum(z < .025 for z in values)/len(values)
        }

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.resolution_percentage = 75
for name, (track, frames) in actions.items():
    for other, _ in actions.values():
        other.mute = other != track
    scene.frame_set(max(1, int(frames*.58)))
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
camera = scene.camera
camera.location = (1.1, -1.7, .65)
camera.rotation_euler = (Vector((.16, -.19, .11)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = .65
scene.render.filepath = str(out / "hoof-detail.png")
bpy.ops.render.render(write_still=True)
for track, _ in actions.values():
    track.mute = True
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "analytic-gait-study.blend"))
(out / "contact-report.json").write_text(json.dumps({
    "status": "Study only. Visual and dynamic contact review required.",
    "method": "Two-link analytic IK, rest-plane knee, fixed hoof orientation in stance",
    "profiles": reports, "footSampleVertices": {k: len(v) for k,v in foot_ids.items()}
}, indent=2))





