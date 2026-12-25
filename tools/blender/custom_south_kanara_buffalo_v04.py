"""South Kanara buffalo proportion study v04. Internal prototype, not final art."""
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

hide = principled('South Kanara black hide | prototype PBR', (0.025, 0.027, 0.025), 0.70)
nodes = hide.node_tree.nodes
links = hide.node_tree.links
bsdf = nodes.get('Principled BSDF')
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 115.0
noise.inputs['Detail'].default_value = 2.2
noise.inputs['Roughness'].default_value = 0.72
bump = nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = 0.08
bump.inputs['Distance'].default_value = 0.006
links.new(noise.outputs['Fac'], bump.inputs['Height'])
links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
color_noise = nodes.new('ShaderNodeTexNoise')
color_noise.inputs['Scale'].default_value = 3.8
color_noise.inputs['Detail'].default_value = 3.0
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.2
ramp.color_ramp.elements[0].color = (0.009, 0.011, 0.010, 1)
ramp.color_ramp.elements[1].position = 0.82
ramp.color_ramp.elements[1].color = (0.043, 0.048, 0.045, 1)
links.new(color_noise.outputs['Fac'], ramp.inputs['Fac'])
links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
horn_mat = principled('Horn keratin', (0.16, 0.14, 0.105), 0.34)
hoof_mat = principled('Cloven hoof keratin', (0.035, 0.030, 0.026), 0.38)
eye_mat = principled('Eye wet dark brown', (0.018, 0.010, 0.006), 0.16)
nostril_mat = principled('Nostril and mouth recess', (0.012, 0.009, 0.008), 0.72)
lower_hair = principled('Pale brown-grey hair below knees | prototype', (0.13, 0.115, 0.095), 0.88)
hair_noise = lower_hair.node_tree.nodes.new('ShaderNodeTexNoise')
hair_noise.inputs['Scale'].default_value = 150.0
hair_bump = lower_hair.node_tree.nodes.new('ShaderNodeBump')
hair_bump.inputs['Strength'].default_value = 0.12
hair_bump.inputs['Distance'].default_value = 0.004
lower_hair.node_tree.links.new(hair_noise.outputs['Fac'], hair_bump.inputs['Height'])
lower_hair.node_tree.links.new(hair_bump.outputs['Normal'], lower_hair.node_tree.nodes.get('Principled BSDF').inputs['Normal'])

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

# X points toward the head, Y is lateral, Z is up. Adult male reference values
# are body length 1.245 m, withers height 1.190 m, and mean horn length 0.510 m.
# The fused masses preserve a medium barrel and smooth, sloped South Kanara shoulder.
hide_parts = [
    ellipsoid('Medium straight-backed barrel', (-0.20, 0, 0.81), (0.65, 0.355, 0.36), hide, 64, 40),
    ellipsoid('Deep chest', (0.29, 0, 0.79), (0.39, 0.37, 0.40), hide),
    ellipsoid('Long sloped shoulder', (0.19, 0, 0.99), (0.47, 0.335, 0.255), hide),
    ellipsoid('Long neck', (0.65, 0, 0.99), (0.34, 0.255, 0.33), hide),
    ellipsoid('Moderate dewlap', (0.56, 0, 0.73), (0.23, 0.24, 0.28), hide),
    ellipsoid('Long broad-foreheaded skull', (0.95, 0, 1.075), (0.275, 0.225, 0.225), hide),
    ellipsoid('Muzzle and nose pad', (1.205, 0, 0.99), (0.225, 0.205, 0.155), hide),
]
for side in (-1, 1):
    for front, x in ((True, 0.33), (False, -0.59)):
        label = 'Front' if front else 'Hind'
        # Strong, grounded upper limbs overlap the torso and narrow toward the joints.
        hide_parts.append(ellipsoid(f'{label} upper limb {side}', (x, side*0.235, 0.445),
                                    ((0.19 if front else 0.18), 0.145, 0.31 if front else 0.29), hide))

bpy.ops.object.select_all(action='DESELECT')
for o in hide_parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = hide_parts[0]
bpy.ops.object.join()
body = bpy.context.object
body.name = 'South Kanara buffalo | fused proportion base v04'
remesh = body.modifiers.new('Fuse anatomy masses', 'REMESH')
remesh.mode = 'VOXEL'
remesh.voxel_size = 0.014
remesh.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier=remesh.name)
smooth = body.modifiers.new('Relax fused surface', 'SMOOTH')
smooth.factor = 1.15
smooth.iterations = 7
bpy.ops.object.modifier_apply(modifier=smooth.name)
sub = body.modifiers.new('Sculpt preview subdivision', 'SUBSURF')
sub.levels = 1
body['prototype_status'] = 'INTERNAL SCULPT BASE ONLY — NOT PRODUCTION ART'
body['species_target'] = 'South Kanara / Kanara buffalo (domestic Bubalus bubalis)'
body['source_measurements'] = 'Kathiravan et al. 2008: adult male means: body length 1.245 m, withers 1.190 m, horn 0.510 m'
body['reference'] = 'Textual morphometry only; FAO Animal Genetic Resources Information 43 (2008); see project review record'

# Short dark cannons and split hooves remain separate so the sculpt base has
# recognizable pastern/hoof anatomy and can later be rigged by limb groups.
for side in (-1, 1):
    for front, x in ((True, 0.33), (False, -0.59)):
        label = 'Front' if front else 'Hind'
        ellipsoid(f'{label} lower-leg hair {side}', (x+0.015, side*0.235, 0.225), (0.105, 0.105, 0.185), lower_hair, 32, 20)
        ellipsoid(f'{label} cannon {side}', (x+0.015, side*0.235, 0.245), (0.075, 0.078, 0.15), hide, 32, 20)
        for half in (-1, 1):
            ellipsoid(f'{label} split hoof {side} {half}', (x+0.045, side*0.235+half*0.048, 0.075),
                      (0.105, 0.052, 0.067), hoof_mat, 28, 18)

# South Kanara horns are flat/corrugated and sweep backward, outward, then down.
# These curves are kept near the published adult male mean of 0.51 m.
for side in (-1, 1):
    ellipsoid(f'Horn boss {side}', (0.91, side*0.17, 1.225), (0.105, 0.095, 0.085), hide)
    tapered_curve(f'Buffalo horn {side}', [
        (0.92, side*0.18, 1.24), (0.91, side*0.31, 1.29),
        (0.80, side*0.46, 1.28), (0.64, side*0.52, 1.18),
        (0.52, side*0.46, 1.04)], horn_mat, 0.042, [1.0, 0.90, 0.70, 0.38, 0.015])
    # Fine raised keratin rings at the horn base suggest the documented ridges.
    for j, (x, y, z, radius) in enumerate([(0.908, side*0.245, 1.267, .070), (0.883, side*0.292, 1.281, .064)]):
        ring = ellipsoid(f'Horn corrugation {side} {j}', (x,y,z), (0.055, radius, radius), horn_mat, 20, 12)
    # Eyes sit on the sides of the skull with a raised lid rim.
    ellipsoid(f'Eye socket ridge {side}', (1.012, side*0.205, 1.115), (0.070, 0.030, 0.052), hide, 32, 20)
    ellipsoid(f'Eye {side}', (1.027, side*0.228, 1.117), (0.027, 0.018, 0.025), eye_mat, 28, 18)
    # Moderately long erect ears.
    ear = ellipsoid(f'Erect pinna {side}', (0.77, side*0.31, 1.205), (0.16, 0.095, 0.055), hide)
    ear.rotation_euler[0] = side * 0.18
    # Nostrils sit on the broad front of the nose pad.
    ellipsoid(f'Nostril {side}', (1.405, side*0.105, 1.035), (0.015, 0.031, 0.024), nostril_mat, 20, 12)

# Side mouth crease and thin flexible tail with a black switch.
for side in (-1, 1):
    tapered_curve(f'Mouth crease {side}', [(1.05,side*.205,.888),(1.18,side*.198,.866),(1.31,side*.16,.89)], nostril_mat, 0.006)
tapered_curve('Flexible tail', [(-0.78,0,0.83),(-0.92,0.01,0.60),(-0.91,0.02,0.34),(-0.82,0.025,0.16)], hide, 0.018, [1,0.82,0.55,0.35])
ellipsoid('Black tail switch', (-0.82,0.025,0.15), (0.035,0.038,0.09), nostril_mat, 24, 16)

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
bpy.ops.object.camera_add(location=(2.55,3.15,2.05))
camera = bpy.context.object
camera.data.lens = 40
camera.rotation_euler = (Vector((0.08,0,0.78))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera = camera
for name, loc, energy, size in [('Key', (1.0,3.2,2.8), 80, 2.5), ('Fill', (2.0,-3.0,1.9), 32, 3.0), ('Rim', (-2.5,0.2,2.4), 58, 2.0)]:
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
print('REFERENCE=South Kanara male mean length 1.245m, withers 1.190m, horns 0.510m; v04 render changes narrower horns, wider framing, lower studio light (Kathiravan et al. 2008)')
print('STATUS=proportion study prototype only; no rig, animation, topology/art acceptance, or Unity integration')

