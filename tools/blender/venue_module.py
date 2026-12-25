"""Original portable trackside pavilion. Local axes along, outward, up in metres."""
from math import sin, cos, tau, pi, sqrt, isfinite
import struct,sys
from pathlib import Path
fabric=(153,25,47,0); trim=(244,174,56,0); metal=(75,74,64,0)
wood=(162,113,61,0); cable=(55,45,36,0); glass=(255,209,133,255)
v=[]; faces=[]
def add(pos,tint):
    v.append((*pos,*tint))
    return len(v)-1
def quad(a,b,c,d):faces.extend([(a,b,c),(a,c,d)])
def tube(p,q,r,c,r2=None,n=6):
    if r2 is None:r2=r
    x,y,z=[b-a for a,b in zip(p,q)]
    length=sqrt(x*x+y*y+z*z)
    x,y,z=x/length,y/length,z/length
    h=sqrt(x*x+y*y)
    u=(-y/h,x/h,0) if h>.001 else (1,0,0)
    w=(-z*u[1],z*u[0],x*u[1]-y*u[0])
    first=len(v)
    for center,radius in ((p,r),(q,r2)):
        for j in range(n):
            a=tau*j/n
            add([b+radius*(du*cos(a)+dw*sin(a)) for b,du,dw in zip(center,u,w)],c)
    for j in range(n):
        a=first+j;b=first+(j+1)%n
        quad(a,b,b+n,a+n)
def section(t):
    x=t*12-6
    z=2.75-.103*abs(sin(t*pi*3))-.018*sin(13*t*pi)
    y=-.16+.019*sin(t*25*pi)
    scallop=.125+.138*abs(sin(t*pi*18))
    return [add(pt,c) for pt,c in [
        ((x,2.58,z-.05),fabric),((x,1.32,z+.36),fabric),((x,y,z),fabric),
        ((x,y-.026,z-scallop),fabric),((x,y-.027,z-scallop),trim),
        ((x,y-.028,z-scallop-.044),trim)]]
prev=section(0)
for i in range(1,73):
    cur=section(i/72)
    for j in [0,1,2,4]:quad(prev[j],prev[j+1],cur[j+1],cur[j])
    prev=cur
for x in [-6,-2,2,6]:
    for y in [0,2.45]:
        tube((x,y,-.44),(x,y,2.75),.047,wood,.039)
        tube((x,y,2.71),(x,1.32,3.10),.037,wood)
        tube((x,y,2.14),(x,.71 if y==0 else 1.79,2.82),.028,wood)
    if abs(x)==6:
        tube((x,0,2.28),(x,-.95,2.90),.031,metal)
        tube((x,0,2.72),(x,-.95,2.9),.03,metal)
for y,z in [(0,2.68),(1.3,3.03),(2.45,2.66)]:
    tube((-6,y,z),(6,y,z),.037,wood)
# Suspended globes and cable droop
def sag(x):return 2.9-.34*(1-(x/6)**2)
for i in range(-6,6):
    tube((i,-.95,sag(i)),(i+1,-.95,sag(i+1)),.012,cable,n=4)
for x in [-4.5,-1.5,1.5,4.5]:
    z=sag(x)-.24
    tube((x,-.95,z+.1),(x,-.95,sag(x)),.017,metal)
    for j in range(5):
        a,b=pi*j/5,pi*(j+1)/5
        tube((x,-.95,z+.147*cos(a)),(x,-.95,z+.147*cos(b)),.136*sin(a)+.006,glass,.136*sin(b)+.006,8)
    tube((x,-.95,z-.13),(x,-.95,z-.25),.022,trim,.048)
# Flared PA horn, rim and recessed throat
tube((-5.97,0,2.04),(-5.97,-.25,2.04),.062,metal)
tube((-5.97,-.25,2.04),(-5.97,-.56,1.99),.046,metal,.19,12)
tube((-5.97,-.56,1.99),(-5.97,-.59,1.985),.193,(202,190,159,0),.194,12)
tube((-5.97,-.59,1.985),(-5.97,-.39,2.02),.176,(33,30,25,0),.012,12)
def write(path):
    assert 0<len(v)<5000 and len(faces)<5000
    assert all(all(isfinite(a) for a in p) and abs(p[0])<6.3 and p[1]>-1.2 for p in v)
    assert all(len(set(f))==3 and max(f)<len(v) for f in faces)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sii',b'PAV1',len(v),len(faces)*3))
        for x,y,z,*c in v:fp.write(struct.pack('<3f4B',y,z,x,*c))
        for f in faces:fp.write(struct.pack('<3H',*f))
    print(len(v),'vertices',len(faces),'triangles',path)
if __name__=='__main__':write(Path(sys.argv[1]))
