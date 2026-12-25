from pathlib import Path
import bpy,sys
path=next(Path(sys.argv[sys.argv.index("--")+1]).glob("stride-quarter-speed*.mp4"))
movie=bpy.data.movieclips.load(str(path))
assert movie.frame_duration==48 and tuple(movie.size)==(960,600)
print("PREVIEW_CHECK", movie.frame_duration, tuple(movie.size), movie.fps)
