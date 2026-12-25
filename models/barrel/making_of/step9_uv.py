"""Barrel step 9: cut the joined barrel at seams, lay it flat and pack it. Wood grain runs left to right."""
import bpy, bmesh, math, sys, json
import numpy as np
from mathutils import Vector
from collections import defaultdict
OUT = sys.argv[-1]
o = bpy.data.objects['barrel']; me = o.data; vl = bpy.context.view_layer
b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); b.edges.ensure_lookup_table()
mat = [m.name for m in me.materials]

# 1. Every connected piece is one part. Name it from its position.
part = [None]*len(b.faces); axis = {}; done = set(); lid = 0; LD = Vector((math.cos(math.radians(28)), math.sin(math.radians(28)), 0))
for f in b.faces:
    if f in done: continue
    st = [f]; done.add(f); g = []
    while st:
        x = st.pop(); g.append(x)
        for v in x.verts:
            for y in v.link_faces:
                if y not in done: done.add(y); st.append(y)
    vs = {v for x in g for v in x.verts}; lo = Vector([min(v.co[i] for v in vs) for i in range(3)]); hi = Vector([max(v.co[i] for v in vs) for i in range(3)]); c = (lo + hi)/2; m = mat[g[0].material_index]
    k = round((math.degrees(math.atan2(c.y, c.x)) + 90)/30) % 12
    if m == 'inside_dark': n = 'inside'
    elif m == 'metal_light': n = f'bolt_{k}_{round(c.z*100)}_{round(c.x*100)}'
    elif m == 'metal': n = ('band' if hi.x - lo.x > .5 else 'joint') + f'_{round(c.z*100)}'
    elif hi.z - lo.z < .1: lid += 1; n = f'lid_{lid}'
    else: n = f'plank_{k+1:02}'
    for x in g: part[x.index] = n

# 2. Which faces stay together; a seam goes between different kinds.
def kind(f):
    n = part[f.index]; z = min(v.co.z for v in f.verts); N = f.normal
    if n.startswith('plank'):
        a = math.radians(-90 + 30*(int(n[6:]) - 1)); d = Vector((math.cos(a), math.sin(a), 0))
        if z > .8: return 'chip' if n in ('plank_04', 'plank_08') else 'end'
        if N.z < -.8: return 'bottom'
        return 'back' if N.dot(d) < -.5 else 'front'
    if n.startswith('lid'): return 'under' if N.z < -.8 else 'top'
    if n.startswith('band'):                                  # two halves; the slivers inside the wood are cut off
        c = f.calc_center_median()
        return 'inner' if N.dot(Vector((c.x, c.y, 0)).normalized()) < -.5 else 'left' if c.x < -.01 else 'right'
    if n == 'inside': return 'cap' + str(N.z > 0) if abs(N.z) > .9 else 'wall'
    return 'all'
kinds = [kind(f) for f in b.faces]
for e in b.edges:
    lf = e.link_faces; e.seam = len(lf) == 2 and kinds[lf[0].index] != kinds[lf[1].index]
for e in b.edges:
    if part[e.link_faces[0].index] == 'inside' and abs(e.verts[0].co.z - e.verts[1].co.z) > .1 and all(abs(v.co.x - min(w.co.x for w in b.verts if abs(w.co.z - v.co.z) < 1e-4 and part[w.link_faces[0].index] == 'inside')) < 1e-3 and v.co.y > 0 for v in e.verts): e.seam = True
    if part[e.link_faces[0].index].startswith('joint') and len(e.link_faces) == 2:
        a, c = e.link_faces
        if max(a.normal.y, c.normal.y) < .8: e.seam = True     # side strips fold out from the front plate like petals
    if len(e.link_faces) == 2 and part[e.link_faces[0].index].startswith('band') and all(abs(f.normal.z) > .8 for f in e.link_faces): e.seam = True
    if len(e.link_faces) == 2 and part[e.link_faces[0].index].startswith('lid') and all(abs(f.normal.z) < .3 for f in e.link_faces): e.seam = True
    if part[e.link_faces[0].index].startswith('bolt') and len(e.link_faces) == 2 and abs((e.verts[1].co - e.verts[0].co).normalized().dot(Vector((e.link_faces[0].calc_center_median().x, e.link_faces[0].calc_center_median().y, 0)).normalized())) > .3: e.seam = True
isl = [-1]*len(b.faces); n = 0
for f in b.faces:
    if isl[f.index] >= 0: continue
    st = [f]; isl[f.index] = n
    while st:
        x = st.pop()
        for e in x.edges:
            if e.seam: continue
            for y in e.link_faces:
                if isl[y.index] < 0: isl[y.index] = n; st.append(y)
    n += 1
b.to_mesh(me); b.free(); print('CHK islands', n)

# 3. Unwrap.
for x in vl.objects: x.select_set(False)
o.select_set(True); vl.objects.active = o
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', margin=.001); bpy.ops.object.mode_set(mode='OBJECT')
uv = me.uv_layers[0].data; co = lambda l: me.vertices[me.loops[l].vertex_index].co
area = lambda p: sum(uv[p.loop_indices[i]].uv.cross(uv[p.loop_indices[(i+1) % len(p.loop_indices)]].uv) for i in range(len(p.loop_indices)))/2
G = defaultdict(list)
for p in me.polygons: G[isl[p.index]].append(p)
# The bands and lid boards only have flat faces, so they can be unfolded exactly, like a paper model.
import heapq
for g in G.values():
    name, k = part[g[0].index], kinds[g[0].index]
    if not (name.startswith('band') and k != 'inner' or name.startswith('lid') and k == 'top'): continue
    by = defaultdict(list)
    for p in g:
        for e in p.edge_keys: by[e].append(p)
    wall = lambda p: name.startswith('band') and abs(p.normal.z) < .5
    big = max(p.area for p in g); mid = sum((p.center*p.area for p in g), Vector())/sum(p.area for p in g)
    root = min((p for p in g if p.area > big*.9), key=lambda p: (p.center - mid).length)
    e1 = (me.vertices[root.vertices[1]].co - me.vertices[root.vertices[0]].co).normalized(); e2 = root.normal.cross(e1)
    flat = {root.index: {i: Vector((me.vertices[i].co.dot(e1), me.vertices[i].co.dot(e2))) for i in root.vertices}}; heap = []; c = 0
    def push(p):
        global c
        for e in p.edge_keys:
            for q in by[e]:
                if q.index not in flat: c += 1; heapq.heappush(heap, (not (wall(p) and wall(q)), -(me.vertices[e[0]].co - me.vertices[e[1]].co).length, c, p.index, q.index, e))
    push(root)
    while heap:
        *_, pi, qi, (i, j) = heapq.heappop(heap)
        if qi in flat: continue
        q = me.polygons[qi]; A, D3 = me.vertices[i].co, (me.vertices[j].co - me.vertices[i].co).normalized(); P0, P1 = flat[pi][i], flat[pi][j]; d = (P1 - P0).normalized(); up = Vector((-d.y, d.x)); in3 = q.normal.cross(D3)
        flat[qi] = {v: P0 + d*(me.vertices[v].co - A).dot(D3) + up*(me.vertices[v].co - A).dot(in3) for v in q.vertices}; flat[qi][i], flat[qi][j] = P0, P1; push(q)   # shared corners must be exactly equal
    for p in g:
        for l in p.loop_indices: uv[l].uv = flat[p.index][me.loops[l].vertex_index]
# 4. Turn each piece so the grain lies flat, and give everything the same sharpness (small bolts get double).
for g in G.values():
    name, k = part[g[0].index], kinds[g[0].index]
    ax = None
    if name.startswith('plank') and k in ('front', 'back'): ax = Vector((0, 0, 1))
    elif name.startswith('lid'): ax = LD
    elif name.startswith('joint'): ax = Vector((1, 0, 0))
    if ax is not None:
        J = Vector((0, 0))
        for p in g:
            t = ax - p.normal*ax.dot(p.normal)
            if t.length < .3: continue
            e1 = t.normalized(); e2 = p.normal.cross(e1); X = np.array([[(co(l) - p.center).dot(e1), (co(l) - p.center).dot(e2), 1] for l in p.loop_indices])
            J += Vector(np.linalg.lstsq(X, np.array([uv[l].uv for l in p.loop_indices]), rcond=None)[0][0])*p.area
        ang = math.atan2(J.y, J.x)
    else:
        Q = np.array([uv[l].uv for p in g for l in p.loop_indices]); vt = np.linalg.svd(Q - Q.mean(0))[2]; ang = math.atan2(vt[0][1], vt[0][0])
    s = math.sqrt(sum(p.area for p in g)/abs(sum(area(p) for p in g)))*.3*(2 if name.startswith('bolt') else .12 if name == 'inside' else .3 if k == 'inner' else 1)
    c_, s_ = math.cos(-ang)*s, math.sin(-ang)*s
    for p in g:
        for l in p.loop_indices: x, y = uv[l].uv; uv[l].uv = (c_*x - s_*y, s_*x + c_*y)
# 5. Pack without turning anything.
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
ts = bpy.context.scene.tool_settings; was = ts.use_uv_select_sync; ts.use_uv_select_sync = True
bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=.0055, shape_method='CONCAVE')
ts.use_uv_select_sync = was; bpy.ops.object.mode_set(mode='OBJECT')
uv = me.uv_layers[0].data
if '--dump' in sys.argv:
    json.dump({'isl': isl, 'part': part, 'kind': kinds, 'm': [p.material_index for p in me.polygons], 'c': [list(p.center) for p in me.polygons],
               'p': [[list(uv[l].uv) for l in p.loop_indices] for p in me.polygons], 'v': [[list(co(l)) for l in p.loop_indices] for p in me.polygons]}, open(sys.argv[sys.argv.index('--dump') + 1], 'w'))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
