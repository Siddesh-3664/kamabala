"""Frame-eight Blender study of the Unity wake and C# strike samples."""
from math import sin, cos, tau

def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)

def height(x,y):
    back=-x
    age=max(0,back)/8
    bank=1-smooth(1.35,1.87,abs(y))
    env=bank*smooth(-.68,.18,back)*(1-smooth(.14,1,age))
    path=abs(abs(y)-.51)
    edge=abs(y)-(.66+max(0,back)*.17)
    ridge=1-smooth(.015,.29+age*.22,abs(edge))
    trench=(1-smooth(.055,.30,path))*(1-smooth(.05,.55,age))
    bow=(1-smooth(.03,.39,abs(back+.32+path*.52)))*(1-smooth(.08,.52,path))
    churn=env*(.26+.74*trench)*(1-smooth(.05,.57,edge))
    return .016+.059*(env*ridge+bank*bow)-.031*churn

def channel(out,obj,mesh,water,material):
    xs=[-62]+[i*.045 for i in range(-200,42)]+[42]
    ys=[-1.9+i*.04 for i in range(101)]+[6.1]
    n=len(ys)
    verts=[(x,y,height(x,y)) for x in xs for y in ys]
    faces=[(i,i+n,i+n+1,i+1) for i in range(len(verts)-n) if i%n!=n-1]
    surf=mesh('Wake',verts,faces,water)
    for face in surf.polygons:face.use_smooth=True
    obj('Wake',surf)
    data=(out/'impact.log').read_text().splitlines()
    sheet=material('Silt crest',(.32,.155,.058),.135)
    for idx,(x,y) in enumerate([(.36,-.72),(.29,.37),(-.5,-.33),(-.45,.68)]):
        t=[2,3,4,1][idx]
        _,r,h,trail=map(float,data[t].split())
        x-=t*.043*9+trail
        vs=[];fs=[]
        for i in range(32):
            a=tau*i/32
            rim=.83+.057*sin(7*a)+.036*cos(11*a)
            top=(.74+.16*sin(9*a)+.10*cos(5*a))*(.73-.27*sin(a))
            for radius,dy in [(rim-.23,0),(rim,top*h),(rim+.19,0)]:
                u=x+sin(a)*radius*r*1.28
                v=y-cos(a)*radius*r
                vs.append((u,v,height(u,v)+.004+dy))
            for j in (0,1):
                b=i*3+j;c=(i+1)%32*3+j
                fs.append((b,b+1,c+1,c))
        obj('Hoof lip',mesh('Sheet',vs,fs,sheet))
