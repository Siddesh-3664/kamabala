from pathlib import Path
import bpy, sys
from mathutils import Vector
s=bpy.context.scene
out=Path(sys.argv[-1])
s.cycles.samples=6
s.render.resolution_x=760
s.render.resolution_y=430
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
cam=s.camera
cam.location=(2,-6,1.54)
cam.rotation_euler=(Vector((-.55,0,.88))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=4.55
tones=[]
for i,v in enumerate([.29,.365]):
    mat=s.objects['Racer '+str(i+1)].data.materials[0]
    tones.append(next(n.inputs[2] for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and abs(n.inputs[2].default_value[0]-v)<.001))
for label,frame,band,cloth,left,right in [
 ('Naveen',4,(.08,.59,.52),(.07,.21,.23),(.35,.32,.30),(.48,.38,.31)),
 ('Dinesh',8,(.97,.88,.64),(.14,.33,.51),(.47,.46,.43),(.36,.35,.34)),
 ('Pradeep',2,(.71,.07,.16),(.46,.07,.12),(.32,.33,.36),(.405,.38,.36))]:
    for m in bpy.data.materials:
        if 'Headband' in m.name or 'Woven_Cloth' in m.name:
            rgb=band if 'Headband' in m.name else cloth
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    n.inputs['Base Color'].default_value=(*(x**2.2 for x in rgb),1)
    for node,col in zip(tones,(left,right)):
        node.default_value=(*col,1)
    s.frame_set(frame)
    s.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
