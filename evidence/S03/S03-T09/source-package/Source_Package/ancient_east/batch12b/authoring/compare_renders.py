from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;rows=[]
for tier in ['GAME','HERO']:
 for view in ['overall','head']:
  a=R/'previews'/f'{tier}_source_{view}.png';b=R/'previews'/f'{tier}_glb_{view}.png';aa=np.asarray(Image.open(a).convert('RGB')).astype(float);bb=np.asarray(Image.open(b).convert('RGB')).astype(float);d=np.abs(aa-bb);h,w=aa.shape[:2];central=d[int(h*.12):int(h*.9),int(w*.12):int(w*.9)];rows.append({'tier':tier,'view':view,'source_image_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'fresh_glb_image_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'mean_absolute_RGB_byte_error':float(d.mean()),'central_78_percent_crop_mean_absolute_RGB_byte_error':float(central.mean()),'maximum_RGB_byte_error':float(d.max()),'fraction_pixels_any_channel_error_over_2_bytes':float((d.max(2)>2).mean()),'pass':float(d.mean())<1.5 and float(central.mean())<2})
r={'method':'Pixel comparison of saved source and independently imported GLB under identical camera/light/seed settings. Full image and central crop reported. This is secondary to exact oriented-triangle and per-corner attribute parity; no compositing or image normalization is used for the comparison.','pairs':rows,'pass':all(x['pass'] for x in rows)};(R/'qa/render_pair_comparison.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));assert r['pass']
for view in ['overall','head']:
 canvas=Image.new('RGB',(1800,1560),'#20272b');draw=ImageDraw.Draw(canvas)
 for row,tier in enumerate(['GAME','HERO']):
  for col,kind in enumerate(['source','glb']):
   im=Image.open(R/'previews'/f'{tier}_{kind}_{view}.png').convert('RGB');canvas.paste(im,(col*900,row*780+45));draw.text((col*900+22,row*780+14),f'{tier}  |  {"SAVED SOURCE" if kind=="source" else "FRESH GLB IMPORT"}  |  {view.upper()}',fill='white',font_size=21)
 canvas.save(R/'previews'/f'final_{view}_source_glb_comparison.png')
if '--pairs-only' in sys.argv:sys.exit(0)
# Lossless layout of the four current hidden-surface witnesses; no per-image retouching.
canvas=Image.new('RGB',(1600,1700),'#20272b');draw=ImageDraw.Draw(canvas)
for i,view in enumerate(['back','underside','hoof','shoulder']):
 row,col=divmod(i,2);im=Image.open(R/'previews'/f'GAME_glb_{view}.png').convert('RGB');x=col*800+(800-im.width)//2;y=row*850+45+(800-im.height)//2;canvas.paste(im,(x,y));draw.text((col*800+20,row*850+14),f'GAME | FRESH GLB | {view.upper()}',fill='white',font_size=21)
canvas.save(R/'previews/final_hidden_surface_contact.png')
