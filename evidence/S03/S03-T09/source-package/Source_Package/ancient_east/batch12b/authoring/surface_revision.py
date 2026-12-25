"""One targeted surface revision. Positions/topology/UVs are left unchanged."""
import bpy,math,json,hashlib
from mathutils import Vector
from pathlib import Path

def apply(o):
 m=o.data
 def sm(a,b,x):
  t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
 def g(x,c,w):return math.exp(-((x-c)/w)**2)
 def attr(name,typ='FLOAT'):
  old=m.attributes.get(name)
  if old:m.attributes.remove(old)
  return m.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT') if typ=='COLOR' else m.attributes.new(name,'FLOAT','POINT')
 for name in ['SurfaceMuzzle','SurfaceNeck','SurfaceJoint','SurfaceRoughness','EyeLens']:attr(name)
 attr('OriginalHideColor','COLOR');attr('EyeColor','COLOR')
 # Fetch after allocations because Blender attribute wrappers may be invalidated.
 masks={n:m.attributes[n] for n in ['SurfaceMuzzle','SurfaceNeck','SurfaceJoint','SurfaceRoughness','EyeLens']};col=m.color_attributes['OriginalHideColor'];ec=m.color_attributes['EyeColor']
 for i,v in enumerate(m.vertices):
  x,y,z=v.co;ax=abs(x)
  nose=sm(1.31,1.45,y)*(1-sm(1.20,1.37,z))
  neck=g(y,.76,.28)*g(z,1.40,.26)*sm(.12,.28,ax)
  joint=(g(z,.47,.12)+.6*g(z,.73,.12))*sm(.2,.3,ax)*min(1,g(y,.55,.25)+g(y,-1.05,.24))
  warm=sm(1.28,1.72,z)*g(y,-.12,.8)
  cool=g(y,.72,.38)*g(z,1.47,.29)
  under=(1-sm(.9,1.17,z))*(1-sm(1,1.25,y))
  brow=g(y,1.13,.23)*g(z,1.67,.17)
  base=Vector((.035,.046,.047)).lerp(Vector((.090,.073,.050)),warm*.62).lerp(Vector((.045,.070,.075)),cool*.55).lerp(Vector((.035,.026,.018)),under*.60).lerp(Vector((.072,.063,.044)),brow*.46).lerp(Vector((.013,.023,.024)),nose)
  tail=sm(1.29,1.39,-y)*(1-sm(.07,.12,ax))*(1-sm(.85,.97,z));base=base.lerp(Vector((.012,.016,.014)),tail)
  col.data[i].color=(*base,1)
  masks['SurfaceMuzzle'].data[i].value=nose;masks['SurfaceNeck'].data[i].value=neck;masks['SurfaceJoint'].data[i].value=min(1,joint)
  masks['SurfaceRoughness'].data[i].value=.66+.10*warm-.12*cool-.32*nose+.10*tail
  # An inset amber-brown iris and horizontal bovine pupil; wet dielectric shader is added below.
  h=((ax-.2052)*.66+(y-1.1802)*.75)/.027;vv=(z-1.4772)/.020;r=math.sqrt(h*h+vv*vv)
  iris=1-sm(.72,.99,r);pupil=1-sm(.86,1.15,math.sqrt((h/.70)**2+(vv/.28)**2))
  c=Vector((.017,.010,.005)).lerp(Vector((.095,.044,.014)),iris).lerp(Vector((.003,.005,.005)),pupil*iris)
  ec.data[i].color=(*c,1);masks['EyeLens'].data[i].value=max(0,1-r*r)*(1-sm(.75,1,r))
 skin,keratin,eye=list(m.materials)[:3]
 def newmat(ma):
  ma.use_nodes=True;n=ma.node_tree.nodes;l=ma.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');bs=n.new('ShaderNodeBsdfPrincipled');l.new(bs.outputs[0],out.inputs[0]);return n,l,bs
 def a(n,name):q=n.new('ShaderNodeAttribute');q.attribute_name=name;return q.outputs['Fac']
 def mathnode(n,l,op,x,y=None):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,k in enumerate([x,y]):
   if k is None:continue
   if isinstance(k,(int,float)):q.inputs[i].default_value=k
   else:l.new(k,q.inputs[i])
  return q.outputs[0]
 n,l,bs=newmat(skin);vc=n.new('ShaderNodeVertexColor');vc.layer_name='OriginalHideColor';l.new(vc.outputs['Color'],bs.inputs['Base Color']);l.new(a(n,'SurfaceRoughness'),bs.inputs['Roughness'])
 tc=n.new('ShaderNodeTexCoord');pos=tc.outputs['Object'];nm=a(n,'SurfaceMuzzle');nk=a(n,'SurfaceNeck');jt=a(n,'SurfaceJoint')
 # Five-millimetre lobulated nasal leather only. The rest of the animal is not covered in noise.
 vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=205;l.new(pos,vor.inputs['Vector'])
 cell=n.new('ShaderNodeMapRange');cell.clamp=True;cell.inputs['From Min'].default_value=.005;cell.inputs['From Max'].default_value=.16;l.new(vor.outputs['Distance'],cell.inputs[0]);height=mathnode(n,l,'MULTIPLY',cell.outputs[0],nm)
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.0013;l.new(height,bump.inputs['Height'])
 # Directionally stretched, irregular fine folds confined to neck/shoulder and small joint masks.
 mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(12,95,18);l.new(pos,mul.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.2;l.new(mul.outputs[0],noise.inputs['Vector'])
 env=mathnode(n,l,'ADD',nk,mathnode(n,l,'MULTIPLY',jt,.35));height2=mathnode(n,l,'MULTIPLY',noise.outputs['Fac'],env);b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.35;b2.inputs['Distance'].default_value=.0019;l.new(height2,b2.inputs['Height']);l.new(bump.outputs['Normal'],b2.inputs['Normal']);l.new(b2.outputs['Normal'],bs.inputs['Normal'])
 # Small local roughness variation follows the same real surface regions.
 rr=mathnode(n,l,'ADD',a(n,'SurfaceRoughness'),mathnode(n,l,'MULTIPLY',mathnode(n,l,'SUBTRACT',noise.outputs['Fac'],.5),mathnode(n,l,'MULTIPLY',env,.15)));l.new(rr,bs.inputs['Roughness'])
 n,l,bs=newmat(keratin);ht=a(n,'HornT');hk=a(n,'HornKind');ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]);e=ramp.color_ramp.elements[0];e.position=.31;e.color=(.145,.116,.068,1)
 for p,c in [(.68,(.105,.087,.052,1)),(1,(.040,.033,.019,1))]:e=ramp.color_ramp.elements.new(p);e.color=c
 ramp.color_ramp.interpolation='EASE';l.new(ht,ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.020,.026,.023,1);l.new(hk,mix.inputs[0]);root=n.new('ShaderNodeMapRange');root.interpolation_type='SMOOTHERSTEP';root.inputs['From Min'].default_value=.13;root.inputs['From Max'].default_value=.36;l.new(ht,root.inputs[0]);vc=n.new('ShaderNodeVertexColor');vc.layer_name='OriginalHideColor';rootmix=n.new('ShaderNodeMixRGB');l.new(root.outputs[0],rootmix.inputs[0]);l.new(vc.outputs['Color'],rootmix.inputs[1]);l.new(ramp.outputs['Color'],rootmix.inputs[2]);l.new(rootmix.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 rough=n.new('ShaderNodeMapRange');rough.inputs['From Min'].default_value=.12;rough.inputs['From Max'].default_value=.34;rough.inputs['To Min'].default_value=.64;rough.inputs['To Max'].default_value=.38;l.new(ht,rough.inputs[0]);rmix=n.new('ShaderNodeMixRGB');l.new(root.outputs[0],rmix.inputs[0]);l.new(a(n,'SurfaceRoughness'),rmix.inputs[1]);rmix.inputs[2].default_value=(.38,.38,.38,1);l.new(rmix.outputs[0],bs.inputs['Roughness'])
 tc=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(440,8,1);l.new(tc.outputs['UV'],mul.inputs[0]);no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=2;l.new(mul.outputs[0],no.inputs[0]);sine=mathnode(n,l,'SINE',mathnode(n,l,'MULTIPLY',ht,220));height=mathnode(n,l,'ADD',sine,mathnode(n,l,'MULTIPLY',no.outputs['Fac'],.55));bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.20;bu.inputs['Distance'].default_value=.0017;l.new(height,bu.inputs['Height']);l.new(bu.outputs['Normal'],bs.inputs['Normal'])
 n,l,bs=newmat(eye);vc=n.new('ShaderNodeVertexColor');vc.layer_name='EyeColor';l.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.11;bs.inputs['IOR'].default_value=1.38;bs.inputs['Specular IOR Level'].default_value=.55;bs.inputs['Coat Weight'].default_value=.70;bs.inputs['Coat Roughness'].default_value=.065;bs.inputs['Coat IOR'].default_value=1.38
 # Optical normal curvature on the existing inset ocular cap, not an added sphere.
 eb=n.new('ShaderNodeBump');eb.inputs['Strength'].default_value=1;eb.inputs['Distance'].default_value=.0025;l.new(a(n,'EyeLens'),eb.inputs['Height']);l.new(eb.outputs['Normal'],bs.inputs['Normal']);l.new(eb.outputs['Normal'],bs.inputs['Coat Normal'])
 return {'revision':'targeted_surface_v2','geometry_modified':False,'UV_modified':False,'changes':['Regional graphite/slate, warm shoulder and darker underside without global stochastic coloration','Muzzle-only 4.9 mm cellular grain and local wet roughness','Directional fine neck/shoulder relief with local joint attenuation','Warmer horn keratin blended from the exact shared skin color/roughness attributes at the root, with darker tips','Inset amber-brown iris/horizontal pupil; curved corneal normal and dielectric coat on the existing shallow ocular cap, no added eye geometry']}

if __name__=='__main__':
 import sys
 R=Path(__file__).resolve().parent.parent;tier=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'GAME'
 src=R/'authoring'/f'ancient_east_water_buffalo_{tier}_PROCEDURAL.blend';bpy.ops.wm.open_mainfile(filepath=str(src));o=next(o for o in bpy.context.scene.objects if o.type=='MESH');evidence=apply(o);out=R/'authoring'/f'{tier}_SURFACE_STUDY.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);evidence['input_sha256']=hashlib.sha256(src.read_bytes()).hexdigest();evidence['output_sha256']=hashlib.sha256(out.read_bytes()).hexdigest();(R/'qa'/f'{tier}_surface_study.json').write_text(json.dumps(evidence,indent=2))
