"""South Kanara buffalo v06 anatomy study; internal prototype only.

Uses the project's licensed reference photos as visual guidance and the
published South Kanara morphometry notes. It does not claim breed approval.
X points forward, Y is lateral, Z is up. The user's open Blender file is not
loaded or modified by this background-only generator.
"""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 1:
    raise SystemExit('expected output directory')
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def material(name, color, roughness, bump_scale=None, bump_strength=.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = roughness
    if bump_scale:
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = bump_scale
        noise.inputs['Detail'].default_value = 3.2
        noise.inputs['Roughness'].default_value = .72
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = .004
        nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = .22
        ramp.color_ramp.elements[0].color = (color[0]*.55,color[1]*.55,color[2]*.55,1)
        ramp.color_ramp.elements[1].position = .78
        ramp.color_ramp.elements[1].color = (*color,1)
        nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    return m

hide = material('Black charcoal hide | procedural PBR study', (.042,.047,.044), .72, 82, .10)
hoofmat = material('Hoof horn | muted charcoal', (.035,.029,.023), .42, 34, .05)
hornmat = material('Horn keratin | dark root to ivory tip', (.12,.10,.072), .36, 28, .04)
skinmat = material('Muzzle and eyelid skin', (.075,.061,.052), .66, 68, .08)
recess = material('Nostril and mouth recess', (.009,.007,.006), .86)
eyemat = material('Natural dark brown eye', (.018,.011,.007), .2)
glint = material('Corneal reflection', (.55,.46,.34), .16)

def loft_x(name, stations, mat, seg=64, interp=6):
    # stations: x, center_y, center_z, y radius, z radius
    def cat(a,b,c,d,t):
        return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
    samples=[]
    for i in range(len(stations)-1):
        s0=stations[max(0,i-1)]; s1=stations[i]; s2=stations[i+1]; s3=stations[min(len(stations)-1,i+2)]
        for q in range(interp):
            t=q/interp
            row=[cat(s0[k],s1[k],s2[k],s3[k],t) for k in range(5)]
            row[3]=max(.002,row[3]); row[4]=max(.002,row[4]); samples.append(row)
    samples.append(stations[-1])
    verts=[]; faces=[]
    for x,cy,cz,ry,rz in samples:
        for j in range(seg):
            a=2*math.pi*j/seg
            verts.append((x,cy+ry*math.cos(a),cz+rz*math.sin(a)))
    for i in range(len(samples)-1):
        a=i*seg; b=a+seg
        for j in range(seg):
            k=(j+1)%seg; faces.append((a+j,a+k,b+k,b+j))
    faces += [tuple(range(seg-1,-1,-1)),tuple((len(samples)-1)*seg+j for j in range(seg))]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob

def loft_z(name, stations, mat, seg=48):
    # z, center_x, center_y, x radius, y radius
    verts=[]; faces=[]
    for z,cx,cy,rx,ry in stations:
        for j in range(seg):
            a=2*math.pi*j/seg
            verts.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for i in range(len(stations)-1):
        a=i*seg; b=a+seg
        for j in range(seg):
            k=(j+1)%seg; faces.append((a+j,a+k,b+k,b+j))
    faces += [tuple(range(seg-1,-1,-1)),tuple((len(stations)-1)*seg+j for j in range(seg))]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob)
    for p in me.polygons:p.use_smooth=True
    return ob

def ellipsoid(name, loc, scale, mat, seg=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    ob.data.materials.append(mat)
    for p in ob.data.polygons:p.use_smooth=True
    return ob

def tapered_curve(name, points, mat, depth, radii):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=24
    cu.bevel_depth=depth; cu.bevel_resolution=5
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for i,(bp,co) in enumerate(zip(sp.bezier_points,points)):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'; bp.radius=radii[i]
    ob=bpy.data.objects.new(name,cu); scene.collection.objects.link(ob); cu.materials.append(mat)
    return ob

# Proportion target is normalized to 1.19 m at the withers. The cited adult
# male mean body length is 1.245 m; head, tail, and individual vary.
# Build the trunk as a deliberately asymmetric livestock silhouette:
# rising withers, long level back, deep chest, tapered belly, rounded quarter.
body_parts=[loft_x('Ribcage and barrel',[(-.59,0,.73,.015,.025),(-.54,0,.75,.19,.23),(-.43,0,.76,.285,.32),(-.25,0,.76,.32,.34),(-.04,0,.77,.31,.33),(.14,0,.80,.30,.31),(.31,0,.87,.30,.31),(.43,0,.93,.27,.27),(.51,0,.94,.18,.18),(.55,0,.93,.04,.05)],hide)]
# Distinct shoulder/chest and rump volumes are fused so transitions have no
# primitive seams while retaining bovid landmark changes in silhouette.
body_parts += [loft_x('Forechest and brisket',[(-.05,0,.47,.16,.14),(.08,0,.58,.24,.28),(.22,0,.72,.27,.37),(.38,0,.82,.265,.34),(.49,0,.84,.20,.25),(.54,0,.83,.04,.06)],hide)]
body_parts += [loft_x('Sloping neck and throat',[(-.02,0,.74,.24,.19),(.13,0,.84,.25,.25),(.31,0,.91,.22,.27),(.45,0,.92,.18,.24),(.57,0,.89,.15,.205),(.68,0,.87,.13,.17),(.73,0,.86,.06,.08)],hide)]
body_parts += [loft_x('Long forehead, cheek and tapering face',[(.52,0,.91,.06,.07),(.59,0,.91,.13,.14),(.70,0,.89,.175,.18),(.81,0,.85,.17,.17),(.91,0,.80,.15,.14),(1.00,0,.75,.17,.115),(1.06,0,.735,.16,.09),(1.10,0,.73,.09,.06),(1.12,0,.73,.02,.02)],hide)]
# Full shoulder/haunch masses taper into elongated limbs and small distal joints.
for side in (-1,1):
    y=side*.205
    body_parts += [loft_z(f'Front shoulder and upper limb {side}',[(.34,.31,y,.09,.095),(.43,.31,y,.13,.13),(.56,.31,y,.165,.16),(.69,.32,y,.18,.17),(.81,.32,y,.20,.175),(.93,.31,y,.19,.16),(1.02,.30,y,.13,.11)],hide)]
    body_parts += [loft_z(f'Hindquarter and upper limb {side}',[(.32,-.40,y,.09,.09),(.42,-.40,y,.13,.13),(.56,-.40,y,.19,.17),(.70,-.40,y,.235,.19),(.83,-.39,y,.23,.19),(.93,-.37,y,.18,.15),(1.00,-.35,y,.08,.08)],hide)]
    # Hind hock angles backward; front cannon stays nearly straight.
    body_parts += [loft_z(f'Front cannon {side}',[(.12,.325,y,.065,.064),(.19,.325,y,.062,.061),(.29,.32,y,.069,.067),(.39,.315,y,.083,.079),(.46,.31,y,.095,.09)],hide,40)]
    body_parts += [loft_z(f'Hind cannon and hock {side}',[(.12,-.42,y,.06,.061),(.20,-.42,y,.058,.058),(.28,-.43,y,.062,.063),(.37,-.40,y,.074,.074),(.47,-.37,y,.09,.09),(.53,-.39,y,.105,.095)],hide,40)]

# Fuse the entire hide surface, keeping hooves, eyes, and keratin as separate parts.
bpy.ops.object.select_all(action='DESELECT')
for ob in body_parts: ob.select_set(True)
bpy.context.view_layer.objects.active=body_parts[0]
bpy.ops.object.join(); body=bpy.context.object; body.name='South Kanara buffalo | fused anatomy study v06'
rem=body.modifiers.new('Fuse anatomy at 6 mm','REMESH'); rem.mode='VOXEL'; rem.voxel_size=.006; rem.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=rem.name)
sm=body.modifiers.new('Relax remesh lightly','SMOOTH'); sm.factor=.65; sm.iterations=3
bpy.ops.object.modifier_apply(modifier=sm.name)
body['prototype_status']='INTERNAL ANATOMY STUDY — NOT PRODUCTION ART; NOT EXPERT APPROVED'
body['species_target']='Domestic South Kanara / Kanara buffalo (Bubalus bubalis)'
body['source_basis']='South Kanara morphometry in Kathiravan et al., FAO Animal Genetic Resources Information 43 (2008); reference photos used as cues, not full orthographic model sheets'
body['normalized_height_m']=1.19
body['mean_body_length_reference_m']=1.245

# Minimal cloven toes with flatter ground-facing soles.
for side in (-1,1):
    for front,x in ((True,.325),(False,-.42)):
        y=side*.205
        for half in (-1,1):
            toe=ellipsoid(('Front' if front else 'Hind')+f' split hoof {side} {half}',(x+.035,y+half*.047,.075),(.092,.044,.061),hoofmat,32,20)
            toe.rotation_euler[1]=-.08 if front else .05

# Side-swept, back-turning horns grow from the forehead. Thick roots taper to
# inward-curving points; path is mirrored laterally for the paired horns.
for side in (-1,1):
    ellipsoid(f'Horn root {side}',(.68,side*.145,1.025),(.085,.078,.075),skinmat,32,20)
    tapered_curve(f'South Kanara horn {side}',[
        (.68,side*.15,1.04),(.66,side*.25,1.085),(.57,side*.36,1.105),
        (.43,side*.46,1.075),(.32,side*.49,.985),(.29,side*.45,.925)],hornmat,.052,[1,.95,.78,.53,.28,.012])
    # Small pinnae sit below the horn and trail outward/back rather than upright.
    ear=ellipsoid(f'Low lateral ear {side}',(.56,side*.31,.96),(.15,.105,.045),skinmat,36,22)
    ear.rotation_euler[1]=-.30; ear.rotation_euler[0]=side*.10
    # A restrained orbit and recessed eye replace the bulging toy-eye treatment.
    ellipsoid(f'Brow and eye socket {side}',(.77,side*.151,.94),(.083,.035,.058),hide,36,22)
    ellipsoid(f'Eye globe {side}',(.792,side*.178,.94),(.034,.018,.030),eyemat,32,20)
    ellipsoid(f'Corneal glint {side}',(.802,side*.194,.95),(.007,.004,.007),glint,16,10)
    # Broad flexible muzzle pad and front-facing nostril recesses.
    ellipsoid(f'Rhinarium {side}',(1.075,side*.091,.735),(.052,.082,.049),skinmat,36,22)
    ellipsoid(f'Nostril recess {side}',(1.118,side*.108,.75),(.012,.027,.018),recess,24,16)

# Tail from rump, kinked naturally with a fine terminal switch.
tapered_curve('Buffalo tail', [(-.48,0,.80),(-.63,.012,.61),(-.65,.025,.42),(-.58,.03,.25)],hide,.025,[1,.88,.62,.34])
tapered_curve('Tail switch', [(-.58,.03,.27),(-.57,.035,.20),(-.55,.04,.13)],hoofmat,.018,[1,.7,.03])
# Subtle dewlap folds and cheek/mouth lines are curves, not painted-on graphics.
for side in (-1,1):
    for i in range(3):
        z=.64-i*.045
        tapered_curve(f'Dewlap fold {side} {i}',[(.33,side*.225,z),(.39,side*.226,z-.012),(.45,side*.20,z-.018)],skinmat,.004,[.2,1,.1])
    tapered_curve(f'Mouth seam {side}',[(1.025,side*.13,.655),(1.065,side*.135,.647),(1.105,side*.12,.657)],recess,.004,[.5,1,.1])

# Neutral studio, soft key/fill and a side / front / rear review camera set.
ground=material('Neutral matte studio',(.13,.14,.13),.9)
bpy.ops.mesh.primitive_plane_add(size=200,location=(.2,0,-.006)); floor=bpy.context.object; floor.name='Temporary studio ground'; floor.data.materials.append(ground)
world=bpy.data.worlds.new('Neutral studio world'); world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.18,.18,.18,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8; scene.world=world
# Broad studio sources keep the black hide readable without washing out the form.
for name,loc,power,size in [('Key',(1.8,-3.2,4.0),1250,3.2),('Fill',(2.6,3.0,2.6),720,3.8),('Rim',(-2.8,-.4,3.2),1000,2.6)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    lamp=bpy.context.object; lamp.name=name; lamp.data.energy=power; lamp.data.shape='DISK'; lamp.data.size=size
    lamp.rotation_euler=(Vector((.15,0,.68))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='BLENDER_EEVEE'; scene.eevee.taa_render_samples=64
scene.render.resolution_x=1280; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.view_settings.view_transform='AgX'
bpy.ops.object.camera_add(); cam=bpy.context.object; cam.name='Review camera'; scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=2.55
target=Vector((.23,0,.61))
for name,loc in [('side',Vector((.23,-4.5,1.15))),('front',Vector((4.0,0,1.2))),('rear',Vector((-4.0,0,1.2)))]:
    cam.location=loc; cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/f'south_kanara_v06_{name}.png')
    # Save side camera as the default scene preview; render each view deterministically.
    if name=='side': bpy.ops.wm.save_as_mainfile(filepath=str(out/'south_kanara_anatomy_v06.blend'))
    bpy.ops.render.render(write_still=True)
    print(f'RENDER_{name.upper()}={scene.render.filepath}')
print(f'BODY_VERTICES={len(body.data.vertices)} BODY_FACES={len(body.data.polygons)}')
print('STATUS=prototype anatomy study; not rigged, animated, retopologized, optimized, expert-reviewed, or production-approved')
