"""Bake an isolated regional PBR study to portable 1K texture maps.

Usage: blender -b source.blend -P bake_buffalo_regional_pbr.py -- output_dir
The original source is never overwritten. Masks are spatial approximations
for review and must be visually checked before use in a game.
"""
import bpy
import json
import sys
from pathlib import Path

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
obj = bpy.data.objects.get('Domestic water buffalo | textured candidate')
if not obj or obj.type != 'MESH' or not obj.data.uv_layers.active:
    raise RuntimeError('expected a UV mapped domestic buffalo candidate')
if len(obj.material_slots) != 1 or not obj.material_slots[0].material:
    raise RuntimeError('expected one source material')

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)

# Point-domain colors interpolate over the original UV-mapped surface.
regions = obj.data.color_attributes.new(name='KambalaRegionMask', type='FLOAT_COLOR', domain='POINT')
for v in obj.data.vertices:
    p = obj.matrix_world @ v.co
    horn = smooth(1.33, 1.44, p.z) * smooth(.10, .23, abs(p.y)) * smooth(.14, .35, p.x)
    hoof = 1.0 - smooth(.10, .19, p.z)
    muzzle = smooth(.84, .94, p.x) * (1.0 - smooth(1.25, 1.36, p.z))
    regions.data[v.index].color = (horn, hoof, muzzle, 1.0)

for arm in (o for o in scene.objects if o.type == 'ARMATURE'):
    arm.data.pose_position = 'REST'
mat = obj.material_slots[0].material.copy()
mat.name = 'Regional buffalo PBR bake study'
obj.material_slots[0].material = mat
tree = mat.node_tree
nodes, links = tree.nodes, tree.links
bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
source_color = bsdf.inputs['Base Color'].links[0].from_socket

def disconnect(socket):
    for link in list(socket.links):
        links.remove(link)

def mix_color(factor, a, b, label):
    n = nodes.new('ShaderNodeMixRGB')
    n.label = label
    links.new(factor, n.inputs[0])
    links.new(a, n.inputs[1])
    n.inputs[2].default_value = (*b, 1.0)
    return n.outputs['Color']

hide = nodes.new('ShaderNodeHueSaturation')
hide.label = 'Dark hide albedo'
hide.inputs['Value'].default_value = .08
links.new(source_color, hide.inputs['Color'])
mask = nodes.new('ShaderNodeVertexColor')
mask.layer_name = regions.name
split = nodes.new('ShaderNodeSeparateColor')
links.new(mask.outputs['Color'], split.inputs['Color'])
color = mix_color(split.outputs['Red'], hide.outputs['Color'], (.055, .041, .028), 'Horn')
color = mix_color(split.outputs['Green'], color, (.025, .020, .016), 'Hoof')
color = mix_color(split.outputs['Blue'], color, (.030, .022, .020), 'Muzzle')
disconnect(bsdf.inputs['Base Color'])
links.new(color, bsdf.inputs['Base Color'])
disconnect(bsdf.inputs['Metallic'])
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Specular IOR Level'].default_value = .35
bsdf.inputs['Coat Weight'].default_value = .04
bsdf.inputs['Coat Roughness'].default_value = .30

noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 180.0
noise.inputs['Detail'].default_value = 2.0
noise.inputs['Roughness'].default_value = .65
remap = nodes.new('ShaderNodeMapRange')
remap.inputs['To Min'].default_value = .42
remap.inputs['To Max'].default_value = .68
links.new(noise.outputs['Fac'], remap.inputs['Value'])
roughness = mix_color(split.outputs['Red'], remap.outputs['Result'], (.42, .42, .42), 'Horn roughness')
roughness = mix_color(split.outputs['Green'], roughness, (.50, .50, .50), 'Hoof roughness')
roughness = mix_color(split.outputs['Blue'], roughness, (.29, .29, .29), 'Muzzle roughness')
disconnect(bsdf.inputs['Roughness'])
links.new(roughness, bsdf.inputs['Roughness'])
normal_input = bsdf.inputs['Normal']
old_normal = normal_input.links[0].from_socket if normal_input.links else None
disconnect(normal_input)
bump = nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = .22
bump.inputs['Distance'].default_value = .004
links.new(noise.outputs['Fac'], bump.inputs['Height'])
if old_normal:
    links.new(old_normal, bump.inputs['Normal'])
links.new(bump.outputs['Normal'], normal_input)

# Bake only the selected mesh; keep UVs and source rig in the saved study.
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
scene.render.engine = 'CYCLES'
scene.cycles.samples = 1
scene.render.bake.margin = 12
scene.render.bake.use_clear = True
scene.render.bake.use_selected_to_active = False
target = nodes.new('ShaderNodeTexImage')
emit = nodes.new('ShaderNodeEmission')
maps = []
def bake_image(name, colorspace, bake_type, socket=None):
    image = bpy.data.images.new(name, width=1024, height=1024, alpha=False)
    image.colorspace_settings.name = colorspace
    target.image = image
    if socket:
        disconnect(emit.inputs['Color'])
        links.new(socket, emit.inputs['Color'])
        disconnect(output.inputs['Surface'])
        links.new(emit.outputs['Emission'], output.inputs['Surface'])
    else:
        disconnect(output.inputs['Surface'])
        links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    for n in nodes:
        n.select = False
    target.select = True
    nodes.active = target
    bpy.ops.object.bake(type=bake_type)
    path = out / (name + '.png')
    image.filepath_raw = str(path)
    image.file_format = 'PNG'
    image.save()
    maps.append({'file': path.name, 'type': bake_type, 'size': [1024, 1024], 'colorspace': colorspace})

bake_image('Buffalo_Regional_BaseColor', 'sRGB', 'EMIT', color)
bake_image('Buffalo_Regional_Roughness', 'Non-Color', 'EMIT', roughness)
bake_image('Buffalo_Regional_Normal', 'Non-Color', 'NORMAL')
disconnect(output.inputs['Surface'])
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
report = {'source_blend': bpy.data.filepath, 'maps': maps, 'mask_method': 'approximate spatial vertex masks',
          'status': 'review only; region boundaries and normal bake require visual inspection'}
(out / 'regional-pbr-bake-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('BUFFALO_REGIONAL_BAKE_RESULT=' + json.dumps(report))
