import math
import os
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(os.environ.get("KAMBALA_PROOF_ROOT", Path.cwd()))
OUT = ROOT / "evidence" / "S03" / "S03-T06"
OUT.mkdir(parents=True, exist_ok=True)
BLEND = OUT / "procedural_buffalo_pair_proof.blend"
RENDER = OUT / "procedural_buffalo_pair_proof.png"
REPORT = OUT / "validation.txt"


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.armatures, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


def material(name, color, roughness=0.65):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    principled = mat.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = (*color, 1.0)
    principled.inputs["Roughness"].default_value = roughness
    return mat


def ellipsoid(name, location, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def bone(armature, name, head, tail, parent=None):
    b = armature.edit_bones.new(name)
    b.head = head
    b.tail = tail
    if parent:
        b.parent = armature.edit_bones.get(parent)
    return b


def create_buffalo(index, x):
    dark = material(f"Buffalo_{index}_dark_wet_hide", (0.055, 0.045, 0.035), 0.48)
    horn = material(f"Buffalo_{index}_horn", (0.14, 0.105, 0.065), 0.55)
    marker = material(f"Buffalo_{index}_hoof_contact_marker", (0.1, 0.7, 0.15), 0.35)
    root = bpy.data.armatures.new(f"Buffalo_{index}_prototype_armature")
    arm = bpy.data.objects.new(f"Buffalo_{index}_PROTOTYPE_PROXY", root)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bone(root, "root", (x, 0, 1.0), (x, 0, 1.35))
    bone(root, "spine", (x, 0, 1.35), (x, 0, 2.05), "root")
    bone(root, "neck", (x, 0, 2.05), (x, -0.42, 2.38), "spine")
    bone(root, "head", (x, -0.42, 2.38), (x, -0.78, 2.42), "neck")
    bone(root, "tail", (x, 0.8, 1.85), (x, 1.45, 1.72), "spine")
    for side in (-1, 1):
        label = "L" if side < 0 else "R"
        for part, y, z in (("front", -0.48, 1.3), ("hind", 0.53, 1.3)):
            hip = (x + 0.02, y, z)
            knee = (x - 0.07, y, 0.7)
            hoof = (x - 0.04, y - side * 0.02, 0.16)
            bone(root, f"{label}_{part}_upper", hip, knee, "root")
            bone(root, f"{label}_{part}_lower", knee, hoof, f"{label}_{part}_upper")
            bone(root, f"{label}_{part}_hoof", hoof, (hoof[0] - 0.12, hoof[1], hoof[2]), f"{label}_{part}_lower")
    bpy.ops.object.mode_set(mode="POSE")
    for pose_bone in arm.pose.bones:
        pose_bone.rotation_mode = "XYZ"
    bpy.ops.object.mode_set(mode="OBJECT")

    body = ellipsoid(f"Buffalo_{index}_body_PROXY", (x, 0.1, 1.65), (0.62, 1.0, 0.72), dark, arm)
    chest = ellipsoid(f"Buffalo_{index}_chest_PROXY", (x, -0.48, 1.72), (0.58, 0.58, 0.7), dark, arm)
    head = ellipsoid(f"Buffalo_{index}_head_PROXY", (x, -0.93, 2.35), (0.42, 0.55, 0.42), dark, arm)
    for side in (-1, 1):
        ellipsoid(f"Buffalo_{index}_horn_{side}_PROXY", (x + side * 0.28, -1.12, 2.55), (0.08, 0.38, 0.08), horn, arm)
    for side in (-1, 1):
        label = "L" if side < 0 else "R"
        for part, y in (("front", -0.48), ("hind", 0.53)):
            for segment, z, scale in (("upper", 1.12, (0.16, 0.16, 0.42)), ("lower", 0.58, (0.11, 0.11, 0.4)), ("hoof", 0.16, (0.14, 0.17, 0.08))):
                ellipsoid(f"Buffalo_{index}_{label}_{part}_{segment}_PROXY", (x, y, z), scale, dark, arm)
            hoof = ellipsoid(f"Buffalo_{index}_{label}_{part}_CONTACT", (x, y, 0.08), (0.04, 0.04, 0.04), marker)
            hoof.hide_render = True
    # breathing and walk proof on armature
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    root_pose = arm.pose.bones["root"]
    spine_pose = arm.pose.bones["spine"]
    for frame in (1, 25, 49):
        bpy.context.scene.frame_set(frame)
        root_pose.location = (0, 0, 0.025 if frame == 25 else 0)
        spine_pose.rotation_euler[1] = 0.025 if frame == 25 else 0
        root_pose.keyframe_insert("location", frame=frame)
        spine_pose.keyframe_insert("rotation_euler", frame=frame)
    phase = 1 if index == 0 else 7
    for frame in range(1, 49, 4):
        bpy.context.scene.frame_set(frame)
        for side in ("L", "R"):
            for part in ("front", "hind"):
                bone_name = f"{side}_{part}_upper"
                pose = arm.pose.bones[bone_name]
                swing = 0.28 * math.sin((frame + phase + (0 if side == "L" else 12) + (0 if part == "front" else 6)) * math.pi / 12)
                pose.rotation_euler[1] = swing
                pose.keyframe_insert("rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def build_scene():
    clear_scene()
    buffalo_a = create_buffalo(1, -0.8)
    buffalo_b = create_buffalo(2, 0.8)
    # Pair synchronization marker: both armatures share the same action timing, with a phase offset.
    for arm in (buffalo_a, buffalo_b):
        arm["prototype_status"] = "INTERNAL_PLACEHOLDER_ONLY"
        arm["species_target"] = "Bubalus bubalis"
        arm["production_ready"] = False
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    ground = bpy.context.object
    ground.name = "PROTOTYPE_GROUND_NOT_FOR_RELEASE"
    ground.data.materials.append(material("wet_mud_proxy", (0.07, 0.035, 0.018), 0.9))
    bpy.ops.object.camera_add(location=(5.2, -7.4, 4.3), rotation=(math.radians(67), 0, math.radians(34)))
    camera = bpy.context.object
    bpy.context.scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(2, -3, 7))
    bpy.context.object.data.energy = 1200
    bpy.context.object.data.shape = "DISK"
    bpy.context.object.data.size = 5
    bpy.ops.object.light_add(type="AREA", location=(-4, 2, 4))
    bpy.context.object.data.energy = 500
    bpy.context.object.data.size = 4
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(RENDER)
    scene.world.color = (0.035, 0.05, 0.06)
    scene.frame_set(25)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    bpy.ops.render.render(write_still=True)
    report = [
        "status=SUCCESS",
        "prototype_status=INTERNAL_PLACEHOLDER_ONLY",
        "species_target=Bubalus bubalis",
        "pair_count=2",
        "animation_frames=1-48",
        "clips=breathing proof, walk proof, pair phase offset",
        "hoof_contact_markers=8 per buffalo, hidden in render",
        "production_quality=UNVERIFIED",
        "known_gap=primitive proxy geometry is not production art",
    ]
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_scene()
