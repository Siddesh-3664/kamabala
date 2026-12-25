"""Create mobile LODs and an embedded-texture FBX from a verified CC0 coconut palm."""
import argparse
import json
import os
import sys
import bpy


def parse_args():
    if "--" not in sys.argv:
        raise SystemExit("Usage: blender -b --python create_coconut_palm_lods.py -- --glb PATH --fbx PATH --report PATH --blend PATH")
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--fbx", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--blend", required=True)
    return p.parse_args(sys.argv[sys.argv.index("--") + 1:])


def triangles(obj):
    return sum(len(poly.vertices) - 2 for poly in obj.data.polygons)


def main():
    args = parse_args()
    for path in (args.fbx, args.report, args.blend):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(args.glb))
    source_meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(source_meshes) != 4:
        raise RuntimeError(f"Expected four source mesh groups (trunk, fronds, leaflets, coconuts); found {len(source_meshes)}")

    texture_dir = os.path.join(os.path.dirname(os.path.abspath(args.fbx)), "PalmTextures")
    os.makedirs(texture_dir, exist_ok=True)
    for i, image in enumerate([im for im in bpy.data.images if im.source == "FILE"]):
        safe_name = bpy.path.clean_name(image.name or f"PalmTexture_{i}")
        image.filepath_raw = os.path.join(texture_dir, safe_name + ".png")
        image.file_format = "PNG"
        image.save()

    source_tris = sum(triangles(o) for o in source_meshes)
    entries = []
    ratios = {"LOD0": 1.0, "LOD1": .35, "LOD2": .06}
    for lod_name, leaf_ratio in ratios.items():
        root = bpy.data.objects.new("CoconutPalm_15m_" + lod_name, None)
        bpy.context.collection.objects.link(root)
        lod_total = 0
        for source in source_meshes:
            original_triangles = triangles(source)
            obj = source.copy()
            obj.data = source.data.copy()
            obj.name = source.name.replace("Coconut palm with curved trunk, 15 m", "CoconutPalm") + "_" + lod_name
            bpy.context.collection.objects.link(obj)
            world_matrix = source.matrix_world.copy()
            obj.parent = root
            obj.matrix_parent_inverse = root.matrix_world.inverted()
            obj.matrix_world = world_matrix
            if lod_name != "LOD0" and "Leaflets" in source.name:
                modifier = obj.modifiers.new("Mobile leaflet decimation", "DECIMATE")
                modifier.ratio = leaf_ratio
                bpy.context.view_layer.objects.active = obj
                obj.select_set(True)
                bpy.ops.object.modifier_apply(modifier=modifier.name)
                obj.select_set(False)
            final_triangles = triangles(obj)
            if final_triangles <= 0 or final_triangles > original_triangles:
                raise RuntimeError(f"Invalid {lod_name} result for {source.name}: {final_triangles} triangles")
            lod_total += final_triangles
            entries.append({"lod": lod_name, "object": obj.name, "triangles": final_triangles, "sourceTriangles": original_triangles})
        if lod_total > source_tris:
            raise RuntimeError(f"{lod_name} exceeds source triangle count")
        root["triangle_count"] = lod_total

    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    export_objects = [o for o in bpy.context.scene.objects if o.type in {"MESH", "EMPTY"}]
    for obj in export_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in export_objects if o.type == "EMPTY" and o.name.endswith("LOD0"))
    bpy.ops.export_scene.fbx(
        filepath=os.path.abspath(args.fbx), use_selection=True, object_types={"MESH", "EMPTY"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=False,
        axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True,
        use_mesh_modifiers=True, add_leaf_bones=False, mesh_smooth_type="FACE",
    )
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
    totals = {lod: sum(item["triangles"] for item in entries if item["lod"] == lod) for lod in ratios}
    report = {
        "status": "Blender LOD generation and FBX export pass; Unity import/visual/performance validation pending",
        "blender": bpy.app.version_string,
        "source": os.path.abspath(args.glb),
        "sourceTriangleCount": source_tris,
        "lodTriangleCounts": totals,
        "lodLeafletDecimateRatios": ratios,
        "meshGroups": entries,
        "lodCount": len(ratios),
        "textures": len([im for im in bpy.data.images if im.source == "FILE"]),
        "fbx": os.path.abspath(args.fbx),
        "blend": os.path.abspath(args.blend),
        "materialSource": "Preserved glTF materials and embedded texture images; inspect Unity import before use",
    }
    with open(os.path.abspath(args.report), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
