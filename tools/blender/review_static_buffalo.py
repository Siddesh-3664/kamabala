"""Render a static buffalo GLB from several directions for anatomy review."""
import bpy
import json
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
source, output = Path(args[0]), Path(args[1])
output.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
points = [o.matrix_world @ Vector(p) for o in meshes for p in o.bound_box]
lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
center = (lo + hi) * .5
extent = hi - lo
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.resolution_percentage = 80
scene.world.color = (.35,.35,.35)
bpy.ops.mesh.primitive_plane_add(size=200, location=(center.x, center.y, lo.z-.015))
floor = bpy.context.object
mat = bpy.data.materials.new("Review floor")
mat.diffuse_color = (.20,.20,.19,1)
floor.data.materials.append(mat)
for location, energy, size in [((3,-4,6), 700, 5), ((-3,3,4), 450, 4)]:
    bpy.ops.object.light_add(type="AREA", location=center + Vector(location))
    bpy.context.object.data.energy = energy
    bpy.context.object.data.shape = "DISK"
    bpy.context.object.data.size = size
    bpy.context.object.rotation_euler = (center-bpy.context.object.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = max(extent) * 1.75
scene.camera = camera
long_axis = Vector((1,0,0)) if extent.x > extent.y else Vector((0,1,0))
side_axis = Vector((-long_axis.y, long_axis.x, 0))
for name, direction in [("side", side_axis*4 + Vector((0,0,.6))),
                        ("front", -long_axis*4 + Vector((0,0,.6))),
                        ("quarter", side_axis*3 - long_axis*2 + Vector((0,0,1.2))),
                        ("rear-quarter", side_axis*3 + long_axis*2 + Vector((0,0,1.2))),
                        ("rear", long_axis*4 + Vector((0,0,.6)))]:
    camera.location = center + direction
    camera.rotation_euler = (center-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath = str(output / (name + ".png"))
    bpy.ops.render.render(write_still=True)
report = {"source": str(source), "boundsBlender": list(extent),
          "meshes": [{"name": o.name, "vertices": len(o.data.vertices),
                      "triangles": sum(len(p.vertices)-2 for p in o.data.polygons),
                      "armatureModifiers": sum(m.type == "ARMATURE" for m in o.modifiers)}
                     for o in meshes],
          "images": [i.name for i in bpy.data.images if i.type == "IMAGE"]}
(output / "mesh-report.json").write_text(json.dumps(report, indent=2))
