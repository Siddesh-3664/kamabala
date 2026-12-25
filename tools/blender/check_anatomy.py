"""Check actual FBX deltas and animated sole contact without relying on Unity."""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
floor=next(o for o in s.objects if o.name.startswith('Review ground'))
actors=[s.objects['Racer '+str(j)] for j in (1,2)]
for f in range(1,14):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    soles=[min(p.co.z for p in o.evaluated_get(dg).data.vertices)-floor.location.z for o in actors]
    print('Frame',f,soles)
    assert max(map(abs,soles))<.006
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(Path('game/Assets/Resources/RacingSkin.fbx').resolve()),use_anim=False)
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
keys=o.data.shape_keys.key_blocks
assert len(keys)==5 and len(o.data.vertices)==9950
for key in list(keys)[1:]:
    shifts=[((p.co-q.co).length,q.co) for p,q in zip(key.data,keys[0].data)]
    wrong=max(d for d,v in shifts if ('_L' in key.name)!=(v.y<0))
    max_d=max(d for d,v in shifts)
    print(key.name,'maximum',max_d,'opposite',wrong)
    assert .02<max_d<.043 and wrong<.00001
print('PASS skin separation and sampled contact')
