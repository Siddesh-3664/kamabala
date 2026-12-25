"""Read-only report for the preserved 22-bone candidate rig."""
import bpy
from pathlib import Path

arm = bpy.data.objects.get('Bubalus_Rig_CANDIDATE_PROTO')
if arm is None or arm.type != 'ARMATURE':
    raise RuntimeError('candidate quadruped armature not found')
output = Path(bpy.path.abspath('//rig-joint-report.txt'))
with output.open('w', encoding='utf-8') as f:
    f.write(f'armature_object_matrix={tuple(tuple(round(v,5) for v in row) for row in arm.matrix_world)}\n')
    f.write(f'armature_object_location={tuple(round(v,5) for v in arm.location)}\n')
    if mesh := bpy.data.objects.get('Domestic water buffalo | textured candidate'):
        f.write(f'mesh_object_matrix={tuple(tuple(round(v,5) for v in row) for row in mesh.matrix_world)}\n')
        f.write(f'mesh_object_location={tuple(round(v,5) for v in mesh.location)}\n')
    for bone in arm.data.bones:
        head = tuple(round(v, 5) for v in bone.head_local)
        tail = tuple(round(v, 5) for v in bone.tail_local)
        parent = bone.parent.name if bone.parent else '-'
        f.write(f'{bone.name}: head={head} tail={tail} length={bone.length:.5f} parent={parent}\n')
print('RIG_JOINT_REPORT=' + str(output))
