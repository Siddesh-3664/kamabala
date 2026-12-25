import bpy, sys
from pathlib import Path

src = Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
verts = sum(len(o.data.vertices) for o in meshes)
tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
mats = sorted({m.name for o in meshes for m in o.data.materials if m})
print(f'file={src.name}')
print(f'mesh_objects={len(meshes)}')
print(f'vertices={verts}')
print(f'triangles={tris}')
print(f'materials={len(mats)}')
print(f'armatures={sum(o.type == "ARMATURE" for o in bpy.context.scene.objects)}')
print(f'dimensions={[round(v,4) for v in meshes[0].dimensions] if meshes else []}')
