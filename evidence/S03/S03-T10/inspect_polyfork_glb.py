import bpy
from pathlib import Path
asset=Path(r'G:\Kamabala\kambala-legends\evidence\S03\S03-T10\polyfork-water-buffalo-animation-prototype.glb')
bpy.ops.import_scene.gltf(filepath=str(asset))
for a in bpy.data.actions:
 slots=getattr(a,'slots',[])
 print('ACTION',a.name,'range',tuple(a.frame_range),'slot_count',len(slots),'slot_ids',[getattr(s,'identifier','?') for s in slots])
for o in bpy.context.scene.objects:
 if o.type=='ARMATURE': print('ARMATURE',o.name,len(o.data.bones), 'action',o.animation_data.action.name if o.animation_data else None, 'slot',getattr(o.animation_data,'action_slot',None))
