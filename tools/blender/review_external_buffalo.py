"""Import an external GLB into an isolated scene and render neutral review views."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

source, output = [Path(p).resolve() for p in sys.argv[sys.argv.index('--') + 1:]]
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError('No meshes imported')
corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector(tuple(min(p[i] for p in corners) for i in range(3)))
hi = Vector(tuple(max(p[i] for p in corners) for i in range(3)))
center = (lo + hi) * .5
size = max(hi - lo)
print('EXTERNAL_BUFFALO_BOUNDS', tuple(lo), tuple(hi), 'triangles', sum(len(o.data.polygons) for o in meshes))
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1100, 820
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Review world')
scene.world.color = (.22, .22, .22)
bpy.ops.mesh.primitive_plane_add(size=size * 8, location=(center.x, center.y, lo.z - size * .005))
floor = bpy.context.object
mat = bpy.data.materials.new('Neutral ground')
mat.diffuse_color = (.19, .19, .19, 1)
floor.data.materials.append(mat)
for offset, power, area in [((2, -3, 4), 1100, 3), ((-3, -1, 2), 700, 3), ((1, 3, 3), 900, 2)]:
    bpy.ops.object.light_add(type='AREA', location=center + Vector(offset) * size / 3)
    light = bpy.context.object
    light.data.energy = power * (size / 3) ** 2
    light.data.shape = 'DISK'
    light.data.size = area * size / 3
    light.rotation_euler = (center - light.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.ortho_scale = size * 1.45
for name, direction in [('three_quarter', (1.3, -1.8, .8)), ('side', (0, -2.4, .45)), ('front', (2.4, 0, .45))]:
    camera.location = center + Vector(direction) * size
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(output / (name + '.png'))
    bpy.ops.render.render(write_still=True)
print('EXTERNAL_BUFFALO_REVIEW=RENDERED')
