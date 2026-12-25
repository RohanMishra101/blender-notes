"""Barrel step 4: a sunken lid of four boards, and a dark shape inside that closes the gaps."""
import bpy, bmesh, math, sys
from mathutils import Vector
OUT = sys.argv[-1]
THICK, TOP, LID_THICK, GAP = .045, .85, .03, .006             # the lid sits 5 cm below the 0.90 m rim
mine = bpy.data.collections['my_barrel']; half = math.pi / 12
rings = {}
for v in bpy.data.meshes['body'].vertices: rings[round(v.co.z, 4)] = v.co.xy.length * math.cos(half)
rings = sorted(rings.items())
def side(z):                                                  # center to the middle of a flat side at this height
    for (z0, a), (z1, b) in zip(rings, rings[1:]):
        if z0 <= z <= z1: return a + (b - a)*(z - z0)/(z1 - z0)
def ring(r, z): return [Vector((r/math.cos(half)*math.cos(math.radians(-75 + 30*k)), r/math.cos(half)*math.sin(math.radians(-75 + 30*k)), z)) for k in range(12)]
def make(name, v, f, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    mine.objects.link(bpy.data.objects.new(name, me))

ang = math.radians(28); across = Vector((-math.sin(ang), math.cos(ang), 0))
def clip(p, at, sign):                                        # keep the part of the outline on one side of a straight cut
    out = []
    for a, b in zip(p, p[1:] + p[:1]):
        da, db = (a.dot(across) - at)*sign, (b.dot(across) - at)*sign
        if da >= 0: out.append(a)
        if da*db < 0: out.append(a.lerp(b, da/(da - db)))
    return out
outline = ring(side(TOP) - THICK + .004, 0)                   # 4 mm into the planks, so no light gets in at the edge
cuts, heights = (-1, -.125, .005, .12, 1), (0, -.005, .003, -.003)
for i in range(4):
    p = clip(clip(outline, cuts[i] + GAP/2, 1), cuts[i+1] - GAP/2, -1); n = len(p); z = TOP + heights[i]
    v = [Vector((q.x, q.y, z - LID_THICK)) for q in p] + [Vector((q.x, q.y, z)) for q in p]
    make(f'lid_{i+1}', v, [tuple(range(n)), tuple(range(n, 2*n))] + [(j, (j+1) % n, n + (j+1) % n, n + j) for j in range(n)], bpy.data.materials['wood'])

dark = bpy.data.materials.new('inside_dark'); dark.diffuse_color = (.03, .014, .006, 1)
s = next(n for n in dark.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); s.inputs['Base Color'].default_value = (.03, .014, .006, 1); s.inputs['Roughness'].default_value = 1
v = []
for z in (.02, .45, .812): v += ring(side(z) - .018, z)
f = [(i*12 + k, i*12 + (k+1) % 12, i*12 + 12 + (k+1) % 12, i*12 + 12 + k) for i in range(2) for k in range(12)] + [tuple(range(12)), tuple(range(24, 36))]
make('inside', v, f, dark)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
