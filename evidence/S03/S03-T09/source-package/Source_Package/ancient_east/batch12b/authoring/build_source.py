import bpy,json,math,bmesh,sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent.parent
TIER=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'GAME'
HERO=TIER=='HERO'
KEY='ancient_east_water_buffalo'
bpy.ops.wm.read_factory_settings(use_empty=True)
def sm(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def gauss(x,m,s):return math.exp(-((x-m)/s)**2)
def warp(p,i=None):
 x,y,z=p;head=sm(2.3,3.2,y);leg=1-sm(-1.5,-.5,z)
 # New wide ribcage and working shoulder; preserve limb landmarks and pelvic structure.
 xx=x*(1.17+.06*gauss(y,1.4,1.5)*(1-leg))
 xx+=math.copysign(.055*gauss(y,1.8,1.5)*gauss(z,1.0,1.25),x) if x else 0
 xx+=math.copysign(.10*gauss(y,.40,.34)*gauss(z,1.1,1.1),x) if x else 0
 zz=z+.10*gauss(y,1.1,1.4)*sm(1.2,2.2,z)-.09*gauss(y,-.7,1.2)*sm(1.4,2.2,z)
 # Heavier low-set cranial mass, broad frontal plane, and a longer flat muzzle.
 xx=xx*(1-head)+x*(1.19+.55*sm(3.9,4.7,y))*head
 zz-=head*(.32+.14*max(0,y-3.2))
 yy=y+.05*head*sm(3.9,4.7,y)
 # Remove the cow's hanging throat: retain buffalo throat volume and tighter underside.
 zz+=.17*gauss(y,2.0,.6)*gauss(z,-.3,.7)
 # Expanded soft-ground feet, shorter canonical height, flat soles.
 foot=1-sm(-2.8,-2.1,z)
 if foot:
  legx=math.copysign(.77 if y>0 else .62,x)
  xx+=(x-legx)*.14*foot
  zz=max(-3.1998,zz)
 # Flatten dairy udder volume, retaining coherent adult female anatomy.
 if -.7<x<.7 and -3.5<y<-2 and -.7<z<-.1:zz+=.12*gauss(y,-2.8,.6)
 if i is not None and 1616<=i<=1753:
  w=sm(.55,1.20,abs(x));zz-=.62*w;yy-=.06*w;xx*=1+.08*w
 return Vector((xx*.31,yy*.31,(zz+3.1998)*.31))
def mat(name,color,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;return m
skin=mat('Buffalo hide | original graphite slate',(.055,.069,.071),.62)
n=skin.node_tree.nodes;l=skin.node_tree.links;bs=n.get('Principled BSDF');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=160;noise.inputs['Detail'].default_value=3.0;bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.09;bump.inputs['Distance'].default_value=.003;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
keratin=mat('Buffalo horn and hoof | original keratin',(.09,.085,.068),.48)
eye=mat('Buffalo eyes | original wet umber',(.008,.006,.004),.27)
eye.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.32
raw=json.loads((R/'source/sanitized_mesh_data.json').read_text());d=raw[0];eyeids=set(range(1968,2072))|set(range(2330,2352));keep_face=lambda f:max(f)<2352 and not all(i in eyeids for i in f);verts=[warp(p,i) for i,p in enumerate(d['vertices'][:2352])];faces=[f for f in d['faces'] if keep_face(f)]
# Re-author the original connected horn extrusion rather than adding collars.
rings=[[1754,1756,1758,1760,1764,1762],[1772,1776,1774,1770,1766,1768],[1778,1780,1782,1784,1788,1786],[1796,1800,1798,1794,1792,1790],[1802,1804,1806,1808,1812,1810],[1820,1824,1822,1818,1816,1814],[1828,1826,1830,1832,1836,1834],[1844,1848,1846,1842,1840,1838],[1852,1850,1854,1856,1860,1858]]
centers=[(.68,3.44,2.55),(.99,3.31,2.59),(1.43,3.05,2.62),(1.86,2.71,2.75),(2.19,2.32,2.94),(2.34,1.97,3.18),(2.35,1.72,3.46),(2.27,1.55,3.72),(2.13,1.50,3.91),(1.98,1.53,4.07)]
radii=[.25,.29,.27,.24,.20,.155,.110,.070,.036]
# Keep r0 attached to the cranial mesh; all later rings share its ordered perimeter.
rc=sum((Vector(d['vertices'][i]) for i in rings[0]),Vector())/6
angles=[math.atan2(d['vertices'][i][2]-rc.z,d['vertices'][i][1]-rc.y) for i in rings[0]]
for side in [1,-1]:
 for idx in rings[0]:
  p=Vector(d['vertices'][idx]);p=rc+(p-rc)*1.12;p.x+=.075;p.y-=.035;p.x*=side;verts[idx+(side<0)]=warp(p)
 for j in range(1,9):
  c=Vector(centers[j]);prev=Vector(centers[j-1]);nex=Vector(centers[j+1]);t=(nex-prev).normalized();u=Vector((0,1,0));u=(u-t*u.dot(t)).normalized();v=t.cross(u).normalized()
  for k,idx in enumerate(rings[j]):
   # Slightly compressed upper/lower faces form credible triangular buffalo keratin.
   a=angles[k];rad=radii[j]*(1+.10*math.cos(3*a));p=c+u*(math.cos(a)*rad)+v*(math.sin(a)*rad*.80);p.x*=side;verts[idx+(side<0)]=warp(p)
 p=Vector(centers[-1]);p.x*=side;verts[1862+(side<0)]=warp(p)
# Socket closure is built from the actual open orbital loops: shallow dark ocular caps,
# sharing boundary vertices with the eyelids. No separate protruding spheres.
import collections
edges=collections.Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
bd=[(a,b) for f in faces for a,b in zip(f,f[1:]+f[:1]) if edges[tuple(sorted((a,b)))]==1]
eye_face_start=len(faces)
for side in [1,-1]:
 edge=[(a,b) for a,b in bd if verts[a].x*side>0];ids=sorted(set(i for e in edge for i in e));c=sum((verts[i] for i in ids),Vector())/len(ids);c+=Vector((side*.0015,.001,.0003));ci=len(verts);verts.append(c)
 for a,b in edge:faces.append((b,a,ci))
# Broad, local corrective smoothing in the shoulder only; preserve feet and head.
adj=[set() for _ in verts]
for face in faces:
 for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
# Separate the upper oral roof and lower oral floor inside the preserved outer muzzle.
for i in range(1206,1419):
 verts[i].z += -.022 if i<=1303 else .015
 if d['vertices'][i][1]<4.15:verts[i].x*=.82
# Local attachment relaxation removes a fold at the now-drooping ear root only.
for repeat in range(8):
 old=[v.copy() for v in verts]
 for i in range(1560,1754):
  x,y,z=d['vertices'][i];w=.4*gauss(abs(x),.66,.14)*gauss(y,3.20,.22)
  if adj[i]:verts[i]=old[i].lerp(sum((old[j] for j in adj[i]),Vector())/len(adj[i]),w)
for repeat in range(7):
 old=[v.copy() for v in verts]
 for i,v in enumerate(old):
  if i>=2352:continue
  x,y,z=d['vertices'][i];w=.32*gauss(y,.40,.85)*gauss(z,1.1,1.4)*sm(.35,.85,abs(x))
  if w and adj[i]:verts[i]=v.lerp(sum((old[j] for j in adj[i]),Vector())/len(adj[i]),w)
m=bpy.data.meshes.new('Buffalo redesigned continuous body');m.from_pydata(verts,[],faces);m.update()
uv=m.uv_layers.new(name='BuffaloUV');old_loop=0;new_loop=0;edgeuv={}
for of in d['faces']:
 ou=d['uv'][old_loop:old_loop+len(of)];old_loop+=len(of)
 if not keep_face(of):continue
 for k,i in enumerate(of):
  u,v=ou[k];uv.data[new_loop].uv=(.02+.96*u,.19+.79*v);new_loop+=1
 for k,(a,b) in enumerate(zip(of,of[1:]+of[:1])):
  edgeuv[(a,b)]=((.02+.96*ou[k][0],.19+.79*ou[k][1]),(.02+.96*ou[(k+1)%len(of)][0],.19+.79*ou[(k+1)%len(of)][1]))
for side in [1,-1]:
 edge=[(a,b) for a,b in bd if verts[a].x*side>0];pts=[edgeuv[(a,b)][0] for a,b in edge];cc=(sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
 for a,b in edge:
  aa,bb=edgeuv[(a,b)]
  for p in [bb,aa,cc]:uv.data[new_loop].uv=p;new_loop+=1
assert new_loop==len(m.loops)
o=bpy.data.objects.new('Buffalo body, skull, ears, connected horn roots and hooves',m);bpy.context.collection.objects.link(o)
m.attributes.new('HornT','FLOAT','POINT');m.attributes.new('HornKind','FLOAT','POINT')
ht=m.attributes['HornT'];hk=m.attributes['HornKind']
for side in [1,-1]:
 for j,ring in enumerate(rings):
  for k,i in enumerate(ring):ht.data[i+(side<0)].value=j/9+.012*math.sin(angles[k]*3);hk.data[i+(side<0)].value=1
 ht.data[1862+(side<0)].value=1;hk.data[1862+(side<0)].value=1
for ma in [skin,keratin,eye]:m.materials.append(ma)
for f in m.polygons:
 f.use_smooth=True
 if f.index>=eye_face_start or all((1968<=i<=2071 or 2330<=i<=2351) for i in f.vertices):f.material_index=2
 elif all(1766<=i<=1863 for i in f.vertices) or all(d['vertices'][i][2]<-2.63 for i in f.vertices):f.material_index=1
# Keratin root color/roughness begins with the adjoining skin values, then fades
# over the connected horn surface. Hoof keratin stays dark. No painted random spots.
kn=keratin.node_tree.nodes;kl=keratin.node_tree.links;kbs=kn.get('Principled BSDF')
kt=kn.new('ShaderNodeAttribute');kt.attribute_name='HornT';kk=kn.new('ShaderNodeAttribute');kk.attribute_name='HornKind'
kr=kn.new('ShaderNodeValToRGB');kr.color_ramp.elements[0].position=.12;kr.color_ramp.elements[0].color=(.055,.069,.071,1);kr.color_ramp.elements[1].position=.30;kr.color_ramp.elements[1].color=(.035,.040,.034,1);kr.color_ramp.interpolation='EASE';kl.new(kt.outputs['Fac'],kr.inputs[0])
km=kn.new('ShaderNodeMixRGB');km.blend_type='MIX';km.inputs[1].default_value=(.022,.027,.024,1);kl.new(kk.outputs['Fac'],km.inputs[0]);kl.new(kr.outputs['Color'],km.inputs[2]);kl.new(km.outputs[0],kbs.inputs['Base Color'])
krough=kn.new('ShaderNodeMapRange');krough.inputs['From Min'].default_value=.12;krough.inputs['From Max'].default_value=.3;krough.inputs['To Min'].default_value=.62;krough.inputs['To Max'].default_value=.48;kl.new(kt.outputs['Fac'],krough.inputs[0]);kl.new(krough.outputs[0],kbs.inputs['Roughness'])
# Fine transverse growth ridges are attached to the actual horn-length attribute.
wave=kn.new('ShaderNodeMath');wave.operation='MULTIPLY';wave.inputs[1].default_value=220;kl.new(kt.outputs['Fac'],wave.inputs[0]);sine=kn.new('ShaderNodeMath');sine.operation='SINE';kl.new(wave.outputs[0],sine.inputs[0]);kb=kn.new('ShaderNodeBump');kb.inputs['Strength'].default_value=.16;kb.inputs['Distance'].default_value=.0014;kl.new(sine.outputs[0],kb.inputs['Height']);kl.new(kb.outputs[0],kbs.inputs['Normal'])

sub=o.modifiers.new('Anatomical surface subdivision','SUBSURF');sub.levels=3 if HERO else 2;sub.render_levels=sub.levels
# Original vertex color field darkens the broad moist muzzle without a fourth material.
rough=m.attributes.new('HideRoughness','FLOAT','POINT')
tailmask=m.attributes.new('TailMask','FLOAT','POINT')
m.color_attributes.new(name='OriginalHideColor',type='FLOAT_COLOR',domain='POINT')
rough=m.attributes['HideRoughness'];tailmask=m.attributes['TailMask'];col=m.color_attributes['OriginalHideColor']
for i,v in enumerate(m.vertices):
 p=d['vertices'][i] if i<2352 else [0,0,0];x,y,z=p;mask=sm(4.35,4.72,y)
 dust=sm(1.25,2.3,z)*(1-sm(2.3,3.4,y))*.14;warm=(1-sm(-.4,.5,z))*(1-sm(2.3,3.4,y))*.12
 base=Vector((.055,.069,.071)).lerp(Vector((.080,.087,.082)),dust).lerp(Vector((.067,.064,.057)),warm).lerp(Vector((.018,.025,.025)),mask)
 tm=sm(4.2,4.4,-y)*(1-sm(.2,.35,abs(x)))*(1-sm(-.35,-.1,z));tailmask.data[i].value=tm;base=base.lerp(Vector((.018,.023,.022)),tm)
 col.data[i].color=(*base,1);rough.data[i].value=(.65+.06*dust-.24*mask)*(1-tm)+.79*tm
attr=skin.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='OriginalHideColor';skin.node_tree.links.new(attr.outputs['Color'],skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
# Authored regional roughness with restrained broad hide variation, not uniform flat color.
sn=skin.node_tree.nodes;sl=skin.node_tree.links;sbs=sn.get('Principled BSDF');ra=sn.new('ShaderNodeAttribute');ra.attribute_name='HideRoughness';rn=sn.new('ShaderNodeTexNoise');rn.inputs['Scale'].default_value=18;rn.inputs['Detail'].default_value=2;rm=sn.new('ShaderNodeMath');rm.operation='MULTIPLY_ADD';rm.inputs[1].default_value=.07;rm.inputs[2].default_value=-.035;sl.new(rn.outputs['Fac'],rm.inputs[0]);add=sn.new('ShaderNodeMath');add.operation='ADD';sl.new(ra.outputs['Fac'],add.inputs[0]);sl.new(rm.outputs[0],add.inputs[1]);sl.new(add.outputs[0],sbs.inputs['Roughness'])
# Actual UV-aligned keratin fibres complement the sparse transverse growth rings.
kuv=kn.new('ShaderNodeTexCoord');kmul=kn.new('ShaderNodeVectorMath');kmul.operation='MULTIPLY';kmul.inputs[1].default_value=(520,7,1);kl.new(kuv.outputs['UV'],kmul.inputs[0]);knoise=kn.new('ShaderNodeTexNoise');knoise.inputs['Scale'].default_value=1;knoise.inputs['Detail'].default_value=2;kl.new(kmul.outputs[0],knoise.inputs['Vector']);kh=kn.new('ShaderNodeMath');kh.operation='MULTIPLY_ADD';kh.inputs[1].default_value=.42;kl.new(knoise.outputs['Fac'],kh.inputs[0]);kl.new(sine.outputs[0],kh.inputs[2]);kl.new(kh.outputs[0],kb.inputs['Height'])
# Subdivide the anatomical control cage, then add three restrained neck folds.
bpy.context.view_layer.objects.active=o;o.select_set(True)
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(m);bm.free()
bpy.ops.object.modifier_apply(modifier=sub.name);print('BUILD_SUBDIVIDED',TIER,flush=True)
m=o.data;m.update()
# Freeze normals before edits to avoid repeated global normal recalculation per vertex.
fold_normals=[v.normal.copy() for v in m.vertices]
for v in m.vertices:
 x,y,z=v.co;env=sm(.16,.30,abs(x))*sm(1.02,1.20,z)*(1-sm(1.55,1.75,z))*sm(.55,.68,y)*(1-sm(.99,1.12,y))
 if env:
  depth=0
  for k,c in enumerate([.77,.94]):
   curve=c+.07*(z-1.3)+.035*math.sin((z-1.05)*5+k*.35);depth-=.0055*math.exp(-((y-curve)/.012)**2)
  v.co+=fold_normals[v.index]*depth*env
m.update()
# Longitudinal shape in the small tail tuft, keeping seven restrained integrated bundles.
for v in m.vertices:
 x,y,z=v.co
 if abs(x)<.105 and y<-1.32 and .46<z<.91:
  mask=sm(.46,.55,z)*(1-sm(.82,.91,z));cy=-1.425-.035*(z-.65);ang=math.atan2(y-cy,x);fac=1+.09*math.cos(7*ang+.5*z)*mask
  v.co.x*=fac;v.co.y=cy+(y-cy)*fac
# Stable sole-contact plane; compress only the lowest 2 cm, preserving toe volumes.
for v in m.vertices:
 if v.co.z<.045:
  w=1-sm(.023,.045,v.co.z);v.co.z=(1-w)*v.co.z+w*.003
print('BUILD_FOLDS_AND_TAIL',TIER,flush=True)
if HERO:
 bpy.context.view_layer.objects.active=o;dc=o.modifiers.new('Hero curvature-preserving density budget','DECIMATE');dc.decimate_type='COLLAPSE';dc.ratio=.56;dc.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dc.name);m=o.data
print('BUILD_DENSITY_READY',TIER,flush=True)
# Four actual closed interdigital grooves extend from the toe toward the heel.
# The wedge ends before the heel and before the coronet, retaining both connections.
groove=keratin.copy();groove.name='Temporary groove surface';m.materials.append(groove)
for side in [1,-1]:
 for fore in [True,False]:
  y0,y1=(1.22,2.20) if fore else (-3.95,-3.10);cx0=1.118 if fore else .721;cy0=1.8 if fore else -3.5;cv=[]
  for yy,fac in [(y0-.06,.18),(y0,.65),(y0+.08,1),(y1,1)]:
   cx=warp((side*(cx0+.08*(yy-cy0)),yy,-3.05)).x;Y=yy*.31;top=.115*fac
   cv.extend([(cx-.017*fac,Y,-.08),(cx+.017*fac,Y,-.08),(cx+.004*fac,Y,top),(cx-.004*fac,Y,top)])
  cf=[(3,2,1,0),(12,13,14,15)]
  for j in range(3):
   for k in range(4):cf.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
  cm=bpy.data.meshes.new('Temporary interdigital cutter');cm.from_pydata(cv,[],cf);cm.update()
  cbm=bmesh.new();cbm.from_mesh(cm);bmesh.ops.recalc_face_normals(cbm,faces=list(cbm.faces))
  if cbm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(cbm,faces=list(cbm.faces))
  assert cbm.calc_volume(signed=True)>0;cbm.to_mesh(cm);cbm.free();cb=bpy.data.objects.new('Temporary interdigital cutter',cm);bpy.context.collection.objects.link(cb)
  for ma in [skin,keratin,eye,groove]:cm.materials.append(ma)
  for f in cm.polygons:f.material_index=3
  bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Actual divided hoof groove','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cb;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cb,do_unlink=True)
m=o.data
# Soften only the new groove rims. The main anatomical surface is untouched.
bm=bmesh.new();bm.from_mesh(m);layer=bm.edges.layers.float.new('bevel_weight_edge')
for e in bm.edges:e[layer]=1 if any(f.material_index==3 for f in e.link_faces) else 0
bm.to_mesh(m);bm.free();be=o.modifiers.new('Soft keratin groove rims','BEVEL');be.limit_method='WEIGHT';be.width=.0014;be.segments=2;be.affect='EDGES';be.material=3;bpy.ops.object.modifier_apply(modifier=be.name)
m=o.data
# Remove zero-area slivers created by exact planar sole compression, preserving a closed mesh.
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.dissolve_degenerate(bm,dist=1e-7,edges=list(bm.edges));bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
# Collapse only microscopic sole/rim slivers with the closed-manifold link condition.
# This removes numerical scraps without opening holes or discarding faces independently.
micro_collapses=0
for _ in range(200):
 small=sorted([f for f in bm.faces if f.calc_area()<1e-12],key=lambda f:f.calc_area())
 if not small:break
 choice=None
 for f in small:
  for e in sorted(f.edges,key=lambda e:e.calc_length()):
   a,b=e.verts;na={x.other_vert(a) for x in a.link_edges};nb={x.other_vert(b) for x in b.link_edges}
   if len(na&nb)==2 and len(e.link_faces)==2 and e.calc_length()<1e-4:choice=e;break
  if choice:break
 assert choice is not None,'Unresolved micro sliver'
 bmesh.ops.collapse(bm,edges=[choice],uvs=True);micro_collapses+=1
assert not any(f.calc_area()<1e-12 for f in bm.faces)
bm.to_mesh(m);bm.free();m.update()
# Planar UV patches for the added cut faces occupy the deliberately reserved lower strip.
uv=m.uv_layers.active
def cut_uv_patch(p):
 n=p.normal;axis=max(range(3),key=lambda a:abs(n[a]));axes=[a for a in range(3) if a!=axis];sector=axis*2+(1 if n[axis]>0 else 0)
 for li in p.loop_indices:
  co=m.vertices[m.loops[li].vertex_index].co
  if axis==0:uu=(co.y+1.4)/2.2;vv=(co.z+.02)/.18
  elif axis==1:uu=(co.x+.5)/1.0;vv=(co.z+.02)/.18
  else:uu=(co.x+.5)/1.0;vv=(co.y+1.4)/2.2
  uv.data[li].uv=((sector+max(0,min(1,uu))*.90+.05)/6,.015+max(0,min(1,vv))*.14)

uv_repairs=0
for p in m.polygons:
 if p.material_index==3:
  cut_uv_patch(p);p.material_index=1;p.use_smooth=True
# Boolean interpolation can leave a valid tiny hoof triangle on a collapsed inherited UV edge.
# Give those faces the same real dominant-plane cut-surface UV projection, not a zero-UV exception.
for p in m.polygons:
 a,b,c=[uv.data[i].uv for i in p.loop_indices];det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
 if abs(det)<2e-14:
  assert p.material_index==1 and p.center.z<.2
  cut_uv_patch(p);uv_repairs+=1
  a,b,c=[uv.data[i].uv for i in p.loop_indices];det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  if abs(det)<2e-14:
   # Numerically safe local planar patch for a microscopic, nonzero physical triangle.
   axis=max(range(3),key=lambda a:abs(p.normal[a]));ax=[a for a in range(3) if a!=axis];co=[m.vertices[i].co for i in p.vertices];cx=sum(q[ax[0]] for q in co)/3;cy=sum(q[ax[1]] for q in co)/3;uu=sum(uv.data[i].uv.x for i in p.loop_indices)/3;vv=sum(uv.data[i].uv.y for i in p.loop_indices)/3;points=[(q[ax[0]]-cx,q[ax[1]]-cy) for q in co];a,b,c=points;dd=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]));fac=math.sqrt(1e-9/dd)
   for li,q in zip(p.loop_indices,points):uv.data[li].uv=(uu+q[0]*fac,vv+q[1]*fac)
   a,b,c=[uv.data[i].uv for i in p.loop_indices];det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  assert abs(det)>=2e-14, ('Cut UV remains degenerate',p.index,det)
m.materials.pop(index=3)
m.update()
# Physical fold and hoof-groove rims use split normals rather than averaging across sharp creases.
m.set_sharp_from_angle(angle=math.radians(60))
bm=bmesh.new();bm.from_mesh(m);m.calc_loop_triangles()
qa={'stage':'Authored procedural mesh before image-PBR conversion; final exports independently audited','actual_hoof_UV_projection_repairs':uv_repairs,'manifold_micro_edge_collapses':micro_collapses,'vertices':len(m.vertices),'triangles':len(m.loop_triangles),'materials':[ma.name for ma in m.materials],'boundary_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'inconsistent_winding_edges':sum(e.is_manifold and not e.is_contiguous for e in bm.edges),'signed_volume_m3':bm.calc_volume(signed=True),'zero_area_faces':sum(f.area<1e-14 for f in m.polygons),'micro_area_faces_below_1e_12_m2':sum(f.area<1e-12 for f in m.polygons),'rig':False,'runtime_UV_and_baking':'Native UV finalized; image bake and final float32 export UV stabilization independently recorded','source':'CC0 cow topology, substantial buffalo reshape; see PROVENANCE.json'}
bm.free();(R/'qa'/f'{TIER}_authored_geometry.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa))

if qa['zero_area_faces']:
 print('MICROFACE_DETAILS',json.dumps([{'index':p.index,'area':p.area,'verts':[list(m.vertices[i].co) for i in p.vertices]} for p in m.polygons if p.area<1e-12]),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'authoring'/f'{TIER}_failed_geometry.blend'),compress=True)
assert qa['boundary_edges']==0 and qa['nonmanifold_edges']==0 and qa['inconsistent_winding_edges']==0 and qa['zero_area_faces']==0
assert qa['triangles']<(220000 if HERO else 100000)
o.name=KEY+'_'+TIER;m.name=o.name+'_editable_mesh';o['asset_id']=KEY;o['tier']=TIER;o['license_origin']='CC0 derivative, Lyndon Daniels cow scaffold';o['rigged']=False;o['animated']=False;o['sex']='adult female'
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1;s.world=bpy.data.worlds.new('Preview World');s.world.color=(.22,.22,.22);s.view_settings.view_transform='AgX'
sys.path.insert(0,str(R/'authoring'))
from surface_revision import apply as apply_surface
apply_surface(o)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'authoring'/f'{KEY}_{TIER}_PROCEDURAL.blend'),compress=True)
print('AUTHORED_SOURCE_READY',TIER,qa['triangles'],flush=True)
