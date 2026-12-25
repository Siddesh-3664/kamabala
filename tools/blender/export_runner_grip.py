"""Export the clothed runner grip, keeping the existing Unity controller and material order."""
import bpy,sys
from pathlib import Path
from mathutils import Matrix
out=Path(sys.argv[sys.argv.index('--')+1])
a=bpy.data.objects['Kambala_Jockey_Anatomical_Rig']
body=bpy.data.objects['Jockey_Anatomical_Body']
a.animation_data_clear()
a.matrix_world=Matrix.Identity(4)
a.data.pose_position='REST'
# Give the fitted wrap ease over the seat and thigh, preserving the waistband.
# The source has a separate solidified garment. Offset both layers together.
from math import sin, exp
cloth={i for i,m in enumerate(body.data.materials) if 'Woven_Cloth' in m.name}
ids={i for f in body.data.polygons if f.material_index in cloth for i in f.vertices}
assert ids
points=[body.data.vertices[i].co for i in ids]
lo=min(v.z for v in points)
hi=max(v.z for v in points)
assert .15<hi-lo<.55,(lo,hi)
for v in points:
    h=(v.z-lo)/(hi-lo)
    ease=min(1.,(1-h)*5.)
    # A shallow fabric bridge over the centre seam and a small turned hem.
    seat=exp(-((h-.58)/.23)**2)*exp(-(v.x/.052)**2)
    hem=exp(-((h-.045)/.034)**2)
    rear=max(0.,min(1.,(v.y-.015)/.055))
    v.y+=ease*(rear*(.005+.015*seat+.003*hem)-max(0.,min(1.,-v.y/.06))*.005)
    v.x*=1+ease*(.045+.019*hem+.008*sin(23*h+v.y*24))
body.data.update()
bpy.ops.object.select_all(action='DESELECT')
a.select_set(True);body.select_set(True)
bpy.context.view_layer.objects.active=a
bpy.context.view_layer.update()
dst=out/'RunnerGrip.fbx'
bpy.ops.export_scene.fbx(filepath=str(dst),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',apply_unit_scale=True)
def read(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(p),use_anim=False)
    a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    return [m.name for m in o.data.materials],[v.co.copy() for v in o.data.vertices],{b.name:(o.matrix_world.inverted()@a.matrix_world@b.matrix_local).copy() for b in a.data.bones}
old=read(Path('game/Assets/Art/Jockey/Anatomical/KambalaJockeyAnatomical.fbx').absolute())
new=read(dst)
assert old[0]==new[0] and len(old[1])==len(new[1])
assert old[2].keys()==new[2].keys()
assert max(abs(x) for name in old[2] for r in (old[2][name]-new[2][name]) for x in r)<.0001
moved=[p for p,q in zip(old[1],new[1]) if (p-q).length>.0001]
print(len(moved),len(old[1]),new[0])
assert moved and all((p.x>.34 and .91<p.z<1.22) or (abs(p.x)<.35 and lo-.001<p.z<hi+.001) for p in moved)
