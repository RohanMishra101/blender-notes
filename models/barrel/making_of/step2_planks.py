"""Barrel step 2: cut the body into 12 solid planks. Each one follows the rings of `body`."""
import bpy, math, sys
from mathutils import Vector
OUT = sys.argv[-1]
GAP, THICK = .007, .045
body = bpy.data.objects['body']; mine = bpy.data.collections['my_barrel']
half = math.pi / 12
rings = {}                                                    # height -> center to the middle of a flat side, read from the body
for v in body.data.vertices: rings[round(v.co.z, 4)] = v.co.xy.length * math.cos(half)
rings = sorted(rings.items()); n = len(rings)
names = {0: 'front', 3: 'right', 6: 'back', 9: 'left'}
for k in range(12):
    a = math.radians(-90 + 30*k); d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0))
    v = []                                                    # four corner lines: outer left, outer right, inner right, inner left
    for side, inset in ((-1, 0), (1, 0), (1, THICK), (-1, THICK)):
        for z, r in rings: v.append(d*(r - inset) + t*side*((r - inset)*math.tan(half) - GAP/2) + Vector((0, 0, z)))
    f = [(c*n + i, (c+1)%4*n + i, (c+1)%4*n + i+1, c*n + i+1) for c in range(4) for i in range(n - 1)]
    f += [(0, 3*n, 2*n, n), (n-1, 2*n-1, 3*n-1, 4*n-1)]
    name = f'plank_{k+1:02}' + ('_' + names[k] if k in names else '')
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(bpy.data.materials['wood']); me.update()
    mine.objects.link(bpy.data.objects.new(name, me))
old = bpy.data.collections.new('earlier_steps'); bpy.context.scene.collection.children.link(old)
old.objects.link(body); mine.objects.unlink(body)
vl = bpy.context.view_layer; vl.layer_collection.children['earlier_steps'].exclude = True
vl.active_layer_collection = vl.layer_collection.children['my_barrel']
vl.objects.active = bpy.data.objects['plank_01_front']
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
