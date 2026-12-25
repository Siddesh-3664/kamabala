"""South Kanara v05 continuous-mass study. Internal prototype only."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[-1]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'

def mat(name, color, rough):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough
    return m
hide=mat('Black hide | procedural surface study',(0.025,0.027,0.025),.62)
p=hide.node_tree.nodes.get('Principled BSDF')
noise=hide.node_tree.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=165; noise.inputs['Detail'].default_value=2.5
bump=hide.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.09; bump.inputs['Distance'].default_value=.003
hide.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']); hide.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
hornmat=mat('Horn keratin',(.085,.067,.044),.38)
hoofmat=mat('Hoof keratin',(.022,.018,.015),.34)
eyemat=mat('Eye',(.012,.008,.006),.15)
recess=mat('Nostril recess',(.005,.004,.003),.8)
hair=mat('Lower leg hair',(.085,.074,.062),.9)

def loft_x(name, stations, material, segments=64):
    # station=(x, center_y, center_z, radius_y, radius_z), interpolated with Catmull-Rom
    def cat(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
    samples=[]
    for i in range(len(stations)-1):
        s0=stations[max(0,i-1)]; s1=stations[i]; s2=stations[i+1]; s3=stations[min(len(stations)-1,i+2)]
        for q in range(5):
            t=q/5
            samples.append(tuple(cat(s0[k],s1[k],s2[k],s3[k],t) for k in range(5)))
    samples.append(stations[-1])
    verts=[]; faces=[]
    for x,cy,cz,ry,rz in samples:
        ry=max(.004,ry); rz=max(.004,rz)
        for j in range(segments):
            a=2*math.pi*j/segments
            verts.append((x,cy+ry*math.cos(a),cz+rz*math.sin(a)))
    for i in range(len(samples)-1):
        base=i*segments; nxt=base+segments
        for j in range(segments):
            k=(j+1)%segments; faces.append((base+j,base+k,nxt+k,nxt+j))
    faces.append(tuple(range(segments-1,-1,-1)))
    end=(len(samples)-1)*segments; faces.append(tuple(end+j for j in range(segments)))
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.materials.append(material); mesh.update()
    obj=bpy.data.objects.new(name,mesh); scene.collection.objects.link(obj)
    for f in mesh.polygons: f.use_smooth=True
    return obj

def loft_z(name, stations, material, segments=40):
    # station=(z, center_x, center_y, radius_x, radius_y)
    verts=[]; faces=[]
    for z,cx,cy,rx,ry in stations:
        for j in range(segments):
            a=2*math.pi*j/segments
            verts.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for i in range(len(stations)-1):
        base=i*segments; nxt=base+segments
        for j in range(segments):
            k=(j+1)%segments; faces.append((base+j,base+k,nxt+k,nxt+j))
    faces.extend([tuple(range(segments-1,-1,-1)),tuple((len(stations)-1)*segments+j for j in range(segments))])
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob)
    for f in me.polygons: f.use_smooth=True
    return ob

def curve(name, points, material, depth, radii=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=24; cu.bevel_depth=depth; cu.bevel_resolution=5
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for i,(bp,co) in enumerate(zip(sp.bezier_points,points)):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
        if radii: bp.radius=radii[i]
    ob=bpy.data.objects.new(name,cu); scene.collection.objects.link(ob); cu.materials.append(material); return ob

def ellipsoid(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); ob.data.materials.append(material)
    for f in ob.data.polygons:f.use_smooth=True
    return ob

# A continuous longitudinal torso with shoulder/withers profile, rather than intersecting round torso primitives.
parts=[loft_x('Long barrel torso',[
 (-.64,0,.75,.025,.04),(-.57,0,.77,.20,.26),(-.43,0,.79,.31,.33),(-.17,0,.80,.355,.34),
 (.10,0,.83,.355,.34),(.32,0,.91,.34,.34),(.49,0,.99,.29,.27),(.60,0,1.02,.13,.13),(.64,0,1.02,.02,.02)],hide)]
# Swept neck joins to chest; the skull is a long head with a narrow, forward muzzle.
parts += [loft_x('Sloped neck and moderate dewlap',[
 (.23,0,.69,.16,.13),(.35,0,.78,.245,.26),(.48,0,.90,.27,.30),(.62,0,1.02,.23,.28),(.77,0,1.07,.18,.23),(.85,0,1.07,.10,.13)],hide)]
parts += [loft_x('Long broad forehead and face',[
 (.69,0,1.105,.045,.07),(.77,0,1.105,.15,.16),(.91,0,1.09,.185,.17),(1.06,0,1.04,.165,.135),(1.18,0,.99,.13,.095),(1.25,0,.98,.075,.065),(1.28,0,.98,.015,.015)],hide)]
# Each limb is a tapered, joint-aware loft that blends into the trunk at the shoulder/hip.
for side in (-1,1):
    for front,x in ((True,.32),(False,-.43)):
        tag=('Front' if front else 'Hind')+(' L' if side<0 else ' R')
        y=side*.205
        parts.append(loft_z(tag+' articulated upper limb',[
            (.31,x,y,.075,.075),(.40,x,y,.105,.11),(.52,x+(.015 if front else -.02),y,.13,.13),
            (.66,x,y,.17,.155),(.79,x-.015,y,.205,.175),(.91 if front else .83,x-.025,y,.18,.16)],hide))
        parts.append(loft_z(tag+' cannon',[
            (.13,x+.012,y,.055,.055),(.20,x+.012,y,.067,.067),(.29,x,y,.074,.075),(.38,x,y,.084,.085)],hide))
        # Pale brown-grey hair below the knees as a short fitted sleeve.
        parts.append(loft_z(tag+' lower hair cuff',[(.16,x+.012,y,.061,.061),(.19,x+.012,y,.069,.069),(.29,x,y,.075,.076)],hair))

# Fuse the principal hide masses into one smooth surface. Keep hooves and facial/horn details separate.
bpy.ops.object.select_all(action='DESELECT')
for ob in parts: ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.object.join(); body=bpy.context.object; body.name='South Kanara buffalo | continuous loft sculpt base v05'
rem=body.modifiers.new('Fuse torso, neck and limb masses','REMESH'); rem.mode='VOXEL'; rem.voxel_size=.009; rem.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=rem.name)
sm=body.modifiers.new('Sculpt relaxation','SMOOTH'); sm.factor=1.0; sm.iterations=5; bpy.ops.object.modifier_apply(modifier=sm.name)
body['prototype_status']='INTERNAL STUDY — NOT PRODUCTION ART'; body['species_target']='Domestic South Kanara / Kanara buffalo (Bubalus bubalis)'
body['source_basis']='South Kanara morphometry and written breed traits; FAO 2008; sample means, not universal standard'
body['body_construction']='Longitudinal loft torso, swept neck, elongated head, tapered joint-aware limbs, voxel fused'

# Distinct paired cloven hooves with credible short, broad proportions.
for side in (-1,1):
    for front,x in ((True,.32),(False,-.43)):
        y=side*.205
        for half in (-1,1):
            # split toes straddle the lateral axis, rounded only at the toe tip
            hoof=ellipsoid(('Front' if front else 'Hind')+f' hoof {side} {half}',(x+.035,y+half*.043,.075),(.103,.043,.064),hoofmat,28,16)
        # South Kanara horns: forward bases, backward/sideward/downward sweep.
    # horns with tapers and two restrained corrugations at the roots
    ellipsoid(f'Horn boss {side}',(.78,side*.145,1.255),(.075,.072,.065),hide)
    curve(f'Keratin horn {side}',[
        (.78,side*.15,1.26),(.72,side*.25,1.31),(.58,side*.38,1.32),(.43,side*.48,1.25),(.34,side*.48,1.12),(.32,side*.43,1.08)],hornmat,.036,[1,.93,.73,.50,.25,.015])
    for k in range(2): ellipsoid(f'Horn root ridge {side} {k}',(.738-k*.024,side*(.20+k*.035),1.294-k*.003),(.027,.048,.042),hornmat,20,12)
    # modest lateral eye, small pinna, nostril openings on the front plane
    ellipsoid(f'Eye lid {side}',(.91,side*.169,1.115),(.046,.024,.035),hide,28,18)
    ellipsoid(f'Eye {side}',(.925,side*.185,1.118),(.018,.012,.019),eyemat,24,16)
    ear=ellipsoid(f'Ear pinna {side}',(.70,side*.27,1.19),(.115,.060,.035),hide,32,20); ear.rotation_euler[0]=side*.22
    ellipsoid(f'Nostril {side}',(1.266,side*.083,.999),(.012,.026,.018),recess,20,12)
curve('Long flexible tail',[(-.52,0,.77),(-.72,.008,.58),(-.72,.02,.34),(-.65,.02,.14)],hide,.015,[1,.85,.58,.34])
ellipsoid('Tail switch',(-.65,.02,.12),(.025,.027,.075),recess,20,14)

# Neutral, restrained studio exposure so the dark hide remains readable.
ground=mat('Matte studio floor',(.085,.09,.085),.82)
bpy.ops.mesh.primitive_plane_add(size=200,location=(.2,0,-.006)); floor=bpy.context.object; floor.name='Temporary studio floor'; floor.data.materials.append(ground)
world=bpy.data.worlds.new('Neutral studio'); world.use_nodes=True; world.node_tree.nodes['Background'].inputs['Color'].default_value=(.075,.075,.075,1); world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35; scene.world=world
scene.render.engine='BLENDER_EEVEE'; scene.eevee.taa_render_samples=64
scene.render.resolution_x=1440; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.view_settings.view_transform='AgX'
bpy.ops.object.camera_add(location=(2.2,3.6,2.15)); cam=bpy.context.object; cam.data.lens=52; cam.rotation_euler=(Vector((.18,0,.72))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
for name,loc,power,size in [('Key',(1.3,3.0,3.0),250,2.8),('Fill',(1.0,-3.2,1.8),100,3.0),('Rim',(-2.0,.4,2.5),180,2.2)]:
    bpy.ops.object.light_add(type='AREA',location=loc); lamp=bpy.context.object; lamp.name=name; lamp.data.energy=power; lamp.data.shape='DISK'; lamp.data.size=size; lamp.rotation_euler=(Vector((0,0,.8))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(out.with_suffix('.png'))
body.select_set(True); bpy.context.view_layer.objects.active=body
bpy.ops.wm.save_as_mainfile(filepath=str(out)); bpy.ops.render.render(write_still=True)
print(f'BLEND={out}'); print(f'RENDER={out.with_suffix(".png")}'); print(f'VERTICES={len(body.data.vertices)} FACES={len(body.data.polygons)}')
print('STATUS=internal proportion/surface study only; no rig, animation, Unity/device review, or production approval')
