"""Experimental Blender IK foot-target gait/contact probe (candidate art only).

Reads the preserved S03-T11 study blend and writes a separate study. It tests
whether two-bone IK can keep weighted hoof envelopes near z=0; it does not
claim realistic gait, authored weights, or production-art quality.
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
if len(args)!=1: raise SystemExit('expected output directory')
out=Path(args[0]).resolve(); out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
source_blend=bpy.data.filepath
arm=bpy.data.objects.get('Bubalus_Rig_CANDIDATE_PROTO')
mesh=bpy.data.objects.get('Domestic water buffalo | textured candidate')
if not arm or not mesh: raise RuntimeError('preserved v15 mesh or armature not found')
for track in arm.animation_data.nla_tracks: track.mute=True
arm.animation_data.action=None
for pb in arm.pose.bones: pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)

LEGS=('front_L','front_R','hind_L','hind_R')
goals={}; poles={}; neutral_ankles={}; ik_constraints=[]; solver_residuals={}
def world_pos(arm_space): return arm.matrix_world @ arm_space

# Use the source knee's deviation from the hip-to-ankle line to define the
# natural bend plane; extend that perpendicular so the IK pole is well-conditioned.
for leg in LEGS:
    upper=arm.pose.bones[leg+'_upper']; lower=arm.pose.bones[leg+'_lower']; hoof=arm.pose.bones[leg+'_hoof']
    goal=bpy.data.objects.new('IK goal '+leg,None); scene.collection.objects.link(goal)
    goal.empty_display_type='SPHERE'; goal.empty_display_size=.035
    neutral_ankles[leg]=world_pos(hoof.tail.copy()).copy()
    goal.location=neutral_ankles[leg]; goals[leg]=goal
    hip=upper.head.copy(); knee=upper.tail.copy(); ankle=hoof.tail.copy()
    axis=ankle-hip; axis_len=max(1e-6,axis.length_squared)
    along=(knee-hip).dot(axis)/axis_len
    projection=hip+axis*along
    bend=knee-projection
    if bend.length<.01: bend=Vector((-0.1,0,0.1))
    pole_pos=projection+bend.normalized()*.65
    pole=bpy.data.objects.new('IK pole '+leg,None); scene.collection.objects.link(pole)
    pole.empty_display_type='CIRCLE'; pole.empty_display_size=.12
    pole.location=world_pos(pole_pos); poles[leg]=pole
    con=hoof.constraints.new('IK'); con.name='Three-bone hoof contact IK • prototype'
    con.target=goal; con.pole_target=pole; con.chain_count=3; con.use_stretch=False
    ik_constraints.append(con)

PROFILES={
 'Walk_IK': {'frames':25,'duty':.66,'stride':.070,'lift':.115,'offsets':{'hind_L':0,'front_L':.25,'hind_R':.5,'front_R':.75}},
 'Trot_IK': {'frames':17,'duty':.56,'stride':.085,'lift':.155,'offsets':{'front_L':0,'hind_R':0,'front_R':.5,'hind_L':.5}},
 'Gallop_IK': {'frames':13,'duty':.42,'stride':.095,'lift':.205,'offsets':{'hind_L':0,'hind_R':.10,'front_L':.48,'front_R':.59}},
 'Sprint_IK': {'frames':10,'duty':.34,'stride':.10,'lift':.245,'offsets':{'hind_L':0,'hind_R':.085,'front_L':.47,'front_R':.56}},
}
def smooth(t): t=max(0,min(1,t)); return t*t*(3-2*t)

def pose_gait(t,p):
    phase=t*2*math.pi
    for leg in LEGS:
        local=(t-p['offsets'][leg])%1.0
        if local < p['duty']:
            q=local/p['duty']
            # The hoof translates backward relative to the advancing body in stance.
            dx=p['stride']*(.5-q)
            dz=0.0
        else:
            q=(local-p['duty'])/(1-p['duty'])
            u=smooth(q)
            dx=p['stride']*(-.5+u)
            dz=p['lift']*math.sin(math.pi*q)
        base=neutral_ankles[leg]
        goals[leg].location=Vector((base.x+dx,base.y,base.z+dz))
    # Heavy torso response, restrained head stabilization, and secondary motion.
    arm.pose.bones['pelvis'].rotation_euler.x=.008*math.sin(phase*2+.2)
    arm.pose.bones['spine'].rotation_euler.x=.018*math.sin(phase*2)
    arm.pose.bones['neck'].rotation_euler.y=.014*math.sin(phase+.4)
    arm.pose.bones['head'].rotation_euler.y=.018*math.sin(phase+.8)
    arm.pose.bones['tail_mid'].rotation_euler.x=.05*math.sin(phase*.6+.2)
    arm.pose.bones['tail_tip'].rotation_euler.x=.085*math.sin(phase*.6+.65)
    arm.pose.bones['ear_L'].rotation_euler.z=.022*math.sin(phase*1.2)
    arm.pose.bones['ear_R'].rotation_euler.z=-.02*math.sin(phase*1.15+.5)
    bpy.context.view_layer.update()

actions={}
for name,p in PROFILES.items():
    action=bpy.data.actions.new(name+'_CANDIDATE_IK_PROTO'); action.use_fake_user=True
    arm.animation_data.action=action
    solver_residuals[name]={leg:0.0 for leg in LEGS}
    for frame in range(1,p['frames']+1):
        scene.frame_set(frame)
        # Clear only local pose rotations; IK constraints solve limb joints.
        for pb in arm.pose.bones: pb.rotation_euler=(0,0,0)
        pose_gait((frame-1)/(p['frames']-1),p)
        for leg in LEGS:
            solved=arm.matrix_world @ arm.pose.bones[leg+'_hoof'].tail
            solver_residuals[name][leg]=max(solver_residuals[name][leg],(solved-goals[leg].location).length)
        evaluated_pose={pb.name:pb.matrix.copy() for pb in arm.pose.bones}
        for con in ik_constraints: con.mute=True
        for bone in arm.data.bones:
            pb=arm.pose.bones[bone.name]
            pb.matrix=evaluated_pose[bone.name]
            bpy.context.view_layer.update()
            pb.keyframe_insert(data_path='location',frame=frame,group=pb.name)
            pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=pb.name)
            pb.keyframe_insert(data_path='scale',frame=frame,group=pb.name)
        for con in ik_constraints: con.mute=False
        bpy.context.view_layer.update()
    arm.animation_data.action=None
    track=arm.animation_data.nla_tracks.new(); track.name=name+'_CANDIDATE_IK_PROTO'
    strip=track.strips.new(name+'_CANDIDATE_IK_PROTO',1,action)
    strip.action_frame_start=1; strip.action_frame_end=p['frames']; strip.blend_type='REPLACE'; strip.extrapolation='NOTHING'; track.mute=True
    actions[name]=(action,track,p)

# The actions now contain solved bone rotations. Mute live constraints so the
# preview and measured playback evaluate the baked animation, not static goals.
for con in ik_constraints: con.mute=True

foot_groups={leg+'_hoof':set() for leg in LEGS}
for name in foot_groups:
    group=mesh.vertex_groups.get(name)
    if not group: raise RuntimeError('missing weighted hoof group: '+name)
    for v in mesh.data.vertices:
        if any(a.group==group.index and a.weight>=.25 for a in v.groups): foot_groups[name].add(v.index)

def contact_probe(name,track,frames=48):
    for _,other,_ in actions.values(): other.mute=(other!=track)
    track.mute=False
    p=actions[name][2]; report={}
    for leg in LEGS:
        z_samples=[]; xy=[]
        indices=foot_groups[leg+'_hoof']
        for i in range(frames):
            fr=1+(p['frames']-1)*i/frames; scene.frame_set(round(fr)); bpy.context.view_layer.update()
            dep=bpy.context.evaluated_depsgraph_get(); evaluated=mesh.evaluated_get(dep); em=evaluated.to_mesh()
            try:
                pts=[evaluated.matrix_world @ em.vertices[j].co for j in indices]
                z_samples.append(min(v.z for v in pts))
                low=[v for v in pts if v.z<=.12]
                if low: xy.append((sum(v.x for v in low)/len(low),sum(v.y for v in low)/len(low)))
            finally: evaluated.to_mesh_clear()
        report[leg]={'minZ':min(z_samples),'maxZ':max(z_samples),'nearGroundFraction':sum(z<=.12 for z in z_samples)/len(z_samples),'nearGroundSamples':sum(z<=.12 for z in z_samples),'totalSamples':len(z_samples),'maxIKTargetResidualM':solver_residuals[name][leg],'stanceLowPointDriftM':(math.dist(xy[0],xy[-1]) if len(xy)>1 else None),'interpretation':'weighted lower envelope; sampling/drift diagnostics only, not visual proof of no skating'}
    for _,other,_ in actions.values(): other.mute=True
    return report

contact={name:contact_probe(name,track) for name,(_,track,_) in actions.items()}
# Render representative side poses for visual inspection; no quality claim.
camera=scene.camera
if camera:
    scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=960; scene.render.resolution_y=720; scene.render.resolution_percentage=75
    scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
    for name,(action,track,p) in actions.items():
        for _,other,_ in actions.values(): other.mute=(other!=track)
        track.mute=False; scene.frame_set(max(1,int(p['frames']*.58))); bpy.context.view_layer.update()
        scene.render.filepath=str(out/(name.lower().replace('_ik','')+'_ik_review.png')); bpy.ops.render.render(write_still=True)
for _,track,_ in actions.values(): track.mute=True
arm.animation_data.action=None; scene.frame_set(1)
blend=out/'domestic_water_buffalo_hoof_ik_probe.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
result={'status':'EXPERIMENTAL THREE-BONE IK PROBE FAILED ART/CONTACT GATE; NOT PRODUCTION-APPROVED','sourceBlend':source_blend,'outputBlend':str(blend),'bones':len(arm.data.bones),'vertexCount':len(mesh.data.vertices),'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons),'ikLegs':LEGS,'gaits':{n:{'frames':p['frames'],'strideM':p['stride'],'liftM':p['lift'],'duty':p['duty']} for n,(_,_,p) in actions.items()},'contactProbe':contact,'limits':'The solver reaches most toe goals within 0.013 m, but the rendered limbs cross/knot and the weighted hind-hoof envelope remains 0.18–0.20 m above the floor in all tested gaits. Front contact fractions alone do not pass the quadruped contact gate. Reject this output; do not integrate. No Unity/Android test; source mesh and automatic weights are prototype-only.'}
(out/'hoof-ik-probe-report.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('IK_LEGS=4')
for gait,feet in contact.items():
    vals=';'.join(f'{leg}:ground={d["nearGroundFraction"]:.2f}, ikResidual={d["maxIKTargetResidualM"]:.3f}m, drift={d["stanceLowPointDriftM"]}' for leg,d in feet.items())
    print(gait+';'+vals)
print('STATUS='+result['status'])
