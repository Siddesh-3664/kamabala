"""Export the separate analytic gait study and bake its mobile albedo.

Usage: blender -b analytic-gait-study.blend -P this.py -- output_dir
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Quaternion, Vector

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
body = bpy.data.objects["Domestic water buffalo | textured candidate"]
animation = arm.animation_data
tracks = animation.nla_tracks
walk = next(t for t in tracks if t.name == "Walk_Contact")
sprint = next(t for t in tracks if t.name == "Sprint_Gallop")
names = [b.name for b in arm.pose.bones]

def sample(track, phase):
    for t in tracks:
        t.mute = True
    animation.action = track.strips[0].action
    end = 25 if track == walk else 10
    f = 1 + (phase % 1) * (end - 1)
    scene.frame_set(int(f), subframe=f-int(f))
    bpy.context.view_layer.update()
    return {b.name: b.matrix_basis.decompose()[:2] for b in arm.pose.bones}

def make_transition(name, frames, accelerating):
    samples = []
    for frame in range(frames):
        t = frame/(frames-1)
        ramp = t*t*(3-2*t)
        phase = t*(1 + 1.35*t) if accelerating else t*(2.35-1.35*t)
        a, b = sample(walk, phase), sample(sprint, phase)
        blend = ramp if accelerating else 1-ramp
        samples.append({n: (a[n][0].lerp(b[n][0], blend),
                            a[n][1].slerp(b[n][1], blend)) for n in names})
    for track in tracks:
        track.mute = True
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    animation.action = action
    for frame, pose in enumerate(samples, 1):
        for n in names:
            bone = arm.pose.bones[n]
            bone.rotation_mode = "QUATERNION"
            bone.location, bone.rotation_quaternion = pose[n]
            bone.keyframe_insert(data_path="location", frame=frame, group=n)
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=n)
    animation.action = None
    return action

idle_pose = sample(walk, 0)
for track in tracks:
    track.mute = True
idle = bpy.data.actions.new("Idle_Breathing_CANDIDATE_PROTO")
idle.use_fake_user = True
animation.action = idle
for frame in range(1, 26):
    phase = math.sin((frame-1) / 24 * math.tau)
    for n in names:
        bone = arm.pose.bones[n]
        bone.rotation_mode = "QUATERNION"
        bone.location, bone.rotation_quaternion = idle_pose[n]
        if n == "spine":
            bone.rotation_quaternion = bone.rotation_quaternion @ Quaternion(Vector((1,0,0)), .008*phase)
        bone.keyframe_insert(data_path="location", frame=frame, group=n)
        bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=n)
animation.action = None
make_transition("Acceleration_Transition_CANDIDATE_PROTO", 19, True)
make_transition("Deceleration_Transition_CANDIDATE_PROTO", 16, False)

# Retain only the seven actions intended for export. NLA tracks can otherwise
# introduce duplicate takes in the FBX.
keep = {"Idle_Breathing_CANDIDATE_PROTO", "Acceleration_Transition_CANDIDATE_PROTO",
        "Deceleration_Transition_CANDIDATE_PROTO"}
for track in list(tracks):
    if track.name in ("Walk_Contact", "Trot_Cycle", "Run_Gallop", "Sprint_Gallop"):
        action = track.strips[0].action
        action.name = track.name + "_CANDIDATE_PROTO"
        action.use_fake_user = True
        keep.add(action.name)
for track in list(tracks):
    tracks.remove(track)
for action in list(bpy.data.actions):
    if action.name not in keep:
        bpy.data.actions.remove(action)
animation.action = None
arm.data.pose_position = "REST"

# Bake the original UV skin plus hoof mask, with spatial horn and muzzle
# pigmentation. The source mesh and the generated map remain independently editable.
region = body.data.attributes.new("BuffaloRegion", "FLOAT_COLOR", "POINT")
def smooth(a, b, x):
    t = max(0, min(1, (x-a)/(b-a)))
    return t*t*(3-2*t)
for v in body.data.vertices:
    p = v.co
    horn = smooth(1.33,1.44,p.z) * smooth(.10,.23,abs(p.y)) * smooth(.14,.35,p.x)
    muzzle = smooth(.84,.94,p.x) * (1-smooth(1.25,1.36,p.z))
    region.data[v.index].color = (horn, muzzle, 0, 1)
mat = body.data.materials[0]
tree = mat.node_tree
nodes, links = tree.nodes, tree.links
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
base = shader.inputs["Base Color"].links[0].from_socket
attr = nodes.new("ShaderNodeAttribute")
attr.attribute_name = "BuffaloRegion"
sep = nodes.new("ShaderNodeSeparateColor")
links.new(attr.outputs["Color"], sep.inputs[0])
def mix(socket, fac, color):
    node = nodes.new("ShaderNodeMixRGB")
    links.new(socket, node.inputs[1])
    links.new(fac, node.inputs[0])
    node.inputs[2].default_value = (*color, 1)
    return node.outputs[0]
color = mix(base, sep.outputs["Red"], (.055,.042,.028))
color = mix(color, sep.outputs["Green"], (.030,.023,.019))
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.render.bake.margin = 12
scene.render.bake.use_selected_to_active = False
image = bpy.data.images.new("Buffalo_Analytic_Albedo", width=1024, height=1024, alpha=False)
image.colorspace_settings.name = "sRGB"
target = nodes.new("ShaderNodeTexImage")
target.image = image
for node in nodes: node.select = False
target.select = True
nodes.active = target
emission = nodes.new("ShaderNodeEmission")
links.new(color, emission.inputs["Color"])
for link in list(output.inputs["Surface"].links): links.remove(link)
links.new(emission.outputs[0], output.inputs["Surface"])
bpy.ops.object.bake(type="EMIT")
image.filepath_raw = str(out / "BuffaloAnalyticAlbedo.png")
image.file_format = "PNG"
image.save()
for link in list(output.inputs["Surface"].links): links.remove(link)
links.new(shader.outputs[0], output.inputs["Surface"])
arm.data.pose_position = "POSE"
scene.frame_start, scene.frame_end = 1, 25
scene.render.fps = 24
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=str(out / "BuffaloAnalytic.fbx"), use_selection=True,
    object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
    bake_anim_simplify_factor=0, axis_forward="-Z", axis_up="Y",
    apply_unit_scale=True, mesh_smooth_type="FACE")
(out / "export-report.json").write_text(json.dumps({
    "actions": sorted(keep), "source": bpy.data.filepath,
    "albedo": "1024 sRGB emission bake", "status": "candidate awaiting Unity review"
}, indent=2))
