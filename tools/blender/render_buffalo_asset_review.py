"""Import and render a downloaded buffalo GLB for a repeatable visual review.

Usage: blender --background --python render_buffalo_asset_review.py -- input.glb output-dir
This is a review/inspection scene; it does not modify or promote the source asset.
"""
import bpy
import sys
from pathlib import Path
from mathutils import Vector


args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2:
    raise SystemExit("expected input GLB and output directory")
source = Path(args[0]).resolve()
out_dir = Path(args[1]).resolve()
out_dir.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 960
scene.render.resolution_y = 960
scene.render.resolution_percentage = 80
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.color_depth = '8'

bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [o for o in scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError("GLB imported without mesh objects")
corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
mins = Vector(tuple(min(p[i] for p in corners) for i in range(3)))
maxs = Vector(tuple(max(p[i] for p in corners) for i in range(3)))
center = (mins + maxs) * 0.5
dimensions = maxs - mins
radius = max(dimensions) * 0.5

world = bpy.data.worlds.new('Neutral studio world')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.16, 0.17, 0.18, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
scene.world = world

ground_mat = bpy.data.materials.new('Neutral matte review ground')
ground_mat.diffuse_color = (0.22, 0.23, 0.23, 1)
ground_mat.use_nodes = True
ground_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.22, 0.23, 0.23, 1)
ground_mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.78
bpy.ops.mesh.primitive_plane_add(size=max(dimensions.x, dimensions.y, dimensions.z) * 8,
                                 location=(center.x, center.y, mins.z - 0.015))
plane = bpy.context.object
plane.name = 'Review ground (not part of asset)'
plane.data.materials.append(ground_mat)

def area(name, location, energy, size, color):
    bpy.ops.object.light_add(type='AREA', location=location)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy = energy
    lamp.data.shape = 'DISK'
    lamp.data.size = size
    lamp.data.color = color
    lamp.rotation_euler = (Vector((center.x, center.y, center.z)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()

area('Large soft key', center + Vector((radius * 2.0, -radius * 2.7, radius * 3.0)), 950, radius * 2.1, (1.0, 0.91, 0.8))
area('Cool fill', center + Vector((-radius * 2.5, -radius * 0.8, radius * 1.6)), 650, radius * 2.4, (0.72, 0.83, 1.0))
area('Rim', center + Vector((radius * 0.3, radius * 2.4, radius * 2.4)), 1100, radius * 1.8, (1.0, 1.0, 1.0))

bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.ortho_scale = max(dimensions.x, dimensions.y, dimensions.z) * 1.72
camera.data.lens = 50

# Four neutral study angles avoid assuming the asset's forward-axis convention.
views = {
    'three_quarter_a': (1.8, -2.4, 1.05),
    'side_a': (0.0, -3.2, 0.18),
    'three_quarter_b': (-1.8, 2.4, 1.05),
    'front_or_rear': (3.2, 0.0, 0.12),
}
report = [f'source={source}', f'mesh_objects={len(meshes)}',
          f'bounds_xyz={tuple(round(v, 4) for v in dimensions)}',
          f'mesh_triangles={sum(len(o.data.polygons) for o in meshes)}']
materials = sorted({m.name for o in meshes for m in o.data.materials if m})
report.append(f'materials={materials}')
for view_name, direction in views.items():
    camera.location = center + Vector(direction).normalized() * radius * 4.0
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(out_dir / f'{view_name}.png')
    bpy.ops.render.render(write_still=True)
    report.append(f'render={scene.render.filepath}')

blend_path = out_dir / 'domestic_water_buffalo_review.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
report.append(f'blend={blend_path}')
(out_dir / 'inspection.txt').write_text('\n'.join(report) + '\n', encoding='utf-8')
print('\n'.join(report))
