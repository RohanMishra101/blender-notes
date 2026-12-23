"""Pictures of the crate being built, for its book on the site.
blender -b models/crate/crate.blend --python models/crate/making_of/render_stages.py
Every picture uses the site's camera angle, so one can turn into the next. The .blend is not saved."""
import bpy, math, os, re
from mathutils import Vector

root = os.path.dirname(bpy.data.filepath)
out = os.path.normpath(os.path.join(root, '../../app/content/models/crate/stages'))
os.makedirs(out, exist_ok=True)
parts = {o.name: o for o in bpy.data.collections['my_crate'].all_objects}
crate = bpy.data.collections['crate_final'].all_objects[0]
for c in ('my_crate', 'crate_final'): bpy.data.collections[c].hide_render = False
view = bpy.data.scenes.new('stages'); bpy.context.window.scene = view
for o in [*parts.values(), crate]: view.collection.objects.link(o); o.hide_viewport = False

corners = [crate.matrix_world @ Vector(c) for c in crate.bound_box]
lo = Vector([min(c[i] for c in corners) for i in range(3)]); hi = Vector([max(c[i] for c in corners) for i in range(3)])
mid, R = (lo + hi) / 2 - Vector((0, 0, .035)), (hi - lo).length / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); view.collection.objects.link(cam); view.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = .01
def aim(turn=32, up=16, zoom=.86, at=None):
    a, e = math.radians(turn), math.radians(up)
    way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.data.angle = math.radians(30)
    cam.location = (at or mid) + way * R / math.sin(math.radians(15)) * .98 * zoom; cam.rotation_euler = way.to_track_quat('Z', 'Y').to_euler()
for at, power, col in (((-1.1, -1.5, 1.9), 3.2, (1, .95, .9)), ((2, 2, 1), 1.2, (.8, .88, 1))):
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = power; s.data.color = col; s.data.angle = .15
    s.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler(); view.collection.objects.link(s)
view.world = bpy.data.worlds.new('w')
if view.world.node_tree:
    for n in view.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs[0].default_value = (.45, .45, .45, 1)
r = view.render; r.engine = 'BLENDER_EEVEE'; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1000, 900, 100
view.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'WEBP'; r.image_settings.color_mode = 'RGBA'; r.image_settings.quality = 86

def shoot(name, *patterns, joined=False):
    for n, o in parts.items(): o.hide_render = joined or not any(re.fullmatch(p, n) for p in patterns)
    crate.hide_render = not joined
    r.filepath = f'{out}/{name}.webp'; bpy.ops.render.render(write_still=True)

aim()
front = ['front_rail', 'front_post_.*', 'top_rail']
shoot('frame-1', 'front_rail'); shoot('frame-2', 'front_rail', 'front_post_.*'); shoot('frame-3', *front)

# The dark core is small now. For these stages it stands in for the first plain box.
box = parts['crate_box']; small = box.scale.copy(); box.scale = small * 1.035
have = [*front]
for i, more in enumerate((['right_.*'], ['back_(top_rail|post_.*|bottom_rail)', 'left_.*'], ['crate_box'], ['(front|back)_brace'], ['lid_.*'], ['nail_.*', 'corner_splinter']), 1):
    have += more; shoot(f'build-{i}', *have)

close = parts['lid_front'].matrix_world.translation.copy(); close.x = .17; close.z = .47
aim(zoom=.42, at=close)
bevels = [m for o in parts.values() for m in o.modifiers if m.type == 'BEVEL']
for m in bevels: m.show_render = False
shoot('bevel-1', *have)
for m in bevels: m.show_render = True
shoot('bevel-2', *have)

aim()
box.scale = small
shoot('planks-1', *have, 'plank_front_1', 'plank_right_1'); shoot('planks-2', *have, 'plank_(front|right)_[12]'); shoot('planks-3', '.*')

# Pulled apart, then together.
home = {n: o.matrix_world.copy() for n, o in parts.items()}
def way(n, o):
    c = home[n].translation
    if n == 'crate_box': return Vector()
    if n.startswith('lid') or n.startswith('plank_top') or c.z > .53 and n.startswith('nail'): return Vector((0, 0, .26 if not n.startswith('plank') else .12))
    k = .1 if n.startswith('plank') else .2 if not n.startswith('nail') else .29
    side = next((s for s in ('front', 'back', 'left', 'right') if n.startswith((s, 'plank_' + s))), None)
    if n == 'top_rail': side = 'front'
    if n == 'corner_splinter': side = 'right'
    side = side or max((('front', -c.y), ('back', c.y), ('left', -c.x), ('right', c.x)), key=lambda t: t[1])[0]
    return {'front': Vector((0, -k, 0)), 'back': Vector((0, k, 0)), 'left': Vector((-k, 0, 0)), 'right': Vector((k, 0, 0))}[side]
aim(zoom=1.2, at=mid + Vector((0, 0, .035)))
for i, t in enumerate((1, .55, .2, 0), 1):
    for n, o in parts.items():
        m = home[n].copy(); m.translation += way(n, o) * t; o.matrix_world = m
    shoot(f'join-{i}', '.*')

aim()
shoot('painted', joined=True)

img = bpy.data.images.new('checker', 1024, 1024); N, q = 1024, 32
a, b = (.93, .91, .86, 1), (.23, .47, .64, 1)
row = [[v for x in range(N) for v in (a if (x // q + k) % 2 else b)] for k in (0, 1)]
img.pixels = [v for y in range(N) for v in row[y // q % 2]]
mat = bpy.data.materials.new('checker')
if not mat.node_tree: mat.use_nodes = True
nt = mat.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Closest'
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Roughness'].default_value = .9; nt.links.new(tex.outputs[0], bsdf.inputs['Base Color'])
crate.data.materials[0] = mat
shoot('checker', joined=True)
print('@@done')
