"""Find which deform-bone class blocks Blender heat weights on the candidate mesh.

Usage: blender --background rigged-review.blend --python probe_buffalo_weight_solver.py -- report.txt
This diagnostic copies the mesh/armature and does not alter the source blend.
"""
import bpy
import sys
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 1:
    raise SystemExit('expected output report path')
out = Path(args[0]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
source_mesh = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Domestic water buffalo'))
source_arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
tests = {
    'all_deform_bones': set(),
    'no_tail_deform': {'tail_'},
    'no_hoof_deform': {'_hoof'},
    'no_tail_or_hoof': {'tail_', '_hoof'},
    'no_tail_lower_or_hoof': {'tail_', '_lower', '_hoof'},
    'body_only': {'front_', 'hind_', 'tail_'} ,
    'upper_limb_only': {'_lower', '_hoof', 'tail_'},
}
lines = []

for test_name, disabled_tokens in tests.items():
    mesh = source_mesh.copy()
    mesh.data = source_mesh.data.copy()
    mesh.name = f'Weight test mesh {test_name}'
    bpy.context.scene.collection.objects.link(mesh)
    mesh.parent = None
    for mod in list(mesh.modifiers):
        if mod.type == 'ARMATURE':
            mesh.modifiers.remove(mod)
    for group in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(group)

    arm = source_arm.copy()
    arm.data = source_arm.data.copy()
    arm.name = f'Weight test rig {test_name}'
    bpy.context.scene.collection.objects.link(arm)
    for bone in arm.data.bones:
        if any(token in bone.name for token in disabled_tokens):
            bone.use_deform = False
        if bone.name == 'root' or bone.name.startswith('ear_'):
            bone.use_deform = False

    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    result = bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    weighted = sum(1 for vertex in mesh.data.vertices if vertex.groups)
    total = len(mesh.data.vertices)
    lines.append(f'{test_name}: result={result}; weighted={weighted}/{total}; groups={len(mesh.vertex_groups)}')
    print(lines[-1])

    bpy.data.objects.remove(mesh, do_unlink=True)
    bpy.data.objects.remove(arm, do_unlink=True)

out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
