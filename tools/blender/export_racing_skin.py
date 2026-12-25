"""Export a replacement skin and static fitting parts. The Unity rig owns locomotion."""
import bpy,sys,json
from pathlib import Path
from mathutils import Matrix,Vector
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
body=bpy.data.objects['Racer 1']
rig=body.modifiers[0].object
rig.animation_data_clear()
rig.data.pose_position='REST'
rig.location=body.location=(0,0,0)
body.data.shape_keys.animation_data_clear()
for k in body.data.shape_keys.key_blocks:k.value=0
body.data.materials.clear()
totals=[sum(g.weight for g in v.groups) for v in body.data.vertices]
print("Weight range",min(totals),max(totals),sum(abs(t-1)>.002 for t in totals))
for v,total in zip(body.data.vertices,totals):
    assert total>0
    for g in list(v.groups):
        body.vertex_groups[g.group].add([v.index],g.weight/total,"REPLACE")
body.parent=rig
body.matrix_parent_inverse=Matrix.Identity(4)
rig.hide_set(False)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in (body,rig):ob.select_set(True)
bpy.context.view_layer.objects.active=rig
dst=out/'RacingSkin.fbx'
bpy.ops.export_scene.fbx(filepath=str(dst),use_selection=True,object_types={'ARMATURE','MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,use_mesh_modifiers=False,mesh_smooth_type='FACE')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(dst),use_anim=False)
skin=next(o for o in bpy.context.scene.objects if o.type=='MESH')
assert len(skin.data.vertices)==9950 and len(skin.data.shape_keys.key_blocks)==5
assert skin.modifiers[0].type=='ARMATURE'
assert len(skin.data.uv_layers)>0
assert all(abs(sum(g.weight for g in v.groups)-1)<.002 for v in skin.data.vertices)
print('Skin roundtrip',skin.dimensions[:],len(skin.data.vertices),[k.name for k in skin.data.shape_keys.key_blocks])
# Export all attachments in metres, relative to their own pivots in Unity axes.
# Use flat linear colours per original part and let the lit material handle colour space.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out.parent/'regalia/PairFittings.fbx'))
import struct
with (out/'RacingTack.bytes').open('wb') as fp:
    fp.write(b'KAM1')
    for label in ['HeadA','HeadB','Bridge','Tie']:
        ob=bpy.data.objects['Fitting_'+label]
        m=ob.data
        m.calc_loop_triangles()
        tint=m.color_attributes[0]
        fp.write(struct.pack('<ii',len(m.vertices),len(m.loop_triangles)*3))
        for v in m.vertices:
            x,y,z=ob.matrix_world.to_3x3() @ v.co
            c=tint.data[v.index if tint.domain=='POINT' else next(l.index for l in m.loops if l.vertex_index==v.index)].color
            fp.write(struct.pack('<fff4B',-y,z,x,*[round(max(0,min(1,b))**(1/2.2)*255) for b in c]))
        for tri in m.loop_triangles:
            fp.write(struct.pack('<3H',*reversed(tri.vertices)))
        print(label,len(m.vertices),len(m.loop_triangles))

