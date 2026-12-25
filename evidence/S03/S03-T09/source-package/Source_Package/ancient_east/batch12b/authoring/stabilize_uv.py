"""Preserve valid triangles when glTF's float32 V flip would collapse a microscopic UV."""
import math,struct

def stabilize(mesh):
 uv=mesh.uv_layers.active;rows=[]
 f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
 def det(points):
  a,b,c=points;return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 for p in mesh.polygons:
  assert len(p.vertices)==3
  coords=[tuple(uv.data[i].uv) for i in p.loop_indices];native=det(coords);exported=det([(u,f32(1-v)) for u,v in coords])
  if min(abs(native),abs(exported))>2e-14:continue
  assert p.material_index==1 and p.center.z<.2, ('Unexpected degenerate UV region',p.index)
  axis=max(range(3),key=lambda a:abs(p.normal[a]));ax=[a for a in range(3) if a!=axis];co=[mesh.vertices[i].co for i in p.vertices];cx=sum(q[ax[0]] for q in co)/3;cy=sum(q[ax[1]] for q in co)/3;uc=sum(q[0] for q in coords)/3;vc=sum(q[1] for q in coords)/3;points=[(q[ax[0]]-cx,q[ax[1]]-cy) for q in co];dd=abs(det(points));assert dd>0;fac=math.sqrt(1e-9/dd)
  for li,q in zip(p.loop_indices,points):uv.data[li].uv=(uc+q[0]*fac,vc+q[1]*fac)
  after=[tuple(uv.data[i].uv) for i in p.loop_indices];export_after=det([(u,f32(1-v)) for u,v in after]);assert min(abs(det(after)),abs(export_after))>2e-14
  rows.append({'triangle':p.index,'center_m':list(p.center),'native_UV_determinant_before':native,'actual_float32_glTF_UV_determinant_before':exported,'actual_float32_glTF_UV_determinant_after':export_after,'method':'Local dominant-plane patch around the same shared keratin atlas location, expanded only enough for stable float32 UV derivatives. Physical geometry unchanged.'})
 return rows
