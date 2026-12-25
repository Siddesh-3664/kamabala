from pathlib import Path
import hashlib
d=Path('game/Assets/Art/Buffalo/Analytic')
meta=(d/'RaceHide.png.meta').read_text()
guid=meta.split('guid: ')[1][:32]
assert 'sRGBTexture: 0' in meta and 'enableMipMap: 1' in meta
assert guid in (d/'BuffaloAnalytic.mat').read_text().split('_Grain:')[1].splitlines()[1]
assert 'Buffalo/Analytic/RaceHide.png' in Path('game/Assets/Editor/BuffaloAnalyticPipeline.cs').read_text(encoding='utf8')
assert (d/'RaceHide.png').read_bytes()[16:24]==bytes.fromhex('0000020000000200')
assert Path('game/Assets/Resources/RacingSkin.fbx').read_bytes()==Path('evidence/S07/hide15/RacingSkin.fbx').read_bytes()
print('PASS material, pipeline, 512px linear mipmapped mask and installed FBX')
for p in [d/'RaceHide.png',Path('game/Assets/Resources/RacingSkin.fbx')]:
 print(p,hashlib.sha256(p.read_bytes()).hexdigest())
