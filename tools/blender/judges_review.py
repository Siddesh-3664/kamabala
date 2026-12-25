"""Place line officials around the player at the start using the game bank profile."""
from pathlib import Path
from math import sin,pi,atan2
from mathutils import Vector
import bpy,sys
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
with bpy.data.libraries.load(str(out/'LineJudge.blend'),link=False) as (data,load):
    load.objects=['LineJudge']
def bank(x,z):
    t=max(0,min(1,(abs(x)-3.9)/(2.2+.25*sin(z*.48))))
    return -.035-.325*t+sin(pi*t)*(.2+.04*sin(z*.8))
def material(title,rgb,glow=0):
    m=bpy.data.materials.new(title);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Emission Color'].default_value=(*rgb,1)
    bs.inputs['Emission Strength'].default_value=glow
    return m
dark=material('Timing unit',(.028,.039,.043))
lit=material('Start',(.052,1,.37),2.5)
for side in [-1,1]:
    v=[];faces=[]
    for i in range(161):
        z=-20+i/4
        for j in range(15):
            x=side*(3.9+j/14*(2.2+.25*sin(z*.48)))
            v.append((z,2.1+x,bank(x,z)))
            n=len(v)-1
            if i*j:
                f=(n-16,n-1,n,n-15)
                faces.append(f if side>0 else tuple(reversed(f)))
    d=bpy.data.meshes.new('Banks');d.from_pydata(v,[],faces);d.update()
    d.materials.append(bpy.data.materials['Wet red earth'])
    o=bpy.data.objects.new('Judging bank',d);s.collection.objects.link(o)
    x=side*4.35
    floor=bank(x,0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18,radius=.027,depth=1.36,location=(0,2.1+x,floor+.64))
    bpy.context.object.data.materials.append(dark)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,2.1+x,floor+1.28))
    bpy.context.object.scale=(.16,.16,.23);bpy.context.object.data.materials.append(dark)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.075,location=(0,2.1+x,floor+1.435))
    bpy.context.object.scale.z=.8;bpy.context.object.data.materials.append(lit)
for i,(x,z) in enumerate([(-5.05,-1.25),(5.05,-1.25),(-5.05,1.3)]):
    actor=load.objects[0].copy();s.collection.objects.link(actor)
    actor.location=(z,2.1+x,bank(x,z))
    actor.scale=(1+(i%3-1)*.072,1,.97+.018*i)
    actor.rotation_mode='XYZ'
    actor.rotation_euler.z=atan2(-z,x-(2.1 if x>0 else -2.1))
    target=Vector((0,4.2 if x>0 else 0,actor.location.z))
    assert (actor.rotation_euler.to_quaternion()@Vector((0,-1,0))).dot((target-actor.location).normalized())>.999
    actor.data=actor.data.copy()
    m=actor.data.materials[0].copy()
    actor.data.materials[0]=m
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    base=bs.inputs['Base Color']
    mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.8
    mix.inputs[2].default_value=[(.4,.67,.69,1),(.65,.62,.5,1),(1,1,1,1)][i]
    t.links.new(base.links[0].from_socket,mix.inputs[1]);t.links.new(mix.outputs[0],base)
    print('Line of sight',i,tuple(actor.location))
s.cycles.samples=6
s.camera.location=(6.45,-4.67,2.43)
s.camera.data.lens=31
s.camera.rotation_euler=(Vector((-.72,-.34,.95))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(out/'start.png')
bpy.ops.render.render(write_still=True)

s.camera.location=(5.3,2.32,1.42)
s.camera.data.lens=30
s.camera.rotation_euler=(Vector((-.32,-.35,.88))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(out/'lane.png')
bpy.ops.render.render(write_still=True)
