"""Export the licensed CC0 buffalo rig proof and its textures for Unity import testing.

Usage:
  blender --background proof.blend --python export_domestic_buffalo_unity_candidate.py -- output_dir

This creates a prototype/import-test asset. It does not approve the mesh or its
automatic weights for production use.
"""
import bpy
import hashlib
import sys
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 1:
    raise SystemExit('expected one Unity candidate output directory')
out_dir = Path(args[0]).resolve()
out_dir.mkdir(parents=True, exist_ok=True)

mesh = bpy.data.objects.get('Domestic water buffalo | textured candidate')
arm = bpy.data.objects.get('Bubalus_Rig_CANDIDATE_PROTO')
if mesh is None or mesh.type != 'MESH' or arm is None or arm.type != 'ARMATURE':
    raise RuntimeError('expected the v15 buffalo mesh and armature in the input blend')

# Extract the embedded, licensed PBR maps so Unity can import them as ordinary
# assets. Original maps are retained byte-for-byte in appearance, PNG-encoded.
texture_files = []
for name, filename in [('diffuse', 'buffalo_diffuse.png'),
                       ('normal', 'buffalo_normal.png'),
                       ('orm', 'buffalo_orm.png')]:
    image = bpy.data.images.get(name)
    if image is None or tuple(image.size) != (2048, 2048):
        raise RuntimeError(f'missing expected 2048x2048 source map: {name}')
    image.filepath_raw = str(out_dir / filename)
    image.file_format = 'PNG'
    image.save()
    texture_files.append(out_dir / filename)

for obj in bpy.context.selected_objects:
    obj.select_set(False)
mesh.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 25
bpy.context.scene.render.fps = 24

fbx_path = out_dir / 'DomesticWaterBuffalo_CandidatePrototype.fbx'
bpy.ops.export_scene.fbx(
    filepath=str(fbx_path),
    use_selection=True,
    object_types={'ARMATURE', 'MESH'},
    use_mesh_modifiers=True,
    use_mesh_modifiers_render=True,
    mesh_smooth_type='FACE',
    use_tspace=True,
    add_leaf_bones=False,
    use_armature_deform_only=False,
    armature_nodetype='NULL',
    bake_anim=True,
    bake_anim_use_nla_strips=False,
    bake_anim_use_all_actions=True,
    bake_anim_force_startend_keying=True,
    bake_anim_step=1.0,
    bake_anim_simplify_factor=0.0,
    path_mode='COPY',
    embed_textures=False,
    axis_forward='-Z',
    axis_up='Y',
    apply_unit_scale=True,
    global_scale=1.0,
    use_custom_props=True,
)

outputs = [fbx_path] + texture_files
report = [
    'status=INTERNAL UNITY IMPORT CANDIDATE; NOT PRODUCTION APPROVED',
    f'blender={bpy.app.version_string}',
    'source=domestic-rig-proof-v15/domestic_water_buffalo_rig_proof.blend',
    f'armature={arm.name}',
    f'bones={len(arm.data.bones)}',
    f'vertices={len(mesh.data.vertices)}',
    f'triangles={sum(len(poly.vertices) - 2 for poly in mesh.data.polygons)}',
    f'actions={";".join(action.name for action in bpy.data.actions if action.name.endswith("CANDIDATE_PROTO"))}',
    'coordinate_convention=+X forward, +Z up in Blender; standard FBX Unity axis conversion',
]
for path in outputs:
    report.append(f'file={path.name};bytes={path.stat().st_size};sha256={hashlib.sha256(path.read_bytes()).hexdigest()}')
(out_dir / 'unity-export-validation.txt').write_text('\n'.join(report) + '\n', encoding='utf-8')
print('\n'.join(report))
