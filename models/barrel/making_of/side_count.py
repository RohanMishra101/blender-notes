"""Barrel step 1: the same plain barrel with 8, 12 and 24 sides, saved side by side, plus two renders."""
import bpy, math, sys, os
from mathutils import Vector
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, 'making_of')
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.unit_settings.system = 'METRIC'
s.view_settings.view_transform = 'Standard'

def mat(name, col, rough, metal=0):
    m = bpy.data.materials.new(name)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*col, 1)
    return m
wood = mat('wood', (.4851, .2159, .0685), .8)          # the crate's own colors
light = mat('wood_light', (.7231, .4452, .2016), .8)
metal = mat('metal', (.075, .08, .095), .55)

H, RINGS = .9, [(0, .275), (.2, .335), (.45, .36), (.7, .335), (.9, .275)]
def radius(z):
    for (a, ra), (b, rb) in zip(RINGS, RINGS[1:]):
        if a <= z <= b: return ra + (rb - ra) * (z - a) / (b - a)

def barrel(n, x, col):
    v, f, mi = [], [], []
    def ring(z, r):
        i = len(v)
        v.extend((r * math.cos(2*math.pi*(k+.5)/n), r * math.sin(2*math.pi*(k+.5)/n), z) for k in range(n))
        return i
    def bridge(a, b, m):
        for k in range(n):
            j = (k+1) % n
            f.append((a+k, a+j, b+j, b+k)); mi.append(m)
    rs = [ring(z, r) for z, r in RINGS]
    for a, b in zip(rs, rs[1:]): bridge(a, b, 0)
    f.append(tuple(reversed(range(rs[0], rs[0]+n)))); mi.append(0)
    lip, low = ring(H, .235), ring(H-.03, .235)          # rim, then a sunken lid
    bridge(rs[-1], lip, 0); bridge(lip, low, 0)
    f.append(tuple(range(low, low+n))); mi.append(1)
    for z0, z1 in ((.13, .2), (.7, .77)):                # two metal bands
        t = .014
        a, b, c, d = ring(z0, radius(z0)-.004), ring(z0, radius(z0)+t), ring(z1, radius(z1)+t), ring(z1, radius(z1)-.004)
        bridge(a, b, 2); bridge(b, c, 2); bridge(c, d, 2)
    me = bpy.data.meshes.new(f'barrel_{n}_sides'); me.from_pydata(v, [], f)
    for m in (wood, light, metal): me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.validate(); me.update()
    o = bpy.data.objects.new(me.name, me); o.location.x = x; col.objects.link(o)
    me.calc_loop_triangles(); print('TRIS', n, len(me.loop_triangles), 'SIZE', [round(q, 3) for q in o.dimensions])

col = bpy.data.collections.new('side_count_test'); s.collection.children.link(col)
for n, x in ((8, -1), (12, 0), (24, 1)): barrel(n, x, col)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root, 'barrel.blend'))

# Everything below is only for the pictures and is not saved in the file.
w = bpy.data.worlds.new('w'); s.world = w
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.75, .82, .9, 1); bg.inputs[1].default_value = .55
fm = bpy.data.meshes.new('floor'); fm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)], [], [(0,1,2,3)]); fm.materials.append(mat('floor', (.62,.6,.55), 1))
s.collection.objects.link(bpy.data.objects.new('floor', fm))
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3; sun.angle = .1
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(48), math.radians(8), math.radians(-38)); s.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); s.collection.objects.link(co); s.camera = co
s.render.engine = 'BLENDER_EEVEE'
def shot(name, dist, lens, size):
    d = Vector((0, -math.cos(math.radians(27)), math.sin(math.radians(27))))
    co.location = Vector((0, 0, .42)) + d*dist; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.lens = lens; s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = name; bpy.ops.render.render(write_still=True)
tmp = sys.argv[-1]
shot(os.path.join(tmp, 'close.png'), 6, 62, (1500, 640))
shot(os.path.join(tmp, 'game.png'), 12, 35, (1920, 1080))
