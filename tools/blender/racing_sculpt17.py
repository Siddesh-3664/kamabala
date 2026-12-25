"""Rest-space contour pass. Use the hide15 Anatomy.blend, never a previously sculpted output."""
import bpy, math, sys, runpy
from pathlib import Path
from mathutils import Vector
import numpy as np

root=Path.cwd()
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
assert Path(bpy.data.filepath).parent.name=='hide15'
def bell(x,w):
    return math.exp(-(x/w)**2)
def ramp(x):
    a=min(1,max(0,x))
    return a*a*(3-2*a)

def sculpt(x,y,z):
    dy=dz=dx=0
    a=abs(y)
    # Oblique muscle boundaries at the shoulder, ribcage and rear leg.
    # Avoid tail and halter contact areas.
    trunk=ramp((z-.31)/.18)*ramp((1.32-z)/.11)*ramp((.54-x)/.12)*ramp((x+1)/.14)
    flank=trunk*ramp((a-.084)/.15)
    ham=x+.75-.23*(z-.74)
    dy+=flank*(.017*bell(ham,.105)*bell(z-.73,.23)
        -.010*bell(ham-.117,.05)*bell(z-.78,.17)
        +.017*bell(x+.565,.112)*bell(z-1.09,.15)
        -.011*bell(x+.38,.126)*bell(z-1.025,.145)
        +.013*bell(x+.045,.206)*bell(z-.875,.214)
        +.015*bell(x-.249+.3*(z-.83),.092)*bell(z-.786,.202)
        -.009*bell(x-.136+.39*(z-.89),.061)*bell(z-.849,.17))
    # Central backline, raised hip points and groove above the stifle.
    dz+=trunk*(.011*bell(a,.05)*bell(z-1.17,.14)*bell(x+.21,.4)
        +.016*bell(a-.188,.089)*bell(z-1.17,.125)*bell(x+.6,.142)
        +.014*bell(x+.36,.113)*bell(z-.607,.114))
    # The lower jaw widens into the masseter and narrows below the cheek.
    if x>.44:
        dy+=ramp((x-.44)/.11)*ramp(a/.09)*(
            .012*bell(x-.632,.077)*bell(z-1.079,.076)
            -.006*bell(x-.761,.065)*bell(z-1.102,.046)
            +.007*bell(x-.88,.057)*bell(z-1.068,.061))
        dz-=.011*bell(x-.881,.065)*bell(z-1.005,.054)
        # Swept horn tip and fuller base. The poll, eye and yoke anchors stay fixed.
        horn=ramp((a-.185)/.193)*ramp((z-1.218)/.044)*ramp((.655-x)/.106)
        dx-=.021*horn
        dz+=.023*horn
        dy+=.019*horn
    # Fascia between the cannon and flexor, sculpted fetlock and toe notch.
    if z<.51 and (x>-.02 or x<-.46):
        front=x>-.02
        toe=.238 if front else -.67
        center=.189 if front else .19
        cannon=(.137 if front else -.776)-.08*z
        side=1 if a>center-.064*z else -1
        dy+=side*(.004*bell(z-.125,.032)-.003*bell(z-.196,.05)
            -.003*bell(x-cannon,.018)*bell(z-.29,.121))
        dx-=.012*bell(a-center,.012)*bell(z-.035,.045)*ramp((x-toe+.046)/.045)
        dx+=.005*bell(x-toe+.026,.029)*bell(z-.068,.022)
    return Vector((dx,dy if y>=0 else -dy,dz))

for name in ('Racer 1','Racer 2'):
    mesh=scene.objects[name].data
    keys=mesh.shape_keys.key_blocks
    assert len(keys)==5 and len(mesh.vertices)==9950 and mesh.users==1
    mesh.calc_loop_triangles()
    tris=np.array([t.vertices[:] for t in mesh.loop_triangles])
    def normals(coords):
        a,b,c=coords[tris].transpose(1,0,2)
        return np.cross(b-a,c-a)
    original=np.array([p.co[:] for p in keys[0].data])
    delta=np.array([sculpt(*p)[:] for p in original])
    # Reduce only corrections that would fold a small existing triangle.
    for key in keys:
        source=np.array([p.co[:] for p in key.data])
        before=normals(source)
        for trial in range(12):
            after=normals(source+delta)
            bad=(before*after).sum(1)<.45*(before**2).sum(1)
            if not bad.any():break
            delta[np.unique(tris[bad])]*=.65
        assert not bad.any()
    for i,movement in enumerate(delta):
        for key in keys:key.data[i].co+=Vector(movement)
        mesh.vertices[i].co=keys[0].data[i].co
    mesh.update()
    print('SCULPT',name,'shifted > 2mm',int((np.linalg.norm(delta,axis=1)>.002).sum()),'max m',np.linalg.norm(delta,axis=1).max())
ground=next(o for o in scene.objects if o.name.startswith('Review ground'))
for f in range(1,14):
    scene.frame_set(f)
    graph=bpy.context.evaluated_depsgraph_get()
    for name in ('Racer 1','Racer 2'):
        sole=min(v.co.z for v in scene.objects[name].evaluated_get(graph).data.vertices)
        assert abs(sole-ground.location.z)<.006,(name,f,sole)
print('CONTACT PASS, frames 1-13')
scene.frame_set(4)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Sculpt.blend'))
runpy.run_path(str(root/'tools/blender/export_racing_skin.py'))

def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    skin=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    bind={b.name:(skin.matrix_world.inverted()@arm.matrix_world@b.matrix_local).copy() for b in arm.data.bones}
    keys=skin.data.shape_keys.key_blocks
    xyz=np.array([[v.co[:] for v in k.data] for k in keys])
    uv=np.array([v.uv[:] for v in skin.data.uv_layers.active.data])
    weights=[sorted((skin.vertex_groups[g.group].name,round(g.weight,5)) for g in v.groups) for v in skin.data.vertices]
    return bind,xyz,uv,weights,[k.name for k in keys]
old,v0,u0,w0,k0=inspect(out/'previous.fbx')
new,v1,u1,w1,k1=inspect(out/'RacingSkin.fbx')
assert k0==k1 and old.keys()==new.keys() and w0==w1
assert max(abs(x) for b in old for r in (old[b]-new[b]) for x in r)<.0001
assert np.max(abs(u0-u1))<.00001 and np.max(abs((v0-v0[0])-(v1-v1[0])))<.00001
assert np.max(abs(v0-v1))>.01
print('PASS: bind matrices, vertex weights, UVs and flex deltas preserved')
