import bpy
s=bpy.context.scene
a=next(o for o in s.objects if o.type=='ARMATURE')
a.data.pose_position='POSE'
for t in a.animation_data.nla_tracks:t.mute=True
a.animation_data.action=next(t for t in a.animation_data.nla_tracks if t.name=='Run_Gallop').strips[0].action
o=bpy.data.objects['Rest fit']
print('weights',[(g.name,g.index) for g in o.vertex_groups],list(o.data.vertices[0].groups))
print('body',bpy.data.objects['Domestic water buffalo | textured candidate'].matrix_world)
for f in range(1,14):
 s.frame_set(f)
 print(f, [(round(a.pose.bones[b].head.x,2),round(a.pose.bones[b].head.z,2)) for b in ['head','front_L_hoof','hind_L_hoof','front_L_lower','hind_L_lower']],tuple(round(x,2) for x in a.pose.bones['head'].matrix.to_euler()))
