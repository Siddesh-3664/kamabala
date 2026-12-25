"""Extract glTF embedded PBR maps and pack ORM into Unity Standard channels."""
import hashlib, io, json, os, struct, sys
from PIL import Image

if len(sys.argv) != 3:
    raise SystemExit('usage: python extract_glb_pbr_maps.py source.glb output_dir')
source, output_dir = map(os.path.abspath, sys.argv[1:])
os.makedirs(output_dir, exist_ok=True)
data = open(source, 'rb').read()
if data[:4] != b'glTF': raise SystemExit('Input is not GLB')
json_len = struct.unpack_from('<I', data, 12)[0]
document = json.loads(data[20:20 + json_len])
bin_offset = 20 + json_len
bin_len = struct.unpack_from('<I', data, bin_offset)[0]
if data[bin_offset + 4:bin_offset + 8] != b'BIN\x00': raise SystemExit('Missing GLB BIN chunk')
binary = data[bin_offset + 8:bin_offset + 8 + bin_len]
images = {}
for record in document.get('images', []):
    view = document['bufferViews'][record['bufferView']]
    start = view.get('byteOffset', 0); end = start + view['byteLength']
    images[record['name']] = Image.open(io.BytesIO(binary[start:end])).convert('RGB')
required = {'diffuse', 'normal', 'orm'}
if not required.issubset(images): raise SystemExit('Required GLB image maps missing: ' + repr(sorted(images)))
outputs = {}
for name in ('diffuse', 'normal'):
    path = os.path.join(output_dir, f'indian_jockey_{name}.png')
    images[name].save(path, optimize=True); outputs[name] = path
orm = images['orm']
metal_smooth = Image.new('RGBA', orm.size)
src = orm.load(); dst = metal_smooth.load()
for y in range(orm.height):
    for x in range(orm.width):
        r, g, b = src[x, y]
        dst[x, y] = (b, 0, 0, 255 - g)
path = os.path.join(output_dir, 'indian_jockey_metallic_smoothness.png')
metal_smooth.save(path, optimize=True); outputs['metallic_smoothness'] = path
for name, path in outputs.items():
    digest = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    print(f'{name}={path}; size={os.path.getsize(path)}; sha256={digest}')
print('GLB_PBR_EXTRACTION=PASS; material channels=diffuse:sRGB,normal:Unity NormalMap,ORM blue->metallic red, inverse green->smoothness alpha')
