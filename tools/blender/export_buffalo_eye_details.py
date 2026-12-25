"""Export the fitted eye details in the source buffalo's coordinate system."""
import bpy
import sys
from pathlib import Path

output = Path(sys.argv[sys.argv.index("--") + 1])
output.parent.mkdir(parents=True, exist_ok=True)
names = [prefix + "_" + side for prefix in ("Eyelid", "Cornea", "Pupil") for side in ("L", "R")]
bpy.ops.object.select_all(action="DESELECT")
for name in names:
    obj = bpy.data.objects.get(name)
    if not obj:
        raise RuntimeError("Missing eye detail " + name)
    obj.select_set(True)
    # Export the fitted rest geometry without the armature modifier.
bpy.context.view_layer.objects.active = bpy.data.objects[names[0]]
bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True, object_types={"MESH"},
    use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
    axis_forward="-Z", axis_up="Y", apply_unit_scale=True)
