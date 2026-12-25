"""Staged lighting and splash comparison. No third party images or audio."""
from pathlib import Path
import bpy,sys,random,struct,re,math
from mathutils import Vector
from math import pi,cos,sin,tau
sys.path.insert(0,str(Path(__file__).resolve().parent))
import venue_module as pavilion
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
s.frame_set(8)
rng=random.Random(710)
for o in list(s.objects):
    if o.type=='LIGHT' or o.name.startswith('Review ground'):o.hide_render=True
def obj(name,data):
    ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob);return ob
def material(name,color,rough=.55,emission=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*color,1)
    n.inputs['Roughness'].default_value=rough
    if emission:
        n.inputs['Emission Color'].default_value=(*color,1)
        n.inputs['Emission Strength'].default_value=emission
    return m
def mesh(name,vs,fs,m=None):
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    if m:d.materials.append(m)
    return d
def noise(m,scale,dist):
    t=m.node_tree
    coord=t.nodes.new('ShaderNodeTexCoord')
    a=t.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=4
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=dist
    t.links.new(coord.outputs['Object'],a.inputs['Vector'])
    t.links.new(a.outputs['Fac'],b.inputs['Height'])
    t.links.new(b.outputs['Normal'],t.nodes.get('Principled BSDF').inputs['Normal'])
def light(name,at,target,power,size,color):
    d=bpy.data.lights.new(name,'AREA')
    ob=obj(name,d);ob.location=at;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    d.energy=power;d.size=size;d.color=color
    return ob
def box(name,at,radii,m):
    bpy.ops.mesh.primitive_cube_add(size=2,location=at)
    o=bpy.context.object;o.name=name;o.scale=radii;o.data.materials.append(m)
    return o
def tube(name,p,q,r,m):
    vec=Vector(q)-Vector(p)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=vec.length,location=(Vector(p)+Vector(q))*.5)
    o=bpy.context.object;o.name=name;o.rotation_euler=vec.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    return o
mud=material('Wet red earth',(.155,.067,.023),.6);noise(mud,12,.085)
water=material('Silt suspension',(.13,.061,.019),.096);noise(water,4,.005)
wood=material('Bamboo',(.24,.124,.04))
box('Paddy',(-10,2.1,-.62),(100,100,.25),mud)
if (out/'impact.log').exists():
    from wave_study import channel
    channel(out,obj,mesh,water,material)
else:
    box('Flooded channels',(-10,2.1,-.105),(52,4,.121),water)
for y,w,h in [(2.1,.30,.215),(-2.1,.56,.26),(6.3,.56,.26)]:
    vv=[];ff=[]
    for i in range(401):
        x=-60+i/4
        for k in range(13):
            u=k/12
            vv.append((x,y+.057*sin(x*.21)+(2*u-1)*w, -.035+h*sin(pi*u)**.63-(.39 if k in (0,12) else 0)+rng.uniform(-.012,.012)))
            if k*i:
                a=len(vv)-1;ff.append((a-14,a-1,a,a-13))
    ob=obj('Earthen bund',mesh('Bund',vv,ff,mud))
    for p in ob.data.polygons:p.use_smooth=True
pmesh=mesh('Pavilion',[v[:3] for v in pavilion.v],pavilion.faces)
palette={}
for face in pmesh.polygons:
    c=pavilion.v[face.vertices[0]][3:]
    if c not in palette:
        palette[c]=len(pmesh.materials)
        pmesh.materials.append(material('Marquee',tuple((x/255)**2.2 for x in c[:3]),.64,5 if c[3] else 0))
    face.material_index=palette[c]
assets=Path('game/Assets')
img=bpy.data.images.load(str((assets/'Art/Jockey/ProvisionalCandidate/indian_jockey_diffuse.png').resolve()))
clothes=[]
for rgb in [(1,.74,.4),(.18,.51,.63),(.9,.9,.84),(.72,.23,.08),(.22,.42,.21),(.47,.19,.36)]:
    m=material('Spectator clothing',rgb)
    t=m.node_tree;tex=t.nodes.new('ShaderNodeTexImage');tex.image=img
    mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.83;mix.inputs[2].default_value=(*rgb,1)
    t.links.new(tex.outputs[0],mix.inputs[1]);t.links.new(mix.outputs[0],t.nodes.get('Principled BSDF').inputs[0])
    clothes.append(m)
crowd=[]
for i in range(4):
    src=(assets/f'Resources/FieldCrowd/Far{i}.asset').read_text()
    raw=lambda key:bytes.fromhex(re.search(key+': ([0-9a-f]+)',src)[1])
    verts=list(struct.iter_unpack('<11f',raw('_typelessdata')))
    tri=list(struct.iter_unpack('<HHH',raw('m_IndexBuffer')))
    d=mesh('Spectator',[(p[0],-p[2],p[1]) for p in verts],[tuple(reversed(f)) for f in tri],clothes[0])
    uv=d.uv_layers.new()
    for l in d.loops:uv.data[l.index].uv=verts[l.vertex_index][6:8]
    crowd.append(d)
for side in [-1,1]:
    for station in [-40,-26,-12,2,16]:
        roof=obj('Festival enclosure',pmesh);roof.location=(station,2.1+side*7.72,0)
        roof.rotation_euler.z=0 if side>0 else pi
        for row in range(2):
            for j in range(12):
                x=station-5.4+j*.92+row*.36+rng.uniform(-.11,.11)
                y=2.1+side*(8.25+row*1.03+rng.uniform(-.11,.11))
                person=obj('Crowd',rng.choice(crowd));person.location=(x,y,-.37)
                person.rotation_euler.z=roof.rotation_euler.z+rng.uniform(-.38,.38)
                person.material_slots[0].link='OBJECT';person.material_slots[0].material=rng.choice(clothes)
                person.scale=(rng.uniform(.94,1.22),1,rng.uniform(.91,1.09))
        light('Lantern wash',(station,2.1+side*6.5,2.4),(station,2.1+side*9,.8),420,5,(1,.57,.27))
    y=2.1+side*7.58
    for x in range(-54,34,3):tube('Post',(x,y,-.39),(x,y,1.15),.046,wood)
    for z in [.32,.87]:tube('Rail',(-54,y,z),(34,y,z),.038,wood)
    for x in [-40,-17,6]:
        y=2.1+side*11.75
        tube('Tower',(x,y,-.4),(x,y,8.5),.098,wood)
        light('Stadium',(x,y,8.45),(x-3,.6,.2),4850,2.2,(1,.82,.65))
        box('Lamp array',(x,y,8.45),(.55,.22,.32),material('Lamp',(1,.84,.66),.31,12))
# Ballistic spray, emitted in tracking coordinates from each of the four hoof corridors.
spray=material('Suspended silt',(.53,.27,.076),.21)
foam=material('Aerated droplets',(.68,.46,.24),.18)
v=[];f=[]
for side in [-1,1]:
    for leg in [-1,1]:
        for j in range(6050):
            age=rng.random()**1.7*.57
            up=rng.uniform(1.2,4.9)+rng.gauss(0,.43)
            z=.03+up*age-4.905*age*age
            if z<.02:continue
            x=leg*.43-age*rng.uniform(6.5,10.8)+rng.gauss(0,.073)
            y=side*(.51+rng.choice([-.16,.16])+age*rng.uniform(-1.3,1.96)+rng.gauss(0,.32))
            if abs(y)>1.93+rng.uniform(-.18,.16):continue
            r=rng.uniform(.001,.0075)*(1.21-age)
            if j%16==0:r*=1.75
            k=len(v)
            v.extend([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r*1.3),(x,y,z-r*1.3)])
            for a,b in [(0,2),(2,1),(1,3),(3,0)]:
                f.extend([(k+a,k+b,k+4),(k+b,k+a,k+5)])
d=mesh('Droplets',v,f,spray);d.materials.append(foam)
for face in d.polygons:face.material_index=int(face.index//8%4==1);face.use_smooth=True
obj('Hoof spray study',d)
# Irregular fronds and sagging overhead cables break the open horizon.
leaf=material('Fronds',(.013,.041,.016))
for side in (-1,1):
    for i in range(32):
        x=rng.uniform(-55,14);y=2+side*rng.uniform(13,26)
        h=rng.uniform(5,11);tip=Vector((x+rng.uniform(-1.6,1.6),y,h))
        tube('Trunk',(x,y,-.45),tip,.13,wood)
        vs=[];fs=[]
        for n in range(12):
            a=n*2.4;sideways=Vector((-sin(a),cos(a),0))
            forward=Vector((cos(a),sin(a),0))
            span=rng.uniform(1.9,3.3);drop=rng.uniform(1.3,4)
            for j in range(23):
                t=j/22
                pos=tip+forward*span*t+Vector((0,0,2.65*t-drop*t*t))
                w=.43*sin(pi*t)**.6*rng.uniform(.62,1.03)
                vs.extend([pos+sideways*w,pos-sideways*w])
                k=len(vs)-2
                if j:fs.append((k-2,k-1,k+1,k))
        obj('Palm',mesh('Fronds',vs,fs,leaf))
    for i in range(-40,6):
        tube('Cable',(i,2.1+side*11.75,8.2-.9*abs(sin((i-6)*pi/23))),(i+1,2.1+side*11.75,8.2-.9*abs(sin((i+1-6)*pi/23))),.012,wood)
# Short tapered jets under finer suspended droplets. Avoid a solid wall of mist.
vs=[];fs=[]
for side in [-1,1]:
    for j in range(325):
        x0=rng.uniform(-.81,.42);y0=side*(.52+rng.uniform(-.23,.22))
        direction=rng.uniform(-1,2.4)*side
        up=rng.uniform(1,4.1);speed=rng.uniform(5.1,9.8)
        width=rng.uniform(.005,.028)
        for k in range(7):
            age=k*.018
            z=.025+age*(up-4.905*age)+rng.uniform(-.009,.009)
            x=x0-speed*age
            y=y0+age*direction+rng.uniform(-.025,.025)
            w=width*(1-k/6.1)
            vs.extend([(x,y-w,z-w),(x,y+w,z+w)])
            a=len(vs)-2
            if k and rng.random()>.07:fs.append((a-2,a-1,a+1,a))
obj('Jets',mesh('Short jets',vs,fs,spray))
# Distant low ground cover layered behind the stands.
cover=[material('Undergrowth',c) for c in [(.024,.087,.021),(.048,.135,.039),(.066,.14,.022)]]

for n in range(175):
    x=rng.uniform(-58,16)
    y=rng.uniform(14,24)
    if n<35:x,y=rng.uniform(-63,-54),rng.uniform(-25,25)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,rng.uniform(0,.96)))
    shrub=bpy.context.object
    shrub.scale=(rng.uniform(1.7,4),rng.uniform(1,3),rng.uniform(1.2,3.6))
    for vert in shrub.data.vertices:vert.co*=rng.uniform(.77,1.17)
    shrub.data.materials.append(rng.choice(cover))
light('Finish fill',(5,-4,3.9),(-.8,0,.9),270,4,(.71,.83,1))
light('Back wash',(-4,2,4),(0,0,1),1050,3,(1,.71,.41))
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.009,.017,.037,1);bg.inputs[1].default_value=.36
cam=s.camera;cam.data.type='PERSP'
s.render.resolution_x=1344;s.render.resolution_y=756;s.render.resolution_percentage=100
s.cycles.samples=12;s.cycles.use_denoising=True
s.view_settings.exposure=-.25
bpy.context.preferences.filepaths.save_version=0
if (out/'impact.log').exists():
    s.cycles.samples=7
    s.render.resolution_x=1088;s.render.resolution_y=612
for label,loc,goal,focal in [('night',(5.3,-4.3,1.04),(-.53,0,.83),45),('stands',(5,-4.2,1.46),(-1.75,1.3,1.06),30)]:
    if (out/'impact.log').exists() and label=='stands':
        label,loc,goal,focal='close',(4.8,-1.85,.77),(-.2,0,.82),48
    cam.location=loc;cam.data.lens=focal
    cam.rotation_euler=(Vector(goal)-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'VenueStudy.blend'))

# Daylight comparison using the same pose and camera.
for ob in s.objects:
    if ob.type=='LIGHT':ob.hide_render=True
    if ob.name.startswith('Lamp array'):ob.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0
for mat in pmesh.materials:
    mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0
bg.inputs[0].default_value=(.52,.7,.86,1);bg.inputs[1].default_value=.86
sun=obj('Afternoon',bpy.data.lights.new('Afternoon','SUN'))
sun.rotation_euler=(.58,.72,.09);sun.data.energy=4.4;sun.data.angle=.085;sun.data.color=(1,.83,.61)
s.view_settings.exposure=.38
s.render.filepath=str(out/'day.png')
bpy.ops.render.render(write_still=True)
