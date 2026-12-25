"""Static paired fitting on the existing v10 animal. Coordinates in metres."""
import bpy, math, sys, random
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1])
scene=bpy.context.scene
body=next(o for o in scene.objects if o.name.startswith('Domestic'))
arm=next(o for o in scene.objects if o.type=='ARMATURE')
arm.data.pose_position='REST'
bpy.context.view_layer.update()
mesh=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
mesh.transform(body.matrix_world)
body.hide_render=True
body.hide_set(True)
arm.hide_set(True)
for i in range(13,27):
    pts=[v.co for v in mesh.vertices if abs(v.co.x-i*.05)<.025 and v.co.z>.7 and abs(v.co.y)<.22]
    if pts: print(i*.05,*(round(f(p.z for p in pts),3) for f in [min,max]),round(max(p.y for p in pts),3))
print(scene.render.engine,[(m.name if m else None) for m in mesh.materials])
def link(name,data):
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    return o
def mat(name,rgb,rough=.5,metal=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*rgb,1)
    n.inputs['Roughness'].default_value=rough
    n.inputs['Metallic'].default_value=metal
    return m
wood=mat('Oiled timber',(.24,.076,.018),.32)
hemp=mat('Coir',(.53,.32,.14),.78)
red=mat('Vermilion',(.65,.016,.009))
gold=mat('Marigold',(.96,.43,.018))
green=mat('Leaf',(.012,.25,.09))
brass=mat('Brass',(.78,.43,.11),.29,.78)
silver=mat('Polished disc',(.75,.81,.8),.19,.78)
def cord(name,coords,r,m,closed=False):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=2
    c.use_fill_caps=True
    sp=c.splines.new('POLY')
    sp.points.add(len(coords)-1)
    for p,v in zip(sp.points,coords): p.co=(*v,1)
    sp.use_cyclic_u=closed
    c.materials.append(m)
    return link(name,c)
sin,cos,tau=math.sin,math.cos,math.tau
rng=random.Random(41)
gap=.51
# Tilt the distal horns rearward around the head and narrow their spread.
def fade(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
for v in mesh.vertices:
    x,y,z=v.co
    u=abs(y)
    w=fade((u-.14)/.15)*fade((z-1.20)/.082)*fade((x-.24)/.12)
    if w:
        angle=.79*w
        v.co.x=.655+cos(angle)*(x-.655)-sin(angle)*(z-1.327)
        v.co.z=1.327+sin(angle)*(x-.655)+cos(angle)*(z-1.327)
        v.co.y=y*(1-.28*w)
mesh.update()
# Preserve the existing painted map. Add a fine irregular skin response in metres.
hide=mesh.materials[0].copy()
mesh.materials[0]=hide
nodes=hide.node_tree.nodes
wire=hide.node_tree.links.new
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
coord=nodes.new('ShaderNodeTexCoord')
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=185
noise.inputs['Detail'].default_value=3
noise.inputs['Roughness'].default_value=.68
wire(coord.outputs['Object'],noise.inputs['Vector'])
bump=nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.48
bump.inputs['Distance'].default_value=.0018
wire(noise.outputs['Fac'],bump.inputs['Height'])
wire(bump.outputs['Normal'],bs.inputs['Normal'])
rough=nodes.new('ShaderNodeMapRange')
rough.inputs['To Min'].default_value=.18
rough.inputs['To Max'].default_value=.55
wire(noise.outputs['Fac'],rough.inputs['Value'])
wire(rough.outputs[0],bs.inputs['Roughness'])
tone=nodes.new('ShaderNodeMixRGB')
tone.blend_type='MULTIPLY'
tone.inputs[0].default_value=1
tone.inputs[2].default_value=(.29,.335,.36,1)
base=bs.inputs['Base Color']
if base.links: wire(base.links[0].from_socket,tone.inputs[1])
else: tone.inputs[1].default_value=base.default_value
wire(tone.outputs[0],base)
bs.inputs['Coat Weight'].default_value=.115
bs.inputs['Coat Roughness'].default_value=.25
for label,pos,power,size,tint in [
    ('Daylight',(3,-3,4),480,3,(1,.91,.8)),
    ('Sky',(2,3,2.6),260,3,(.71,.84,1)),
    ('Edge',(-2,1,3),340,2,(1,.88,.77))]:
    light=link(label,bpy.data.lights.new(label,'AREA'))
    light.location=pos
    light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy=power
    light.data.size=size
    light.data.color=tint
ground=next(o for o in scene.objects if o.name.startswith("Review ground"))
ground.hide_render=False
ground.location.z=min(v.co.z for v in mesh.vertices)-.002

cord('Cross timber',[(.60,y,1.434+.032*max(0,(abs(y)-.70)/.13)**2) for y in [i*.01 for i in range(-83,84)]],.031,wood)
cord('Upper stay',[(.60,-.82,1.482),(.60,.82,1.482)],.009,brass)
for center in [-gap,gap,0]:
    cord('Yoke lashing',[(.60+.04*cos(i*tau/18),center-.044+i*.00061,1.449+.055*sin(i*tau/18)) for i in range(145)],.006,hemp)
for k,m in enumerate([red,gold,green]):
    cord('Interwoven tie',[(.941+.008*cos(i*.4+k*tau/3),-(gap-.086)+i*(gap-.086)/100,1.076-.033*sin(math.pi*i/200)+.008*sin(i*.4+k*tau/3)) for i in range(201)],.0075,m)
from mathutils.bvhtree import BVHTree
surface=BVHTree.FromPolygons([v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons])
eye=mat("Cornea",(.012,.005,.002),.12)
rim=mat("Lid",(.025,.019,.016),.43)
nose=mat("Nostril",(.002,.001,.001),.86)
def oval(label,at,axis,size,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=at)
    o=bpy.context.object
    o.name=label
    o.rotation_euler=axis.to_track_quat('X','Z').to_euler()
    o.scale=size
    o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth=True
for y in [-gap,gap]:
    for band in range(10):
        cord('Coir cushion',[(.565+.008*band,y+t*.012,1.399-.022*(t/10)**2) for t in range(-10,11)],.009,hemp)
    animal=link('Rest fit',mesh)
    animal.location.y=y
    for sign in [-1,1]:
        direction=Vector((.69,sign*.72,0)).normalized()
        pos=surface.ray_cast(Vector((.71,0,1.244))+direction*.40,-direction)[0]+Vector((0,y,0))
        oval('Dark iris',pos,direction,(.014,.026,.014),eye)
        across=Vector((-direction.y,direction.x,0))
        for upper in [-1,1]:
            cord('Eyelid',[pos+across*(.029*cos(a*math.pi/20))+Vector((0,0,upper*.014*sin(a*math.pi/20))) for a in range(21)],.004,rim)
        axis=Vector((1,sign*.32,0)).normalized()
        tip=surface.ray_cast(Vector((1.1,sign*.043,1.109)),Vector((-1,0,0)))[0]
        oval('Nostril',tip+Vector((0,y,0)),axis,(.004,.017,.009),nose)
        cord('Cheek rope' ,[(.965,y,1.075),(.94,y+sign*.089,1.077),(.839,y+sign*.114,1.16),(.762,y+sign*.145,1.186),(.747,y+sign*.146,1.278),(.716,y+sign*.133,1.36),(.63,y+sign*.122,1.431),(.60,y+sign*.043,1.466)],.011,gold)
        cord('Forehead band',[(.682,y,1.394),(.77,y+sign*.017,1.355),(.828,y+sign*.036,1.28),(.854,y+sign*.064,1.211),(.94,y+sign*.085,1.077)],.012,red)
        for j in range(9):
            d=rng.uniform(-.025,.025)
            cord('Chin fringe',[(.94,y+sign*.09,1.077),(.918+d,y+sign*.108,1.006+rng.random()*.026)],.004,gold)
    cord('Brow strap',[(.60,y,1.46),(.69,y,1.423),(.798,y,1.34)],.02,hemp)
    for r,m in [(.055,red),(.047,brass),(.039,hemp)]:
        cord('Woven rim',[(.803-.66*r*sin(i*tau/40),y+r*cos(i*tau/40),1.34+.85*r*sin(i*tau/40)) for i in range(40)],.005,m,True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=12,location=(.804,y,1.34))
    disc=bpy.context.object
    disc.name='Brow mirror'
    disc.scale=(.009,.04,.043)
    disc.rotation_euler.y=-.66
    disc.data.materials.append(silver)
    for j in range(88):
        u=rng.uniform(-1,1)
        h=.183-.048*u*u+rng.uniform(-.022,.022)
        dx=rng.uniform(-.032,.032)
        cord('Dyed fibre',[(.604+dx*t,y+u*(.012+.068*t**1.5),1.482+h*t) for t in (0,.28,.55,.78,1)],rng.uniform(.0016,.0034),red if abs(u)<.61 else (green if u<0 else gold))
    for i in range(5):
        cord('Plume binding',[(.604+.022*cos(a*tau/24),y+.023*sin(a*tau/24),1.495+i*.008) for a in range(24)],.005,gold if i%2 else green,True)
bpy.context.preferences.filepaths.save_version=0
scene.render.engine='CYCLES'
scene.cycles.samples=14
scene.cycles.use_denoising=True
scene.render.resolution_x=960
scene.render.resolution_y=620
scene.render.resolution_percentage=100
scene.render.image_settings.media_type='IMAGE'
scene.render.image_settings.file_format='PNG'
cam=scene.camera
cam.data.type='ORTHO'
for name,loc,z,scale in [('front',(5,0,1.65),1.08,2.25),('quarter',(4,-3,2),.87,3.1)]:
    cam.location=loc
    cam.rotation_euler=(Vector((.25,0,z))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'pair-fit.blend'))

# Build separate, unrigged mobile fittings with one colour attribute per vertex.
# Keep the full-detail .blend untouched. Never export the rest-pose animals.
import json
groups={key:[] for key in ('Bridge','Tie','HeadA','HeadB')}
plumes=0
for o in list(scene.objects):
    label=o.name.split('.')[0]
    if o.type!='CURVE' and label!='Brow mirror': continue
    if label in ('Eyelid','Chin fringe'): continue
    if o.type=='CURVE':
        if label=='Dyed fibre':
            plumes+=1
            if plumes%4: continue
            o.data.bevel_depth*=1.85
        o.data.bevel_resolution=0
        o.data.bevel_mode='ROUND'
        # Thin out straight sections and reduce hidden loops for the mobile mesh.
        stride={'Interwoven tie':3,'Yoke lashing':3,'Cross timber':8,
                'Coir cushion':5,'Woven rim':2,'Plume binding':3,'Dyed fibre':2}.get(label,1)
        if stride>1:
            old=o.data.splines[0]
            closed=old.use_cyclic_u
            all_points=[tuple(pt.co) for pt in old.points]
            points=all_points[::stride]
            if not closed and points[-1]!=all_points[-1]: points.append(all_points[-1])
            o.data.splines.clear()
            sp=o.data.splines.new('POLY')
            sp.points.add(len(points)-1)
            sp.use_cyclic_u=closed
            for pt,co in zip(sp.points,points): pt.co=co
    elif label=='Brow mirror':
        mod=o.modifiers.new('Simplify disc','DECIMATE')
        mod.ratio=.23
    y=(o.matrix_world @ Vector(o.bound_box[0])).y
    key='Bridge' if label in ('Cross timber','Upper stay','Yoke lashing','Coir cushion') else 'Tie' if label=='Interwoven tie' else 'HeadA' if y<0 else 'HeadB'
    groups[key].append(o)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
palette=mat('Vertex tint',(.8,.8,.8))
report={}
for key,parts in groups.items():
    coords=[]; faces=[]; colours=[]
    pivot=Vector((.60,0,1.434) if key=='Bridge' else (.94,0,1.077) if key=='Tie' else (.72,-gap if key=='HeadA' else gap,1.29))
    for o in parts:
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        geo=ev.to_mesh()
        offset=len(coords)
        coords.extend(o.matrix_world@v.co-pivot for v in geo.vertices)
        colours.extend([tuple(o.data.materials[0].diffuse_color)]*len(geo.vertices))
        faces.extend(tuple(offset+i for i in f.vertices) for f in geo.polygons)
        ev.to_mesh_clear()
    data=bpy.data.meshes.new(key)
    data.from_pydata(coords,[],faces)
    assert not data.validate() and len(coords)>0
    data.update()
    data.materials.append(palette)
    attr=data.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
    for entry,color in zip(attr.data,colours): entry.color=color
    part=link('Fitting_'+key,data)
    part.location=pivot
    part.select_set(True)
    data.calc_loop_triangles()
    report[key]=len(data.loop_triangles)
assert sum(report.values()) < 10000,report
assert report['HeadA']==report['HeadB'],report
print('Fitting triangles',report)
(out/'triangles.json').write_text(json.dumps(report,indent=2))
bpy.ops.export_scene.fbx(filepath=str(out/'PairFittings.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,apply_unit_scale=True,colors_type='SRGB')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out/'PairFittings.fbx'))
imported=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(imported)==4
for o in imported:
    o.data.calc_loop_triangles()
    assert len(o.data.loop_triangles)==report[o.name.removeprefix('Fitting_')]
    assert len(o.data.color_attributes)>0
    assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
    print('Verified',o.name,len(o.data.loop_triangles),tuple(round(n,3) for n in o.dimensions))

