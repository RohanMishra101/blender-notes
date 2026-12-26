"""Saves the finished tree for the reference drawing. blender -b round_tree_a.blend --python sheet_dump.py -- sheet_shape.npz"""
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
D = bpy.data; V, F, part, names, card, N, UV = [], [], [], [], [], [], []
def add(vs, fs, p, nr=None, uv=None, c=0):
    o = len(V); V.extend(vs); F.extend([[o+i for i in f]+[-1]*(8-len(f)) for f in fs]); part.extend(p); card.extend([c]*len(fs)); N.extend(nr or [(0, 0, 0)]*len(fs)); UV.extend(uv or [[(0, 0)]*4]*len(fs))
def split(o):   # no face with more than 8 corners
    me = o.data; mw = o.matrix_world; out = []
    for p in me.polygons: v = list(p.vertices); out += [v] if len(v) <= 8 else [[v[0], v[i], v[i+1]] for i in range(1, len(v)-1)]
    return [tuple(mw @ v.co) for v in me.vertices], out
def leaves(o, trees):
    me = o.data; ln = [v.vector[:] for v in me.attributes['light_normal'].data]; lf = [v.color[3] for v in me.attributes['leaf'].data]; uv = [u.uv[:] for u in me.uv_layers[0].data]
    for kind in (0, 1):
        ps = [p for p in me.polygons if (lf[p.vertices[0]] > .5) == bool(kind)]; used = sorted({i for p in ps for i in p.vertices}); ix = {v: i for i, v in enumerate(used)}
        if ps: add([me.vertices[i].co[:] for i in used], [[ix[i] for i in p.vertices] for p in ps], [min(trees, key=lambda k: trees[k].find_nearest(p.center)[3]) for p in ps], [tuple(np.mean([ln[i] for i in p.vertices], 0)) for p in ps], [([uv[i] for i in p.loop_indices]+[(0, 0)])[:4] for p in ps], kind+1)
balls = {}; ob = sorted((o for o in D.collections['round_tree_a_parts'].all_objects if o.type == 'MESH'), key=lambda o: o.name); size = {}
for o in ob:
    k = len(names); names.append(o.name); vs, fs = split(o)
    a = np.array(vs); size[o.name] = np.r_[a.min(0), a.max(0)]
    if o.name.startswith(('ball', 'leaf_mass', 'twig_leaves', 'big', 'left_ball', 'right_ball', 'front_ball', 'back_ball')) : balls[k] = BVHTree.FromPolygons(vs, fs)
    else: add(vs, fs, [k]*len(fs))
print('NAMES', names, 'balls', [names[k] for k in balls]); leaves(D.objects['round_tree_a_leaves'], balls); near = len(F)
k = len(names); names.append('far wood'); vs, fs = split(D.objects['round_tree_a_light_wood']); add(vs, fs, [k]*len(fs)); m = len(names); far = {}
n0 = len(names); names += ['far '+names[b] for b in balls]; leaves(D.objects['round_tree_a_light_leaves'], {n0+i: t for i, t in enumerate(balls.values())})
np.savez_compressed(sys.argv[-1], V=np.array(V, np.float32), F=np.array(F, np.int32), part=np.array(part, np.int16), names=names, card=np.array(card, np.int8), N=np.array(N, np.float32), UV=np.array(UV, np.float32), near=near, size_names=list(size), size=np.array(list(size.values()))); print('FACES', near, len(F))
