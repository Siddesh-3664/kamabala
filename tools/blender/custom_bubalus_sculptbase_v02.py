"""Reference-informed domestic Bubalus sculpt base. Internal prototype, not final art."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[-1]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def principled(name, color, roughness, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Metallic'].default_value = metallic
    return m

hide = principled('Dark slate hide | prototype PBR', (0.075, 0.082, 0.079), 0.62)
nodes = hide.node_tree.nodes
links = hide.node_tree.links
bsdf = nodes.get('Principled BSDF')
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 115.0
noise.inputs['Detail'].default_value = 2.2
noise.inputs['Roughness'].default_value = 0.72
bump = nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = 0.11
bump.inputs['Distance'].default_value = 0.012
links.new(noise.outputs['Fac'], bump.inputs['Height'])
links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
color_noise = nodes.new('ShaderNodeTexNoise')
color_noise.inputs['Scale'].default_value = 3.8
color_noise.inputs['Detail'].default_value = 3.0
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.2
ramp.color_ramp.elements[0].color = (0.040, 0.047, 0.045, 1)
ramp.color_ramp.elements[1].position = 0.82
ramp.color_ramp.elements[1].color = (0.105, 0.116, 0.111, 1)
links.new(color_noise.outputs['Fac'], ramp.inputs['Fac'])
links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
horn_mat = principled('Horn keratin', (0.16, 0.14, 0.105), 0.34)
hoof_mat = principled('Cloven hoof keratin', (0.035, 0.030, 0.026), 0.38)
eye_mat = principled('Eye wet dark brown', (0.018, 0.010, 0.006), 0.16)
nostril_mat = principled('Nostril and mouth recess', (0.012, 0.009, 0.008), 0.72)

def ellipsoid(name, loc, scale, mat, seg=40, rings=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def tapered_curve(name, points, material, depth, radii=None):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.resolution_u = 20
    c.bevel_depth = depth
    c.bevel_resolution = 5
    sp = c.splines.new('BEZIER')
    sp.bezier_points.add(len(points)-1)
    for i, (bp, co) in enumerate(zip(sp.bezier_points, points)):
        bp.co = co
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
        if radii:
            bp.radius = radii[i]
    o = bpy.data.objects.new(name, c)
    scene.collection.objects.link(o)
    c.materials.append(material)
    return o

# X points toward the head, Y is lateral, Z is up. The fused hide masses create
# a continuous sculptable torso, hump, neck, head and attached upper limbs.
hide_parts = [
    ellipsoid('Barrel ribcage', (-0.05, 0, 1.11), (1.02, 0.48, 0.53), hide, 64, 40),
    ellipsoid('Deep forechest', (0.52, 0, 1.10), (0.59, 0.51, 0.64), hide),
    ellipsoid('Shoulder rise', (0.20, 0, 1.49), (0.61, 0.45, 0.39), hide),
    ellipsoid('Withers and neck', (0.78, 0, 1.35), (0.49, 0.36, 0.49), hide),
    ellipsoid('Long buffalo head', (1.15, 0, 1.53), (0.43, 0.315, 0.32), hide),
    ellipsoid('Broad nose bridge', (1.43, 0, 1.43), (0.31, 0.295, 0.245), hide),
]
for side in (-1, 1):
    for front, x in ((True, 0.57), (False, -0.68)):
        label = 'Front' if front else 'Hind'
        # Large upper limb masses overlap the barrel/chest, avoiding the
        # disconnected capsule look of the first blockout.
        hide_parts.append(ellipsoid(f'{label} upper limb {side}', (x, side*0.31, 0.65),
                                    ((0.245 if front else 0.225), 0.19, 0.49 if front else 0.43), hide))

bpy.ops.object.select_all(action='DESELECT')
for o in hide_parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = hide_parts[0]
bpy.ops.object.join()
body = bpy.context.object
body.name = 'Bubalus bubalis | fused sculpt base v02'
remesh = body.modifiers.new('Fuse anatomy masses', 'REMESH')
remesh.mode = 'VOXEL'
remesh.voxel_size = 0.022
remesh.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier=remesh.name)
smooth = body.modifiers.new('Relax fused surface', 'SMOOTH')
smooth.factor = 1.15
smooth.iterations = 7
bpy.ops.object.modifier_apply(modifier=smooth.name)
sub = body.modifiers.new('Sculpt preview subdivision', 'SUBSURF')
sub.levels = 1
body['prototype_status'] = 'INTERNAL SCULPT BASE ONLY — NOT PRODUCTION ART'
body['species_target'] = 'Bubalus bubalis (domestic Indian water buffalo reference proportions)'
body['reference'] = 'CC0 reference photo: Anutosh Deb, local provenance in S03-T01/references'

# Short dark cannons and split hooves remain separate so the sculpt base has
# recognizable pastern/hoof anatomy and can later be rigged by limb groups.
for side in (-1, 1):
    for front, x in ((True, 0.57), (False, -0.68)):
        label = 'Front' if front else 'Hind'
        ellipsoid(f'{label} cannon {side}', (x+0.015, side*0.31, 0.245), (0.122, 0.119, 0.27), hide, 32, 20)
        for half in (-1, 1):
            ellipsoid(f'{label} split hoof {side} {half}', (x+0.065, side*0.31+half*0.064, 0.073),
                      (0.145, 0.064, 0.082), hoof_mat, 28, 18)

# Broad lateral horns sweep outward then rise and turn subtly inward, rather
# than the short pointed horns in the original toy-like base.
for side in (-1, 1):
    ellipsoid(f'Horn boss {side}', (1.00, side*0.235, 1.755), (0.17, 0.15, 0.14), hide)
    tapered_curve(f'Buffalo horn {side}', [
        (1.00, side*0.25, 1.78), (0.97, side*0.49, 1.82),
        (0.91, side*0.72, 1.94), (0.94, side*0.83, 2.13),
        (1.08, side*0.79, 2.30)], horn_mat, 0.135, [1.0, 0.90, 0.68, 0.38, 0.015])
    # Eyes sit on the sides of the skull with a raised lid rim.
    ellipsoid(f'Eye socket ridge {side}', (1.25, side*0.292, 1.605), (0.115, 0.048, 0.085), hide, 32, 20)
    ellipsoid(f'Eye {side}', (1.279, side*0.329, 1.61), (0.052, 0.027, 0.047), eye_mat, 28, 18)
    ellipsoid(f'Eye catchlight {side}', (1.292, side*0.352, 1.627), (0.012, 0.008, 0.012), principled(f'Catchlight {side}', (0.42,0.39,0.32), 0.12), 12, 8)
    # Wide, slightly drooping pinnae.
    ear = ellipsoid(f'Pinna {side}', (0.91, side*0.49, 1.68), (0.22, 0.16, 0.085), hide)
    ear.rotation_euler[0] = side * 0.12
    # Nostrils are small dark openings on the front-facing muzzle plane.
    ellipsoid(f'Nostril {side}', (1.654, side*0.158, 1.471), (0.018, 0.047, 0.034), nostril_mat, 20, 12)

# Mouth seam and a short, bushy tail tuft.
tapered_curve('Mouth crease', [(1.60,-0.19,1.285),(1.69,0,1.27),(1.60,0.19,1.285)], nostril_mat, 0.009)
tapered_curve('Tail', [(-0.92,0,1.28),(-1.10,0.015,0.99),(-1.18,0.025,0.67),(-1.12,0.03,0.50)], hide, 0.031, [1,0.86,0.58,0.38])
ellipsoid('Tail tuft', (-1.115,0.03,0.48), (0.048,0.052,0.12), hide, 24, 16)

# Ground, neutral studio world, soft key and broad fill for an inspectable turntable.
ground = principled('Neutral studio ground', (0.115, 0.125, 0.12), 0.82)
ellipsoid('Temporary render ground', (0,0,-0.075), (200,200,0.1), ground, 32, 16)
scene.world = bpy.data.worlds.new('Neutral studio world')
scene.world.color = (0.16,0.16,0.16)
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 48
scene.render.resolution_x = 1200
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out.with_suffix('.png'))
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
bpy.ops.object.camera_add(location=(3.45,3.65,2.75))
camera = bpy.context.object
camera.data.lens = 54
camera.rotation_euler = (Vector((0.05,0,1.10))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera = camera
for name, loc, energy, size in [('Key', (1.0,3.6,4.2), 1150, 3.0), ('Fill', (2.0,-3.5,2.7), 520, 3.4), ('Rim', (-3.0,0.2,3.2), 900, 2.5)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy = energy
    lamp.data.shape = 'DISK'
    lamp.data.size = size
    lamp.rotation_euler = (Vector((0,0,1.0))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene.render.image_settings.color_mode = 'RGBA'
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.wm.save_as_mainfile(filepath=str(out))
bpy.ops.render.render(write_still=True)
mesh = body.data
print(f'BLEND={out}')
print(f'RENDER={out.with_suffix(".png")}')
print(f'BODY_VERTICES={len(mesh.vertices)} BODY_POLYGONS={len(mesh.polygons)}')
print('STATUS=prototype sculpt base only; no rig, animation, topology/art acceptance, or Unity integration')
