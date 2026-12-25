"""Add a reusable prototype quadruped armature and breathing/walk actions."""
import bpy, math, sys
from pathlib import Path

src = Path(sys.argv[-2]).resolve()
dst = Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(src))
scene = bpy.context.scene

arm_data = bpy.data.armatures.new('Bubalus Quadruped Rig')
arm = bpy.data.objects.new('Bubalus_Rig_PROTO', arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
specs = {
 'root':((0,0,0.12),(0,0,0.65),None),
 'pelvis':((-0.65,0,0.95),(-0.15,0,1.1),'root'),
 'spine':((-0.15,0,1.1),(0.45,0,1.3),'pelvis'),
 'neck':((0.45,0,1.3),(0.87,0,1.56),'spine'),
 'head':((0.87,0,1.56),(1.42,0,1.48),'neck'),
 'tail':((-0.72,0,1.2),(-1.18,0,0.82),'pelvis'),
}
for side, label in [(-1,'L'),(1,'R')]:
    for limb, x, ztop in [('front',0.62,1.02),('hind',-0.68,0.98)]:
        hip=(x,side*.3,ztop); knee=(x+(.08 if limb=='front' else -.12),side*.3,.53); hoof=(x+.07,side*.3,.12)
        upper=f'{limb}_{label}_upper'; lower=f'{limb}_{label}_lower'; foot=f'{limb}_{label}_hoof'
        specs[upper]=(hip,knee,'spine' if limb=='front' else 'pelvis')
        specs[lower]=(knee,hoof,upper); specs[foot]=(hoof,(hoof[0]+.15,hoof[1],.1),lower)
for name,(head,tail,parent) in specs.items():
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
arm['prototype_status']='INTERNAL RIG PROOF'; arm['species_target']='Bubalus bubalis'

# Weight the combined sculpt base by nearest bone segment; accessory geometry remains unskinned.
mesh=bpy.data.objects.get('Bubalus bubalis | sculpt base')
if mesh and mesh.type=='MESH':
    for name in specs: mesh.vertex_groups.new(name=name)
    for v in mesh.data.vertices:
        p=mesh.matrix_world @ v.co
        # torso/neck/head routing; limb regions selected by nearest limb chain midpoint.
        if p.x > .85 and p.z > 1.25: choices=['head','neck']
        elif p.x > .42 and p.z > .85: choices=['neck','spine']
        elif p.z < 1.1:
            choices=[n for n in specs if n.endswith('_upper') or n.endswith('_lower') or n.endswith('_hoof')]
        else: choices=['spine','pelvis']
        def distance(name):
            a,b,_=specs[name]; a=__import__('mathutils').Vector(a); b=__import__('mathutils').Vector(b)
            ab=b-a; t=max(0,min(1,(p-a).dot(ab)/(ab.length_squared or 1))); return (p-(a+t*ab)).length
        best=sorted(choices,key=distance)[:2]
        weights=[1/max(distance(n),.02) for n in best]; total=sum(weights)
        for n,w in zip(best,weights): mesh.vertex_groups[n].add([v.index],w/total,'REPLACE')
    mod=mesh.modifiers.new('Prototype armature','ARMATURE'); mod.object=arm

def action(name, frames, pose_fn):
    arm.animation_data_create()
    arm.animation_data.action = None
    scene.frame_start,scene.frame_end=frames[0],frames[-1]
    for pb in arm.pose.bones: pb.rotation_mode='XYZ'
    for f in frames:
        scene.frame_set(f)
        for pb in arm.pose.bones: pb.rotation_euler=(0,0,0)
        pose_fn(f)
        for pb in arm.pose.bones:
            if pb.name in {'spine','neck','head','tail'} or '_upper' in pb.name or '_lower' in pb.name:
                pb.keyframe_insert(data_path='rotation_euler',frame=f,group=pb.name)
    scene.frame_set(frames[0])
    created = arm.animation_data.action
    created.name = name
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, frames[0], created)
    strip.action_frame_start = frames[0]
    strip.action_frame_end = frames[-1]
    strip.blend_type = 'REPLACE'
    arm.animation_data.action = None
    return created

action('Idle_Breathing_PROTO',[1,13,25],lambda f: setattr(arm.pose.bones['spine'],'rotation_euler',(0,0,0.025 if f==13 else 0)))

def walk_pose(f):
    phase=(f-1)/24*2*math.pi
    for label,offset in [('L',0),('R',math.pi)]:
        for limb,phaseoff in [('front',0),('hind',math.pi)]:
            theta=phase+offset+phaseoff
            arm.pose.bones[f'{limb}_{label}_upper'].rotation_euler.y=.22*math.sin(theta)
            arm.pose.bones[f'{limb}_{label}_lower'].rotation_euler.y=max(0,.18*math.sin(theta+1))
    arm.pose.bones['head'].rotation_euler.y=.035*math.sin(phase*2)
    arm.pose.bones['tail'].rotation_euler.x=.09*math.sin(phase)

action('Walk_Cycle_PROTO',[1,7,13,19,25],walk_pose)

bpy.ops.wm.save_as_mainfile(filepath=str(dst))
print(f'output={dst}')
print('bones='+str(len(arm_data.bones)))
print('actions='+','.join(a.name for a in bpy.data.actions))
