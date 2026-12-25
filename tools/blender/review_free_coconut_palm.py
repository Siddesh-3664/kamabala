"""Offline inspection render for a rights-checked real-scale coconut palm GLB."""
import argparse
import json
import os
import sys
import bpy
from mathutils import Vector


def parse_args():
    if "--" not in sys.argv:
        raise SystemExit("Usage: blender -b --python review_free_coconut_palm.py -- --glb PATH --out DIR")
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(sys.argv[sys.argv.index("--") + 1:])


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(args.glb))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("GLB imported without mesh objects")
    bpy.context.view_layer.update()
    world_points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    minimum = Vector((min(p.x for p in world_points), min(p.y for p in world_points), min(p.z for p in world_points)))
    maximum = Vector((max(p.x for p in world_points), max(p.y for p in world_points), max(p.z for p in world_points)))
    center = (minimum + maximum) * .5
    dimensions = maximum - minimum
    triangles = sum(sum(len(poly.vertices) - 2 for poly in o.data.polygons) for o in meshes)

    ground_mat = bpy.data.materials.new("Neutral review ground")
    ground_mat.diffuse_color = (.18, .21, .14, 1)
    bpy.ops.mesh.primitive_plane_add(size=max(dimensions.x, dimensions.y, dimensions.z) * 5, location=(center.x, center.y, minimum.z))
    ground = bpy.context.object
    ground.name = "Neutral review ground"
    ground.data.materials.append(ground_mat)

    bpy.ops.object.camera_add(location=center + Vector((dimensions.x * 1.7, -dimensions.y * 1.6, dimensions.z * .16)))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(dimensions.x, dimensions.y, dimensions.z) * 1.45
    aim(camera, center)
    scene = bpy.context.scene
    scene.camera = camera
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("Palm review world")
    scene.world.color = (.22, .25, .3)
    scene.view_settings.view_transform = "AgX"
    bpy.ops.object.light_add(type="AREA", location=center + Vector((dimensions.x, dimensions.y * 1.2, dimensions.z * .35)))
    key = bpy.context.object
    key.data.energy = 3000
    key.data.shape = "DISK"
    key.data.size = max(dimensions.x, dimensions.y, dimensions.z) * .75
    aim(key, center)
    bpy.ops.object.light_add(type="AREA", location=center + Vector((-dimensions.x, dimensions.y * .5, -dimensions.z * .4)))
    fill = bpy.context.object
    fill.data.energy = 1300
    fill.data.size = max(dimensions.x, dimensions.y, dimensions.z)
    aim(fill, center)
    scene.render.filepath = os.path.join(args.out, "coconut_palm_source_review.png")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, "coconut_palm_source_review.blend"))
    bpy.ops.render.render(write_still=True)
    report = {
        "status": "import/render inspection only; no production approval",
        "blender": bpy.app.version_string,
        "source": os.path.abspath(args.glb),
        "meshObjects": len(meshes),
        "vertices": sum(len(o.data.vertices) for o in meshes),
        "triangles": triangles,
        "dimensionsMeters": [round(v, 4) for v in dimensions],
        "materials": [m.name for m in bpy.data.materials if m.name != ground_mat.name],
        "imageTextures": len([i for i in bpy.data.images if i.source == "FILE"]),
        "render": scene.render.filepath,
        "reviewBlend": os.path.join(args.out, "coconut_palm_source_review.blend"),
    }
    with open(os.path.join(args.out, "coconut_palm_source_review.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
