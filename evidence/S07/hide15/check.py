import bpy
for o in [bpy.data.objects['Racer 1'],bpy.data.objects['Racer 2']]:
 keys=o.data.shape_keys.key_blocks
 for k in list(keys)[1:]:
    print(k.name,max(((p.co-q.co).length,tuple(q.co),tuple(p.co)) for p,q in zip(k.data,keys[0].data)))
