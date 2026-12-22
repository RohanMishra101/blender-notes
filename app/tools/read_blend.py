# Reads a .blend and writes what the site needs. The .blend itself is never saved.
# blender -b file.blend --python read_blend.py -- <out folder> <name> <turn> [references folders]
import bpy, bmesh, json, math, os, re, sys
import numpy as np
from mathutils import Matrix, Vector

out, slug, turn, *more = sys.argv[sys.argv.index('--') + 1:]
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
unit = scene.unit_settings.scale_length or 1
warn = []

def wanted(o):
    return o.type in {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'} and not o.hide_render and o.visible_get() and not re.search(r'-(conv)?col(only)?\b', o.name)

source = [o for o in scene.objects if wanted(o)]

def describe(m):
    t = m.type
    if t == 'BEVEL':
        how = {'ANGLE': 'by angle', 'WEIGHT': 'by bevel weight', 'VGROUP': 'by vertex group', 'NONE': 'all edges'}.get(m.limit_method, '')
        return f'{m.width * unit * 100:.3g} cm wide, {m.segments} segment{"s" * (m.segments != 1)}, {how}'
    if t == 'MIRROR': return 'on ' + ' and '.join(a for a, on in zip('XYZ', m.use_axis) if on)
    if t == 'ARRAY': return f'{m.count} copies' if hasattr(m, 'count') else ''
    if t == 'SUBSURF': return f'level {m.levels}'
    if t == 'SOLIDIFY': return f'{abs(m.thickness) * unit * 100:.3g} cm thick'
    if t == 'BOOLEAN': return m.operation.lower() + (f' with {m.object.name}' if m.object else '')
    if t == 'DECIMATE': return f'ratio {m.ratio:.2f}'
    if t == 'SCREW': return f'{math.degrees(m.angle):.0f} degrees, {m.steps} steps'
    return ''

# Final shape: modifiers applied on copies, in world space.
new, objects = [], []
count = dict(verts=0, edges=0, faces=0, tris=0, quads=0, triangles=0, ngons=0)
check = dict(open=0, shared=0, loose=0)
smooth = 0
wv, we, unapplied = [], [], []
for o in source:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if not me or not me.polygons: continue
    me.transform(Matrix.Scale(unit, 4) @ o.matrix_world)
    if o.matrix_world.determinant() < 0: me.flip_normals()
    if not any(me.materials):
        grey = bpy.data.materials.get('No material') or bpy.data.materials.new('No material')
        me.materials.clear(); me.materials.append(grey)
    c = bpy.data.objects.new(o.name + ' ', me); new.append(c)
    me.calc_loop_triangles()
    sides = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', sides)
    flat = np.empty(len(me.polygons), bool); me.polygons.foreach_get('use_smooth', flat); smooth += int(flat.sum())
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', ed)
    we.append(ed.astype('u4') + sum(len(x) for x in wv)); wv.append(co)
    count['verts'] += len(co); count['edges'] += len(me.edges); count['faces'] += len(sides); count['tris'] += len(me.loop_triangles)
    count['triangles'] += int((sides == 3).sum()); count['quads'] += int((sides == 4).sum()); count['ngons'] += int((sides > 4).sum())
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        n = len(e.link_faces); check['open'] += n == 1; check['shared'] += n > 2; check['loose'] += n == 0
    bm.free()
    if any(abs(s - 1) > 1e-4 for s in o.scale): unapplied.append(o.name)
    size = co.max(0) - co.min(0)
    objects.append(dict(name=o.name, size=[round(float(x), 4) for x in size], faces=len(sides),
        modifiers=[dict(type=m.type, name=bpy.types.Modifier.bl_rna.properties['type'].enum_items[m.type].name, text=describe(m)) for m in o.modifiers if m.show_viewport]))
if not new: sys.exit('No visible mesh in this file.')
if unapplied: warn.append(f'scale is not applied (Ctrl+A in Object Mode): {", ".join(unapplied[:4])}' + (f' and {len(unapplied) - 4} more' if len(unapplied) > 4 else ''))
co = np.concatenate(wv); lo, hi = co.min(0), co.max(0)

# Materials and the images behind them.
def images(sock, seen):
    for l in sock.links:
        n = l.from_node
        if n in seen: continue
        seen.add(n)
        if n.type == 'TEX_IMAGE' and n.image: yield n.image
        elif n.type == 'GROUP': warn.append(f'node group "{n.name}" may not show on the site')
        elif n.type.startswith('TEX_') and n.type != 'TEX_COORD': warn.append(f'"{n.name}" is made by nodes. Bake it to an image to show it on the site')
        for i in n.inputs: yield from images(i, seen)

mats, tex = [], {}
trees = {m.node_tree for o in new for m in o.data.materials if m and m.node_tree}
for tree in [*trees, *{n.node_tree for t in trees for n in t.nodes if n.type == 'GROUP' and n.node_tree}]:
    for n in [n for n in tree.nodes if n.type == 'TEX_IMAGE' and n.image and not n.image.size[0]]:
        warn.append(f'texture "{n.image.name}" is missing, so the plain color is used'); tree.nodes.remove(n)
for m in dict.fromkeys(m for o in new for m in o.data.materials if m):
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if not p: warn.append(f'material "{m.name}" has no Principled BSDF'); mats.append(dict(name=m.name)); continue
    srgb = lambda x: 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055
    color = p.inputs['Base Color']
    mats.append(dict(name=m.name, color=None if color.links else '#%02x%02x%02x' % tuple(round(255 * min(1, max(0, srgb(x)))) for x in color.default_value[:3]),
        roughness=None if p.inputs['Roughness'].links else round(p.inputs['Roughness'].default_value, 2), metallic=None if p.inputs['Metallic'].links else round(p.inputs['Metallic'].default_value, 2)))
    for s in p.inputs:
        for img in images(s, set()): tex.setdefault(img, []); tex[img].append(s.name) if s.name not in tex[img] else None

def shrink(img, to, side):
    w, h = img.size
    if not w or not h: return False
    k = min(1, side / max(w, h))
    if k < 1: img.scale(max(1, round(w * k)), max(1, round(h * k)))
    img.filepath_raw = to; img.file_format = 'WEBP'; img.save(quality=86); return True

textures = []
for img, use in tex.items():
    size = list(img.size)
    if size[0] > 1024 or size[1] > 1024: k = 1024 / max(size); img.scale(round(size[0] * k), round(size[1] * k))
    name = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(img.name)[0].lower()).strip('-') or 'texture'
    os.makedirs(f'{out}/textures', exist_ok=True)
    c = img.copy()
    if shrink(c, f'{out}/textures/{name}.webp', 1024): textures.append(dict(name=img.name, use=use, size=size, file=f'textures/{name}.webp'))

# UV layout as a small drawing.
uv = None
polys = [(o, p) for o in new if o.data.uv_layers for p in o.data.polygons]
if polys:
    uv = dict(objects=sum(bool(o.data.uv_layers) for o in new), of=len(new))
    if textures and len(polys) <= 8000:
        d = ''.join('M' + 'L'.join('%.1f %.1f' % (u[0] * 512, 512 - u[1] * 512) for u in (o.data.uv_layers.active.data[i].uv for i in p.loop_indices)) + 'z' for o, p in polys)
        open(f'{out}/uv.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><path fill="#e87d1e" fill-opacity=".18" stroke="#e87d1e" stroke-width=".8" d="{d}"/></svg>'); uv['file'] = 'uv.svg'

# Edges exactly as modelled. A .glb only keeps triangles.
wire = None
if count['edges'] <= 250000:
    y = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1).astype('<f4'); wire = dict(verts=len(y), edges=count['edges'])
    with open(f'{out}/wire.bin', 'wb') as f: f.write(y.tobytes()); f.write(np.concatenate(we).astype('<u4').tobytes())
else: warn.append('too many edges to show the real topology, so the site shows triangles')

view = bpy.data.scenes.new('site'); bpy.context.window.scene = view
for o in new: view.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=f'{out}/{slug}.glb', export_format='GLB', use_active_scene=True, export_animations=False, export_image_format='WEBP', export_yup=True)

# Cover picture from the same angle as the site's 3D view.
c = Vector([float(x) for x in (lo + hi) / 2]); R = float(np.linalg.norm(hi - lo)) / 2
a, e = math.radians(float(turn)), math.radians(16)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); view.collection.objects.link(cam); view.camera = cam
d = R / math.sin(math.radians(15)) * 1.1; way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
cam.location = c + way * d; cam.rotation_euler = way.to_track_quat('Z', 'Y').to_euler(); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(30); cam.data.clip_start = d / 100; cam.data.clip_end = d * 10
for at, power, col in (((-1.1, -1.5, 1.9), 3.2, (1, .95, .9)), ((2, 2, 1), 1.2, (.8, .88, 1))):
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = power; s.data.color = col; s.data.angle = .15; s.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler(); view.collection.objects.link(s)
view.world = bpy.data.worlds.new('w'); view.world.color = (.45, .45, .45)
if view.world.node_tree:
    bg = next((n for n in view.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg: bg.inputs[0].default_value = (.45, .45, .45, 1)
r = view.render; r.engine = 'BLENDER_EEVEE'; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1200, 900, 100
view.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'WEBP'; r.image_settings.color_mode = 'RGBA'; r.image_settings.quality = 88; r.filepath = f'{out}/cover.webp'; bpy.ops.render.render(write_still=True)

for refs in filter(os.path.isdir, more):
    os.makedirs(f'{out}/references', exist_ok=True)
    for f in sorted(os.listdir(refs)):
        if re.search(r'\.(png|jpe?g|webp|bmp|tiff?)$', f, re.I):
            shrink(bpy.data.images.load(os.path.join(refs, f)), f'{out}/references/' + re.sub(r'[^a-z0-9]+', '-', os.path.splitext(f)[0].lower()).strip('-') + '.webp', 1600)

json.dump(dict(blender=bpy.app.version_string, size=[round(float(x), 4) for x in hi - lo], mesh=count, checks=check, smooth=round(smooth / count['faces'], 3), objects=objects, materials=mats, textures=textures, uv=uv, wire=wire, warnings=list(dict.fromkeys(warn))),
    open(f'{out}/details.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('@@done')
