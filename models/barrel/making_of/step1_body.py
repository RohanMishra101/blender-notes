"""Barrel step 1: the plain 12-sided body, and the reference drawings placed around it."""
import bpy, math, os, sys
from mathutils import Euler
ROOT, OUT = sys.argv[-2:]
I = os.path.join(ROOT, 'references')
sc = bpy.context.scene; q = math.pi / 2
def coll(name, parent, color='NONE'):
    c = bpy.data.collections.new(name); parent.children.link(c); c.color_tag = color; return c
mine = coll('my_barrel', sc.collection, 'COLOR_04')
ref = coll('references', sc.collection, 'COLOR_05')
C = {n: coll(n, ref) for n in ('1_straight_views', '2_angled_views', '3_lid', '4_sheet')}

def add(name, c, loc, rot, size, straight):
    e = bpy.data.objects.new('ref_' + name, None); C[c].objects.link(e)
    e.empty_display_type = 'IMAGE'; e.data = bpy.data.images.load(os.path.join(I, f'barrel_{name}.jpg'))
    e.empty_display_size = size; e.empty_image_offset = (-.5, -.5); e.location = loc; e.rotation_euler = rot; e.hide_select = True
    if straight:
        e.empty_image_side = 'FRONT'; e.show_empty_image_perspective = False; e.show_empty_image_only_axis_aligned = True
    else: e.show_empty_image_orthographic = False
# The straight drawings show 1.2 m of space (top: 1 m), so at this size they are exactly real size.
for k, x, y, r in (('front', 0, 1, 0), ('back', 0, -1, 2*q), ('right', -1, 0, q), ('left', 1, 0, -q)):
    add(k, '1_straight_views', (x, y, .45), (q, 0, r), 1.2, True)
add('top', '1_straight_views', (0, 0, -.05), (0, 0, 0), 1.0, True)
for i, k in enumerate(('front_left', 'front_right', 'back_right', 'back_left')):
    add('angle_' + k, '2_angled_views', ((i - 1.5) * 1.1, 2, .5), (q, 0, 0), 1.05, False)
for i, k in enumerate(('front_right', 'back_left')): add('lid_' + k, '3_lid', (3.0, 2, 1.62 - i*.65), (q, 0, 0), 1.3, False)
add('sheet', '4_sheet', (-3.1, 2, 1.0), (q, 0, 0), 2.0, False)

# The body. The bends sit at the band heights, so the metal bands will cover them.
SIDES, RINGS = 12, (0, .165, .45, .735, .9)
flat = lambda z: (.36 - .085 * ((z - .45) / .45) ** 2) * .985      # center to the middle of a flat side
v, f = [], []
for z in RINGS:
    r = flat(z) / math.cos(math.pi / SIDES)
    v += [(r * math.cos(2*math.pi*(k + .5)/SIDES), r * math.sin(2*math.pi*(k + .5)/SIDES), z) for k in range(SIDES)]
for i in range(len(RINGS) - 1):
    for k in range(SIDES):
        j = (k + 1) % SIDES; f.append((i*SIDES + k, i*SIDES + j, (i+1)*SIDES + j, (i+1)*SIDES + k))
f += [tuple(reversed(range(SIDES))), tuple(range((len(RINGS)-1)*SIDES, len(RINGS)*SIDES))]
me = bpy.data.meshes.new('body'); me.from_pydata(v, [], f); me.materials.append(bpy.data.materials['wood']); me.update()
mine.objects.link(bpy.data.objects.new('body', me))

vl = bpy.context.view_layer
vl.layer_collection.children['side_count_test'].exclude = True      # kept, but switched off
vl.active_layer_collection = vl.layer_collection.children['my_barrel']
vl.objects.active = bpy.data.objects['body']; bpy.data.objects['body'].select_set(True)
for s in bpy.data.screens:
    for a in s.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces[0]; sp.shading.type = 'MATERIAL'; sp.overlay.show_stats = True; r = sp.region_3d
            r.view_perspective = 'PERSP'; r.view_location = (0, .6, .6); r.view_distance = 5
            r.view_rotation = Euler((math.radians(74), 0, math.radians(12))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
