"""Render two tracking angles, then encode three loops per view at half speed."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
combined='Kambala_Jockey_Anatomical_Rig' in s.objects
s.cycles.samples=3 if combined else 4
s.render.resolution_x=896
s.render.resolution_y=560
s.render.image_settings.file_format='PNG'
cam=s.camera
ground=next(o for o in s.objects if o.name.startswith('Review ground'))
ground.scale*=6
views=[('team',(-.95,-6,1.4),4.17),('oblique',(3,-4,1.55),4.05)] if combined else [('side',(.75,-5,1.15),3.1),('front',(5,-1.45,1.28),3.58)]
for label,loc,scale in views:
    cam.location=loc
    cam.rotation_euler=(Vector((-.57 if combined else 0,0,.84))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    for i in range(24):
        p=out/f'{label}{i:02}.png'
        if p.exists():continue
        s.frame_set(1+i//2,subframe=(i%2)*.5)
        s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
seq=s.sequence_editor_create()
for i in range(6):
    name=('team' if combined else 'side') if i<3 else ('oblique' if combined else 'front')
    strip=seq.strips.new_image(name,str(out/(name+'00.png')),channel=1,frame_start=1+i*24)
    for j in range(1,24):strip.elements.append(f'{name}{j:02}.png')
    strip.frame_final_duration=24
s.render.use_sequencer=True
s.frame_start=1;s.frame_end=144
s.render.fps=24
s.render.image_settings.media_type='VIDEO'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4'
s.render.ffmpeg.codec='H264'
s.render.ffmpeg.audio_codec='NONE'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=str(out/('TeamStride' if combined else 'StrideReview'))
bpy.ops.render.render(animation=True)
