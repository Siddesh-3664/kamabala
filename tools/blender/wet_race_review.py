"""Inspect the game mask on the staged wet course with Cycles lighting."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
out=Path(sys.argv[-1])
image=bpy.data.images.load(str(Path('game/Assets/Art/Buffalo/Analytic/RaceHide.png').resolve()))
image.colorspace_settings.name='Non-Color'
for obj in ['Racer 1','Racer 2']:
    tree=s.objects[obj].data.materials[0].node_tree
    add=tree.nodes.new
    wire=tree.links.new
    bs=tree.nodes['Principled BSDF']
    coord=add('ShaderNodeTexCoord')
    scale=add('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(3,4,1)
    wire(coord.outputs['UV'],scale.inputs[0])
    tex=add('ShaderNodeTexImage')
    tex.image=image
    wire(scale.outputs[0],tex.inputs[0])
    rgb=add('ShaderNodeSeparateColor')
    wire(tex.outputs[0],rgb.inputs[0])
    bump=tree.nodes['Bump']
    bump.inputs['Strength'].default_value=.58
    bump.inputs['Distance'].default_value=.0024
    wire(rgb.outputs[0],bump.inputs['Height'])
    wire(bump.outputs[0],bs.inputs['Coat Normal'])
    rough=tree.nodes['Map Range']
    rough.inputs['From Min'].default_value=.26
    rough.inputs['From Max'].default_value=.74
    rough.inputs['To Min'].default_value=.58
    rough.inputs['To Max'].default_value=.25
    wire(rgb.outputs[1],rough.inputs['Value'])
    wire(rough.outputs[0],bs.inputs['Coat Roughness'])
    bs.inputs['Coat Weight'].default_value=.14
    z=add('ShaderNodeSeparateXYZ')
    wire(coord.outputs['Generated'],z.inputs[0])
    low=add('ShaderNodeMapRange')
    low.inputs['From Min'].default_value=.28
    low.inputs['From Max'].default_value=.91
    low.inputs['To Min'].default_value=.82
    low.inputs['To Max'].default_value=0
    wire(z.outputs[2],low.inputs[0])
    factor=add('ShaderNodeMath')
    factor.operation='MULTIPLY'
    wire(low.outputs[0],factor.inputs[0])
    wire(rgb.outputs[2],factor.inputs[1])
    mix=add('ShaderNodeMixRGB')
    wire(factor.outputs[0],mix.inputs[0])
    wire(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value=(.145,.082,.039,1)
    wire(mix.outputs[0],bs.inputs['Base Color'])
# Replace the previous opaque jet ribbons with a dispersed fan of ballistic drops.
import random
rng=random.Random(152)
jets=s.objects['Jets']
jets.hide_render=True
vs=[];fs=[]
for side in (-1,1):
    for j in range(760):
        origin=rng.uniform(-.81,.42)
        track=side*(.51+rng.uniform(-.24,.24))
        lift=rng.uniform(1.1,5.5)
        drift=side*rng.uniform(-1.2,2.22)
        speed=rng.uniform(8.9,12.5)
        for k in range(13):
            age=(k+rng.random())*.011
            if rng.random()<age*2:continue
            x=origin-age*speed+rng.gauss(0,.028)
            y=track+drift*age+rng.gauss(0,.018+age*.3)
            z=.029+age*(lift-4.905*age)+rng.gauss(0,.009+age*.33)
            r=rng.uniform(.002,.015)*(1-age*5.2)
            n=len(vs)
            vs.extend([(x+1.42*r,y,z-r*.55),(x-1.42*r,y,z+r*.55),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
            for a,b in ((0,2),(2,1),(1,3),(3,0)):
                fs.extend([(n+a,n+b,n+4),(n+b,n+a,n+5)])
d=bpy.data.meshes.new('Broken jet droplets')
d.from_pydata(vs,[],fs)
d.materials.append(jets.data.materials[0])
d.materials.append(bpy.data.materials['Aerated droplets'])
for face in d.polygons:
    face.use_smooth=True
    face.material_index=int(face.index//8%5==0)
s.collection.objects.link(bpy.data.objects.new('Short ballistic jets',d))
for ob in s.objects:
    if ob.name.startswith('Hoof lip'):
        for face in ob.data.polygons:face.use_smooth=True
cam=s.camera
cam.location=(4.25,-4.3,1.0)
cam.rotation_euler=(Vector((-.42,0,.83))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=46
s.cycles.samples=10
s.render.resolution_x=1216
s.render.resolution_y=684
s.render.filepath=str(out/'WetRace.png')
bpy.ops.render.render(write_still=True)
