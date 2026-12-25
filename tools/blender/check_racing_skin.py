import bpy,sys,math
from pathlib import Path
root=Path.cwd()
s=bpy.context.scene
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    mesh=next(o for o in scene.objects if o.type=='MESH')
    print(mesh.name,mesh.matrix_world,arm.matrix_world)
    return {b.name:(mesh.matrix_world.inverted()@arm.matrix_world@b.matrix_local).copy() for b in arm.data.bones}
old=load(root/'game/Assets/Art/Buffalo/Analytic/BuffaloAnalytic.fbx')
new=load(root/'game/Assets/Resources/RacingSkin.fbx')
assert set(old)==set(new)
gap=max(abs(x) for name in old for r in (old[name]-new[name]) for x in r)
print('BIND DELTA',gap)
assert gap<.0001
