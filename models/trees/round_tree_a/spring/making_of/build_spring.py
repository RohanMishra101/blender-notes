"""Round tree A in spring: the whole body with UVs, in plain colors, no textures. Built from the finished summer tree.
blender -b ../../round_tree_a.blend --python build_spring.py -- SKILL_SCRIPTS SHAPE.npz OUT.blend     (SHAPE.npz comes from spring_design.py)
UVs: every leaf or blossom card covers the whole picture (square 1). The balls inside the crown lie next to it (square 2), so nothing overlaps them."""
import bpy, bmesh, sys, os, math, numpy as np
TOOLS, SHAPE, OUT = sys.argv[-3:]; Z = np.load(SHAPE); D = bpy.data; n = lambda x: 'round_tree_a_spring'+x; lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))+(1,)
for o in list(D.collections['round_tree_a_parts'].all_objects): D.objects.remove(o)   # the editable parts stay in the summer file
D.collections.remove(D.collections['round_tree_a_parts'])
for c in ('round_tree_a', 'round_tree_a_light'): D.collections[c].name = c.replace('round_tree_a', n(''))
for x in ('_wood', '_leaves', '_light_wood', '_light_leaves'): o = D.objects['round_tree_a'+x]; o.name = o.data.name = n(x)
near, light = D.collections[n('')], D.collections[n('_light')]; plain = {}
for k, h in (('wood', 'A57A59'), ('leaves', '83BF4C'), ('blossoms', 'F4A9BE')):
    m = plain[k] = D.materials.new(f'spring_plain_{k}'); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = m.diffuse_color = lin(h); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15
def paint(o, k): o.data.materials.clear(); o.data.materials.append(plain[k])
for x, k in (('_wood', 'wood'), ('_light_wood', 'wood'), ('_leaves', 'leaves'), ('_light_leaves', 'leaves')): paint(D.objects[n(x)], k)
def mesh(name, vs, fs, uv, leaf, ln, wind, col, moves):
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], [list(map(int, f)) for f in fs]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array(uv, np.float32).ravel())
    for a, ty, d in (('leaf', 'FLOAT_COLOR', leaf), ('light_normal', 'FLOAT_VECTOR', ln), ('wind', 'FLOAT_VECTOR', wind)): me.attributes.new(a, ty, 'POINT').data.foreach_set('color' if ty == 'FLOAT_COLOR' else 'vector', np.array(d, np.float32).ravel())
    o = D.objects.new(name, me); paint(o, 'blossoms'); me.shade_flat(); col.objects.link(o)
    if moves: o.modifiers.new('Soft wind', 'NODES').node_group = D.node_groups['Soft wind']
    return o
# --- blossom bunches: a flat card on top of a leaf card, and a standing card in the place of the standing leaf card
o = D.objects[n('_leaves')]; me = o.data; lf, ln, wd = me.attributes['leaf'].data, me.attributes['light_normal'].data, me.attributes['wind'].data; cards = [p.index for p in me.polygons if lf[p.vertices[0]].color[3] > .5]; vs, uv, L, NN, WW = [], [], [], [], []; far_ = 0
for quad, s in zip(Z['quads'], Z['source']): p = me.polygons[cards[s]]; far_ = max(far_, np.linalg.norm(quad.mean(0)-np.mean([me.vertices[v].co[:] for v in p.vertices], 0))); vs += list(quad); uv += [me.uv_layers[0].data[i].uv[:] for i in p.loop_indices]; L += [lf[v].color[:] for v in p.vertices]; NN += [ln[v].vector[:] for v in p.vertices]; WW += [wd[v].vector[:] for v in p.vertices]
assert far_ < .09, far_
mesh(n('_blossoms'), vs, [[4*i+k for k in range(4)] for i in range(len(Z['quads']))], uv, L, NN, WW, near, True); gone = {cards[s] for s in Z['source'][1::2]}
b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
# --- petals and pink points: every piece is unfolded flat at its true size, then set in a grid
def loose(name, v, f, per, col, up, moves):
    f = f-f.min(); vs, fs, L, NN, tiles = [], [], [], [], []
    for i in range(0, len(f), per):
        q = [v[t].astype(float) for t in f[i:i+per]]
        if up and np.cross(q[0][1]-q[0][0], q[0][2]-q[0][0])[2] < 0: q = [t[::-1] for t in q]
        flat = []; piv = q[0][0] if per == 2 else q[0][2]; a0 = 0.   # both petal halves share point 0, the three sides of a point share the tip
        for t in q:
            j = 0 if per == 2 or up else 2; j = min(range(3), key=lambda x: np.linalg.norm(t[x]-piv)); a, b, c = t[j], t[(j+1) % 3], t[(j+2) % 3]; la, lc = np.linalg.norm(b-a), np.linalg.norm(c-a); w = math.acos(np.clip((b-a)@(c-a)/la/lc, -1, 1)); p = [None]*3; p[j] = (0., 0.); p[(j+1) % 3] = (la*math.cos(a0), la*math.sin(a0)); p[(j+2) % 3] = (lc*math.cos(a0+w), lc*math.sin(a0+w)); a0 += w; flat.append(p)
        tiles.append(np.array(flat).reshape(-1, 2))
        for t in q: k = np.cross(t[1]-t[0], t[2]-t[0]); fs.append([len(vs)+x for x in range(3)]); vs += list(t); L += [(.5, .5+.4*math.sin(i*1.7), 1, 0)]*3; NN += [k/np.linalg.norm(k)]*3
    # turn every piece to its smallest box, then one scale for all
    def tight(p): return min((((p@np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]))) for a in np.linspace(0, math.pi, 91)), key=lambda q: np.ptp(q[:, 0])*np.ptp(q[:, 1])+1e-3*np.ptp(q[:, 1]))
    tiles = [tight(p) for p in tiles]; w, h = max(np.ptp(p[:, 0]) for p in tiles), max(np.ptp(p[:, 1]) for p in tiles); c = min(range(1, len(tiles)+1), key=lambda c: max(c*w, math.ceil(len(tiles)/c)*h)); gap = .012; w += gap*max(c*w, math.ceil(len(tiles)/c)*h); h += gap*max(c*w, math.ceil(len(tiles)/c)*h); k = .98/max(c*w, math.ceil(len(tiles)/c)*h)
    uv = np.concatenate([((p-p.min(0))+[(i % c)*w, (i//c)*h])*k+.012 for i, p in enumerate(tiles)])
    return mesh(name, vs, fs, uv, L, NN, [(0, 0, 0)]*len(vs), col, moves)
loose(n('_petals'), Z['petal_v'], Z['petal_f'], 2, near, True, False); loose(n('_light_blossoms'), Z['far_v'], Z['far_f'], 3, light, False, True)
# --- the balls inside the crown and the far-away crown get a real layout
sys.path.append(TOOLS); import uv_tools
vl = bpy.context.view_layer.layer_collection.children; vl[n('_light')].hide_viewport = False
def only(me, keep, invert=False):   # deletes all faces that are not in keep, the order of the others stays
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if (f.index in keep) == invert], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
for x, shift in (('_leaves', 1.), ('_light_leaves', 0.)):
    o = D.objects[n(x)]; isball = lambda m: {p.index for p in m.polygons if m.attributes['leaf'].data[p.vertices[0]].color[3] < .5}
    t = D.objects.new('balls', o.data.copy()); (near if shift else light).objects.link(t); only(t.data, isball(t.data)); hid = uv_tools.hidden_faces(t.data); order = sorted(isball(o.data)); print('SPRING', x, 'ball faces', len(order), 'nobody can see', len(hid)); only(o.data, {order[i] for i in hid}, True); only(t.data, set(hid), True)
    me = t.data; uv_tools.seams_by_direction(me, lambda i: 24)
    for y in bpy.context.view_layer.objects: y.select_set(False)
    t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); uv_tools.even_detail(t.data); uv_tools.pack(t, .006, True)
    me = o.data; got = [[t.data.uv_layers[0].data[l].uv[:] for l in p.loop_indices] for p in t.data.polygons]; order = sorted(isball(me)); assert len(order) == len(got)
    for i, q in zip(order, got):
        for l, a in zip(me.polygons[i].loop_indices, q): me.uv_layers[0].data[l].uv = (a[0]+shift, a[1])
    m = t.data; D.objects.remove(t); D.meshes.remove(m)
vl[n('_light')].hide_viewport = True
C = [float(os.environ[k]) for k in ('CX', 'CY', 'CZ')]
for k in ('front', 'back', 'left', 'right', 'top'):
    r = D.objects['ref_'+k]; r.data.filepath = f'//references/round_tree_a_spring_{k}.jpg'; r.data.name = f'round_tree_a_spring_{k}.jpg'
    if k in ('front', 'back'): r.location.x, r.location.z = C[0], C[2]
    elif k == 'top': r.location.xy = C[:2]
    else: r.location.y, r.location.z = C[1], C[2]
for x in bpy.context.view_layer.objects: x.select_set(False)
bpy.context.view_layer.objects.active = D.objects[n('_wood')]
for m in [m for m in D.materials if m not in plain.values()]: D.materials.remove(m)
D.orphans_purge(do_recursive=True); tri = lambda c: {x.name: sum(len(p.vertices)-2 for p in x.data.polygons) for x in c.objects}
print('SPRING near', tri(near), sum(tri(near).values())); print('SPRING light', tri(light), sum(tri(light).values())); print('SPRING images', [i.name for i in D.images], 'materials', [m.name for m in D.materials]); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
