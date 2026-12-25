"""Jockey blocking on the paired stride, retaining the project's clothed runner."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from math import tau,cos,sin
out=Path(sys.argv[sys.argv.index('--')+1])
src=out.parents[1]/'S04/S04-T04-makehuman-jockey/KambalaJockeyAnatomical.blend'
s=bpy.context.scene
with bpy.data.libraries.load(str(src),link=False) as (data,load):
    load.objects=['Kambala_Jockey_Anatomical_Rig','Jockey_Anatomical_Body']
arm,runner=load.objects
for o in load.objects:s.collection.objects.link(o)
arm.animation_data_clear()
arm.rotation_euler.z=math.pi/2
bones=arm.pose.bones
for mat in runner.data.materials:
    if 'Headband' in mat.name or 'Woven' in mat.name:
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(.87,.38,.015,1) if 'Headband' in mat.name else (.54,.062,.014,1)
# Curl the gripping fingers around a narrow lead using hand-space longitudinal arcs.
wrist=arm.data.bones['Hand_L'].head_local.copy()
along=Vector((.23,-.77,-.60)).normalized()
inward=Vector((-.88,-.34,.10))
inward=(inward-along*inward.dot(along)).normalized()
group=runner.vertex_groups['Hand_L'].index
for v in runner.data.vertices:
    if not any(g.group==group and g.weight>.8 for g in v.groups):continue
    d=v.co-wrist
    length=d.dot(along)
    cross=d.dot(inward)
    if length<=.061:continue
    if cross>.034:
        v.co-=inward*.026*min(1,(length-.061)/.04)
        continue
    radius=.027
    angle=min(3.43,(length-.061)/radius)
    v.co+=along*(.061+(radius-cross)*sin(angle)-length)+inward*((radius-cross)*(1-cos(angle)))
# Tied folds on the head wrap, parented to the animated head.
def update():bpy.context.view_layer.update()
def rotate(p,axis,radians):
    m=p.matrix.copy()
    m=Matrix.Translation(m.translation)@Quaternion(axis,radians).to_matrix().to_4x4()@Matrix.Translation(-m.translation)@m
    p.matrix=m
    update()
def aim(p,point):
    q=(p.tail-p.head).rotation_difference(point-p.head)
    rotate(p,q.axis,q.angle)
def solve(u,l,h,goal,pole):
    a,b=(l.head-u.head).length,(h.head-l.head).length
    d=goal-u.head
    axis=d.normalized()
    length=min(a+b-.001,max(abs(a-b)+.001,d.length))
    along=(a*a-b*b+length*length)/(2*length)
    bend=(pole-axis*pole.dot(axis)).normalized()
    joint=u.head+axis*along+bend*math.sqrt(max(0,a*a-along*along))
    aim(u,joint)
    aim(l,u.head+axis*length)
def lead():
    c=bpy.data.curves.new('Hand lead','CURVE')
    c.dimensions='3D';c.bevel_depth=.012;c.bevel_resolution=2
    sp=c.splines.new('POLY');sp.points.add(12)
    o=bpy.data.objects.new('Hand lead',c);s.collection.objects.link(o)
    c.materials.append(bpy.data.materials['Vermilion'])
    return sp
rope=lead()
yoke=bpy.data.objects['Yoke pivot']
stats=[]
for f in range(1,14):
    s.frame_set(f)
    t=(f-1)/12
    a=t*tau
    for p in bones:p.matrix_basis=Matrix.Identity(4)
    arm.location=(-1.79,-.18+.036*sin(a),-.074-.025*cos(2*a-1))
    update()
    rotate(bones['Spine'],(1,0,0),.43+.043*cos(2*a))
    rotate(bones['Chest'],(1,0,0),.14)
    rotate(bones['UpperChest'],(0,0,1),.11*sin(a))
    rotate(bones['Neck'],(1,0,0),-.35)
    for suffix,sign in [('_L',1),('_R',-1)]:
        foot=bones['Foot'+suffix]
        phase=(t+(0 if sign==1 else .5))%1
        duty=.20
        lift=pitch=0
        reach=.295-phase*2.95
        if phase>=duty:
            w=(phase-duty)/(1-duty)
            arc=sin(math.pi*w)
            reach=-.295+.59*w*w*(3-2*w)-.28*sin(tau*w)
            lift=arc*(.36+.115*sin(tau*w))
            pitch=arc*(.62+.41*sin(tau*w))
        target=Vector((sign*.118,-reach,.093+lift+.018-arm.location.z))
        solve(bones['UpperLeg'+suffix],bones['LowerLeg'+suffix],foot,target,Vector((0,-1,0)))
        m=foot.bone.matrix_local.copy();m.translation=foot.head
        foot.matrix=m;update()
        rotate(foot,(1,0,0),pitch)
    l=bones['UpperArm_L'];r=bones['UpperArm_R']
    solve(l,bones['Forearm_L'],bones['Hand_L'],l.head+Vector((-.12,-.343,-.253)),Vector((.3,0,-1)))
    solve(r,bones['Forearm_R'],bones['Hand_R'],r.head+Vector((-.365,.16+.115*sin(a),-.225+.08*cos(a))),Vector((0,.3,-1)))
    start=yoke.matrix_world@Vector((.6,0,1.436))
    grip=bones['Hand_L'].matrix@bones['Hand_L'].bone.matrix_local.inverted()
    end=arm.matrix_world@grip@(wrist+along*.072+inward*.026)
    for i,p in enumerate(rope.points):
        u=i/12
        p.co=(*(start.lerp(end,u)-Vector((0,0,.045*sin(math.pi*u)))),1)
        p.keyframe_insert(data_path='co',frame=f)
    arm.keyframe_insert(data_path='location',frame=f)
    for p in bones:
        p.rotation_mode='QUATERNION'
        p.keyframe_insert(data_path='rotation_quaternion',frame=f)
        p.keyframe_insert(data_path='location',frame=f)
    update()
    ev=runner.evaluated_get(bpy.context.evaluated_depsgraph_get())
    low=min((ev.matrix_world@v.co).z for v in ev.data.vertices)
    stats.append(dict(frame=f,low=low,lead=(end-start).length))
(out/'runner.json').write_text(json.dumps(stats,indent=2))
assert max(abs(stats[i]['low']-.009) for i in (0,1,2,6,7,8,12))<.019
s.frame_set(1)
head=bones['Head']
band=bpy.data.materials['Jockey_Madder_Headband']
for i in range(3):
    c=bpy.data.curves.new('Wrap fold','CURVE')
    c.dimensions='3D';c.bevel_depth=.011 if i<2 else .014;c.bevel_resolution=3
    sp=c.splines.new('POLY');sp.points.add(19)
    for j,pt in enumerate(sp.points):
        u=j/19
        if i<2:
            angle=tau*u
            pos=Vector((.089*sin(angle),-.018+.108*cos(angle),1.638+.019*i+.012*sin(angle+i)))
        else:pos=Vector((.016+.054*u,.085+.061*sin(2.2*u),1.65-.108*u))
        pt.co=(*(head.bone.matrix_local.inverted()@pos),1)
    ob=bpy.data.objects.new('Wrap fold',c);s.collection.objects.link(ob)
    ob.parent=arm;ob.parent_type='BONE';ob.parent_bone='Head'
    ob.location.y=-head.length
    c.materials.append(band)
s.cycles.samples=5
s.render.resolution_x=1056;s.render.resolution_y=620
cam=s.camera
bpy.context.preferences.filepaths.save_version=0
for label,loc,subject,scale,f in [('runner-side',(-1,-6,1.34),(-.57,0,.87),4.05,4),('runner-front',(3,-4,1.55),(-.52,0,.82),4.05,8),('runner-chase',(-4,-2,2.1),(-.6,0,.88),3.8,2)]:
    cam.location=loc
    cam.rotation_euler=(Vector(subject)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    s.frame_set(f)
    s.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'HaggaStride.blend'))
