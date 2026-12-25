import bpy,sys,json,hashlib
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path(__file__).resolve().parent.parent;args=sys.argv[sys.argv.index('--')+1:];key,tier=args[:2];kind=args[2] if len(args)>2 else 'source';out=R;src=out/f'{key}_{tier}.blend' if kind=='source' else out/f'{key}_{tier}.glb';
bpy.ops.wm.open_mainfile(filepath=str(out/f'{key}_{tier}.blend'));literal=None
if kind=='glb':
 sys.path.insert(0,str(R/'authoring'));from literal_geometry_loader import reconstruct_named_literal_glb;literal=reconstruct_named_literal_glb(src)
rows=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 vs=[o.matrix_world@v.co for v in o.data.vertices];fs=[tuple(f.vertices) for f in o.data.polygons];sets=[set(f) for f in fs];tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);pairs=sorted(set((a,b) for a,b in tree.overlap(tree) if a<b and not sets[a]&sets[b]));rows.append({'object':o.name,'triangles':len(fs),'nonadjacent_self_intersection_pair_count':len(pairs),'example_pairs':[{'triangle_indices':[a,b],'vertices_m':[[list(vs[i]) for i in fs[t]] for t in [a,b]]} for a,b in pairs[:8]],'pass':not pairs})
report={'id':key,'tier':tier,'geometry_stage':kind,'literal_binary_geometry':literal,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'method':'Each named component of the specified geometry stage is tested against itself by actual triangle BVH intersection. Duplicate pair order, a face against itself and pairs sharing any mesh vertex are excluded. This detects nonadjacent folding/self-crossing; intended intersections between separately assembled components are assessed by the support and coplanarity diagnostics instead. Adjacent face orientation and float32 degeneracy are separately audited.','components':rows,'nonadjacent_self_intersection_pair_count':sum(r['nonadjacent_self_intersection_pair_count'] for r in rows),'pass':all(r['pass'] for r in rows)};(out/'qa'/f'{tier}_{kind}_self_intersections.json').write_text(json.dumps(report,indent=2));print('SELF_INTERSECTIONS',report['pass'],json.dumps([{'object':r['object'],'pairs':r['nonadjacent_self_intersection_pair_count']} for r in rows if not r['pass']]))
