"""Transfer the study rig's surface weights to a separately licensed buffalo GLB."""
import bpy
import json
import sys
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

source, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
output.mkdir(parents=True, exist_ok=True)
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
original = bpy.data.objects["Domestic water buffalo | textured candidate"]
old = original.data
old.calc_loop_triangles()
verts = [v.co.copy() for v in old.vertices]
tris = [tuple(t.vertices) for t in old.loop_triangles]
tree = BVHTree.FromPolygons(verts, tris, all_triangles=True)
weights = [{g.group: g.weight for g in v.groups} for v in old.vertices]
group_names = [g.name for g in original.vertex_groups]
old_lo = Vector(tuple(min(v[i] for v in verts) for i in range(3)))
old_hi = Vector(tuple(max(v[i] for v in verts) for i in range(3)))

bpy.ops.object.select_all(action="DESELECT")
bpy.ops.import_scene.gltf(filepath=str(source))
objects = [o for o in bpy.context.selected_objects if o.type == "MESH"]
if len(objects) != 1:
    raise RuntimeError("Expected one static buffalo mesh")
animal = objects[0]
mesh = animal.data
mesh.transform(Matrix.Rotation(1.57079632679, 4, "Z") @ animal.matrix_world)
animal.parent = None
animal.matrix_world = Matrix.Identity(4)
lo = Vector(tuple(min(v.co[i] for v in mesh.vertices) for i in range(3)))
hi = Vector(tuple(max(v.co[i] for v in mesh.vertices) for i in range(3)))
scale = Vector(tuple((old_hi[i]-old_lo[i])/(hi[i]-lo[i]) for i in range(3)))
for v in mesh.vertices:
    v.co = Vector(tuple(old_lo[i] + (v.co[i]-lo[i])*scale[i] for i in range(3)))
mesh.update()
for name in group_names:
    animal.vertex_groups.new(name=name)
unit = [Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))]
distances = []
for v in mesh.vertices:
    point, normal, index, distance = tree.find_nearest(v.co)
    if index is None:
        raise RuntimeError("Surface transfer failed")
    distances.append(distance)
    ids = tris[index]
    bary = barycentric_transform(point, *(verts[i] for i in ids), *unit)
    values = {}
    for corner, vertex_id in enumerate(ids):
        for group, weight in weights[vertex_id].items():
            values[group] = values.get(group, 0) + max(0, bary[corner]) * weight
    strongest = sorted(values.items(), key=lambda item: item[1], reverse=True)[:4]
    total = sum(w for _, w in strongest)
    if total <= 0:
        raise RuntimeError("Unweighted transferred vertex")
    for group, weight in strongest:
        animal.vertex_groups[group].add([v.index], weight/total, "REPLACE")
modifier = animal.modifiers.new("Transferred quadruped rig", "ARMATURE")
modifier.object = arm
animal.parent = arm
animal.matrix_parent_inverse = arm.matrix_world.inverted()
animal.name = "Mint Asian buffalo | rig transfer study"
original.hide_render = True
original.hide_set(True)
for child in original.children:
    child.hide_render = True
    child.hide_set(True)
for track in arm.animation_data.nla_tracks:
    track.mute = True
run = next(t for t in arm.animation_data.nla_tracks if t.name == "Run_Gallop")
arm.animation_data.action = run.strips[0].action
scene = bpy.context.scene
bpy.ops.object.camera_add(location=(2.6, -4.2, 2.0))
camera = bpy.context.object
camera.rotation_euler = (Vector((0,0,.8))-camera.location).to_track_quat("-Z","Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 3.3
scene.camera = camera
scene.frame_set(6)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.resolution_percentage = 75
scene.render.filepath = str(output / "run-pose.png")
bpy.ops.render.render(write_still=True)
scene.frame_set(1)
scene.render.filepath = str(output / "neutral.png")
bpy.ops.render.render(write_still=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output / "rig-transfer-study.blend"))
(output / "transfer-report.json").write_text(json.dumps({
    "status": "Review only. Nearest-surface transfer may confuse adjacent limbs and horns.",
    "vertices": len(mesh.vertices), "maximumTransferDistanceM": max(distances),
    "meanTransferDistanceM": sum(distances)/len(distances), "scaleXYZ": list(scale),
}, indent=2))
