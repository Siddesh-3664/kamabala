from pathlib import Path
import bpy,sys
out=Path(sys.argv[sys.argv.index('--')+1])
path=next(out.glob('TeamStride*.mp4'))
movie=bpy.data.movieclips.load(str(path))
print('Video',movie.frame_duration,tuple(movie.size),movie.fps)
assert movie.frame_duration==144 and tuple(movie.size)==(896,560) and movie.fps==24
s=bpy.context.scene
s.render.resolution_x=896;s.render.resolution_y=560;s.render.resolution_percentage=100
s.sequence_editor_create().strips.new_movie('Final',str(path),channel=1,frame_start=1)
for f in [14,88]:
    s.frame_set(f)
    s.render.filepath=str(out/('check%d.png'%f))
    bpy.ops.render.render(write_still=True)
