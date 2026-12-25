import bpy, sys
from pathlib import Path
from mathutils import Vector

src = Path(sys.argv[-1]).resolve()
out = src.parent / 'asian-water-buffalo-review.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in meshes:
    if o.active_material:
        o.active_material.diffuse_color = (0.08, 0.09, 0.085, 1.0)

bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
plane = bpy.context.object
mat = bpy.data.materials.new('Wet Mud Review')
mat.diffuse_color = (0.12, 0.065, 0.035, 1)
plane.data.materials.append(mat)

bpy.ops.object.camera_add(location=(3.6, 2.0, 3.2))
cam = bpy.context.object
bpy.context.scene.camera = cam
target = Vector((0, 0.65, 0.0))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.light_add(type='AREA', location=(2.0, 4.0, 4.0))
bpy.context.object.data.energy = 1200
bpy.context.object.data.shape = 'DISK'
bpy.context.object.data.size = 4
bpy.ops.object.light_add(type='AREA', location=(-3.0, 1.0, 2.0))
bpy.context.object.data.energy = 500
bpy.context.object.data.size = 3

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 900
scene.render.resolution_y = 700
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out)
scene.world = bpy.data.worlds.new('Review World')
scene.world.color = (0.035, 0.05, 0.06)
bpy.ops.render.render(write_still=True)
print(f'render={out}')
