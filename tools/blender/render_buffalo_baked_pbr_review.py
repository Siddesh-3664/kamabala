"""Render the portable regional PBR maps on the preserved buffalo mesh."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
obj = bpy.data.objects.get('Domestic water buffalo | textured candidate')
if not obj:
    raise RuntimeError('candidate mesh missing')
for arm in (o for o in bpy.context.scene.objects if o.type == 'ARMATURE'):
    arm.data.pose_position = 'REST'
mat = bpy.data.materials.new('Regional PBR maps | review only')
mat.use_nodes = True
obj.material_slots[0].material = mat
nodes, links = mat.node_tree.nodes, mat.node_tree.links
bsdf = nodes.get('Principled BSDF')
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Specular IOR Level'].default_value = .35
for filename, space, socket in [
    ('Buffalo_Regional_BaseColor.png', 'sRGB', 'Base Color'),
    ('Buffalo_Regional_Roughness.png', 'Non-Color', 'Roughness'),
    ('Buffalo_Regional_Normal.png', 'Non-Color', 'Normal'),
]:
    image = bpy.data.images.load(str(out / filename), check_existing=False)
    image.colorspace_settings.name = space
    image.pack()
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image
    if socket == 'Normal':
        normal = nodes.new('ShaderNodeNormalMap')
        links.new(tex.outputs['Color'], normal.inputs['Color'])
        links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        links.new(tex.outputs['Color'], bsdf.inputs[socket])

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1280, 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
camera = scene.camera
camera.data.lens = 55
target = Vector((0, 0, .85))
for name, position in [('three_quarter', (3, -4, 2.05)), ('side', (0, -4.6, 1.55)),
                       ('front', (4.6, 0, 1.55))]:
    camera.location = position
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(out / ('baked_' + name + '.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'buffalo_regional_pbr_review.blend'))
print('BUFFALO_BAKED_PBR_REVIEW=PASS (renders saved; visual approval pending)')
