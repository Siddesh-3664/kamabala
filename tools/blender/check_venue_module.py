from pathlib import Path
import struct,math,sys
data=Path(sys.argv[1]).read_bytes()
tag,n,count=struct.unpack_from('<4sii',data)
assert tag==b'PAV1' and 0<n<=5000 and 0<count<=15000 and count%3==0
assert len(data)==12+n*16+2*count
points=[struct.unpack_from('<3f4B',data,12+16*i) for i in range(n)]
bulbs={round(p[2],1) for p in points if p[6]==255}
assert all(math.isfinite(a) for p in points for a in p)
assert all(7.82+p[0]>6.5 and abs(p[2])<6.3 for p in points)
for i in range(0,count,3):
    a,b,c=struct.unpack_from('<3H',data,12+16*n+2*i)
    assert max(a,b,c)<n and len({a,b,c})==3
    u=[points[b][k]-points[a][k] for k in range(3)]
    w=[points[c][k]-points[a][k] for k in range(3)]
    assert sum((u[k]*w[k-1]-u[k-1]*w[k])**2 for k in range(3))>1e-13
for z in [-4.5,-1.5,1.5,4.5]:assert z in bulbs
print('PASS geometry, clearances, indices, four lamp clusters',n,count//3)
