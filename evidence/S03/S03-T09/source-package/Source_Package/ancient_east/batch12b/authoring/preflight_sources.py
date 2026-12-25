import bpy,bmesh,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent.parent
for tier in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['GAME','HERO']):
 src=R/'authoring'/f'ancient_east_water_buffalo_{tier}_PROCEDURAL.blend';bpy.ops.wm.open_mainfile(filepath=str(src));o=next(o for o in bpy.context.scene.objects if o.type=='MESH');m=o.data;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY');bm.to_mesh(m);bm.free();m.update();uv=m.uv_layers.active
 baduv=[];badnormal=[];badarea=[]
 for f in m.polygons:
  a,b,c=[uv.data[i].uv for i in f.loop_indices];det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  if abs(det)<2e-14:baduv.append(f.index)
  a,b,c=[m.vertices[i].co for i in f.vertices];n=(b-a).cross(c-a);area=n.length*.5
  if area<1e-14:badarea.append(f.index)
  dots=[n.normalized().dot(m.corner_normals[i].vector) for i in f.loop_indices]
  if min(dots)<-.001:badnormal.append({'face':f.index,'center':list(f.center),'mindot':min(dots),'area':area})
 vs=[v.co for v in m.vertices];fs=[tuple(f.vertices) for f in m.polygons];sets=[set(f) for f in fs];tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);pairs=sorted(set((a,b) for a,b in tree.overlap(tree) if a<b and not sets[a]&sets[b]))
 r={'tier':tier,'triangles':len(fs),'UV_degenerate':baduv,'geometry_degenerate':badarea,'opposing_corner_normals':badnormal,'self_intersection_pairs':pairs,'self_intersection_examples':[{'faces':[a,b],'centers':[list(m.polygons[x].center) for x in [a,b]]} for a,b in pairs[:20]]};(R/'qa'/f'{tier}_preflight.json').write_text(json.dumps(r,indent=2));print('PREFLIGHT',tier,len(fs),'UVbad',len(baduv),'areabad',len(badarea),'badnormals',len(badnormal),'selfintersections',len(pairs),flush=True)

 assert not baduv and not badarea and not badnormal and not pairs, ('Preflight failed',tier)
