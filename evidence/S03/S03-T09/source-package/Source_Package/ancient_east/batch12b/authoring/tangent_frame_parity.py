"""Read-only per-corner source/GLB TBN parity, using exact oriented triangle keys.

Based on this project's proven scifi_reactionwheel frame audit. No file is saved,
exported or modified. The source MikkTSpace frame is regenerated in memory only.
"""
import bpy, sys, json, struct, hashlib, collections
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parent.parent
key, tier = sys.argv[sys.argv.index('--') + 1:]
src = R / f'{key}_{tier}.blend'
glb = R / f'{key}_{tier}.glb'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {'source_sha256': sha(src), 'glb_sha256': sha(glb)}
bpy.ops.wm.open_mainfile(filepath=str(src))
bank = collections.defaultdict(list)
source_triangles = 0
source_objects = []
for ob in bpy.context.scene.objects:
    if ob.type != 'MESH':
        continue
    # Final sources have applied transforms, no modifiers, and explicit triangles.
    assert np.array_equal(np.asarray(ob.matrix_world), np.eye(4)), ob.name
    assert not ob.modifiers, ob.name
    me = ob.data
    assert me.uv_layers.active
    me.calc_tangents(uvmap=me.uv_layers.active.name)
    source_objects.append(ob.name)
    for f in me.polygons:
        assert len(f.loop_indices) == 3
        points, frames, source_uvs = [], [], []
        for li in f.loop_indices:
            p = ob.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            n, t = me.corner_normals[li].vector, me.loops[li].tangent
            w = me.loops[li].bitangent_sign
            source_uvs.append(tuple(float(v) for v in me.uv_layers.active.data[li].uv))
            points.append((float(p.x), float(p.z), float(-p.y)))
            frames.append([float(t.x), float(t.z), float(-t.y), float(w),
                           float(n.x), float(n.z), float(-n.y)])
        start = min(range(3), key=lambda i: points[i])
        order = [start, (start + 1) % 3, (start + 2) % 3]
        bank[tuple(points[i] for i in order)].append((np.asarray([frames[i] for i in order], float), np.asarray([source_uvs[i] for i in order], float)))
        source_triangles += 1

raw = glb.read_bytes()
assert raw[:4] == b'glTF' and struct.unpack_from('<I', raw, 4)[0] == 2
length = struct.unpack_from('<I', raw, 12)[0]
g = json.loads(raw[20:20 + length])
assert raw[24 + length:28 + length] == b'BIN\x00'
blob = raw[28 + length:]
def acc(i):
    a = g['accessors'][i]
    assert 'sparse' not in a and not a.get('normalized', False)
    v = g['bufferViews'][a['bufferView']]
    dt = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
    c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    return np.ndarray((a['count'], c), dtype=dt, buffer=blob,
        offset=v.get('byteOffset', 0) + a.get('byteOffset', 0),
        strides=(v.get('byteStride', c * dt.itemsize), dt.itemsize)).copy()

matched = corners = zero_source = zero_export = Wbad = derivedbad = nonfinite = 0
max_error = {'T': 0., 'B': 0., 'N': 0.}
min_dot = {'T': 1., 'B': 1., 'N': 1.}
min_raw_dot = {'T': 1., 'B': 1., 'N': 1.}
source_derivedbad = derivative_set_differences = 0
derivative_rows = []
max_unit_error = {'source': 0., 'glb': 0.}
max_orthogonality = {'source': 0., 'glb': 0.}
limits = {'T': .0003, 'B': .0004, 'N': .0002}
bad = []
for mesh in g['meshes']:
    for primitive in mesh['primitives']:
        assert primitive.get('mode', 4) == 4
        at = primitive['attributes']
        xyz, uv, nn, tt = [acc(at[a]) for a in ['POSITION', 'TEXCOORD_0', 'NORMAL', 'TANGENT']]
        indices = acc(primitive['indices']).reshape(-1, 3)
        for triangle in indices:
            points = [tuple(float(v) for v in xyz[i]) for i in triangle]
            start = min(range(3), key=lambda i: points[i])
            order = [start, (start + 1) % 3, (start + 2) % 3]
            k = tuple(points[i] for i in order)
            assert bank[k], 'Unmatched exact oriented triangle'
            ref, source_uv = bank[k].pop()
            ii = triangle[order]
            T, N = tt[ii].astype(float), nn[ii].astype(float)
            B = np.cross(N, T[:, :3]) * T[:, 3, None]
            source = {'T': ref[:, :3], 'N': ref[:, 4:],
                      'B': np.cross(ref[:, 4:], ref[:, :3]) * ref[:, 3, None]}
            actual = {'T': T[:, :3], 'B': B, 'N': N}
            matched += 1
            corners += 3
            zero_source += int(np.sum(np.linalg.norm(source['T'], axis=1) < .5))
            zero_export += int(np.sum(np.linalg.norm(actual['T'], axis=1) < .5))
            nonfinite += int(np.sum(~np.isfinite(ref))) + int(np.sum(~np.isfinite(T))) + int(np.sum(~np.isfinite(N)))
            errors = {}
            for a in ['T', 'B', 'N']:
                errors[a] = float(np.abs(source[a] - actual[a]).max())
                max_error[a] = max(max_error[a], errors[a])
                raw_dot = np.sum(source[a] * actual[a], axis=1)
                min_raw_dot[a] = min(min_raw_dot[a], float(raw_dot.min()))
                cosine = raw_dot / (np.linalg.norm(source[a], axis=1) * np.linalg.norm(actual[a], axis=1))
                min_dot[a] = min(min_dot[a], float(cosine.min()))
            for label, frame in [('source', source), ('glb', actual)]:
                max_unit_error[label] = max(max_unit_error[label], *(float(np.abs(np.linalg.norm(frame[a], axis=1) - 1).max()) for a in ['T', 'B', 'N']))
                max_orthogonality[label] = max(max_orthogonality[label], *(float(np.abs(np.sum(frame[a] * frame[b], axis=1)).max()) for a, b in [('T', 'N'), ('B', 'N'), ('T', 'B')]))
            mismatches = int(np.sum(T[:, 3] != ref[:, 3]))
            Wbad += mismatches
            if any(errors[a] > limits[a] for a in errors) or mismatches:
                bad.append({'triangle': matched - 1, 'maximum_component_errors': errors, 'handedness_mismatch_corners': mismatches})
            ps, us = xyz[ii].astype(float), uv[ii].astype(float)
            e1, e2 = ps[1] - ps[0], ps[2] - ps[0]
            du, dv = us[1] - us[0], us[2] - us[0]
            determinant = du[0] * dv[1] - du[1] * dv[0]
            assert determinant != 0, 'Collapsed actual GLB UV triangle'
            B_up = -(e2 * du[0] - e1 * dv[0]) / determinant
            sign = np.where(np.sum(np.cross(N, T[:, :3]) * B_up, axis=1) < 0, -1, 1)
            mismatch = sign != T[:, 3]
            derivedbad += int(np.sum(mismatch))
            sd1, sd2 = source_uv[1] - source_uv[0], source_uv[2] - source_uv[0]
            sdet = sd1[0] * sd2[1] - sd1[1] * sd2[0]
            assert sdet != 0
            source_Bup = (e2 * sd1[0] - e1 * sd2[0]) / sdet
            source_sign = np.where(np.sum(np.cross(source['N'], source['T']) * source_Bup, axis=1) < 0, -1, 1)
            source_mismatch = source_sign != ref[:, 3]
            source_derivedbad += int(np.sum(source_mismatch))
            derivative_set_differences += int(np.sum(source_mismatch != mismatch))
            for ci in np.where(mismatch | source_mismatch)[0]:
                derivative_rows.append({'global_triangle': matched - 1, 'canonical_corner': int(ci), 'position_gltf_xyz_m': ps[ci].tolist(), 'source_frame_handedness': float(ref[ci, 3]), 'glb_frame_handedness': float(T[ci, 3]), 'source_face_derivative_sign': int(source_sign[ci]), 'glb_face_derivative_sign': int(sign[ci])})

unmatched = sum(len(v) for v in bank.values())
after = {'source_sha256': sha(src), 'glb_sha256': sha(glb)}
unchanged = before == after
passed = (not bad and not Wbad and not unmatched and not zero_source
          and not zero_export and not nonfinite and matched == source_triangles and unchanged
          and min(min_dot.values()) > .99999 and max(max_unit_error.values()) < .0002
          and max(max_orthogonality.values()) < .0002)
report = {
    'id': key, 'tier': tier, **before, 'blender_version': bpy.app.version_string,
    'read_only': True, 'autoexec_enabled': bpy.context.preferences.filepaths.use_scripts_auto_execute,
    'source_and_glb_hashes_unchanged_after_audit': unchanged,
    'source_objects': source_objects, 'source_triangles': source_triangles,
    'exact_cyclic_triangle_matches': matched, 'compared_corners': corners,
    'unmatched_source_triangles': unmatched,
    'source_zero_generated_tangent_corners': zero_source,
    'glb_zero_tangent_corners': zero_export, 'nonfinite_frame_values': nonfinite,
    'maximum_TBN_component_error': max_error, 'minimum_source_glb_TBN_direction_cosine': min_dot,
    'minimum_source_glb_TBN_raw_dot': min_raw_dot,
    'direction_comparison_note': 'Direction cosines use normalized vectors; raw dot products also reflect the small stored-vector length error. Unit length and orthogonality are separately gated.',
    'maximum_frame_unit_length_error': max_unit_error,
    'maximum_frame_pairwise_orthogonality_dot': max_orthogonality,
    'source_handedness_mismatch_corners': Wbad,
    'normal_map_plus_Y_up_derivative_handedness_mismatch_corners': derivedbad,
    'source_plus_Y_face_derivative_handedness_mismatch_corners': source_derivedbad,
    'source_glb_derivative_mismatch_set_differences': derivative_set_differences,
    'derivative_diagnostic_rows': derivative_rows,
    'derivative_diagnostic_policy': 'Per-face derivatives can cross the half-plane of an averaged MikkTSpace tangent on sheared parameterizations or curved corners. These are diagnostics, not an exact frame-parity criterion. The source/GLB TBN and exact W parity, unit length, orthogonality, complete coverage and immutable hashes are the gates. See the separately recorded incident-triangle/UV-condition diagnostic.',
    'component_error_tolerances': limits, 'minimum_dot_required': .99999,
    'unit_and_orthogonality_tolerance': .0002,
    'failure_triangle_count': len(bad), 'failures': bad[:20],
    'method': 'Regenerate source MikkTSpace tangents in memory. Match every triangle by exact binary32 positions and canonical cyclic corner order without rounding buckets or omitted components. Compare each T, B=cross(N,T)*W, N and exact W. Source and GLB hashes checked before and after. No source or GLB saved or exported.',
    'convention': 'Source uses Blender UV V-up and a +Y-up tangent normal PNG. Export preserves its normal-map frame (T, cross(N,T)*W, N) through the orientation-preserving (x,z,-y) axis conversion while storing UV V as 1-v for the top-left image origin. The +Y-up bitangent therefore corresponds to negative dP/d(raw GLB V); raw +V derivative alone is not a valid defect test.',
    'pass': bool(passed)
}
(R / 'qa' / f'{tier}_source_glb_tangent_frames.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2), flush=True)
assert passed, 'Source/GLB TBN frame parity failed; inspect report'
