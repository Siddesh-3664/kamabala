"""Derive a rig-preserving, textured human rigging candidate from the CC0 source."""
import bpy
import json
import math
import os
import sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) != 3:
    raise SystemExit('usage: blender --background --python prepare_jockey_candidate.py -- source.glb output_dir report.json')
source, output_dir, report_path = map(os.path.abspath, args)
os.makedirs(output_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
body = next((o for o in bpy.context.scene.objects if o.type == 'MESH' and len(o.vertex_groups) >= 50), None)
if body is None:
    raise RuntimeError('No skinned 53-bone human mesh found')
rig = next((m.object for m in body.modifiers if m.type == 'ARMATURE' and m.object), None)
if rig is None or len(rig.data.bones) < 50:
    raise RuntimeError('Human rig is missing or incomplete')
removed = []
for obj in list(bpy.context.scene.objects):
    if obj != body and obj != rig:
        removed.append({'name': obj.name, 'type': obj.type, 'vertices': len(obj.data.vertices) if obj.type == 'MESH' else 0})
        bpy.data.objects.remove(obj, do_unlink=True)

# Give the anatomical base provisional game-usable PBR color regions. These are
# material zones on the source surface, not tailored garments or approved art.
def make_material(name, color, roughness, noise_scale=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    principled = nodes.get('Principled BSDF')
    principled.inputs['Base Color'].default_value = (*color, 1.0)
    principled.inputs['Roughness'].default_value = roughness
    if noise_scale:
        noise = nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = noise_scale
        noise.inputs['Detail'].default_value = 2.0; noise.inputs['Roughness'].default_value = .62
        bump = nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .12
        bump.inputs['Distance'].default_value = .003
        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    return mat

skin = make_material('Jockey_Base_Skin_PBR', (.24, .105, .064), .72, 180.0)
shirt = make_material('Jockey_Provisional_Shirt_PBR', (.24, .19, .105), .84, 300.0)
trousers = make_material('Jockey_Provisional_Trousers_PBR', (.055, .045, .035), .9, 420.0)
body.data.materials.clear()

# Keep the original source intact. A separate decimated derivative targets the
# art-direction budget while retaining its armature modifier and vertex groups.
decimate = body.modifiers.new('Prototype game-mesh reduction', 'DECIMATE')
decimate.decimate_type = 'COLLAPSE'
decimate.ratio = .18
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.modifier_apply(modifier=decimate.name)
body.select_set(False)
triangles = sum(len(p.vertices) - 2 for p in body.data.polygons)
if triangles > 24000:
    raise RuntimeError(f'Decimation missed review budget: {triangles} triangles')
if len(body.vertex_groups) < 50 or not any(m.type == 'ARMATURE' for m in body.modifiers):
    raise RuntimeError('Decimation did not preserve skinned-rig data')
# Assign clothing/color regions after topology reduction so the decimator cannot
# collapse across their boundaries and produce large spikes at the waist/cuffs.
body.data.materials.clear()
for material in (skin, shirt, trousers): body.data.materials.append(material)
for poly in body.data.polygons:
    c = poly.center
    if .10 < c.z < .91 and abs(c.x) < .34:
        poly.material_index = 2
    elif .94 < c.z < 1.43 and abs(c.x) < .57:
        poly.material_index = 1
    else:
        poly.material_index = 0

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Jockey review world')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.16, .16, .16, 1.0)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
ground_mat = make_material('Review_Ground', (.09, .085, .075), .96)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.012))
ground = bpy.context.object; ground.name = 'Review ground'; ground.data.materials.append(ground_mat)

def area_light(name, loc, energy, size, target=Vector((0, 0, .9))):
    data = bpy.data.lights.new(name, 'AREA'); data.energy = energy; data.shape = 'DISK'; data.size = size
    obj = bpy.data.objects.new(name, data); scene.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = (target - obj.location).to_track_quat('-Z', 'Y').to_euler()
area_light('Key softbox', (3, -4, 5), 520, 4)
area_light('Fill', (-4, -2, 2.4), 260, 3)
area_light('Rim', (0, 3, 3.5), 380, 3)
camera_data = bpy.data.cameras.new('Review Camera')
camera = bpy.data.objects.new('Review Camera', camera_data); scene.collection.objects.link(camera); scene.camera = camera
camera_data.type = 'ORTHO'; camera_data.ortho_scale = 2.12; camera_data.lens = 50

def render_view(name, location, target):
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(output_dir, name)
    bpy.ops.render.render(write_still=True)

render_view('jockey-base-front.png', (0, -4.8, 1.05), (0, 0, .86))
render_view('jockey-base-threequarter.png', (2.8, -4.2, 2.1), (0, 0, .9))

report = {
    'source': source,
    'blender': bpy.app.version_string,
    'license_status': 'CC0 1.0 published by Innerscene; commercial use and modification allowed, no attribution required',
    'removed_unweighted_objects': removed,
    'mesh': {'name': body.name, 'vertices': len(body.data.vertices), 'triangles': triangles,
             'vertex_groups': len(body.vertex_groups), 'armature': rig.name, 'bones': len(rig.data.bones),
             'materials': [m.name for m in body.data.materials],
             'warning': 'Flat provisional material regions are not tailored clothing; neutral standing A-pose; not approved jockey art.'},
    'renders': ['jockey-base-front.png', 'jockey-base-threequarter.png'],
    'blender_file': os.path.join(output_dir, 'jockey_rigging_candidate.blend'),
    'fbx': os.path.join(output_dir, 'jockey_rigging_candidate.fbx'),
}
with open(report_path, 'w', encoding='utf-8') as f: json.dump(report, f, indent=2)
bpy.ops.wm.save_as_mainfile(filepath=report['blender_file'])
# Export only the body and armature; review-only camera/lights/ground stay out.
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=report['fbx'], use_selection=True, apply_unit_scale=True,
                         add_leaf_bones=False, bake_anim=False, axis_forward='-Z', axis_up='Y')
print('JOCKEY_CANDIDATE_REPORT=' + json.dumps(report, separators=(',', ':')))
