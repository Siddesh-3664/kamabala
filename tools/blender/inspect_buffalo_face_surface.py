"""Render a coordinate grid on the source buffalo face for anatomical placement."""
import bpy
from mathutils import Vector
from pathlib import Path
import sys

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
body = bpy.data.objects["Domestic water buffalo | textured candidate"]
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
arm.data.pose_position = "REST"
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
evaluated = body.evaluated_get(deps)
red = bpy.data.materials.new("Surface probe")
red.diffuse_color = (1, .03, .01, 1)
red.use_nodes = True
red.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (1, .03, .01, 1)
for x in (.55, .65, .75, .85):
    for z in (1.12, 1.20, 1.28, 1.36):
        hit, pos, normal, _ = evaluated.ray_cast(Vector((x, 2, z)), Vector((0, -1, 0)))
        if hit:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.009, location=pos + normal*.005)
            bpy.context.object.data.materials.append(red)
scene.camera.location = (0.45, 3.0, 1.35)
scene.camera.rotation_euler = (Vector((.65, 0, 1.20)) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = .9
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 900
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.filepath = str(out / "eye-grid.png")
bpy.ops.render.render(write_still=True)
