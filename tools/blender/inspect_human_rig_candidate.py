import bpy
import json
import os
import sys
from mathutils import Vector

source = os.path.abspath(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
meshes = []
armatures = []
for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
        mins = [min(v[i] for v in vertices) for i in range(3)]
        maxs = [max(v[i] for v in vertices) for i in range(3)]
        meshes.append({
            'name': obj.name,
            'vertices': len(obj.data.vertices),
            'triangles': sum(len(p.vertices) - 2 for p in obj.data.polygons),
            'bounds': [round(maxs[i] - mins[i], 4) for i in range(3)],
            'materials': [m.name for m in obj.data.materials if m],
            'vertex_groups': len(obj.vertex_groups),
            'armature_modifiers': [m.object.name for m in obj.modifiers if m.type == 'ARMATURE' and m.object],
            'uv_layers': len(obj.data.uv_layers),
        })
    elif obj.type == 'ARMATURE':
        armatures.append({
            'name': obj.name,
            'bones': [
                {'name': b.name, 'head': [round(c, 4) for c in b.head_local], 'tail': [round(c, 4) for c in b.tail_local], 'parent': b.parent.name if b.parent else None}
                for b in obj.data.bones
            ],
        })
report = {
    'source': source,
    'blender': bpy.app.version_string,
    'objects': [{'name': o.name, 'type': o.type} for o in bpy.context.scene.objects],
    'meshes': meshes,
    'armatures': armatures,
    'actions': [{'name': a.name, 'frame_range': [a.frame_range[0], a.frame_range[1]]} for a in bpy.data.actions],
}
print('HUMAN_CANDIDATE_REPORT=' + json.dumps(report, separators=(',', ':')))
