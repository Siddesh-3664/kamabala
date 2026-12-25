"""Create an isolated cloven-hoof geometry study on the CC0 buffalo rig.

Usage: blender -b buffalo_regional_pbr_review.blend -P this.py -- output_dir
The source shell is cut only on the loaded copy. New claws follow the existing
hoof bones; contact and deformation still require review before any export.
"""
import bmesh
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Matrix, Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = bpy.data.objects.get('Domestic water buffalo | textured candidate')
arm = bpy.data.objects.get('Bubalus_Rig_CANDIDATE_PROTO')
if not body or not arm or body.type != 'MESH' or arm.type != 'ARMATURE':
    raise RuntimeError('preserved buffalo mesh or rig missing')
if any(abs(body.matrix_world[i][j] - Matrix.Identity(4)[i][j]) > 1e-5 for i in range(4) for j in range(4)):
    raise RuntimeError('this study expects the source mesh in identity world coordinates')
arm.data.pose_position = 'REST'
centers = {}
for limb in ('front', 'hind'):
    for side, sign in [('L', -1), ('R', 1)]:
        points = [v.co.copy() for v in body.data.vertices if v.co.z < .15
                  and (v.co.x > 0) == (limb == 'front') and (v.co.y > 0) == (sign > 0)]
        if not points or f'{limb}_{side}_hoof' not in arm.data.bones:
            raise RuntimeError(f'missing hoof region or bone: {limb}_{side}')
        centers[f'{limb}_{side}'] = tuple((min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in (0, 1))

# Remove the malformed lower feet from the derived shell and cap the cuts.
bm = bmesh.new()
bm.from_mesh(body.data)
# Smooth the irregular lower pastern on this copy before cutting. Restrict the
# pass to the feet and fade the contraction into the original leg surface.
pastern = [v for v in bm.verts if .04 < v.co.z < .27]
for _ in range(5):
    bmesh.ops.smooth_vert(bm, verts=pastern, factor=.6, use_axis_x=True,
                          use_axis_y=True, use_axis_z=False)
for v in bm.verts:
    if v.co.z < .26:
        key = min(centers, key=lambda k: (v.co.x-centers[k][0])**2 + (v.co.y-centers[k][1])**2)
        cx, cy = centers[key]
        amount = max(0.0, min(1.0, (.26-v.co.z)/.19))
        factor = 1.0 - .42 * amount
        v.co.x = cx - .025 + (v.co.x - (cx - .025)) * factor
        v.co.y = cy + (v.co.y - cy) * factor
cut_height = .07
bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                       dist=1e-5, plane_co=(0, 0, cut_height), plane_no=(0, 0, 1),
                       clear_inner=True, clear_outer=False)
boundary = [edge for edge in bm.edges if edge.is_boundary]
if not boundary:
    raise RuntimeError('no cut boundaries found')
filled = bmesh.ops.holes_fill(bm, edges=boundary, sides=0)
for face in filled['faces']:
    face.material_index = 1
    face.smooth = True
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
remaining_boundary = sum(e.is_boundary for e in bm.edges)
bm.to_mesh(body.data)
bm.free()
body.data.update()
cap_material = bpy.data.materials.new('Pastern cut cap | isolated study')
cap_material.diffuse_color = (.018, .017, .016, 1)
cap_material.use_nodes = True
cap_material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.018, .017, .016, 1)
cap_material.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .6
body.data.materials.append(cap_material)

keratin = bpy.data.materials.new('Hoof keratin | isolated study')
keratin.use_nodes = True
nodes, links = keratin.node_tree.nodes, keratin.node_tree.links
bsdf = nodes.get('Principled BSDF')
bsdf.inputs['Metallic'].default_value = 0
bsdf.inputs['Roughness'].default_value = .48
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 32
noise.inputs['Detail'].default_value = 3
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (.009, .007, .005, 1)
ramp.color_ramp.elements[1].color = (.034, .025, .017, 1)
links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
bump = nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = .12
bump.inputs['Distance'].default_value = .001
links.new(noise.outputs['Fac'], bump.inputs['Height'])
links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

profiles = [
    (.004, .103, .032, .018), (.010, .116, .037, .018),
    (.023, .111, .036, .010), (.040, .095, .032, -.004),
    (.056, .076, .027, -.020), (.070, .056, .023, -.034),
    (.084, .039, .018, -.044),
]
feet = []
for key, (cx, cy) in centers.items():
    verts, faces, face_uvs = [], [], []
    segments = 32
    for toe in range(2):
        sign = -1 if toe == 0 else 1
        offset = len(verts)
        for z, rx, ry, dx in profiles:
            for i in range(segments):
                theta = 2 * math.pi * i / segments
                c, s = math.cos(theta), math.sin(theta)
                # Slightly taper the front and splay the paired claws outward.
                x = cx + dx + rx * c
                convergence = max(0.0, min(1.0, z / .084))
                y = cy + sign * (.039 - .026 * convergence + .005 * max(0, c)) + ry * s * (1 - .16 * max(0, c))
                verts.append((x, y, z))
        for ring in range(len(profiles) - 1):
            for i in range(segments):
                j = (i + 1) % segments
                a, b = offset + ring * segments + i, offset + ring * segments + j
                faces.append((a, b, b + segments, a + segments))
                u0, u1 = (toe + i / segments) / 2, (toe + (i + 1) / segments) / 2
                v0, v1 = .05 + .90 * ring / (len(profiles) - 1), .05 + .90 * (ring + 1) / (len(profiles) - 1)
                face_uvs.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        for ring, reverse, vbase in [(0, True, .025), (len(profiles) - 1, False, .975)]:
            ids = list(range(segments))
            if reverse:
                ids.reverse()
            faces.append(tuple(offset + ring * segments + i for i in ids))
            face_uvs.append(tuple(((toe + .5 + .20 * math.cos(2 * math.pi * i / segments)) / 2,
                                   vbase + .018 * math.sin(2 * math.pi * i / segments)) for i in ids))
    data = bpy.data.meshes.new(key + ' cloven claws')
    data.from_pydata(verts, [], faces)
    data.update()
    uv = data.uv_layers.new(name='UVMap')
    for poly, coords in zip(data.polygons, face_uvs):
        poly.use_smooth = len(poly.vertices) == 4
        for loop, coord in zip(poly.loop_indices, coords):
            uv.data[loop].uv = coord
    foot = bpy.data.objects.new(key + ' | cloven hoof study', data)
    scene.collection.objects.link(foot)
    foot.data.materials.append(keratin)
    foot.parent = arm
    foot.matrix_parent_inverse = Matrix.Identity(4)
    group = foot.vertex_groups.new(name=key + '_hoof')
    group.add(list(range(len(verts))), 1.0, 'REPLACE')
    modifier = foot.modifiers.new('Follow existing hoof bone', 'ARMATURE')
    modifier.object = arm
    modifier.use_deform_preserve_volume = True
    feet.append({'name': foot.name, 'bone': group.name, 'vertices': len(verts), 'center_xy': [cx, cy]})

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1280, 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
camera = scene.camera
camera.data.lens = 55
target = Vector((0, 0, .85))
for name, position in [('three_quarter', (3, -4, 2.05)), ('side', (0, -4.6, 1.55)),
                       ('front', (4.6, 0, 1.55)), ('hoof_detail', (2.0, -2.3, .65))]:
    camera.location = position
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
    if name == 'hoof_detail':
        target_hoof = Vector((.12, -.19, .13))
        camera.location = (1.05, -1.4, .65)
        camera.rotation_euler = (target_hoof - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.lens = 75
    scene.render.filepath = str(out / ('hoof_study_' + name + '.png'))
    bpy.ops.render.render(write_still=True)
report = {'source': bpy.data.filepath, 'cut_height_m': cut_height, 'remaining_body_boundary_edges': remaining_boundary,
          'feet': feet, 'status': 'geometry study only; skin seam, motion and contact need review'}
(out / 'hoof-study-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'buffalo_cloven_hoof_study.blend'))
print('BUFFALO_HOOF_STUDY_RESULT=' + json.dumps(report))
