"""Checks one finished tree: picture cards, wind, images, loose data. Saves a copy with only the solid leaf parts, for check_model.py (that one is too slow on stacked cards).
blender -b TREE.blend --python check_tree.py -- NAME SOLID.blend"""
import bpy, bmesh, sys, os, numpy as np
D = bpy.data; NAME, OUT = sys.argv[-2:]; bad = []; near = D.collections[NAME]; far = D.collections.get(NAME+'_light'); objs = [o for c in (near, far) if c for o in c.objects if o.type == 'MESH']
vl = bpy.context.view_layer.layer_collection.children; [setattr(vl[c.name], 'hide_viewport', False) for c in (near, far) if c]
for o in objs:
    me = o.data; V = np.array([v.co[:] for v in me.vertices]); assert np.isfinite(V).all(); a = me.attributes.get('leaf'); print(o.name, 'triangles', sum(len(p.vertices)-2 for p in me.polygons), 'material', [m.name for m in me.materials]); U = me.uv_layers[0].data
    if len(me.materials) != 1 or not me.materials[0]: bad.append(o.name+' material')
    if any(abs(x-1) > 1e-5 for x in o.scale) or max(map(abs, o.location)) > 1e-5 or max(map(abs, o.rotation_euler)) > 1e-5: bad.append(o.name+' transform')
    if V[:, 2].min() < -.03: bad.append(f'{o.name} below the ground {V[:, 2].min():.3f}')
    if a:
        C = [p for p in me.polygons if a.data[p.vertices[0]].color[3] > .5]; w = 0; long = 1
        for p in C:
            q = np.array([U[l].uv[:] for l in p.loop_indices]); v = V[list(p.vertices)]; e = np.linalg.norm(np.roll(v, -1, 0)-v, axis=1); long = max(long, e.max()/e.min()); w += len(q) != 4 or 'palm' not in NAME and sorted(map(tuple, q.round(4).tolist())) != [(0., 0.), (0., 1.), (1., 0.), (1., 1.)]
        print('  cards', len(C), 'wrong', w, 'longest / shortest side %.3f' % long); bad += [o.name+' cards'] if w else []
# wind: the foot stands still, the loop closes, things on the ground do not move
S = bpy.context.scene; S.frame_start, S.frame_end = 1, 240
def pts(f): S.frame_set(f); g = bpy.context.evaluated_depsgraph_get(); return {o.name: np.array([v.co[:] for v in o.evaluated_get(g).data.vertices]) for o in objs}
F = {f: pts(f) for f in (1, 13, 37, 61, 121, 241)}
for o in objs:
    b = np.array([v.co[:] for v in o.data.vertices]); mv = max(np.linalg.norm(F[f][o.name]-b, axis=1).max() for f in F); gap = np.linalg.norm(F[1][o.name]-F[241][o.name], axis=1).max(); low = b[:, 2] < .1; foot = max([np.linalg.norm(F[f][o.name]-b, axis=1)[low].max() for f in F]) if low.any() else 0; print('WIND', o.name, 'moves %.3f m, loop gap %.5f, foot %.4f' % (mv, gap, foot))
    if gap > 1e-3 or foot > 2e-3 or (o.modifiers and mv < (.02 if b[:, 2].max() > 3 else .004) and b[:, 2].max() > 1) or mv > .3: bad.append(o.name+' wind')
S.frame_set(1)
for i in D.images:
    if i.source == 'FILE' and not os.path.exists(bpy.path.abspath(i.filepath)) and not (os.environ.get('TEST') and 'references' in i.filepath): bad.append('missing '+i.filepath)
    if i.source == 'FILE' and not i.filepath.startswith('//'): bad.append('absolute '+i.filepath)
for o in objs:   # keep the solid parts only
    me = o.data; a = me.attributes.get('leaf')
    if not a: continue
    b = bmesh.new(); gone = {p.index for p in me.polygons if a.data[p.vertices[0]].color[3] > .5}
    for p in me.polygons:
        if p.index not in gone and max(U_[0] for U_ in (me.uv_layers[0].data[l].uv for l in p.loop_indices)) > 1.0001:
            for l in p.loop_indices: me.uv_layers[0].data[l].uv.x -= 1
    b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True); print('CHECK', 'PASS' if not bad else 'FAIL', bad)
