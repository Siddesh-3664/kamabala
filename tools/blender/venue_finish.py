import bpy,random,sys,math
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
rng=random.Random(492)
for o in list(s.objects):
    if o.type!='MESH' or not o.data.materials:continue
    m=o.data.materials[0]
    if not m or not m.name.startswith('Undergrowth'):continue
    o.location.y+=4
    o.scale.z*=.72
    o.data.materials.clear()
    o.hide_render=True
    o.hide_set(True)
    # Replace faceted silhouettes by sprays of leaves, with a shaded core.
    if o.location.x>9:continue
    points=[];faces=[]
    for j in range(58):
        a=rng.uniform(0,math.tau)
        d=Vector((math.cos(a),math.sin(a),rng.uniform(-.2,1))).normalized()
        p=d*rng.uniform(.47,.96)
        for k in range(17):
            c=p+Vector([rng.uniform(-.21,.21) for _ in range(3)])
            t=rng.uniform(0,math.tau)
            axis=Vector((math.cos(t),math.sin(t),rng.uniform(-.6,.5)))*rng.uniform(.05,.128)
            width=Vector((-math.sin(t),math.cos(t),rng.uniform(-.55,.55)))*.047
            idx=len(points)
            points.extend((c-axis,c+width,c+axis,c-width,c+Vector((0,0,.018))))
            faces.extend([(idx+h,idx+(h+1)%4,idx+4) for h in range(4)])
    mesh=bpy.data.meshes.new('Leaf clusters');mesh.from_pydata(points,[],faces);mesh.update()
    mesh.materials.append(m)
    plant=bpy.data.objects.new('Leaf clusters',mesh);s.collection.objects.link(plant)
    plant.location=o.location;plant.scale=o.scale
for mat in bpy.data.materials:
    if mat.name.startswith('Undergrowth'):
        bs=mat.node_tree.nodes.get('Principled BSDF')
        old=bs.inputs['Base Color'].default_value
        bs.inputs['Base Color'].default_value=(old[0]*.48,old[1]*.56,old[2]*.37,1)
for ob in s.objects:
    if ob.name.startswith('Crowd'):
        ob.rotation_euler.z+=rng.uniform(-.38,.38)
        ob.scale.z*=rng.uniform(.94,1.06)
    if ob.name.startswith('Lantern wash'):ob.data.energy=225
s.cycles.samples=9
s.render.filepath=str(out/'festival-night.png')
cam=s.camera
cam.location=(5.35,-4.5,1.21)
cam.data.lens=45
cam.rotation_euler=(Vector((-.56,0,.85))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Festival.blend'),compress=True)
bpy.ops.render.render(write_still=True)
for ob in s.objects:
    if ob.type=='LIGHT':ob.hide_render=True
for mat in bpy.data.materials:
    if mat.name.startswith(('Lamp','Marquee')) and mat.use_nodes:
        mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.46,.68,.89,1);bg.inputs[1].default_value=.8
sun=bpy.data.objects.new('Afternoon',bpy.data.lights.new('Afternoon','SUN'));s.collection.objects.link(sun)
sun.rotation_euler=(.58,.72,.09);sun.data.energy=4.4;sun.data.angle=.085;sun.data.color=(1,.84,.64)
s.view_settings.exposure=.36
cam.location=(5,-4.2,1.46);cam.data.lens=30
cam.rotation_euler=(Vector((-1.75,1.3,1.06))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(out/'festival-day.png')
bpy.ops.render.render(write_still=True)
