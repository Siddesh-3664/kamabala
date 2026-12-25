"""Animate the v10 fitting without editing its source. Blender 5.1.1."""
import bpy, math, sys, json
from mathutils import Vector, Matrix
from pathlib import Path
from math import sin, cos, tau, exp
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
base=next(o for o in s.objects if o.type=='ARMATURE')
animals=[o for o in s.objects if o.name.startswith('Rest fit')]
assert len(animals)==2
old=list(s.objects)
ground=next(o for o in old if o.name.startswith('Review ground'))
ground.location.z=.009
rigs=[]
def link(o):
    s.collection.objects.link(o)
    return o
def head_delta(a):
    return a.matrix_world@a.pose.bones['head'].matrix@a.data.bones['head'].matrix_local.inverted()@a.matrix_world.inverted()
def fixed(o,p):
    m=o.matrix_world.copy()
    o.parent=p
    o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=m
def keys(o,f):
    for k in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=k,frame=f)
def place(o,m,f):
    o.rotation_mode='QUATERNION'
    o.matrix_world=m
    keys(o,f)
# Pins and broad regions have different deformation requirements.
def fade(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def bell(t,c,w):return exp(-((t-c)/w)**2)
import numpy as np
def strain(o):
    edges=np.array([tuple(e.vertices) for e in o.data.edges])
    xyz=np.array([tuple(v.co) for v in o.data.vertices])
    mask=(xyz[:,2]>.38)&(xyz[:,2]<1.14)&(xyz[:,0]<.44)
    edges=edges[mask[edges[:,0]] & mask[edges[:,1]]]
    def lengths(a):
        return np.linalg.norm(a[edges[:,0]]-a[edges[:,1]],axis=1)
    rest=lengths(xyz)
    ratios=[]
    for f in range(1,13):
        s.frame_set(f)
        data=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        d=lengths(np.array([tuple(v.co) for v in data.vertices]))
        ratios.extend(np.abs(np.log(np.maximum(.00001,d[rest>.002]/rest[rest>.002]))))
    return dict(count=len(ratios),extreme=int(np.sum(np.array(ratios)>.69)),p95=float(np.percentile(ratios,95)))
def refine_weights(o):
    # Keep the centre of the brisket on the chest during foreleg extension.
    n=len(o.data.vertices)
    w=np.zeros((n,len(o.vertex_groups)))
    xyz=np.array([tuple(v.co) for v in o.data.vertices])
    for v in o.data.vertices:
        for g in v.groups:w[v.index,g.group]=g.weight
    x,y,z=xyz.T
    edges=np.array([tuple(e.vertices) for e in o.data.edges])
    a,b=np.concatenate([edges,edges[:,::-1]]).T
    degree=np.maximum(1,np.bincount(a,minlength=n))[:,None]
    limit=np.clip((z-.32)/.17,0,1)*np.clip((1.22-z)/.23,0,1)*np.clip((.52-x)/.16,0,1)
    transfer=np.clip((.16-abs(y))/.095,0,1)*limit*np.clip((x+.18)/.17,0,1)*.88
    for group in o.vertex_groups:
        if group.name.startswith('front_'):
            amount=w[:,group.index]*transfer
            w[:,group.index]-=amount
            w[:,o.vertex_groups['spine'].index]+=amount
    for _ in range(5):
        tmp=np.zeros_like(w)
        np.add.at(tmp,a,w[b])
        w+=.58*limit[:,None]*(tmp/degree-w)
    for v in o.data.vertices:
        if limit[v.index]<=0:continue
        row=w[v.index]
        ids=np.argsort(row)[-4:]
        total=row[ids].sum()
        if total<.0001:continue
        for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
        for j in ids:
            if row[j]>0:o.vertex_groups[int(j)].add([v.index],float(row[j]/total),'REPLACE')
    o.data.update()
for i,o in enumerate(animals):
    o.data=o.data.copy()
    o.name='Racer '+str(i+1)
    a=link(base.copy())
    a.data=base.data.copy()
    a.hide_set(False)
    a.data.pose_position='POSE'
    a.location=o.location
    anim=a.animation_data
    for t in anim.nla_tracks:t.mute=True
    anim.action=next(t for t in anim.nla_tracks if t.name=='Run_Gallop').strips[0].action
    o.modifiers.new('Racing skeleton','ARMATURE').object=a
    o.modifiers[-1].use_deform_preserve_volume=True
    for v in o.data.vertices:
        x,y,z=v.co
        # Keep the muzzle and eye sockets with the skull instead of the neck.
        if x>.69 and z>.94:
            for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
            o.vertex_groups['head'].add([v.index],1,'REPLACE')
        w=fade((abs(y)-.08)/.15)
        mass=1 if i==0 else .74
        v.co.y+=math.copysign(w*mass*(.024*bell(x,.18,.17)*bell(z,.9,.24)
            -.015*bell(x,-.04,.12)*bell(z,.86,.25)+.021*bell(x,-.69,.2)*bell(z,.88,.26)),y)
        v.co.z-=.033*bell(x,.39,.115)*bell(z,.62,.14)
        if i and abs(y)>.22 and x>.32 and z>1.24:
            v.co.z-=.029*fade((abs(y)-.22)/.14)*fade((z-1.24)/.073)
    if i==0: before=strain(o)
    refine_weights(o)
    if i==0:
        after=strain(o)
        (out/'strain.json').write_text(json.dumps(dict(before=before,after=after),indent=2))
    o.shape_key_add(name='Basis')
    groups=[]
    for side in [-1,1]:
        for front in [True,False]:
            limb=('front' if front else 'hind')+('_L' if side<0 else '_R')
            k=o.shape_key_add(name=limb+' contraction',from_mix=False)
            for p in k.data:
                x,y,z=p.co
                if y*side<.09: continue
                w=fade((abs(y)-.09)/.16)*bell(z,.86,.24)*bell(x,.18 if front else -.65,.16)
                p.co.y+=side*.021*w
                p.co.z+=.009*w
            groups.append((k,limb))
    rigs.append((a,o,groups))
    if i:
        m=o.data.materials[0].copy()
        o.data.materials[0]=m
        tone=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and abs(n.inputs[2].default_value[0]-.29)<.001)
        tone.inputs[2].default_value=(.365,.325,.29,1)
# Shift the second animal by a fraction of a stride, preserving a seamless loop.
for i,(a,o,groups) in enumerate(rigs):
    ad=a.animation_data
    action=ad.action
    ad.action=None
    tr=ad.nla_tracks.new()
    strip=tr.strips.new('Paired gallop',-11,action)
    strip.repeat=3
    strip.frame_start=-11-i*.85
    strip.frame_end=strip.frame_start+36
    tr.mute=False
heads=[link(bpy.data.objects.new('Head frame',None)) for _ in rigs]
bridge=link(bpy.data.objects.new('Yoke pivot',None))
tie=link(bpy.data.objects.new('Tie pivot',None))
for o in old:
    label=o.name.split('.')[0]
    if label=='Interwoven tie':fixed(o,tie)
    elif label in ['Cross timber','Upper stay','Coir cushion','Yoke lashing','Dyed fibre','Plume binding']: fixed(o,bridge)
    elif label in ['Dark iris','Eyelid','Nostril','Cheek rope','Forehead band','Chin fringe','Brow strap','Woven rim','Brow mirror']:
        y=(o.matrix_world@Vector(o.bound_box[0])).y
        fixed(o,heads[int(y>0)])
def span(mats,p,stretch):
    left,right=[m@(p+Vector((0,y,0))) for m,y in zip(mats,[-.51,.51])]
    axis=right-left
    rot=Vector((0,1,0)).rotation_difference(axis.normalized())
    scale=Matrix.Diagonal((1,axis.length/1.02 if stretch else 1,1,1))
    return Matrix.Translation((left+right)*.5)@rot.to_matrix().to_4x4()@scale@Matrix.Translation(-p)
rows=[]
s.frame_start=1;s.frame_end=12
for f in range(1,14):
    s.frame_set(f)
    for a,o,groups in rigs:
        for k,limb in groups:
            joint=a.pose.bones[limb+'_lower'].head
            pivot=a.pose.bones[limb+'_upper'].head
            k.value=fade(.48+(joint.x-pivot.x)*(-1.8 if limb.startswith('front') else 1.8))
            k.keyframe_insert(data_path='value',frame=f)
    bpy.context.view_layer.update()
    mats=[head_delta(a) for a,o,g in rigs]
    for h,m in zip(heads,mats):place(h,m,f)
    p=Vector((.6,0,1.434))
    b=span(mats,p,False)
    place(bridge,b,f)
    place(tie,span(mats,Vector((.941,0,1.076)),True),f)
    dg=bpy.context.evaluated_depsgraph_get()
    low=[min(v.co.z for v in o.evaluated_get(dg).data.vertices) for a,o,g in rigs]
    err=max(((m@q)-(b@q)).length for m,q in zip(mats,[p+Vector((0,y,0)) for y in [-.51,.51]]))
    rows.append(dict(frame=f,sole=[v-ground.location.z for v in low],bridgeError=err,headZ=[(m@p).z for m in mats]))
assert max(abs(z) for r in rows for z in r["sole"])<.006
(out/'contact.json').write_text(json.dumps(rows,indent=2))
assert max(r['bridgeError'] for r in rows)<.012
assert max(abs(x-y) for x,y in zip(rows[0]['headZ'],rows[-1]['headZ']))<.001
assert max(r['headZ'][0] for r in rows)-min(r['headZ'][0] for r in rows)>.01
cam=s.camera
cam.location=(3.3,-5,1.5)
cam.rotation_euler=(Vector((0,0,.84))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=3.48
s.render.resolution_x=864;s.render.resolution_y=540
s.render.fps=24
s.cycles.samples=5
s.frame_set(5)
for light in s.objects:
    if light.name=='Edge': light.data.energy=165
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'PairedStride.blend'))
for f in [5,10]:
    s.frame_set(f)
    s.render.filepath=str(out/f'pose{f}.png')
    bpy.ops.render.render(write_still=True)
