import bpy
o=bpy.data.objects['Racer 1']
print('BOUNDS',o.bound_box[:],o.location[:])
for n in o.data.materials[0].node_tree.nodes:
 print(n.name,[(i.name,i.is_linked) for i in n.inputs if i.name in ['Base Color','Roughness','Normal','Coat Weight']])
print([(o.name,tuple(o.location)) for o in bpy.context.scene.objects if o.type in ['LIGHT','MESH'] and o.dimensions.length>4])
