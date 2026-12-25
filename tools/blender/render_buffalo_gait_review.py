"""Render a side-on gait sequence from the analytic study for visual review."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
arm = bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
gait = (sys.argv[sys.argv.index("--") + 2:] or ["Run_Gallop"])[0]
track = next(t for t in arm.animation_data.nla_tracks if t.name == gait)
for track in arm.animation_data.nla_tracks:
    track.mute = True
action = next(t for t in arm.animation_data.nla_tracks if t.name == gait).strips[0].action
arm.animation_data.action = action
frames = {"Walk_Contact": 24, "Trot_Cycle": 16, "Run_Gallop": 12, "Sprint_Gallop": 9}[gait]
scene.frame_start, scene.frame_end = 1, frames
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 800, 500
scene.render.resolution_percentage = 100
bpy.ops.object.camera_add(location=(0, -4.5, 1.65))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, .85)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 3.25
scene.camera = camera
for frame in range(1, frames + 1):
    scene.frame_set(frame)
    scene.render.filepath = str(out / f"frame-{frame:02d}.png")
    bpy.ops.render.render(write_still=True)
