"""Overlay the reimported, vertex-tinted FBX on the static study."""
import bpy
from pathlib import Path
from mathutils import Vector
out=Path(bpy.data.filepath).parent
s=bpy.context.scene
for o in s.objects:
    if o.type=='CURVE' and not o.name.startswith(('Eyelid','Chin fringe')) or o.name.startswith('Brow mirror'):
        o.hide_render=True
bpy.ops.import_scene.fbx(filepath=str(out/'PairFittings.fbx'))
objects=[o for o in s.objects if o.name.startswith('Fitting_')]
assert len(objects)==4
m=bpy.data.materials.new("Tint preview")
m.use_nodes=True
colors=m.node_tree.nodes.new('ShaderNodeVertexColor')
colors.layer_name=objects[0].data.color_attributes[0].name
m.node_tree.links.new(colors.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for o in objects:
    o.data.materials[0]=m
cam=s.camera
cam.location=(4,-1.7,1.9)
cam.rotation_euler=(Vector((.6,0,1.245))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=2.13
s.cycles.samples=9
s.render.filepath=str(out/'mobile-fit.png')
bpy.ops.render.render(write_still=True)
