"""Silent, quarter-speed side study of the actual exported run action."""
import bpy, sys
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index("--")+1])
scene=bpy.context.scene
arm=bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
a=arm.animation_data
for track in a.nla_tracks: track.mute=True
a.action=next(t for t in a.nla_tracks if t.name=="Run_Gallop").strips[0].action
cam=scene.camera
cam.location=(.04,-6,1.06)
cam.rotation_euler=(Vector((0,0,.78))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=3.05
scene.render.resolution_x=960
scene.render.resolution_y=600
scene.render.resolution_percentage=100
scene.render.image_settings.media_type='VIDEO'
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.audio_codec='NONE'
scene.render.fps=24
scene.render.filepath=str(out/'stride-quarter-speed')
scene.frame_start=1
scene.frame_end=48
scene.render.frame_map_old=1
scene.render.frame_map_new=4
scene.frame_start=4
scene.frame_end=51
bpy.ops.render.render(animation=True)
