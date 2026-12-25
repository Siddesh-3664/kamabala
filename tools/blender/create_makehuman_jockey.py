"""Build a separate, CC0-based jockey candidate. Run with Blender --background.

Usage: blender -b --python-exit-code 1 -P create_makehuman_jockey.py -- source_dir output_dir
"""
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import random
import struct
import zlib
import numpy as np
import sys

import bpy
from mathutils import Quaternion, Vector

args = sys.argv[sys.argv.index("--") + 1:]
source, output = map(Path, args)
output.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

verts, tex, groups = [], [], collections.defaultdict(list)
group = ""
for line in (source / "base.obj").read_text().splitlines():
    fields = line.split()
    if not fields:
        continue
    if fields[0] == "v":
        verts.append(Vector(tuple(map(float, fields[1:4]))))
    elif fields[0] == "vt":
        tex.append(tuple(map(float, fields[1:3])))
    elif fields[0] == "g":
        group = fields[1]
    elif fields[0] == "f":
        groups[group].append([tuple(int(n) - 1 for n in token.split("/")[:2]) for token in fields[1:]])

# Targets use MakeHuman coordinates and vertex indices.
for filename, amount in (("male-adult.target", 1.0), ("muscular-adult.target", 0.55)):
    for line in (source / filename).read_text().splitlines():
        fields = line.split()
        if len(fields) == 4 and not line.startswith("#"):
            index = int(fields[0])
            verts[index] += Vector(tuple(map(float, fields[1:]))) * amount

skel = json.loads((source / "default.mhskel").read_text())
weights = json.loads((source / "default_weights.mhw").read_text())["weights"]
body_ids = {v for face in groups["body"] for v, _ in face}
height = max(verts[i].y for i in body_ids) - min(verts[i].y for i in body_ids)
floor = min(verts[i].y for i in body_ids)
scale = 1.75 / height

def convert(v):
    return Vector((v.x * scale, -v.z * scale, (v.y - floor) * scale))

points = [convert(v) for v in verts]

def joint(bone, key):
    ids = skel["joints"][skel["bones"][bone][key]]
    return sum((points[i] for i in ids), Vector()) / len(ids)

# Each retained joint has a meaningful anatomical pivot. Intermediate
# MakeHuman deformation bones are folded into their closest retained ancestor.
mapping = {
    "root": "Hips", "spine05": "Spine", "spine03": "Chest",
    "spine01": "UpperChest", "neck01": "Neck", "head": "Head",
}
for side, suffix in ((".L", "_L"), (".R", "_R")):
    for original, name in (("clavicle", "Clavicle"), ("upperarm01", "UpperArm"),
                           ("lowerarm01", "Forearm"), ("wrist", "Hand"),
                           ("upperleg01", "UpperLeg"), ("lowerleg01", "LowerLeg"),
                           ("foot", "Foot"), ("toe1-1", "Toe")):
        mapping[original + side] = name + suffix

def retained(name):
    seen = set()
    while name and name not in mapping:
        if name in seen:
            raise ValueError("Skeleton cycle")
        seen.add(name)
        name = skel["bones"][name]["parent"]
    return mapping.get(name, "Hips")

vertex_weights = collections.defaultdict(lambda: collections.defaultdict(float))
for name, entries in weights.items():
    target = retained(name)
    for index, weight in entries:
        vertex_weights[index][target] += weight

def normalize(w):
    top = sorted(w.items(), key=lambda item: -item[1])[:4]
    total = sum(value for _, value in top)
    return {name: value / total for name, value in top} if total > 1e-8 else {"Hips": 1.0}

vertex_weights = {i: normalize(vertex_weights[i]) for i in range(len(points))}

armature = bpy.data.armatures.new("Kambala anatomical skeleton")
arm = bpy.data.objects.new("Kambala_Jockey_Anatomical_Rig", armature)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
edit = armature.edit_bones
for original, name in mapping.items():
    bone = edit.new(name)
    bone.head = joint(original, "head")
    bone.tail = joint(original, "tail")
    if (bone.tail - bone.head).length < 0.015:
        bone.tail = bone.head + Vector((0, 0, 0.04))
for original, name in mapping.items():
    parent = skel["bones"][original]["parent"]
    if parent:
        bone = edit[name]
        bone.parent = edit[retained(parent)]
        bone.use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")
arm.select_set(False)

def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

skin = material("Jockey_Skin_Warm_Brown", (0.30, 0.135, 0.070), 0.52)
skin.node_tree.nodes.get("Principled BSDF").inputs["Subsurface Weight"].default_value = 0.06
hair = material("Jockey_Hair", (0.025, 0.018, 0.014), 0.72)
eye = material("Jockey_Eye_White", (0.68, 0.60, 0.49), 0.24)
iris = material("Jockey_Iris_Brown", (0.055, 0.023, 0.008), 0.22)
pupil = material("Jockey_Pupil", (0.008, 0.005, 0.003), 0.18)
cloth = material("Jockey_Indigo_Woven_Cloth", (0.025, 0.055, 0.083), 0.82)
band = material("Jockey_Madder_Headband", (0.42, 0.075, 0.025), 0.8)
trim = material("Jockey_Cotton_Waistband", (0.65, 0.49, 0.25), 0.83)

def make_skin_albedo(path):
    """Create an inexpensive, deterministic sRGB skin variation map."""
    size = 1024
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size
    noise = np.random.default_rng(104).normal(0, 1, (size, size))
    variation = (1.5 * np.sin(math.tau * (11*x + 7*y))
                 + 1.2 * np.sin(math.tau * (27*x - 19*y)) + noise * 1.8)
    rgb = np.stack([base + variation * factor for base, factor in
                    ((149, 1.0), (103, 0.85), (75, 0.65))], axis=2)
    pixels = np.clip(rgb, 0, 255).astype(np.uint8)
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    raw = b"".join(b"\0" + row.tobytes() for row in pixels)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

albedo_path = output / "JockeySkinAlbedo.png"
make_skin_albedo(albedo_path)
skin_image = bpy.data.images.load(str(albedo_path), check_existing=True)
skin_image.pack()
skin_tex = skin.node_tree.nodes.new("ShaderNodeTexImage")
skin_tex.image = skin_image
skin.node_tree.links.new(skin_tex.outputs["Color"],
    skin.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])

def surface_detail(mat, frequency, strength, distance):
    tree = mat.node_tree
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = frequency
    noise.inputs["Detail"].default_value = 2
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], tree.nodes.get("Principled BSDF").inputs["Normal"])

surface_detail(skin, 210, 0.16, 0.001)
surface_detail(hair, 125, 0.35, 0.002)
surface_detail(cloth, 170, 0.25, 0.0015)
surface_detail(band, 160, 0.22, 0.0015)
surface_detail(trim, 160, 0.22, 0.0015)

def bind(obj, weights_by_vertex):
    names = {name for w in weights_by_vertex for name in w}
    vgroups = {name: obj.vertex_groups.new(name=name) for name in sorted(names)}
    for index, w in enumerate(weights_by_vertex):
        for name, weight in w.items():
            vgroups[name].add([index], weight, "REPLACE")
    mod = obj.modifiers.new("Anatomical deformation", "ARMATURE")
    mod.object = arm
    mod.use_deform_preserve_volume = True
    obj.parent = arm

# Keep UV coordinates per face corner, including seams.
faces, face_uv, mat_indices = [], [], []
used = sorted(body_ids | {i for g in ("helper-l-eye", "helper-r-eye") for f in groups[g] for i, _ in f})
lookup = {old: new for new, old in enumerate(used)}
for g in ("body", "helper-l-eye", "helper-r-eye"):
    for face in groups[g]:
        faces.append([lookup[i] for i, _ in face])
        face_uv.append([tex[t] for _, t in face])
        center = sum((verts[i] for i, _ in face), Vector()) / len(face)
        # Scalp and eyebrows follow the actual head surface.
        scalp = center.y > 7.93 or (center.y > 7.0 and center.z < -0.13)
        mat_indices.append(2 if g != "body" else 1 if scalp else 0)
mesh = bpy.data.meshes.new("MakeHuman anatomical body")
mesh.from_pydata([points[i] for i in used], [], faces)
mesh.update()
body = bpy.data.objects.new("Jockey_Anatomical_Body", mesh)
bpy.context.collection.objects.link(body)
for mat in (skin, hair, eye):
    mesh.materials.append(mat)
uv = mesh.uv_layers.new(name="UVMap")
for poly, coords, mat in zip(mesh.polygons, face_uv, mat_indices):
    poly.use_smooth = True
    poly.material_index = mat
    for loop, coord in zip(poly.loop_indices, coords):
        uv.data[loop].uv = coord
bind(body, [vertex_weights[i] for i in used])

for side in (-1, 1):
    for name, forward, radius, depth, mat in (
        ("Iris", 1.389, 0.0056, 0.0014, iris),
        ("Pupil", 1.404, 0.0024, 0.0008, pupil),
    ):
        location = convert(Vector((side * 0.31, 7.285, forward)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=location)
        obj = bpy.context.object
        obj.name = name + ("_L" if side > 0 else "_R")
        # Bake the transform so armature deformation uses the shared bind space.
        for v in obj.data.vertices:
            v.co = Vector((v.co.x * radius, v.co.y * depth, v.co.z * radius)) + location
        obj.location = (0, 0, 0)
        obj.data.materials.append(mat)
        for face in obj.data.polygons:
            face.use_smooth = True
        bind(obj, [{"Head": 1.0}] * len(obj.data.vertices))

# Extract fitted garment panels from the body surface. Clip at exact horizontal
# planes to keep hems smooth. Interpolate skin weights at the new edge vertices.
def mix(a, b, t):
    pos = a[0].lerp(b[0], t)
    w = collections.defaultdict(float)
    for name, value in a[1].items():
        w[name] += value * (1 - t)
    for name, value in b[1].items():
        w[name] += value * t
    return pos, normalize(w)

def clip(poly, level, above):
    result = []
    if not poly:
        return result
    for a, b in zip(poly, poly[1:] + poly[:1]):
        inside_a = a[0].z >= level if above else a[0].z <= level
        inside_b = b[0].z >= level if above else b[0].z <= level
        if inside_a:
            result.append(a)
        if inside_a != inside_b:
            result.append(mix(a, b, (level - a[0].z) / (b[0].z - a[0].z)))
    return result

def garment(name, low, high, mat, offset):
    low, high = (low - floor) * scale, (high - floor) * scale
    out_v, out_f, out_w, indices = [], [], [], {}
    for face in groups["body"]:
        # The relaxed source pose places fingertips at hip height. Exclude
        # arms from the wrap panels before clipping the surface.
        if low < (2.0 - floor) * scale and any(abs(verts[i].x) > 2.35 for i, _ in face):
            continue
        polygon = []
        for i, _ in face:
            normal = mesh.vertices[lookup[i]].normal
            polygon.append((points[i] + normal * offset, vertex_weights[i]))
        polygon = clip(clip(polygon, low, True), high, False)
        if len(polygon) < 3:
            continue
        face_indices = []
        for pos, w in polygon:
            key = tuple(round(v, 6) for v in pos)
            if key not in indices:
                indices[key] = len(out_v)
                out_v.append(pos)
                out_w.append(w)
            face_indices.append(indices[key])
        if len(set(face_indices)) >= 3:
            out_f.append(face_indices)
    data = bpy.data.meshes.new(name)
    data.from_pydata(out_v, [], out_f)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    for face in data.polygons:
        face.use_smooth = True
    bind(obj, out_w)
    solid = obj.modifiers.new("Cloth edge thickness", "SOLIDIFY")
    solid.thickness = 0.002
    return obj

garment("Jockey_Fitted_Racing_Wrap", -1.75, 1.65, cloth, 0.012)
garment("Jockey_Waist_Sash", 1.30, 1.85, trim, 0.018)
garment("Jockey_Headband", 7.48, 8.02, band, 0.008)

# Short, swept hair follows the scalp surface. A fixed seed keeps exports
# reproducible. These are tapered 3D strands and remain bound to the head.
rng = random.Random(104)
hair_v, hair_f = [], []
for face in groups["body"]:
    center = sum((verts[i] for i, _ in face), Vector()) / len(face)
    if not (center.y > 8.02 or (center.y > 7.0 and center.z < -0.13)):
        continue
    for k in range(1, len(face) - 1):
        ids = [face[0][0], face[k][0], face[k + 1][0]]
        a, b, c = (points[i] for i in ids)
        area = (b - a).cross(c - a).length * 0.5
        count = int(area * 40000 + rng.random())
        for _ in range(count):
            u, v = rng.random(), rng.random()
            if u + v > 1:
                u, v = 1 - u, 1 - v
            root = a + u * (b - a) + v * (c - a)
            normal = (b - a).cross(c - a).normalized()
            sweep = Vector((rng.uniform(-0.18, 0.18), 0.8, 0.15))
            tangent = (sweep - normal * sweep.dot(normal)).normalized()
            width = normal.cross(tangent).normalized() * rng.uniform(0.00035, 0.00065)
            length = rng.uniform(0.005, 0.012)
            root += normal * 0.0004
            mid = root + tangent * length * 0.45 + normal * length * 0.28
            tip = root + tangent * length + normal * length * 0.18
            n = len(hair_v)
            hair_v.extend((root - width, root + width, mid - width * 0.55,
                           mid + width * 0.55, tip))
            hair_f.extend(((n, n + 1, n + 2), (n + 1, n + 3, n + 2), (n + 2, n + 3, n + 4)))
if hair_v:
    data = bpy.data.meshes.new("Short swept hair")
    data.from_pydata(hair_v, [], hair_f)
    data.update()
    obj = bpy.data.objects.new("Jockey_Short_Hair", data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(hair)
    bind(obj, [{"Head": 1.0}] * len(hair_v))

# World-space rotations expressed in each bone's rest coordinate system.
def rotate_world(name, axis, degrees):
    pose = arm.pose.bones[name]
    rest = armature.bones[name].matrix_local.to_quaternion()
    pose.rotation_mode = "QUATERNION"
    pose.rotation_quaternion = rest.inverted() @ Quaternion(Vector(axis), math.radians(degrees)) @ rest

def aim(name, target):
    bpy.context.view_layer.update()
    pose = arm.pose.bones[name]
    current = (pose.tail - pose.head).normalized()
    desired = (Vector(target) - pose.head).normalized()
    delta = current.rotation_difference(desired)
    desired_rotation = delta @ pose.matrix.to_quaternion()
    rest = armature.bones[name].matrix_local
    if pose.parent:
        base = pose.parent.matrix @ pose.parent.bone.matrix_local.inverted() @ rest
    else:
        base = rest
    pose.rotation_mode = "QUATERNION"
    pose.rotation_quaternion = base.to_quaternion().inverted() @ desired_rotation
    bpy.context.view_layer.update()

scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 13
for frame in range(1, 14):
    for pose in arm.pose.bones:
        pose.rotation_mode = "QUATERNION"
        pose.rotation_quaternion = Quaternion()
    phase = (frame - 1) * math.tau / 12
    rotate_world("Spine", (1, 0, 0), 13)
    rotate_world("Chest", (1, 0, 0), 8)
    rotate_world("Neck", (1, 0, 0), -12)
    for side, shift in (("_L", 0), ("_R", math.pi)):
        p = phase + shift
        rotate_world("UpperLeg" + side, (1, 0, 0), 42 * math.sin(p) + 5)
        rotate_world("LowerLeg" + side, (1, 0, 0), 58 * max(0, math.cos(p)))
        rotate_world("Foot" + side, (1, 0, 0), 18 * math.cos(p))
    bpy.context.view_layer.update()
    # Hands reach forward towards the racing rope. Elbows stay flexed.
    for side, sign in (("_L", 1), ("_R", -1)):
        aim("UpperArm" + side, (sign * 0.31, -0.52, 1.19))
        aim("Forearm" + side, (sign * 0.18, -0.78, 1.15 + 0.015 * math.sin(phase)))
    for pose in arm.pose.bones:
        pose.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=pose.name)
arm.animation_data.action.name = "Kambala_Jockey_Run_Candidate"
scene.frame_set(1)

# Consolidate the skinned parts into one renderer for Android. The source
# garments retain their fitted surface and material boundaries.
body_vertex_count = len(mesh.vertices)
body_polygon_count = len(mesh.polygons)
for obj in list(arm.children):
    for modifier in list(obj.modifiers):
        if modifier.type == "SOLIDIFY":
            obj.modifiers.remove(modifier)
bpy.ops.object.select_all(action="DESELECT")
for obj in arm.children:
    if obj.type == "MESH":
        obj.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()

# Export only the character before adding preview cameras and lights.
bpy.ops.object.select_all(action="DESELECT")
for obj in [arm, *arm.children]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=str(output / "KambalaJockeyAnatomical.fbx"),
    use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
    mesh_smooth_type="FACE", apply_unit_scale=True)

def area(location, energy, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    obj = bpy.context.object
    obj.data.energy, obj.data.shape, obj.data.size = energy, "DISK", size
    obj.rotation_euler = (Vector((0, 0, 0.9)) - obj.location).to_track_quat("-Z", "Y").to_euler()

area((2, -3, 4), 450, 3)
area((-3, -1, 2.5), 270, 2.5)
area((0, 2, 3), 360, 2)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.04))
bpy.context.object.data.materials.append(material("Preview_Floor", (0.12, 0.105, 0.09), 0.85))
bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.ortho_scale = 2.15
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 650
scene.render.resolution_y = 760
scene.render.resolution_percentage = 100
scene.world.color = (0.22, 0.22, 0.22)
for label, location, frame in (
    ("three_quarter", (2.5, -3.7, 1.7), 1),
    ("side", (4, -0.15, 1.5), 4),
    ("front", (0, -4, 1.6), 7),
):
    scene.frame_set(frame)
    camera.location = location
    camera.rotation_euler = (Vector((0, -0.18, 0.88)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(output / (label + ".png"))
    bpy.ops.render.render(write_still=True)
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output / "KambalaJockeyAnatomical.blend"))
report = {
    "source": "MakeHuman CC0 base, targets, skeleton and weights",
    "body_vertices": body_vertex_count, "body_polygons": body_polygon_count,
    "combined_vertices": len(body.data.vertices),
    "hair_triangles": len(hair_f),
    "bones": len(armature.bones), "height_m": height * scale,
    "animation_frames": [1, 13], "fps": 24,
    "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir() if p.is_file()},
    "status": "candidate; visual and Unity review pending",
}
(output / "candidate-report.json").write_text(json.dumps(report, indent=2))
