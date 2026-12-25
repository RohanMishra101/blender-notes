"""Barrel step 6: uneven planks, a V-shaped split (plank_04_right) and a broken corner (plank_08)."""
import bpy, bmesh, math, sys
from mathutils import Vector
OUT = sys.argv[-1]
GAP, THICK = .007, .045
# In mm, for planks 1 to 12: how much higher the top is, and how far the plank is pushed out.
HIGHER = (0, 6, -6, 4, -4, 6, 0, 5, -7, 4, -3, 5)
OUTWARD = (2, -2, 3, 0, 3, -2, 2, -3, 2, -1, 3, -2)
# The broken tops: position across the plank (-1 to 1), and how far that point is above or below the plank's top.
BROKEN = {4: ((-1, 0), (-.25, 0), (.12, -.085), (.42, -.006), (1, -.006)),
          8: ((-1, -.004), (-.1, -.012), (.25, -.045), (1, -.052))}
half = math.pi / 12
rings = {}
for v in bpy.data.meshes['body'].vertices: rings[round(v.co.z, 4)] = v.co.xy.length * math.cos(half)
rings = sorted(rings.items())
planks = {int(o.name[6:8]): o for o in bpy.data.collections['my_barrel'].objects if o.name.startswith('plank_')}
(z0, a0), (z1, a1) = rings[-2:]
slope = (a1 - a0) / (z1 - z0)
for i in range(1, 13):
    a = math.radians(-90 + 30*(i - 1)); d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)); me = planks[i].data
    if i in BROKEN:                                           # only the top section gets extra points; the rest stays simple
        low = [r for r in rings[:-1]]; n = len(low); v = []
        def point(r, inset, u, z): return d*(r - inset) + t*u*((r - inset)*math.tan(half) - GAP/2) + Vector((0, 0, z))
        for u, inset in ((-1, 0), (1, 0), (1, THICK), (-1, THICK)): v += [point(r, inset, u, z) for z, r in low]
        m = len(BROKEN[i]); O, I = 4*n, 4*n + m
        for inset in (0, THICK):
            for u, dz in BROKEN[i]: z = z1 + HIGHER[i-1]/1000 + dz; v.append(point(a0 + slope*(z - z0), inset, u, z))
        f = [(c*n + k, (c+1) % 4*n + k, (c+1) % 4*n + k+1, c*n + k+1) for c in range(4) for k in range(n - 1)]
        f += [(0, 3*n, 2*n, n), (n-1, 2*n-1, *range(O + m - 1, O - 1, -1)), (3*n-1, 4*n-1, *range(I, I + m)),
              (2*n-1, 3*n-1, I + m - 1, O + m - 1), (4*n-1, n-1, O, I)]
        f += [(O + k, O + k+1, I + k+1, I + k) for k in range(m - 1)]
        me.clear_geometry(); me.from_pydata(v, [], f)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    else:
        for v in me.vertices:
            if v.co.z > z1 - .001: v.co.z += HIGHER[i-1]/1000
    for v in me.vertices: v.co += d*OUTWARD[i-1]/1000
    me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
