"""Reference-proportion sculptable Bubalus bubalis blockout; prototype only."""
import bpy, sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def uv(name, loc, scale, mat, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

hide = bpy.data.materials.new('Dark charcoal hide | PBR blockout')
hide.diffuse_color = (0.045, 0.052, 0.05, 1)
hide.use_nodes = True
hide.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.035, 0.043, 0.04, 1)
hide.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = 0.48
horn = bpy.data.materials.new('Keratin horn')
horn.diffuse_color = (0.16, 0.145, 0.11, 1)
horn.use_nodes = True
horn.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.12, 0.1, 0.07, 1)
hoof = bpy.data.materials.new('Hoof keratin')
hoof.diffuse_color = (0.025, 0.022, 0.02, 1)

# X longitudinal, Y width, Z height; shoulder target about 1.25 m.
body = uv('Torso sculpt base', (0, 0, 1.18), (1.03, 0.47, 0.57), hide, 48, 32)
uv('Deep chest', (0.57, 0, 1.13), (0.57, 0.49, 0.65), hide)
uv('Shoulder hump', (0.2, 0, 1.59), (0.52, 0.47, 0.39), hide)
uv('Neck', (0.79, 0, 1.38), (0.39, 0.36, 0.55), hide)
uv('Head', (1.12, 0, 1.59), (0.43, 0.32, 0.36), hide)
uv('Muzzle', (1.43, 0, 1.43), (0.27, 0.28, 0.22), hide)

for side in (-1, 1):
    uv(f'Ear {side}', (1.02, side * 0.36, 1.71), (0.24, 0.19, 0.1), hide)
    curve = bpy.data.curves.new(f'HornCurve {side}', 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 24
    curve.bevel_depth = 0.075
    curve.bevel_resolution = 4
    spline = curve.splines.new('BEZIER')
    spline.bezier_points.add(3)
    points = [(0.98, side * 0.22, 1.83), (1.02, side * 0.48, 1.88), (1.18, side * 0.67, 2.08), (1.37, side * 0.61, 2.28)]
    for p, co in zip(spline.bezier_points, points):
        p.co = co
        p.handle_left_type = 'AUTO'
        p.handle_right_type = 'AUTO'
    spline.bezier_points[-1].radius = 0.08
    horn_obj = bpy.data.objects.new(f'Horn {side}', curve)
    scene.collection.objects.link(horn_obj)
    curve.materials.append(horn)
    for front, x in ((True, 0.62), (False, -0.68)):
        uv(f'{"Front" if front else "Hind"} upper {side}', (x, side * 0.30, 0.68), (0.22, 0.18, 0.48 if front else 0.43), hide)
        uv(f'{"Front" if front else "Hind"} cannon {side}', (x + 0.03, side * 0.30, 0.25), (0.105, 0.11, 0.28), hide)
        uv(f'Hoof {front} {side}', (x + 0.07, side * 0.30, 0.075), (0.15, 0.13, 0.09), hoof, 24, 16)
    uv(f'Eye socket {side}', (1.25, side * 0.282, 1.68), (0.07, 0.035, 0.065), horn, 20, 12)
    uv(f'Eye {side}', (1.26, side * 0.31, 1.685), (0.026, 0.018, 0.027), hoof, 16, 10)

tail_curve = bpy.data.curves.new('TailCurve', 'CURVE')
tail_curve.dimensions = '3D'
tail_curve.bevel_depth = 0.035
tail_curve.bevel_resolution = 3
spline = tail_curve.splines.new('BEZIER')
spline.bezier_points.add(2)
for p, co in zip(spline.bezier_points, [(-0.9, 0, 1.36), (-1.15, 0, 1.02), (-1.25, 0, 0.62)]):
    p.co = co
    p.handle_left_type = 'AUTO'
    p.handle_right_type = 'AUTO'
tail = bpy.data.objects.new('Tail', tail_curve)
scene.collection.objects.link(tail)
tail_curve.materials.append(hide)

organic = [o for o in scene.objects if o.type == 'MESH' and o.name in {'Torso sculpt base', 'Deep chest', 'Shoulder hump', 'Neck', 'Head', 'Muzzle'}]
bpy.ops.object.select_all(action='DESELECT')
for obj in organic:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = 'Bubalus bubalis | sculpt base'
body.modifiers.new('Sculpt smoothing', 'SUBSURF').levels = 1
body['prototype_status'] = 'INTERNAL BLOCKOUT ONLY'
body['species_target'] = 'Bubalus bubalis'

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 900
scene.render.resolution_y = 700
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (0.12, 0.12, 0.12)
bpy.ops.object.camera_add(location=(3.6, 3.5, 2.9))
camera = bpy.context.object
scene.camera = camera
target = Vector((0, 0, 1.15))
camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(2, 3, 4))
bpy.context.object.data.energy = 1400
bpy.context.object.data.shape = 'DISK'
bpy.context.object.data.size = 4
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out.with_suffix('.png'))
bpy.ops.wm.save_as_mainfile(filepath=str(out))
bpy.ops.render.render(write_still=True)
print(f'blend={out}')
print(f'render={out.with_suffix(".png")}')
print(f'objects={len(scene.objects)}')
