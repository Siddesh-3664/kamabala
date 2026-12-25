import bpy, os, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
if len(args) != 2: raise SystemExit('usage: blender --background --python render_static_human.py -- source.glb output.png')
source, output = map(os.path.abspath, args)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=32
scene.render.resolution_x=960; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Human review world'); scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.14,.14,.14,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25
meshes=[o for o in scene.objects if o.type=='MESH']
if not meshes: raise RuntimeError('No mesh imported')
bounds=[]
for obj in meshes:
 for v in obj.data.vertices: bounds.append(obj.matrix_world@v.co)
center=sum(bounds,Vector())/len(bounds)
groundmat=bpy.data.materials.new('Review ground');groundmat.diffuse_color=(.08,.075,.07,1);groundmat.use_nodes=True
groundmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.08,.075,.07,1)
groundmat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.92
bpy.ops.mesh.primitive_plane_add(size=200,location=(center.x,center.y,min(v.z for v in bounds)-.01))
bpy.context.object.data.materials.append(groundmat)
def light(name,loc,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
light('Key',center+Vector((2,-4,4)),500,3);light('Fill',center+Vector((-4,-2,2)),260,3);light('Rim',center+Vector((0,3,3)),380,2.5)
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);scene.collection.objects.link(cam);scene.camera=cam
camd.type='ORTHO';camd.ortho_scale=2.35;cam.location=center+Vector((2.8,-4.2,1.2));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=output;bpy.ops.render.render(write_still=True)
print('STATIC_HUMAN_PREVIEW=PASS; mesh_count=%d; vertices=%d; triangles=%d; output=%s'%(len(meshes),sum(len(o.data.vertices) for o in meshes),sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons),output))
