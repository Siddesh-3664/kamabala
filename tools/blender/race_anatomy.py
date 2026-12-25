"""Resculpt the four existing stride shapes, preserving fit, UVs and limb weights."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[-1])
s=bpy.context.scene
g=lambda x,w:math.exp(-(x/w)**2)
def smooth(x):
    t=max(0,min(1,x))
    return t*t*(3-2*t)
for name in ('Racer 1','Racer 2'):
    o=s.objects[name]
    keys=o.data.shape_keys.key_blocks
    assert len(keys)==5
    peak=0
    for i,pt in enumerate(keys[0].data):
        x,y,z=pt.co
        for k in list(keys)[1:]:k.data[i].co=pt.co
        if z<.37 or z>1.29 or x>.54 or x<-.99:continue
        sign=1 if y>0 else -1
        mask=smooth((z-.37)/.24)*smooth((1.29-z)/.16)*smooth((.54-x)/.16)*smooth((x+.99)/.15)
        side=mask*smooth((abs(y)-.055)/.135)
        blade=x-.20+.38*(z-.89)
        thigh=x+.67-.32*(z-.83)
        # Oblique scapula, triceps and rib transition, rounded gluteal cap.
        width=side*(.024*g(blade,.125)*g(z-.97,.25)
            -.012*g(blade+.17,.066)*g(z-.91,.195)
            +.018*g(x-.31,.125)*g(z-.66,.18)
            +.024*g(thigh,.155)*g(z-.9,.26)
            -.011*g(thigh-.19,.088)*g(z-.83,.19)
            +.012*g(x+.12,.23)*g(z-.82,.21))
        dz=mask*(-.027*g(x-.345,.155)*g(z-.63,.128)*g(y,.14)
            +.018*g(x+.44,.12)*g(z-.64,.17))
        delta=Vector((0,sign*width,dz))
        peak=max(peak,delta.length)
        for key in keys:
            p=key.data[i]
            p.co+=delta
            if key==keys[0] or ('_L' in key.name)!=(y<0):continue
            front='front' in key.name
            axis=blade if front else thigh
            # Shorten the active muscle belly and draw in the opposite margin.
            w=side*g(z-(.85 if front else .82),.195)
            bulk=side*g(z-.86,.24)*g(axis,.16)
            p.co.y+=sign*.019*bulk
            p.co.z+=.006*bulk
            p.co.y+=sign*w*(.012*g(axis,.119)-.011*g(axis+(.135 if front else -.135),.082))
            p.co.z+=w*.014*g(axis,.15)
            p.co.x+=w*(-.011 if front else .012)*g(axis,.18)
    for v,p in zip(o.data.vertices,keys[0].data):v.co=p.co
    o.data.update()
    print(name,'peak shift',peak)
    assert .02<peak<.04
    for k in list(keys)[1:]:
        d=max((p.co-q.co).length for p,q in zip(k.data,keys[0].data))
        print(k.name,d)
        assert .021<d<.043
        assert all((p.co-q.co).length<.00001 for p,q in zip(k.data,keys[0].data)
                   if (q.co.y<0)!=('_L' in k.name) or q.co.z<.37 or q.co.x>.54)
    # Preview only. The Unity material is authored separately.
    tree=o.data.materials[0].node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Coat Weight'].default_value=.32
    bs.inputs['Coat Roughness'].default_value=.235
    noise=tree.nodes.get('Noise Texture')
    for inp,value in [('Strength',.22),('Distance',.0018)]:
        tree.nodes.get('Bump').inputs[inp].default_value=value
s.frame_set(4)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Anatomy.blend'))
