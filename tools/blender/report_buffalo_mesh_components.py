"""Report connected surface islands and bounds on the preserved buffalo mesh."""
import bpy
import json
import sys
from pathlib import Path

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
mesh = bpy.data.objects.get('Domestic water buffalo | textured candidate')
if not mesh or mesh.type != 'MESH':
    raise RuntimeError('buffalo candidate mesh missing')
vertices = mesh.data.vertices
neighbors = [[] for _ in vertices]
for edge in mesh.data.edges:
    a, b = edge.vertices
    neighbors[a].append(b)
    neighbors[b].append(a)
unseen = set(range(len(vertices)))
components = []
while unseen:
    stack = [unseen.pop()]
    component = []
    while stack:
        index = stack.pop()
        component.append(index)
        for neighbor in neighbors[index]:
            if neighbor in unseen:
                unseen.remove(neighbor)
                stack.append(neighbor)
    coords = [mesh.matrix_world @ vertices[i].co for i in component]
    components.append({
        'vertices': len(component),
        'min_xyz': [round(min(p[axis] for p in coords), 4) for axis in range(3)],
        'max_xyz': [round(max(p[axis] for p in coords), 4) for axis in range(3)],
    })
components.sort(key=lambda c: c['vertices'], reverse=True)
report = {'mesh': mesh.name, 'component_count': len(components), 'components': components}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2), encoding='utf-8')
print('BUFFALO_COMPONENT_REPORT=' + json.dumps(report))
