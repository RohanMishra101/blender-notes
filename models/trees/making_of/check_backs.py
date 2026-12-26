"""Wood, snow and the ground together: can anybody see the open back of a snow face? Then list wood pieces with odd UV detail.
blender -b TREE.blend --python check_backs.py -- SKILL_SCRIPTS NAME"""
import bpy, sys, numpy as np
sys.path.append(sys.argv[-2]); import uv_tools as U; N = sys.argv[-1]; D = bpy.data
for x in ('', '_light'):
    V, F, own = [], [], []
    for k in ('_wood', '_snow', '_leaves'):
        if N+x+k not in D.objects: continue
        m = D.objects[N+x+k].data; o = len(V); a = m.attributes.get('leaf'); P = [p for p in m.polygons if not a or a.data[p.vertices[0]].color[3] < .5]; V += [v.co[:] for v in m.vertices]; F += [[o+i for i in p.vertices] for p in P]; own += [(k, p.index) for p in P]
    n = len(F); o = len(V); g = 4; V += [(-g, -g, -.003), (g, -g, -.003), (g, g, -.003), (-g, g, -.003)]; F.append([o, o+1, o+2, o+3]); me = D.meshes.new('t'); me.from_pydata(V, [], F); f, b = U.visibility(me); bad = [(own[i], round(b[i], 3), np.round(me.polygons[i].center, 2).tolist(), round(me.polygons[i].area*1e4)) for i in range(n) if b[i] > .004]
    print('BACKS', N+x, len(bad), 'of', n); [print('  ', q) for q in sorted(bad, key=lambda q: -q[1])[:14]]
m = D.objects[N+'_wood'].data
for g in U.pieces(m):
    a, u = sum(m.polygons[i].area for i in g), abs(U.flat_area(m, g)); r = (u/a)**.5 if a > 1e-9 else 0; D.scenes[0].setdefault('r', []) if 0 else None
    if a < 1e-9 or u < 1e-12: print('ODD', g, a, u, np.round(m.polygons[g[0]].center, 3))
R = [(abs(U.flat_area(m, g))/max(1e-12, sum(m.polygons[i].area for i in g)))**.5 for g in U.pieces(m)]; q = np.median(R); print('detail', q, [(round(r/q, 2), g, [len(m.polygons[i].vertices) for i in g], np.round(m.polygons[g[0]].center, 2).tolist()) for r, g in zip(R, U.pieces(m)) if abs(r/q-1) > .1])
