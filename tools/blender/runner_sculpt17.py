"""Run from project root with Blender 5.1 on evidence/S07/stride11/HaggaStride.blend.
Use -- evidence/S07/runner17. Produces a candidate and comparison, never installs it.
"""
import bpy, sys, json, math, hashlib
from pathlib import Path
from math import exp, sin, cos, atan2
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1]).absolute()
out.mkdir(parents=True,exist_ok=True)
prev=out/'previous.fbx'
src=Path('game/Assets/Resources/RunnerGrip.fbx')
if not prev.exists():
    prev.write_bytes(src.read_bytes())
assert prev.read_bytes()==src.read_bytes(), 'Live resource changed since backup'
# Reuse the verified hand curl and garment ease, without round-tripping the source FBX.
exporter=Path('tools/blender/export_runner_grip.py').read_text()
exec(exporter.split('bpy.ops.object.select_all')[0])
mesh=body.data
old=[v.co.copy() for v in mesh.vertices]
def bell(d,s):
    return exp(-(d/s)**2)
def sat(t):
    return min(1,max(t,0))
def patch(x,z,c,h,w,r):
    return bell(x-c,w)*bell(z-h,r)
for slot in (0,1,5,6,7):
    ids={i for f in mesh.polygons if f.material_index==slot for i in f.vertices}
    for i in ids:
        v=mesh.vertices[i]
        x,y,z=v.co
        u=abs(x)
        if slot==0:
            # Shoulder cap, lat insertion, paired scapula and shallow spinal groove.
            if 1.055<z<1.51 and u<.312:
                edge=sat((z-1.055)/.05)*sat((1.51-z)/.04)*sat((.312-u)/.04)
                rear=sat((y+.007)/.041)
                front=sat((-y-.017)/.06)
                cap=patch(u,z,.188,1.39,.052,.059)
                lat=patch(u,z,.11+.34*(z-1.25),1.25,.044,.113)
                blade=patch(u,z,.076+.21*(z-1.346),1.346,.05,.077)
                back=.011*blade+.006*lat-.004*bell(x,.016)*bell(z-1.29,.15)
                pec=patch(u,z,.078,1.302,.067,.052)
                belly=sum(patch(u,z,.031,h,.028,.026) for h in (1.12,1.18,1.238))
                v.co.y+=edge*(rear*back-front*(.011*pec+.004*belly))
                v.co.x+=math.copysign(edge*(.008*lat+.011*cap),x)
                v.co.y+=edge*cap*(y+.015)*.14
            # Gastrocnemius taper and Achilles line. Retain ankle and knee centres.
            if .126<z<.446:
                calf=bell(z-.323,.077)*sat((.446-z)/.05)*sat((z-.126)/.05)
                axis=.231-.065*(z-.076)/.394
                v.co.x+=math.copysign(1,x)*(u-axis)*.105*calf
                v.co.y+=.009*calf*sat((y+.015)/.05)
        elif slot==1 and z>1.687:
            # Short uneven crown with a soft swept direction above the wrap.
            v.co.z+=sat((z-1.687)/.02)*(.003*sin(95*x+25*y)+.0015*sin(160*y-60*x)+.004)
        elif slot==5:
            # Follow the same coordinates on both surfaces of the solidified shorts.
            h=sat((z-lo)/(hi-lo))
            fold=sin(104*u+16*h+3*sin(6*h)+27*y)
            # Fade out before the overlapping waistband so fabric cannot break through.
            bunch=(bell(h-.72,.16)+.57*bell(h-.24,.18))*sat((.79-h)/.12)
            v.co.y+=.0038*fold*bunch*max(-1,min(1,y/.055))
            v.co.z+=.003*sin(49*x+22*y)*bell(h-.065,.09)
        else:
            cy=-.06 if slot==7 else -.031
            angle=atan2(y-cy,x)
            band=.0017*sin(226*z+2*sin(angle*2))+.001*cos(3*angle+55*z)
            if slot==6:
                band=.0006+.0002*sin(226*z+2*sin(angle*2))
            v.co.x+=band*cos(angle)
            v.co.y+=band*sin(angle)
mesh.update()
delta=[(p-v.co).length for p,v in zip(old,mesh.vertices)]
assert max(delta)<.023 and sum(d>.001 for d in delta)>900
exec(exporter[exporter.index('bpy.ops.object.select_all'):exporter.index('def read(')])

def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    model,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    m=model.data
    bones={b.name:(model.matrix_world.inverted()@rig.matrix_world@b.matrix_local).copy() for b in rig.data.bones}
    weights=[tuple((model.vertex_groups[g.group].name,round(g.weight,5)) for g in v.groups) for v in m.vertices]
    layout=(rig.name,model.name,[mat.name for mat in m.materials],weights,
        [(tuple(f.vertices),f.material_index) for f in m.polygons],
        [(b.name,b.parent.name if b.parent else None) for b in rig.data.bones])
    return layout,bones,[v.co.copy() for v in m.vertices],model,rig

base=read(prev)
new=read(dst)
assert base[0]==new[0], 'Rig, materials, skin weights or polygon assignments changed'
error=max(abs(x) for k in base[1] for row in (base[1][k]-new[1][k]) for x in row)
assert error<1e-5
assert max((p-q).length for p,q in zip(base[2],old))<.0001
assert max((p-q).length for p,q in zip(base[2],new[2]))<.023
report=dict(vertices=len(delta),bones=len(new[1]),max_bind_error=error,material_order=new[0][2],
    moved_over_1mm=sum(d>.001 for d in delta),max_offset_m=max(delta),
    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (prev,dst)})
(out/'validation.json').write_text(json.dumps(report,indent=2))
print(report)

# Front and rear inspection in neutral light using the imported candidate.
scene=bpy.context.scene
model,rig=new[3:]
for orig,angle,x in [(False,.28,-1.5),(True,.28,-.5),(False,3.4,.5),(True,3.4,1.5)]:
    obj=bpy.data.objects.new('Candidate' if orig else 'Previous',model.data.copy())
    for v,p in zip(obj.data.vertices,new[2] if orig else base[2]):
        v.co=p
    obj.data.update()
    scene.collection.objects.link(obj)
    obj.rotation_euler.z=angle
    obj.location.x=x
model.hide_render=True
world=scene.world=bpy.data.worlds.new('Neutral')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.26,.29,.32,1)
for loc,power in [((-3,-3,4),430),((2,1.5,3),270)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy=power
    light.data.shape='DISK'
    light.data.size=2.4
bpy.ops.object.camera_add(location=(0,-6,.92),rotation=(math.pi/2,0,0))
scene.camera=bpy.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=4.15
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.render.resolution_x=1360
scene.render.resolution_y=650
scene.render.resolution_percentage=100
scene.render.filepath=str(out/'comparison.png')
bpy.ops.render.render(write_still=True)
