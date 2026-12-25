"""Build a separate eye and eyelid study on the preserved domestic buffalo rig."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import barycentric_transform, closest_point_on_tri

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
body = bpy.data.objects["Domestic water buffalo | textured candidate"]
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
arm.data.pose_position = "REST"
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
surface = body.evaluated_get(bpy.context.evaluated_depsgraph_get())

def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return mat

lid = body.data.materials[0]
eye = material("Buffalo_Corneal_Brown", (.026, .013, .006), .20)
pupil = material("Buffalo_Pupil", (.005, .004, .003), .14)

def surface_point(x, z, side):
    hit, p, normal, face = surface.ray_cast(Vector((x, side * 2, z)), Vector((0, -side, 0)))
    if not hit:
        raise RuntimeError(f"Eye surface missed at {x}, {z}, side {side}")
    return p, normal, face

def source_uv(point, face_index):
    poly = body.data.polygons[face_index]
    loops = list(poly.loop_indices)
    uv = body.data.uv_layers.active.data
    best, best_distance = None, float("inf")
    for k in range(1, len(loops) - 1):
        tri = (loops[0], loops[k], loops[k+1])
        coords = [body.data.vertices[body.data.loops[i].vertex_index].co for i in tri]
        nearest = closest_point_on_tri(point, *coords)
        distance = (nearest - point).length_squared
        if distance < best_distance:
            uv_coords = [Vector((uv[i].uv.x, uv[i].uv.y, 0)) for i in tri]
            best = barycentric_transform(nearest, *coords, *uv_coords)
            best_distance = distance
    return best

def create_patch(name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    group = obj.vertex_groups.new(name="head")
    group.add(list(range(len(verts))), 1, "REPLACE")
    modifier = obj.modifiers.new("Head deformation", "ARMATURE")
    modifier.object = arm
    obj.parent = arm
    return obj

def patch(side, rx, rz, radius_a, radius_b, depth_a, depth_b, name, mat):
    verts, faces, uvs = [], [], []
    segments, rings = 40, 4
    for r in range(rings + 1):
        t = r / rings
        radius = radius_a * (1-t) + radius_b * t
        depth = depth_a * (1-t) + depth_b * t
        for i in range(segments):
            angle = math.tau * i / segments
            x = .741 + rx * radius * math.cos(angle)
            z = 1.248 + rz * radius * math.sin(angle) - .08 * (x - .741)
            p, n, face = surface_point(x, z, side)
            verts.append(p + n * depth)
            uvs.append(source_uv(p, face))
    for r in range(rings):
        for i in range(segments):
            a, b = r*segments+i, r*segments+(i+1)%segments
            c, d = a+segments, b+segments
            face = (a, b, d, c)
            faces.append(tuple(reversed(face)) if side > 0 else face)
    obj = create_patch(name, verts, faces, mat)
    uv = obj.data.uv_layers.new(name="UVMap")
    for loop in obj.data.loops:
        value = uvs[loop.vertex_index]
        uv.data[loop.index].uv = (value.x, value.y)
    return obj

for side, label in ((1, "L"), (-1, "R")):
    patch(side, .024, .010, 1.25, .88, .0006, .0025, "Eyelid_" + label, lid)
    patch(side, .024, .010, .89, .42, .0026, .006, "Cornea_" + label, eye)
    patch(side, .024, .010, .43, .001, .0061, .007, "Pupil_" + label, pupil)

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1000, 700
scene.render.resolution_percentage = 100
for label, position, target, scale in (
    ("face-side", (.55, 3, 1.32), (.73, 0, 1.22), .85),
    ("face-quarter", (2.3, 2.5, 1.7), (.67, 0, 1.15), 1.55),
):
    camera = scene.camera
    camera.location = position
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = scale
    scene.render.filepath = str(out / (label + ".png"))
    bpy.ops.render.render(write_still=True)

arm.data.pose_position = "POSE"
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "buffalo-eye-study.blend"))
(out / "study.json").write_text(json.dumps({
    "source": "domestic-rig-proof-v15", "eye_center_xz": [.741, 1.248],
    "eye_radii_m": [.024, .010], "attachment_bone": "head",
    "status": "visual study, integration pending"
}, indent=2))
