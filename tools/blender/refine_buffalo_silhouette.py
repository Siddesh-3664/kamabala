"""Compare skin deformation on a copy of the v9 rig. Source X points forward."""
import bpy, numpy as np, sys, json
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
body=bpy.data.objects["Domestic water buffalo | textured candidate"]
arm=bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
for obj in scene.objects: obj.hide_render=True
body.hide_render=False
anim=arm.animation_data
for t in anim.nla_tracks: t.mute=True
run=next(t for t in anim.nla_tracks if t.name=="Run_Gallop").strips[0].action
edges=np.array([tuple(e.vertices) for e in body.data.edges])
def coords(mesh): return np.array([tuple(v.co) for v in mesh.vertices])
def lengths(v): return np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
original=coords(body.data)
x,y,z=original.T
def smooth(t):
    a=np.clip(t,0,1)
    return a*a*(3-2*a)
def bell(t,c,w): return np.exp(-((t-c)/w)**2)
def sculpt():
    v=original.copy()
    # Tuck the flank behind the ribs and retain the deeper chest.
    abdominal=bell(x,-.28,.39)*bell(z,.455,.225)*smooth((z-.30)/.15)
    v[:,2]+=.175*abdominal*(1-.26*smooth((abs(y)-.11)/.17))
    v[:,1]*=1-.205*bell(x,-.285,.30)*bell(z,.79,.39)
    # Add volume over the gluteals, shoulder and lower brisket.
    v[:,1]*=1+.115*bell(x,-.685,.18)*bell(z,.92,.30)+.065*bell(x,.19,.152)*bell(z,.85,.28)
    v[:,2]+=.057*bell(x,-.59,.28)*smooth((z-1.03)/.23)
    v[:,2]-=.026*bell(x,.23,.14)*bell(z,.56,.17)
    for vert,co in zip(body.data.vertices,v): vert.co=co
    body.data.update()
    # Keep flank vertices attached to the trunk across the full gait.
    for vert in body.data.vertices:
        i=vert.index
        if z[i]<.35 or z[i]>1.21 or x[i]>.4: continue
        hind=x[i]<-.22
        side=abs(y[i])
        trunk='pelvis' if hind else 'spine'
        amount=float(smooth((z[i]-.43)/.40)*smooth((1.22-z[i])/.18))
        amount*=float(.38+.56*(1-smooth((side-.10)/.18)))
        transfer=0
        for g in list(vert.groups):
            vg=body.vertex_groups[g.group]
            if vg.name.startswith(('hind_','front_')):
                transfer+=amount*g.weight
                vg.add([i],g.weight*(1-amount),'REPLACE')
        if transfer>.00001: body.vertex_groups[trunk].add([i],transfer,'ADD')
    # Suppress belly pull from the leg nearest the centerline. Keep four
    # normalized influences just as in the mobile skinning path.
    for vert in body.data.vertices:
        i=vert.index
        if z[i]>.95 or z[i]<.16: continue
        weights={body.vertex_groups[g.group].name:g.weight for g in vert.groups}
        for name in list(weights):
            if not name.startswith(('hind_','front_')): continue
            hind=name.startswith('hind_')

            center=-.755 if hind else .13
            width=.15 if hind else .125
            dist=((x[i]-center)**2+(abs(y[i])-.18)**2)**.5
            lock=smooth((dist-width)/.22)*smooth((z[i]-.32)/.16)*smooth((.95-z[i])/.22)
            trunk='pelvis' if hind else 'spine'
            core=smooth((x[i]+.60)/.18)*smooth((.062-x[i])/.16)*smooth((z[i]-.32)/.115)
            amount=weights[name]*max(lock*(0 if hind else .53),core*.78*smooth((.95-z[i])/.28))
            weights[trunk]=weights.get(trunk,0)+amount
            weights[name]-=amount
        keep=sorted(weights.items(),key=lambda w:-w[1])[:4]
        total=sum(value for _,value in keep)
        if total>0:
            for group in list(vert.groups): body.vertex_groups[group.group].remove([i])
            for name,value in keep:
                if value>0: body.vertex_groups[name].add([i],float(value/total),'REPLACE')
    body.data.update()
def sample(row):
    anim.action=run
    base=lengths(coords(body.data))
    region=(base>.002)&(x[edges[:,0]]<-.25)&(z[edges[:,0]]>.35)&(z[edges[:,0]]<1.15)
    ratios=[]
    for frame in range(1,13):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=bpy.data.meshes.new_from_object(obj)
        ratio=lengths(coords(mesh))[region]/base[region]
        ratios.extend(np.abs(np.log(np.maximum(ratio,.00001))).tolist())
        if frame in (1,4,7,10):
            preview=bpy.data.objects.new("Phase",mesh)
            scene.collection.objects.link(preview)
            preview.location=((frame-1)//3*2.45,0,-row*1.85)
        else: bpy.data.meshes.remove(mesh)
    return dict(samples=len(ratios),strain95=float(np.percentile(ratios,95)),strain99=float(np.percentile(ratios,99)),extreme=sum(t>.69 for t in ratios))

def hocks():
    # Preserve the authored ankle trajectories, solve for a rear-facing hock.
    import math
    anim.action=None
    bpy.context.view_layer.objects.active=arm
    arm.hide_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for side,sign in zip('LR',(-1,1)):
        upper,lower,foot=[arm.data.edit_bones['hind_'+side+'_'+b] for b in ('upper','lower','hoof')]
        upper.use_connect=False
        upper.head=(-.615,.205*sign,.925)
        upper.tail=lower.head=(-.80,.18*sign,.43)
        lower.tail=foot.head=(-.758,.18*sign,.14)
        foot.tail=(-.68,.18*sign,.04)
        upper,lower,foot=[arm.data.edit_bones['front_'+side+'_'+b] for b in ('upper','lower','hoof')]
        upper.use_connect=False
        upper.head=(.20,.205*sign,.94)
        upper.tail=lower.head=(.167,.18*sign,.46)
        lower.tail=foot.head=(.15,.18*sign,.14)
        foot.tail=(.22,.18*sign,.04)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    for track in anim.nla_tracks:
        if track.name not in ('Walk_Contact','Trot_Cycle','Run_Gallop','Sprint_Gallop'): continue
        action=track.strips[0].action
        anim.action=action
        poses=[]
        for f in range(1,int(action.frame_range[1])+1):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            duty,stride,lift,offsets={
                'Walk_Contact':(.66,.16,.08,(.5,.25)),
                'Trot_Cycle':(.56,.25,.13,(.5,0)),
                'Run_Gallop':(.42,.72,.12,(0,.10)),
                'Sprint_Gallop':(.34,.80,.145,(0,.085))}[track.name]
            targets=[]
            for side,sign,offset in zip('LR',(-1,1),offsets):
                phase=((f-1)/(action.frame_range[1]-1)-offset)%1
                if phase<duty: dx,dz=stride*(.5-phase/duty),0
                else:
                    t=(phase-duty)/(1-duty)
                    dx,dz=stride*(smooth(t)-.5),lift*math.sin(math.pi*t)
                targets.append((Vector((-.64+dx,.18*sign,.14+dz)),arm.data.bones['hind_'+side+'_hoof'].matrix_local.to_quaternion()))
            offsets={'Walk_Contact':(0,.75),'Trot_Cycle':(0,.5),'Run_Gallop':(.48,.59),'Sprint_Gallop':(.47,.56)}[track.name]
            for side,sign,offset in zip('LR',(-1,1),offsets):
                phase=((f-1)/(action.frame_range[1]-1)-offset)%1
                if phase<duty: dx,dz=stride*(.5-phase/duty),0
                else:
                    t=(phase-duty)/(1-duty)
                    dx,dz=stride*(smooth(t)-.5),lift*math.sin(math.pi*t)
                targets.append((Vector((.18+dx,.18*sign,.14+dz)),arm.data.bones['front_'+side+'_hoof'].matrix_local.to_quaternion()))
            poses.append(targets)
        for f,targets in enumerate(poses,1):
            scene.frame_set(f)
            for leg,(target,rot) in zip(('hind_L','hind_R','front_L','front_R'),targets):
                upper,lower,foot=[arm.pose.bones[leg+'_'+b] for b in ('upper','lower','hoof')]
                origin=upper.head.copy()
                a,b=upper.length,lower.length
                d=target-origin
                axis=d.normalized()
                distance=min(a+b-.0005,d.length)
                pole=Vector((-1 if leg.startswith("hind") else 1,0,0))
                pole=(pole-axis*pole.dot(axis)).normalized()
                along=(a*a-b*b+distance**2)/(2*distance)
                knee=origin+axis*along+pole*math.sqrt(max(0,a*a-along*along))
                for bone,goal in ((upper,knee),(lower,target),(foot,None)):
                    if goal is None: desired=rot
                    else:
                        desired=(bone.tail-bone.head).rotation_difference(goal-bone.head) @ bone.matrix.to_quaternion()
                    base=bone.parent.matrix @ bone.parent.bone.matrix_local.inverted() @ bone.bone.matrix_local
                    bone.rotation_quaternion=base.to_quaternion().inverted() @ desired
                    bone.keyframe_insert(data_path='rotation_quaternion',frame=f,group=bone.name)
                    bpy.context.view_layer.update()
        anim.action=None
before=sample(0)
sculpt()
hocks()
after=sample(1)
report=dict(before=before,after=after)
print(report)
(out/'strain.json').write_text(json.dumps(report,indent=2))
anim.action=None
scene.frame_set(1)
body.hide_render=True
cam=scene.camera
cam.location=(3.66,-9,-.18)
cam.rotation_euler=(Vector((3.66,0,-.18))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=9.95
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='SINGLE'
scene.display.shading.single_color=(.44,.45,.46)
scene.display.shading.show_cavity=True
scene.render.resolution_x=1600
scene.render.resolution_y=640
scene.render.resolution_percentage=100
scene.render.filepath=str(out/'stride-comparison.png')
bpy.ops.render.render(write_still=True)
for o in list(scene.objects):
    if o.name.startswith("Phase"): bpy.data.objects.remove(o,do_unlink=True)
body.hide_render=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'athletic-study.blend'))



