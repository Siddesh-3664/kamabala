"""Render non-destructive darker-hide material variants of the CC0 buffalo rig.

Usage:
  blender --background source.blend --python create_buffalo_dark_coat_variant.py -- output_dir

This only edits the loaded in-memory copy and writes a new review .blend.
The licensed source and the user's open Blender session are not touched.
"""
import bpy
import json
import sys
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 1:
    raise SystemExit('expected one output directory')
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
mesh = bpy.data.objects.get('Domestic water buffalo | textured candidate')
if not mesh or mesh.type != 'MESH':
    raise RuntimeError('expected the preserved domestic buffalo candidate mesh')

materials = []
for slot in mesh.material_slots:
    if slot.material and slot.material.use_nodes:
        material = slot.material.copy()
        material.name = slot.material.name + ' | South Kanara dark hide study'
        slot.material = material
        materials.append(material)
if not materials:
    raise RuntimeError('no node materials found on the candidate mesh')

controls = []
report = {'source_blend': bpy.data.filepath, 'materials': [], 'renders': []}
for mat in materials:
    tree = mat.node_tree
    principled_nodes = [n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED']
    for bsdf in principled_nodes:
        base = bsdf.inputs.get('Base Color')
        if not base:
            continue
        incoming = list(base.links)
        if not incoming:
            continue
        # Animal skin and horn are dielectrics. The source glTF ORM can carry
        # a metallic channel, so force the review material to a nonmetal.
        metallic = bsdf.inputs.get('Metallic')
        if metallic:
            for link in list(metallic.links):
                tree.links.remove(link)
            metallic.default_value = 0.0
        specular = bsdf.inputs.get('Specular IOR Level')
        if specular:
            specular.default_value = 0.35
        coat = bsdf.inputs.get('Coat Weight')
        if coat:
            coat.default_value = 0.04
        coat_roughness = bsdf.inputs.get('Coat Roughness')
        if coat_roughness:
            coat_roughness.default_value = 0.30
        # Add a fine skin surface over the original normal map. This is a
        # Blender review shader; a Unity texture bake is required before export.
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.label = 'Fine hide grain (review only)'
        noise.inputs['Scale'].default_value = 180.0
        noise.inputs['Detail'].default_value = 2.0
        noise.inputs['Roughness'].default_value = 0.65
        rough = bsdf.inputs.get('Roughness')
        if rough:
            for link in list(rough.links):
                tree.links.remove(link)
            remap = tree.nodes.new('ShaderNodeMapRange')
            remap.inputs['From Min'].default_value = 0.0
            remap.inputs['From Max'].default_value = 1.0
            remap.inputs['To Min'].default_value = 0.42
            remap.inputs['To Max'].default_value = 0.68
            tree.links.new(noise.outputs['Fac'], remap.inputs['Value'])
            tree.links.new(remap.outputs['Result'], rough)
        normal = bsdf.inputs.get('Normal')
        if normal:
            previous_normal = normal.links[0].from_socket if normal.links else None
            for link in list(normal.links):
                tree.links.remove(link)
            bump = tree.nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value = 0.22
            bump.inputs['Distance'].default_value = 0.004
            tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
            if previous_normal:
                tree.links.new(previous_normal, bump.inputs['Normal'])
            tree.links.new(bump.outputs['Normal'], normal)
        source = incoming[0].from_socket
        old_node = incoming[0].from_node
        tree.links.remove(incoming[0])
        hue = tree.nodes.new('ShaderNodeHueSaturation')
        hue.name = 'Kambala dark hide value study'
        hue.label = 'Hide value study (non-destructive source texture)'
        hue.location = (old_node.location.x + 260, old_node.location.y)
        hue.inputs['Value'].default_value = 0.48
        tree.links.new(source, hue.inputs['Color'])
        tree.links.new(hue.outputs['Color'], base)
        controls.append(hue.inputs['Value'])
        report['materials'].append({
            'material': mat.name,
            'original_base_color_source': old_node.name,
            'operation': 'HueSaturation value multiplication, nonmetal dielectric, variable roughness and fine grain bump; original albedo and normal retained',
        })
if not controls:
    raise RuntimeError('no Principled BSDF base-color image links found')

scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.engine = 'BLENDER_EEVEE'
scene.camera.data.lens = 55

for value, name in [(0.12, 'grain_hide_value_012'), (0.04, 'grain_hide_value_004')]:
    for control in controls:
        control.default_value = value
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
    report['renders'].append({'file': name + '.png', 'value': value})

for control in controls:
    control.default_value = 0.08
report['saved_variant_value'] = 0.08
report['mesh_vertices'] = len(mesh.data.vertices)
report['mesh_triangles'] = sum(len(poly.vertices) - 2 for poly in mesh.data.polygons)
report['armature_present'] = any(o.type == 'ARMATURE' for o in bpy.context.scene.objects)
blend = out / 'domestic_buffalo_dark_coat_variant.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
(out / 'dark-coat-material-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('DARK_COAT_VARIANT_RESULT=' + json.dumps(report, sort_keys=True))
