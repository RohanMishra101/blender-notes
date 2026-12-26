"""Checks the leaf and blossom cards, and saves a copy with only the balls inside the crown, for check_model.py.
blender -b round_tree_a_spring.blend --python check_cards.py -- BALLS.blend"""
import bpy, bmesh, sys, numpy as np
for name in ('round_tree_a_spring_leaves', 'round_tree_a_spring_blossoms'):
    o = bpy.data.objects[name]; me = o.data; lf = me.attributes['leaf'].data; U = me.uv_layers[0].data; c = [p for p in me.polygons if lf[p.vertices[0]].color[3] > .5]; bad = 0; sq = []
    for p in c:
        q = np.array([U[l].uv[:] for l in p.loop_indices]); v = np.array([me.vertices[i].co[:] for i in p.vertices]); e = np.linalg.norm(np.roll(v, -1, 0)-v, axis=1); sq.append(e.max()/e.min()); n = np.cross(v[1]-v[0], v[2]-v[0]); n /= np.linalg.norm(n)
        bad += not (len(q) == 4 and sorted(map(tuple, q.round(4).tolist())) == [(0., 0.), (0., 1.), (1., 0.), (1., 1.)] and abs((v[3]-v[0])@n) < 1e-4 and np.isfinite(v).all())
    print('CARDS', name, len(c), 'wrong', bad, 'longest side / shortest side at most %.3f' % max(sq))
o = bpy.data.objects['round_tree_a_spring_leaves']; me = o.data; lf = me.attributes['leaf'].data; keep = {p.index for p in me.polygons if lf[p.vertices[0]].color[3] < .5}
for p in me.polygons:
    if p.index in keep:
        for l in p.loop_indices: me.uv_layers[0].data[l].uv.x -= 1
b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], copy=True)
