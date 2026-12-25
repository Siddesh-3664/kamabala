"""Non-animated line official. Project CC0 base, original event pass and cap."""
import bpy,sys,math
from pathlib import Path
from math import sin,cos,tau,pi
from mathutils import Vector,Matrix
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
src=bpy.data.objects['Mesh']
src.hide_render=True
for ob in s.objects:
    if ob.type=='LIGHT':ob.hide_render=False
parts=[]
def paint(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=.65
    return m
navy=paint('Indigo',(.015,.043,.076))
white=paint('Pass',(.88,.83,.67))
gold=paint('Saffron',(.9,.32,.024))
def part(name,v,f,m):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o)
    d.materials.append(m)
    parts.append(o)
    return o
def box(loc,size,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.scale=size
    o.data.materials.append(m)
    parts.append(o)
def cord(points,width,m):
    v=[];f=[]
    for i,(x,y,z) in enumerate(points):
        for j in range(6):
            v.append((x+width*cos(tau*j/6),y+width*sin(tau*j/6),z))
        if i:
            for j in range(6):
                a=6*i+j;b=6*i+(j+1)%6
                f.append((a-6,b-6,b,a))
    part('Pass cord',v,f,m)
body=src.copy();body.data=src.data.copy();s.collection.objects.link(body)
body.hide_render=False
body.modifiers.clear();body.parent=None
body.matrix_world=src.matrix_world
body.data.transform(body.matrix_world);body.matrix_world=Matrix.Identity(4)
body.name='LineJudge'
# Follow shirt surface at both collar seams.
for sign in [-1,1]:
    cord([(sign*x,y,z) for x,y,z in [(0,-.131,1.164),(.035,-.117,1.226),(.077,-.101,1.335),(.099,-.067,1.412),(.097,.01,1.448),(.074,.092,1.428)]],.0065,navy)
box((0,-.134,1.125),(.103,.009,.102),navy)
box((0,-.14,1.126),(.092,.005,.091),white)
box((0,-.144,1.159),(.092,.004,.018),gold)
for i,w in enumerate([.058,.04,.066]):
    box((0,-.144,1.132-i*.012),(w,.004,.005),navy)
# Shallow cloth cap and front visor.
for lo,hi,m in [(0,1,gold),(1,7,navy)]:
    v=[];f=[]
    for i in range(lo,hi+1):
        t=i/7*pi*.5
        for j in range(32):
            a=tau*j/32
            v.append((.095*cos(a)*cos(t),.013+.119*sin(a)*cos(t),1.615+.113*sin(t)))
            if i>lo:
                x=(i-lo)*32+j;y=(i-lo)*32+(j+1)%32
                f.append((x-32,y-32,y,x))
    part('Cap',v,f,m)
v=[];f=[]
for j in range(17):
    a=(j/16-.5)*2.45
    x=.092*sin(a);y=.013-.118*cos(a)
    v.extend([(x,y,1.625),(x*1.13,y-.078*cos(a),1.607-.014*abs(sin(a)))])
    if j:f.extend([(j*2-2,j*2-1,j*2+1,j*2),(j*2,j*2+1,j*2-1,j*2-2)])
part('Visor',v,f,navy)
bpy.ops.object.select_all(action='DESELECT')
for o in [body]+parts:
    o.select_set(True)
    data=o.data
    c=data.color_attributes.new(name='Trim',domain='POINT',type='BYTE_COLOR')
    color=tuple(data.materials[0].diffuse_color) if o!=body else (1,1,1,0)
    for e in c.data:e.color=color
    data.color_attributes.active_color=c
bpy.context.view_layer.objects.active=body
bpy.ops.object.join()
s.camera.location=(1.05,-4.3,1.63)
s.camera.rotation_euler=(Vector((0,0,.97))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=2.04
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True
s.render.resolution_x=480;s.render.resolution_y=580;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'official.png')
bpy.ops.render.render(write_still=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'LineJudge.blend'))
d=body.data
d.materials.clear()
d.calc_loop_triangles()
print('Actor triangles',len(d.loop_triangles))
bpy.ops.export_scene.fbx(filepath=str(out/'LineJudge.fbx'),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y',bake_anim=False,colors_type='SRGB')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out/'LineJudge.fbx'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
colors=o.data.color_attributes.active_color
assert 1.7<o.dimensions.z<1.8 and len(o.data.uv_layers)>0
assert min(v.color[3] for v in colors.data)<.1 and max(v.color[3] for v in colors.data)>.9
print('Verified',o.name,tuple(o.dimensions),colors.name)
