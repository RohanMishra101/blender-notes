"""Round tree A, wood looks: saves the outer sharp edges of every wood face. blender -b round_tree_a.blend --python wood_looks_edges.py -- OBJECT OUT.npz"""
import bpy, sys, numpy as np
o = bpy.data.objects[sys.argv[-2]]; me = o.data; fe = {}
for p in me.polygons:
    for k in p.edge_keys: fe.setdefault(k, []).append(p)
E, F = [], []
for k, ps in fe.items():
    if len(ps) != 2: continue
    a, b = ps
    if a.normal.angle(b.normal, 0) > .33 and (b.center-a.center).dot(a.normal) < 0:
        for p in ps: E.append([me.vertices[i].co[:] for i in k]); F.append(p.index)
np.savez(sys.argv[-1], E=E, F=F); print('EDGES', len(F))
