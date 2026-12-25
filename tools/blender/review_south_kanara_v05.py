"""Render reproducible validation views for the South Kanara v05 study."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[-1]).resolve(); blend=root/'south_kanara_surface_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend))
scene=bpy.context.scene
scene.render.resolution_x=1280; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
# Use fixed orthographic views from world directions; model local forward is +X.
target=Vector((.20,0,.70))
views={
 'side':Vector((0,-4.5,1.35)),
 'front':Vector((4.2,0,1.40)),
 'rear':Vector((-4.2,0,1.40)),
}
cam=scene.camera
if cam is None:
    bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=3.35
report={'blend':str(blend),'views':{},'objects':[]}
for obj in scene.objects:
    if obj.type=='MESH':
        report['objects'].append({'name':obj.name,'vertices':len(obj.data.vertices),'faces':len(obj.data.polygons),'materials':[m.name for m in obj.data.materials if m]})
for name,loc in views.items():
    cam.location=loc; cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    path=root/f'south_kanara_surface_v05_{name}.png'; scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True); report['views'][name]=str(path)
(root/'south-kanara-v05-structure.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('VIEWS=3'); print('STRUCTURE='+str(root/'south-kanara-v05-structure.json'))
