"""The mossy barrel's 32 parts for the site: the parts of the wooden barrel in darker, older colors.
python models/barrel_mossy/making_of/export_parts.py   Run it after models/barrel/making_of/export_parts.py."""
import json, os, struct
here = os.path.dirname(os.path.abspath(__file__)); site = os.path.normpath(os.path.join(here, '../../../app/content/models'))
OLD = {'wood': (.28, .135, .055), 'metal': (.075, .085, .078), 'metal_light': (.15, .165, .15), 'inside_dark': (.03, .014, .006)}
data = open(os.path.join(site, 'barrel/stages/parts.glb'), 'rb').read()
size = struct.unpack('<I', data[12:16])[0]; doc = json.loads(data[20:20 + size]); rest = data[20 + size:]
for m in doc['materials']: m['pbrMetallicRoughness']['baseColorFactor'] = [*OLD[m['name']], 1]
text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
with open(os.path.join(site, 'barrel-mossy/stages/parts.glb'), 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(rest)) + struct.pack('<I4s', len(text), b'JSON') + text + rest)
