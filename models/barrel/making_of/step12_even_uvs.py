"""Barrel step 12: straight bands and the same detail everywhere.
Keeps the old layout as 'painted' (the painted images belong to it) and makes a new 'UVMap'.
Run it after step 10 and before step 11, which then bakes from 'painted' to 'UVMap'. Delete 'painted' afterwards.
blender -b barrel_step9.blend --python step12_even_uvs.py -- <folder with dump.json> <out.blend>"""
import bpy, math, sys, json
from mathutils import Vector
from collections import defaultdict
W, OUT = sys.argv[-2:]; D = json.load(open(W + '/dump.json')); part, kind, isl = D['part'], D['kind'], D['isl']
o = bpy.data.objects.get('barrel') or bpy.data.objects['barrel_orange']; me = o.data; vl = bpy.context.view_layer
old = me.uv_layers[0]; old.name = 'painted'; new = me.uv_layers.new(name='UVMap'); me.uv_layers.active = new; new.active_render = True
uv = me.uv_layers['UVMap'].data; src = me.uv_layers['painted'].data
for i in range(len(uv)): uv[i].uv = src[i].uv
co = lambda l: me.vertices[me.loops[l].vertex_index].co
def flat(p): L = p.loop_indices; return abs(sum(uv[L[i]].uv.cross(uv[L[(i+1) % len(L)]].uv) for i in range(len(L))))/2
G = defaultdict(list)
for p in me.polygons: G[isl[p.index]].append(p)
for g in G.values():
    n, k = part[g[0].index], kind[g[0].index]
    if n.startswith('band') and k != 'inner':
        # Around the barrel is left to right, across the band is up. Every row gets the same length, so the strip is straight.
        key = lambda c: (round(math.hypot(c.x, c.y), 3), round(c.z, 3)); link = defaultdict(set)
        def turn(c): a = math.degrees(math.atan2(c.y, c.x)); return a + 360 if k == 'left' and a < 0 else a
        for p in g:
            for i in p.vertices:
                for j in p.vertices:
                    a, b = me.vertices[i].co, me.vertices[j].co
                    if i != j and abs(turn(a) - turn(b)) < 1: link[key(a)].add(key(b))
        ends = [q for q in link if len(link[q]) == 1]; at = min(ends, key=lambda q: (q[1], q[0])); up = {at: 0}; c15 = math.cos(math.radians(15)); assert len(ends) == 2
        while True:
            nx = [q for q in link[at] if q not in up]
            if not nx: break
            up[nx[0]] = up[at] + math.hypot((nx[0][0] - at[0])*c15, nx[0][1] - at[1]); at = nx[0]
        face = max(g, key=lambda p: p.area); L = sum((me.vertices[a].co - me.vertices[b].co).length for a, b in face.edge_keys if abs(turn(me.vertices[a].co) - turn(me.vertices[b].co)) > 1)/2
        for p in g:
            for l in p.loop_indices: uv[l].uv = (turn(co(l))/30*L + (9 if k == 'left' else 0), up[key(co(l))])
    want = .12 if n == 'inside' and k != 'capFalse' else .3 if k == 'inner' else 1      # faces nobody sees stay small
    s = math.sqrt(sum(p.area for p in g)/sum(flat(p) for p in g))*.3*want
    for p in g:
        for l in p.loop_indices: uv[l].uv = uv[l].uv*s
for x in vl.objects: x.select_set(False)
o.hide_set(False); o.select_set(True); vl.objects.active = o
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.context.scene.tool_settings.use_uv_select_sync = True
bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=.0055, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('CHK saved')
