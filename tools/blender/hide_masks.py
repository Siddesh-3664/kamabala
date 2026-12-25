"""Pack seamless grain, water film and silt into linear RGB."""
import bpy, numpy as np
from pathlib import Path
rng=np.random.default_rng(385)
size=512
y,x=np.mgrid[:size,:size]
def noise(w,h):
    cell=rng.random((h,w))
    u,v=x*w/size,y*h/size
    a,b=u.astype(int),v.astype(int)
    u-=a
    v-=b
    u=u*u*(3-2*u)
    v=v*v*(3-2*v)
    return ((1-u)*cell[b,a]+u*cell[b,(a+1)%w])*(1-v)+((1-u)*cell[(b+1)%h,a]+u*cell[(b+1)%h,(a+1)%w])*v
grain=.44*noise(90,220)+.34*noise(168,310)+.22*rng.random((size,size))
film=.46*noise(6,8)+.27*noise(19,13)+.16*noise(47,27)+.11*grain
grit=np.zeros_like(grain)
dy,dx=np.mgrid[-6:7,-6:7]
for i in range(1350):
    a,b=rng.integers(0,size,2)
    radius=.7+3.5*rng.random()**5
    loc=((b+dy)%size,(a+dx)%size)
    grit[loc]=np.maximum(grit[loc],np.clip(radius+.5-np.hypot(dx,dy*.82),0,1))
pixels=np.stack([grain,film,grit,np.ones_like(grain)],axis=-1).astype('f')
assert .01<grit.mean()<.08 and grain.std()>.1 and film.std()>.1
print('Mean and deviation',pixels.mean((0,1)),pixels.std((0,1)))
im=bpy.data.images.new('Race hide',size,size,alpha=False)
im.colorspace_settings.name='Non-Color'
im.pixels.foreach_set(pixels.ravel())
im.filepath_raw=str(Path('game/Assets/Art/Buffalo/Analytic/RaceHide.png').resolve())
im.file_format='PNG'
im.save()
