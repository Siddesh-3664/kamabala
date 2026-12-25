import json,hashlib,zipfile,sys,struct
from pathlib import Path
R=Path(__file__).resolve().parent.parent;key='ancient_east_water_buffalo';prefix='ancient_east/batch12b/';archive=R/'Expansion_Ancient_Batch12B_1.zip';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):
 p=Path(p);return {'path':prefix+p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def read(p):return json.loads((R/p).read_text())
accepted='--accepted' in sys.argv
status='accepted_for_delivery' if accepted else 'ready_for_independent_final_review'
reports={};tiers={};render_rows=[]
bake=read('qa/bake_receipt.json');assert bake['source_sha256']==sha(R/'authoring'/bake['source'])
for tier in ['GAME','HERO']:
 uv=read(f'qa/{tier}_float32_UV_stabilization.json');assert uv['pass'] and not uv['geometry_changes']
pair_report=read('qa/render_pair_comparison.json');assert pair_report['pass']
for row in pair_report['pairs']:
 for kind,field in [('source','source_image_sha256'),('glb','fresh_glb_image_sha256')]:
  assert row[field]==sha(R/'previews'/f"{row['tier']}_{kind}_{row['view']}.png")
for tier in ['GAME','HERO']:
 glb=R/f'{key}_{tier}.glb';src=R/f'{key}_{tier}.blend';meta=read(f'qa/{tier}_metadata.json');audit=read(f'{key}_{tier}.audit.json');assert audit['pass'] and audit['glb_sha256']==sha(glb);reports[tier]={'binary':audit}
 for suffix in ['saved_source_geometry','exact_source_glb_triangles','source_glb_attributes','source_glb_tangent_frames','binary_component_topology','source_self_intersections','glb_self_intersections','source_pbr_wiring','glb_pbr_wiring','semantic_geometry','actual_material_samples']:
  report=read(f'qa/{tier}_{suffix}.json');assert report['pass'],(tier,suffix);reports[tier][suffix]=report
  for field in ['source_sha256','glb_sha256','asset_sha256','sha256']:
   if field not in report:continue
   is_glb=field=='glb_sha256' or (field=='source_sha256' and suffix=='glb_self_intersections') or (field=='asset_sha256' and suffix=='glb_pbr_wiring')
   assert report[field]==sha(glb if is_glb else src),(tier,suffix,field)
  for map_name,map_sha in report.get('map_sha256',{}).items():assert map_sha==sha(R/'textures'/f'buffalo_{map_name}_2k.png')
 diagnostic=read(f'qa/{tier}_tangent_derivative_diagnostics.json')
 assert diagnostic['glb_sha256']==sha(glb)
 assert diagnostic['diagnostic_mismatch_corners']==reports[tier]['source_glb_tangent_frames']['normal_map_plus_Y_up_derivative_handedness_mismatch_corners']
 for diagnostic_row in diagnostic['rows']:
  for projection in diagnostic_row.get('existing_render_projections',[]):
   assert projection['image_sha256']==sha(R/projection['image'])
 assert reports[tier]['exact_source_glb_triangles']['source_sha256']==sha(src)
 assert reports[tier]['exact_source_glb_triangles']['glb_sha256']==sha(glb)
 for kind in ['source','glb']:
  for view in ['overall','head']:
   rp=R/'qa'/f'{tier}_{kind}_{view}_render.json';r=read(rp.relative_to(R));pic=R/'previews'/f'{tier}_{kind}_{view}.png';assert r['input_sha256']==sha(src if kind=='source' else glb) and r['render_sha256']==sha(pic);render_rows.append(r)
 tiers[tier]={'glb':info(glb),'editable_source':info(src),'triangles':meta['triangles'],'editable_mesh_parts':1,'materials':3,'exported_primitives':len(audit['primitives']),'dimensions_m':meta['dimensions_m'],'decoded_RGBA8_base_MiB':audit['estimated_uncompressed_RGBA8_bytes']/1048576,'decoded_RGBA8_full_mips_MiB':audit['estimated_RGBA8_mipchain_bytes']/1048576}
receipt={'stable_id':key,'name_en':'Slate Water Buffalo','name_zh':'古代东方水牛','asset_count':1,'two_optional_fidelity_tiers_not_two_assets':True,'status':status,'accepted':accepted,'uploaded':False,'authorship':'Substantially reshaped CC0 bovine mesh and UV scaffold by Lyndon Daniels; original buffalo proportion, form, eye/hoof topology changes and surface authoring','third_party_geometry_exception':'CC0 source geometry permits modified raw-source redistribution; no wholly-original-topology claim','tiers':tiers,'technical_gates_pass':True,'gates':{t:{k:v['pass'] for k,v in rr.items()} for t,rr in reports.items()},'render_evidence':render_rows,'source_fresh_glb_image_comparison':pair_report,'runtime_images':3,'runtime_resolution_px':[2048,2048],'rigged':False,'animated':False,'collision':False,'target_engine_validation':False,'normal_convention':'Cycles tangent bake +X +Y +Z; OpenGL +Y','ORM':'R neutral white, G linear roughness, B nonmetal 0; no baked AO claim','source_retention':'Original downloaded .blend retained in production workspace; sanitized literal mesh JSON and author/license evidence included in package'}
receipt['TBN_derivative_diagnostics']={t:{'per_face_vs_averaged_frame_disagreement_corners':reports[t]['source_glb_tangent_frames']['normal_map_plus_Y_up_derivative_handedness_mismatch_corners'],'source_glb_disagreement_set_differences':reports[t]['source_glb_tangent_frames']['source_glb_derivative_mismatch_set_differences'],'exact_source_glb_handedness_mismatches':reports[t]['source_glb_tangent_frames']['source_handedness_mismatch_corners'],'note':'Per-face Jacobians can disagree with an averaged MikkTSpace frame on sheared UV parameterizations; full TBN parity is separately gated. Incident-triangle, sampled-map and existing-render projection evidence is included.'} for t in ['GAME','HERO']}
for view in ['back','underside','hoof','shoulder']:
 r=read(f'qa/GAME_glb_{view}_render.json');assert r['input_sha256']==sha(R/f'{key}_GAME.glb') and r['render_sha256']==sha(R/'previews'/f'GAME_glb_{view}.png');receipt.setdefault('hidden_surface_render_evidence',[]).append(r)
(R/'ASSET_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
index={'stable_id':key,'name_en':'Slate Water Buffalo','name_zh':'古代东方水牛','style':'stylized_ancient_east_CC0_derivative','category':'static_domestic_animal','version':'1.0.0','package_prefix':prefix,'default_tier':'GAME','recommended_default_glb':tiers['GAME']['glb'],'tiers':tiers,'maps':{n:info(R/'textures'/f'buffalo_{n}_2k.png') for n in ['basecolor','normal','orm']},'previews':{t:{k:{v:info(R/'previews'/f'{t}_{k}_{v}.png') for v in ['overall','head']} for k in ['source','glb']} for t in ['GAME','HERO']},'comparison_sheets':{n:info(R/'previews'/f'final_{n}.png') for n in ['overall_source_glb_comparison','head_source_glb_comparison','hidden_surface_contact']},'qa':{'receipt':info(R/'ASSET_RECEIPT.json'),'current_technical_gates_pass':True},'license':{'provenance':info(R/'PROVENANCE.json'),'license_text':info(R/'LICENSE_PROVENANCE.txt'),'source_geometry':'CC0 1.0 Universal, Lyndon Daniels','external_downloads':'One source .blend plus author/license evidence','third_party_code':False,'paid_tools':False},'state':{'accepted':accepted,'uploaded':False,'status':status},'limits':['Static and unrigged','No animation or facial controls','No collision or physics','No target-engine validation','No automatic LOD chain','Shared atlas is not unique lightmap UV space','CC0 derivative; not wholly original starting topology']}
(R/'ASSET_INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
files=[R/p for p in ['README.md','DESIGN_BRIEF.md','LICENSE_PROVENANCE.txt','PROVENANCE.json','DEPENDENCIES.json','ASSET_RECEIPT.json','ASSET_INDEX.json']]
files += list(R.glob(f'{key}_GAME.*'))+list(R.glob(f'{key}_HERO.*'))
files += list((R/'textures').glob('*.png'))
files += [R/'source'/n for n in ['sanitized_mesh_data.json','CC0_1.0_legalcode.txt','author_release_evidence.html']]
files += [R/'authoring'/n for n in ['build_source.py','surface_revision.py','bake_export.py','stabilize_uv.py','repair_tangents.py','audit_exported_pbr.py','audit_glb.py','literal_geometry_loader.py','source_qa.py','triangle_parity.py','attribute_parity.py','tangent_frame_parity.py','tangent_derivative_diagnostics.py','audit_binary_components.py','audit_self_intersections.py','audit_pbr_wiring.py','semantic_qa.py','audit_material_regions.py','render_final.py','render_suite.py','preflight_sources.py','audit_suite.py','seal_package.py','compare_renders.py']]
files += list((R/'authoring').glob('*_PROCEDURAL.blend'))
files += list((R/'authoring').glob('*.sh'))
files += [R/'qa/render_pair_comparison.json',R/'qa/final_tbn_addendum.json',R/'qa/TBN_DIAGNOSTIC_REVIEW.md']
files += [p for p in (R/'qa').glob('*.json') if p.name.startswith(('GAME_','HERO_','bake_','source_inspection')) and 'preflight' not in p.name and 'study' not in p.name]
files += [p for p in (R/'previews').glob('*.png') if (p.name.startswith('final_') or (p.name.startswith(('GAME_source_','GAME_glb_','HERO_source_','HERO_glb_'))))]
files=sorted(set(p for p in files if p.is_file() and p.suffix not in ['.blend1']))
checks={p.relative_to(R).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in files};(R/'CHECKSUMS.json').write_text(json.dumps(checks,indent=2)+'\n');files.append(R/'CHECKSUMS.json')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files:z.write(p,prefix+p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files) and all(x.startswith(prefix) for x in z.namelist())
 for p in files:assert hashlib.sha256(z.read(prefix+p.relative_to(R).as_posix())).hexdigest()==sha(p)
r={'archive':archive.name,'prefix':prefix,'bytes':archive.stat().st_size,'sha256':sha(archive),'members':len(files),'crc_pass':True,'every_member_hash_verified':True,'accepted':accepted,'uploaded':False};(R/'package_verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

archive.with_suffix('.index.json').write_text(json.dumps({'package':r,'asset':index},indent=2)+'\n')
