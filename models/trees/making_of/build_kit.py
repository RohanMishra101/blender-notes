"""Shared Blender steps for all trees: ball UVs, ground leaves, the extra parts of the leaf shader, reference pictures, renaming. Used inside Blender by the build scripts."""
import bpy, bmesh, sys, os, math
import numpy as np
D = bpy.data; lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))+(1,)
iscard = lambda me, p: me.attributes['leaf'].data[p.vertices[0]].color[3] > .5
def attrs(me, **k):
    for a, (ty, dom, d) in k.items(): me.attributes.new(a, ty, dom).data.foreach_set({'FLOAT_COLOR': 'color', 'FLOAT_VECTOR': 'vector', 'FLOAT': 'value'}[ty], np.array(d, np.float32).ravel())
def mesh(name, vs, fs, uv, leaf, ln, wind, col, mat=None, moves=True):
    """a leaf object. uv: per corner. leaf: height, own number, open sky, 1 for picture cards. ln: direction for the light. wind: own moment, strength"""
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], [list(map(int, f)) for f in fs]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(uv, np.float32).ravel())
    attrs(me, leaf=('FLOAT_COLOR', 'POINT', leaf), light_normal=('FLOAT_VECTOR', 'POINT', ln), wind=('FLOAT_VECTOR', 'POINT', wind)); o = D.objects.new(name, me); me.shade_flat(); col.objects.link(o)
    if mat: me.materials.append(mat)
    if moves: o.modifiers.new('Soft wind', 'NODES').node_group = D.node_groups['Soft wind']
    return o
def drop(me, gone):
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
def ball_uvs(o, shift, uv_tools):
    """the leaf shapes inside the crown get a real layout, beside the cards (shift 1) or alone (shift 0). Faces nobody can see are removed"""
    col = o.users_collection[0]; ball = lambda m: [p.index for p in m.polygons if not iscard(m, p)]; t = D.objects.new('balls', o.data.copy()); col.objects.link(t); drop(t.data, [p.index for p in t.data.polygons if iscard(t.data, p)])
    hid = set(uv_tools.hidden_faces(t.data)); order = ball(o.data); drop(o.data, [order[i] for i in hid]); drop(t.data, hid); uv_tools.seams_by_direction(t.data, lambda i: 24)
    for y in bpy.context.view_layer.objects: y.select_set(False)
    t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); uv_tools.even_detail(t.data); uv_tools.pack(t, .006, True)
    me = o.data; order = ball(me); assert len(order) == len(t.data.polygons); U, L = me.uv_layers[0].data, t.data.uv_layers[0].data
    for i, p in zip(order, t.data.polygons):
        for l, k in zip(me.polygons[i].loop_indices, p.loop_indices): U[l].uv = (L[k].uv[0]+shift, L[k].uv[1])
    m = t.data; D.objects.remove(t); D.meshes.remove(m); print('BALLS', o.name, len(order), 'hidden removed', len(hid))
def unfold(v, f, per=2):
    """small folded things (per triangles each, both share corner 0): every one is laid out flat at its true size, in a grid. Gives the UVs per corner"""
    tiles = []
    for i in range(0, len(f), per):
        flat, a0 = [], 0.
        for t in f[i:i+per]: a, b, c = (v[j] for j in t); la, lc = np.linalg.norm(b-a), np.linalg.norm(c-a); w = math.acos(np.clip((b-a)@(c-a)/la/lc, -1, 1)); flat += [(0, 0), (la*math.cos(a0), la*math.sin(a0)), (lc*math.cos(a0+w), lc*math.sin(a0+w))]; a0 += w
        p = np.array(flat); tiles.append(min((p@np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) for a in np.linspace(0, math.pi, 91)), key=lambda q: np.ptp(q[:, 0])*np.ptp(q[:, 1])+1e-3*np.ptp(q[:, 1])))
    w, h = max(np.ptp(p[:, 0]) for p in tiles), max(np.ptp(p[:, 1]) for p in tiles); side = lambda c, w, h: max(c*w, math.ceil(len(tiles)/c)*h); c = min(range(1, len(tiles)+1), key=lambda c: side(c, w, h)); g = .012*side(c, w, h); w += g; h += g; k = .98/side(c, w, h)
    return np.concatenate([((p-p.min(0))+[(i % c)*w, (i//c)*h])*k+.012 for i, p in enumerate(tiles)])
def ground(name, fall_v, fall_f, heap_v, heap_f, col, mat, seed=1):
    """fallen leaves (solid, two folded triangles) and heaps (leaf picture cards). They lie still. The leaves lie beside the heap cards in the UV map"""
    r = np.random.default_rng(seed); vs, fs, L, N = [], [], [], []; uf = unfold(fall_v, fall_f)+[1, 0]; one = lambda n: n/np.linalg.norm(n); own = {}
    for i, t in enumerate(fall_f):
        q = fall_v[t]; n = np.cross(q[1]-q[0], q[2]-q[0]); q, u = (q, uf[3*i:3*i+3]) if n[2] > 0 else (q[::-1], uf[3*i:3*i+3][::-1]); uf[3*i:3*i+3] = u; o = own.setdefault(i//2, (r.random()**.8, r.random())); fs.append([len(vs)+k for k in range(3)]); vs += list(q); L += [(o[0], o[1], 1, 0)]*3; N += [one(n if n[2] > 0 else -n)]*3
    uv = [list(u) for u in uf]
    for i, t in enumerate(heap_f): fs.append([len(vs)+k for k in range(4)]); vs += list(heap_v[t]); L += [(.42+.16*(i % 2), r.random(), .55+.45*(i % 2), 1)]*4; N += [(-.1, -.2, .97)]*4; uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    return mesh(name, vs, fs, uv, L, N, [(0, 0, 0)]*len(vs), col, mat, False)
def flat_balls(g):
    """leaf shapes and solid leaves have their own UVs, so they take one solid color and not the leaf picture"""
    N, W = g.nodes, g.links.new; im = N['Leaf image']; at = next(x for x in N if x.type == 'ATTRIBUTE' and x.attribute_name == 'leaf'); grey = next(l.to_node for l in g.links if l.from_node == im and l.from_socket.name == 'Color'); f = N.new('ShaderNodeMath'); f.operation = 'LESS_THAN'; f.inputs[1].default_value = .5; W(at.outputs['Alpha'], f.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; W(f.outputs[0], mx.inputs[0]); W(im.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.74, .74, .74, 1); W(mx.outputs[2], grey.inputs[0]); f.location, mx.location = (-500, -1050), (-340, -900)
    cut = next(l.to_node for l in g.links if l.from_node == im and l.from_socket.name == 'Alpha'); to = [l.to_socket for l in g.links if l.from_node == cut]; q = N.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; q.location = (560, -200); W(cut.outputs[0], q.inputs[0]); W(f.outputs[0], q.inputs[1]); [W(q.outputs[0], s) for s in to]
def color_groups(g, first, second):
    """autumn: the face attribute 'group' gives some bunches another color. 1 is the first color, 2 the second"""
    for n, h in (('First group', first), ('Second group', second)): s = g.interface.new_socket(n, in_out='INPUT', socket_type='NodeSocketColor'); s.default_value = lin(h)
    N, W = g.nodes, g.links.new; gi = next(x for x in N if x.type == 'GROUP_INPUT'); sc = next(x for x in N if x.type == 'VECT_MATH' and x.operation == 'SCALE'); c = sc.inputs[0].links[0].from_socket; sp = next(x for x in N if x.type == 'SEPARATE_COLOR' and x.inputs[0].links and x.inputs[0].links[0].from_node.type == 'ATTRIBUTE'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'group'; at.location = (-1300, 900)
    def m(op, a, b, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op; n.location = (-900, 900)
        for i, x in enumerate((a, b, c)):
            if x is not None: W(x, n.inputs[i]) if not isinstance(x, (int, float)) else setattr(n.inputs[i], 'default_value', x)
        return n.outputs[0]
    light = m('MULTIPLY_ADD', sp.outputs[1], .30, .84)   # every bunch a little lighter or darker
    for k, n in ((1, 'First group'), (2, 'Second group')):
        v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.location = (-600, 900+k*160); W(gi.outputs[n], v.inputs[0]); W(light, v.inputs['Scale']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.location = (-100+k*180, 800); W(m('COMPARE', at.outputs['Fac'], float(k), .1), x.inputs[0]); W(c, x.inputs[6]); W(v.outputs[0], x.inputs[7]); c = x.outputs[2]
    W(c, sc.inputs[0])
def leaf_material(name, group, bottom, middle, top, view, **k):
    m = D.materials.new(name); m.surface_render_method = 'DITHERED'; m.diffuse_color = lin(view); m.node_tree.nodes.clear(); u = m.node_tree.nodes.new('ShaderNodeGroup'); u.node_tree = group; u.width = 240; u.location = (-300, 0); x = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(u.outputs[0], x.inputs[0])
    for a, h in (('Bottom color', bottom), ('Middle color', middle), ('Top color', top)): u.inputs[a].default_value = lin(h)
    for a, v in k.items(): u.inputs[a.replace('_', ' ')].default_value = v
    return m
def references(folder_name, C):
    for k in ('front', 'back', 'left', 'right', 'top'):
        r = D.objects['ref_'+k]; r.data.filepath = f'//references/{folder_name}_{k}.jpg'; r.data.name = f'{folder_name}_{k}.jpg'
        if k in ('front', 'back'): r.location.x, r.location.z = C[0], C[2]
        elif k == 'top': r.location.xy = C[:2]
        else: r.location.y, r.location.z = C[1], C[2]
def count(col): t = {x.name: sum(len(p.vertices)-2 for p in x.data.polygons) for x in col.objects if x.type == 'MESH'}; return t, sum(t.values())
# ================================================================ solid parts from a drawing shape: wood and snow
WOOD, DARK, SNOW, FRESH = 1, 2, 8, 12
def solid(name, S, pick, col, uv_tools, behind=None):
    """one object from the solid faces with these tones: parts welded, faces nobody can see removed. behind: another object that hides faces too. Every face remembers its part and tone"""
    V = np.array(S['V']); b = bmesh.new(); lp, lt = b.faces.layers.int.new('part'), b.faces.layers.int.new('tone'); new = {}
    for f, p, t, c in zip(S['F'], S['part'], S['tone'], S['card']):
        if c or not pick(t): continue
        q = []
        for i in f:   # points of one part that share a place become one point
            k = (p, *np.round(V[i], 4)); new[k] = new.get(k) or b.verts.new(V[i])
            if new[k] not in q: q.append(new[k])
        if len(q) < 3: continue
        try: g = b.faces.new(q); g[lp], g[lt] = p, t
        except ValueError: pass   # the same face twice
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); me = D.meshes.new(name); b.to_mesh(me); b.free(); me.shade_flat(); o = D.objects.new(name, me); col.objects.link(o); total = len(me.polygons); t = me
    if behind: a, q = me, behind.data; k = len(a.vertices); t = D.meshes.new('t'); t.from_pydata([v.co[:] for v in a.vertices]+[v.co[:] for v in q.vertices], [], [list(p.vertices) for p in a.polygons]+[[k+i for i in p.vertices] for p in q.polygons])
    hid = [i for i in uv_tools.hidden_faces(t) if i < total]; drop(me, hid); print('SOLID', name, 'faces', total, 'hidden removed', len(hid)); return o
def along_uvs(o, S, uv_tools, margin):
    """bark: every side of a tube is cut at its bends and laid along the wood, so no strip lies in a curve and nothing is stretched. The bark is computed in 3D, so the cuts do not show"""
    me = o.data; me.uv_layers.new(name='UVMap'); U = me.uv_layers[0].data; part = [x.value for x in me.attributes['part'].data]; names = S['names']; from mathutils import Vector as X; seg = {}
    for n, t in S['tubes'].items(): P = np.array(t['P']); seg[n] = (P[:-1], P[1:])
    for p in me.polygons:
        n = names[part[p.index]]; c = np.array(p.center); d = None
        cand = [seg[n]] if n in seg else []
        if cand: a, b = cand[0]; k = ((a+b)/2-c); i = int(np.linalg.norm(k, axis=1).argmin()); d = X(b[i]-a[i])
        q = [me.vertices[me.loops[l].vertex_index].co for l in p.loop_indices]; e = max((q[(i+1) % len(q)]-q[i] for i in range(len(q))), key=lambda v: v.length)
        if len(q) == 4: m = [(q[i]+q[(i+1) % 4])/2 for i in range(4)]; e = max((m[2]-m[0], m[3]-m[1]), key=lambda v: v.length)
        d = d if d and abs(d.normalized().dot(p.normal)) < .7 and len(q) == 3 else e; w = (d-p.normal*d.dot(p.normal)).normalized(); s = p.normal.cross(w)
        for l, v in zip(p.loop_indices, q): U[l].uv = (v.dot(w)+4*(p.index % 40), v.dot(s)+4*(p.index//40))
    uv_tools.even_detail(me); uv_tools.pack(o, margin, True)
def faceted_uvs(o, uv_tools, margin, limit=30):
    me = o.data; me.uv_layers.new(name='UVMap'); uv_tools.seams_by_direction(me, lambda i: limit)
    for y in bpy.context.view_layer.objects: y.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); uv_tools.even_detail(me); uv_tools.pack(o, margin, True)
def dirs(S):
    """for the painter: which tubes make each part, in one line where the wood goes on (summer branch + winter branch), and the direction of the wood under each small part"""
    T = {n: dict(P=[list(q) for q in t['P']], R=list(t['R'])) for n, t in S['tubes'].items() if ' rib' not in n}; out = {n: [T[n]] for n in S['names'] if n in T}; loose = [n for n in T if n not in S['names']]
    for n in loose:
        a = np.array(T[n]['P'][0]); k = min(out, key=lambda m: np.linalg.norm(np.array(out[m][0]['P'][-1])-a)); assert np.linalg.norm(np.array(out[k][0]['P'][-1])-a) < .02, n; out[k][0]['P'] += T[n]['P'][1:]; out[k][0]['R'] += T[n]['R'][1:]
    on = {}; V = np.array(S['V']); vs = {}
    for f, p in zip(S['F'], S['part']): vs.setdefault(p, set()).update(f)
    for p, n in enumerate(S['names']):
        if n in out or p not in vs: continue
        c = V[sorted(vs[p])].mean(0); best = 9
        for m, ts in out.items():
            if m.startswith('mush'): continue
            for t in ts:
                Q = np.array(t['P'])
                for a, b, r in zip(Q[:-1], Q[1:], t['R']): u = np.clip((c-a)@(b-a)/max((b-a)@(b-a), 1e-9), 0, 1); e = np.linalg.norm(c-a-u*(b-a))-r; best, on[n] = min((best, on.get(n)), (e, ((b-a)/np.linalg.norm(b-a)).tolist()), key=lambda x: x[0])
    knots = {S['names'][p]: V[sorted(vs[p])].tolist() for p in vs if ('knot' in S['names'][p] or 'owl hole' in S['names'][p])}; caps = []
    for f, t, c in zip(S['F'], S['tone'], S['card']):
        if t == FRESH and not c and len(f) > 4: q = V[f]; m = q.mean(0); n = np.cross(q[0]-m, q[1]-m); caps.append((m.tolist(), (n/np.linalg.norm(n)).tolist(), float(np.linalg.norm(q-m, axis=1).mean())))
    return out, on, knots, caps
def patches(S):
    """moss and birch marks: flat shapes just above the bark. They become color in the picture, not faces"""
    G = {}; V = np.array(S['V'])
    for f, p, t, c in zip(S['F'], S['part'], S['tone'], S['card']):
        if c == 8: G.setdefault((p, t), []).append(f)
    out = []
    for (p, t), fs in G.items():
        for i in range(0, len(fs), 104): q = fs[i:i+104]; ids = sorted({x for f in q for x in f}); m = {x: k for k, x in enumerate(ids)}; out.append((S['names'][p], t, V[ids].tolist(), [[m[f[a]] for a in tri] for f in q for tri in ((0, 1, 2), (0, 2, 3))]))
    return out
def bark(o, S, size, folder, kind, bake_ao, paint=(), far=False):
    """bakes the corner shade and paints the wood picture with paint_wood.py"""
    import subprocess, shutil, tempfile, json; me = o.data; name = o.name; ao = bake_ao(o, size); me = o.data; me.calc_loop_triangles(); U = np.array([l.uv[:] for l in me.uv_layers[0].data]); V = np.array([v.co[:] for v in me.vertices]); pos = np.zeros((size, size, 3), np.float32); poly = np.full((size, size), -1, np.int32)
    for t in me.loop_triangles:
        q = U[list(t.loops)]*size; c = V[list(t.vertices)]; a = np.maximum(np.floor(q.min(0)).astype(int)-1, 0); b = np.minimum(np.ceil(q.max(0)).astype(int)+1, size); X, Y = np.meshgrid(np.arange(a[0], b[0])+.5, np.arange(a[1], b[1])+.5); d = (q[1, 0]-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(q[1, 1]-q[0, 1])
        if abs(d) < 1e-9: continue
        w1 = ((X-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(Y-q[0, 1]))/d; w2 = ((q[1, 0]-q[0, 0])*(Y-q[0, 1])-(X-q[0, 0])*(q[1, 1]-q[0, 1]))/d; s = (slice(a[1], b[1]), slice(a[0], b[0])); m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1+w2 <= 1+1e-6); pos[s][m] = (c[0]+w1[..., None]*(c[1]-c[0])+w2[..., None]*(c[2]-c[0]))[m]; poly[s][m] = t.polygon_index
    at = lambda k: np.array([x.value for x in me.attributes[k].data]); part = at('part'); A = np.array(S['V']); vs = {}
    for f, p in zip(S['F'], S['part']): vs.setdefault(p, set()).update(f)
    vv = [A[sorted(vs[p])] if p in vs else np.zeros((1, 3)) for p in range(len(S['names']))]; fe, E, F = {}, [], []
    for p in me.polygons:
        for k in p.edge_keys: fe.setdefault(k, []).append(p)
    for k, ps in fe.items():
        if len(ps) == 2 and ps[0].normal.angle(ps[1].normal, 0) > .33 and (ps[1].center-ps[0].center).dot(ps[0].normal) < 0:
            for p in ps: E.append([me.vertices[i].co[:] for i in k]); F.append(p.index)
    on = poly >= 0; T = tempfile.mkdtemp(); np.savez(T+'/w.npz', size=size, on=on, P=pos[on], F=poly[on], ao=ao[on], part=part, tone=at('tone'), nrm=[p.normal[:] for p in me.polygons], V=np.concatenate(vv), vp=np.repeat(np.arange(len(vv)), [len(v) for v in vv]), E=np.array(E).reshape(-1, 2, 3), EF=np.array(F, int))
    tubes, along, knots, caps = dirs(S); json.dump(dict(names=S['names'], kind=kind, far=far, tubes=tubes, on=along, knots=knots, caps=caps, patches=paint, foot=[0, 0, 0]), open(T+'/i.json', 'w')); os.makedirs(folder, exist_ok=True); file = f'{name}_basecolor.png'
    r = subprocess.run([os.environ.get('PY', 'python'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paint_wood.py'), T+'/w.npz', T+'/i.json', os.path.join(folder, file)], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}); assert r.returncode == 0, r.stderr[-1500:]
    shutil.rmtree(T); m = D.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15; m.diffuse_color = lin({'dead': '8E857B', 'birch': 'E9E4D8'}.get(kind, 'A57A59'))
    i = D.images.load(os.path.join(folder, file)); i.name = file; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; t.location = (-400, 200); m.node_tree.links.new(t.outputs[0], b.inputs[0]); me.materials.clear(); me.materials.append(m); me.shade_flat(); print('BARK', name, 'image used %.0f%%' % (100*on.mean()), 'pixels per cm %.1f' % ((on.sum()/sum(p.area for p in me.polygons))**.5/100))
def snow_material(name, shade='BACDE2', snow='E3EDF5', sun='FFFFFF', strength=1.):
    """snow: three colors by how much a flat face looks at the sun, the same sun as in the leaf shader. No picture"""
    g = D.node_groups.get('Snow shader')
    if not g:
        g = D.node_groups.new('Snow shader', 'ShaderNodeTree'); I = g.interface; N, W = g.nodes, g.links.new
        for a, t, v in (('Shade color', 'NodeSocketColor', lin(shade)), ('Snow color', 'NodeSocketColor', lin(snow)), ('Sun color', 'NodeSocketColor', lin(sun)), ('Sun direction', 'NodeSocketVector', (-.38, -.62, .72))): s = I.new_socket(a, in_out='INPUT', socket_type=t); s.default_value = v
        I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); gi, go, ge, no, dt, r, m1, m2, a1, a2, e = (N.new(x if x.startswith('NodeGroup') else 'ShaderNode'+x) for x in ('NodeGroupInput', 'NodeGroupOutput', 'NewGeometry', 'VectorMath', 'VectorMath', 'Math', 'Mix', 'Mix', 'MapRange', 'MapRange', 'Emission'))
        no.operation = 'NORMALIZE'; dt.operation = 'DOT_PRODUCT'; W(gi.outputs['Sun direction'], no.inputs[0]); W(ge.outputs['True Normal'], dt.inputs[0]); W(no.outputs[0], dt.inputs[1]); m1.data_type = m2.data_type = 'RGBA'; N.remove(r)
        for x, lo, hi in ((a1, -.25, .55), (a2, .60, 1.)): x.inputs[1].default_value, x.inputs[2].default_value = lo, hi; W(dt.outputs['Value'], x.inputs[0])
        W(a1.outputs[0], m1.inputs[0]); W(gi.outputs['Shade color'], m1.inputs[6]); W(gi.outputs['Snow color'], m1.inputs[7]); W(a2.outputs[0], m2.inputs[0]); W(m1.outputs[2], m2.inputs[6]); W(gi.outputs['Sun color'], m2.inputs[7]); W(m2.outputs[2], e.inputs[0]); W(e.outputs[0], go.inputs[0])
        for i, x in enumerate(N): x.location = ((i % 5)*210-500, -(i//5)*230)
    m = D.materials.new(name); m.diffuse_color = lin(snow); m.node_tree.nodes.clear(); u = m.node_tree.nodes.new('ShaderNodeGroup'); u.node_tree = g; u.width = 240; u.location = (-300, 0); x = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(u.outputs[0], x.inputs[0]); return m
def wind(o, sway=None):
    m = o.modifiers.get('Soft wind') or o.modifiers.new('Soft wind', 'NODES'); m.node_group = D.node_groups['Soft wind']
    if sway is not None:
        k = next(s.identifier for s in m.node_group.interface.items_tree if s.name == 'Sway')
        m.properties.inputs[k]['value'] = sway
# ================================================================ leaves, needles, palm leaves, blossoms from a drawing shape
CORE, CARD, BLOOM, GROUND, HEAP, FROND = 1, 2, 3, 4, 7, 9; C1, C2, DRY = 3, 4, 10; one = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
class Crown:
    """all numbers for the leaf shader, made the same way as on round tree A: height, own number, open sky, direction for the light, wind"""
    def __init__(s, S, near):
        from mathutils.bvhtree import BVHTree; s.S = S; s.V = np.array(S['V']); s.near = near; s.F = [(i, f) for i, (f, c) in enumerate(zip(S['F'], S['card'])) if c == CORE]; c = [f for _, f in s.F] or [f for f, c in zip(S['F'], S['card']) if c == FROND]; used = np.array(sorted({i for f in c for i in f})); s.lo, s.hi = s.V[used, 2].min(), s.V[used, 2].max(); s.bv = BVHTree.FromPolygons([tuple(v) for v in s.V], c)
        s.blob = {b['name']: b for b in S['blobs']}; s.mid = {n: np.array(b['c']) for n, b in s.blob.items()}; s.fib = [np.array((math.sqrt(1-z*z)*math.cos(i*2.4), math.sqrt(1-z*z)*math.sin(i*2.4), z)) for i in range(40) for z in [1-2*(i+.5)/40]]; s.r = np.random.default_rng(4)
        s.qn = np.array([p[2] for p in S['pairs']] or np.zeros((0, 3))); s.nn = np.array([p[3] for p in S['pairs']] or np.zeros((0, 3))); s.of = {f: k for k, p in enumerate(S['pairs']) for f in p[:2]}
        d = np.linalg.norm(s.qn[:, None]-np.array([s.mid[b] for b in s.mid])[None], axis=2) if len(s.qn) else None; s.own = [min((b for b in s.blob if s.blob[b]['lo']-.2 < q[2] < s.blob[b]['hi']+.2), key=lambda b: np.linalg.norm(q-s.mid[b])) if len(s.blob) > 1 else next(iter(s.blob)) for q in s.qn]
        for k, p in enumerate(S['pairs']):   # the real owner is the name of its flat card, only blossoms changed it
            n = S['names'][S['part'][p[0]]]; s.own[k] = n if n in s.blob else s.own[k]
    def tone(s, z, n):
        b = s.blob.get(n)
        if b is None or b['tall']: return float(np.clip(.06+.92*(z-s.lo)/(s.hi-s.lo), 0, 1))
        lo = .10+.42*(b['lo']-s.lo)/max(s.hi-s.lo, .01); return float(np.clip(lo+.56*(z-b['lo'])/max(b['hi']-b['lo'], .01), 0, 1))
    def sky(s, q, n): from mathutils import Vector as X; o = X(q+n*.05); ds = [d for d in s.fib if d@n > .1]; return sum(s.bv.ray_cast(o, X(d), .9)[0] is None for d in ds)/len(ds)
    def cards(s, kind):
        """picture cards. Both cards of a bunch share their own number and their moment in the wind"""
        S = s.S; vs, fs, uv, L, N, W, G = [], [], [], [], [], [], []; sk = [s.sky(q, n)**1.5 for q, n in zip(s.qn, s.nn)]; num = np.random.default_rng(4).random((len(s.qn)+1, 2)); alone = {}
        for i, (f, c) in enumerate(zip(S['F'], S['card'])):
            if c != kind: continue
            q = s.V[f]; m = q.mean(0); q = m+(q-m)*(1.15 if S['pic'] == 'needle_clump' and kind == CARD else 1); k = s.of.get(i); nm = S['names'][S['part'][i]]
            if k is None: k = int(np.linalg.norm(s.qn-m, axis=1).argmin()); r = alone.setdefault((nm, tuple(m.round(2))), s.r.random(2)) if nm == 'tassel' else num[k]
            else: r = num[k]
            h = np.linalg.norm(q-m, axis=1).mean(); ln = one(np.array(S['N'][i])+.35*(q-m)/h); fs.append([len(vs)+j for j in range(4)]); vs += list(q); uv += [tuple(u) for u in S['uv'][i]]; L += [(s.tone(v[2], s.own[k]), r[0], sk[k], 1) for v in q]; N += list(ln); W += [(r[1], float(np.clip((q[:, 2].min()-.08)*2, 0, 1)), 0)]*4; G.append({C2: 1, C1: 2}.get(S['tone'][i], 0) if kind == CARD else 0)
        return vs, fs, uv, L, N, W, G
    def core(s, dim, darker=0):
        """the simple shapes inside the crown"""
        S = s.S; vs, fs, L, N, W, G = [], [], [], [], [], []; parts = {}
        for i, f in s.F: parts.setdefault(S['part'][i], []).append(f)
        for p, F in parts.items():
            n = S['names'][p]; ids = sorted({x for f in F for x in f}); m = {x: k for k, x in enumerate(ids)}; P = s.V[ids]; nr = np.zeros_like(P)
            for f in F:
                x = np.cross(s.V[f[1]]-s.V[f[0]], s.V[f[2]]-s.V[f[0]])
                for v in f: nr[m[v]] += x
            nr = one(nr); o = len(vs); vs += list(P); L += [(max(0, s.tone(q[2], n)-darker), .5, s.sky(q, a)**1.5*dim, 0) for q, a in zip(P, nr)]; N += list(nr); W += [(0, 0, 0)]*len(P)
            for f in F:
                fs.append([o+m[x] for x in f]); g = 0
                if s.near is not None and len(s.near.qn):   # the far-away crown takes the color of the bunches that were here
                    j = np.argsort(np.linalg.norm(s.near.qn-s.V[f].mean(0), axis=1))[:7]; T = s.near.S; k = [{C2: 1, C1: 2}.get(T['tone'][T['pairs'][x][0]], 0) for x in j]; b = max((1, 2), key=k.count); g = b if k.count(b) >= 4 else 0
                G.append(g)
        return vs, fs, [(0, 0)]*sum(map(len, fs)), L, N, W, G
    def fronds(s):
        """palm leaves: picture strips, and the thin solid rib of every leaf that moves with it"""
        S = s.S; vs, fs, uv, L, N, W, G = [], [], [], [], [], [], []; top = {}
        for i, (f, c) in enumerate(zip(S['F'], S['card'])):
            if c == FROND: top.setdefault(S['part'][i], []).extend(s.V[f])
        num = {p: s.r.random(2) for p in top}; root = {p: np.array(q)[np.linalg.norm(np.array(q)[:, :2]-np.mean([np.mean(top[x], 0)[:2] for x in top], 0), axis=1).argmin()] for p, q in top.items()}; far = {p: np.linalg.norm(np.array(q)-root[p], axis=1).max() for p, q in top.items()}
        for i, (f, c, t) in enumerate(zip(S['F'], S['card'], S['tone'])):
            p = S['part'][i]
            if p not in top or (c != FROND and (c or t not in (0, DRY))): continue
            f = [v for j, v in enumerate(f) if all(np.linalg.norm(s.V[v]-s.V[w]) > 1e-5 for w in f[:j])] if c != FROND else f   # a pointed end has two points in one place
            if len(f) < 3: continue
            q = s.V[f]; rib = c != FROND; n = np.array(S['N'][i]) if not rib else one(np.cross(q[1]-q[0], q[2]-q[0])); r = num[p]; u = np.linalg.norm(q-root[p], axis=1)/far[p]; ln = one(n*np.array([1, 1, 1])+np.array([0, 0, .25])) if not rib else one(n*.4+np.array([0, 0, .6]))
            fs.append([len(vs)+j for j in range(len(f))]); vs += list(q); uv += [tuple(x) for x in S['uv'][i]] if not rib else [(0, 0)]*len(f); L += [(float(np.clip(.22+.50*x+.30*(v[2]-s.lo)/(s.hi-s.lo)-(.10 if rib else 0), 0, 1)), r[0], .75+.25*(v[2]-s.lo)/(s.hi-s.lo), 0 if rib else 1) for v, x in zip(q, u)]; N += [tuple(ln)]*len(f); W += [(r[1], 2.2*min(1, x)*min(1, max(0, v[2]-.1)*2), 0) for v, x in zip(q, u)]; G.append(1 if t == DRY else 0)
        b = {}; keep = []; new = []   # points at the same place with the same numbers become one point
        for v, l, n, w in zip(vs, L, N, W): k = (*np.round(v, 5), l[3], *np.round(n, 3)); keep.append(b.setdefault(k, len(b))); new.append((v, l, n, w)) if keep[-1] == len(new) else None
        return [x[0] for x in new], [[keep[i] for i in f] for f in fs], uv, [x[1] for x in new], [x[2] for x in new], [x[3] for x in new], G
def join(a, b): o = len(a[0]); return [list(a[0])+list(b[0]), list(a[1])+[[o+i for i in f] for f in b[1]]]+[list(x)+list(y) for x, y in zip(a[2:], b[2:])]
def far_blossoms(name, crown, near, col, mat):
    """the far-away tree in spring: one flat three-sided point for every group of blossoms, on the face of the crown below it"""
    from mathutils import Vector as X; got, vs, fs, L, N = [], [], [], [], []; r = np.random.default_rng(3); T = near.S
    for q, n, p in zip(near.qn, near.nn, T['pairs']):
        if T['card'][p[1]] != BLOOM or any(np.linalg.norm(q-g) < .30 for g in got): continue
        h = crown.bv.ray_cast(X(q+n*.45), X(-n), 1.2)
        if h[0] is None: continue
        got.append(q); c, m = np.array(h[0]), np.array(h[1]); m = m if m@n > 0 else -m; e = one(np.cross(m, (.3, .2, 1.))); g = np.cross(m, e); a = r.random()*6; w = r.uniform(.17, .23); B = [c-m*.012+(e*math.cos(a+k*2.094)+g*math.sin(a+k*2.094))*w for k in range(3)]; top = c+m*.09
        for k in range(3): t = [top, B[k], B[(k+1) % 3]]; x = one(np.cross(t[1]-t[0], t[2]-t[0])); fs.append([len(vs)+j for j in range(3)]); vs += t; L += [(.5, .5+.4*math.sin(len(got)*1.7), 1, 0)]*3; N += [tuple(one(x+m))]*3
    uv = unfold(np.array(vs), np.array(fs), 3); print('FAR BLOSSOMS', len(got)); return mesh(name, vs, fs, uv, L, N, [(0, 0, 0)]*len(vs), col, mat)
def leaf_object(name, X, col, mat):
    o = mesh(name, *X[:6], col, mat); o.data.attributes.new('group', 'FLOAT', 'FACE').data.foreach_set('value', np.array(X[6], np.float32)); return o
def picture(node, file): i = D.images.load(file, check_existing=True); i.colorspace_settings.name = 'Non-Color'; node.image = i
def blossom_material(name, file, shade, color, light, middle):
    """the blossom shader of round tree A in spring: the grey picture chooses between shade, blossom, light and flower middle"""
    g = D.node_groups.new('Blossom shader', 'ShaderNodeTree'); I = g.interface; N, W = g.nodes, g.links.new
    for a, t, v in (('Shade color', 'NodeSocketColor', lin(shade)), ('Blossom color', 'NodeSocketColor', lin(color)), ('Light color', 'NodeSocketColor', lin(light)), ('Flower middle', 'NodeSocketColor', lin(middle)), ('Difference', 'NodeSocketFloat', .10), ('Sun direction', 'NodeSocketVector', (-.38, -.62, .72)), ('Sun strength', 'NodeSocketFloat', .34), ('Shade', 'NodeSocketFloat', .74), ('Corner shade', 'NodeSocketFloat', .22)): s = I.new_socket(a, in_out='INPUT', socket_type=t); s.default_value = v
    I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    def m_(op, a, b=None, c=None, clamp=False):
        x = N.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        for i, q in enumerate((a, b, c)):
            if q is not None: W(q, x.inputs[i]) if not isinstance(q, (int, float)) else setattr(x.inputs[i], 'default_value', q)
        return x.outputs[0]
    def mix(f, a, b): x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; W(f, x.inputs[0]); W(a, x.inputs[6]); W(b, x.inputs[7]); return x.outputs[2]
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'leaf'; sp = N.new('ShaderNodeSeparateColor'); W(at.outputs['Color'], sp.inputs[0]); _, rand, sky = sp.outputs; im = N.new('ShaderNodeTexImage'); im.name = 'Blossom image'; picture(im, file); sg = N.new('ShaderNodeSeparateColor'); W(im.outputs[0], sg.inputs[0]); flat = m_('LESS_THAN', at.outputs['Alpha'], .5); grey = m_('ADD', m_('MULTIPLY', sg.outputs[0], m_('SUBTRACT', 1, flat)), m_('MULTIPLY', flat, .86))
    t = m_('MULTIPLY_ADD', m_('SUBTRACT', rand, .5), m_('MULTIPLY', gi.outputs['Difference'], 2.), m_('MULTIPLY_ADD', grey, 3.1, -2.1)); c = mix(m_('MULTIPLY', t, 2, clamp=True), gi.outputs['Shade color'], gi.outputs['Blossom color']); c = mix(m_('MULTIPLY_ADD', t, 2, -1, True), c, gi.outputs['Light color']); c = mix(m_('LESS_THAN', grey, .60), c, gi.outputs['Flower middle'])
    nm = N.new('ShaderNodeAttribute'); nm.attribute_name = 'light_normal'; vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; W(nm.outputs['Vector'], vt.inputs[0]); no = N.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'; W(gi.outputs['Sun direction'], no.inputs[0]); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; W(vt.outputs[0], dt.inputs[0]); W(no.outputs[0], dt.inputs[1])
    sun = m_('MULTIPLY_ADD', m_('MULTIPLY_ADD', dt.outputs['Value'], .62, .38, True), gi.outputs['Sun strength'], gi.outputs['Shade']); corner = m_('SUBTRACT', 1, m_('MULTIPLY', gi.outputs['Corner shade'], m_('SUBTRACT', 1, sky))); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; W(c, sc.inputs[0]); W(m_('MULTIPLY', sun, corner), sc.inputs['Scale'])
    e = N.new('ShaderNodeEmission'); W(sc.outputs[0], e.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); W(m_('MAXIMUM', flat, m_('GREATER_THAN', im.outputs[1], .5)), ms.inputs[0]); W(tr.outputs[0], ms.inputs[1]); W(e.outputs[0], ms.inputs[2]); W(ms.outputs[0], go.inputs[0])
    for i, x in enumerate(N): x.location = ((i % 7)*210-800, -(i//7)*230)
    m = D.materials.new(name); m.surface_render_method = 'DITHERED'; m.diffuse_color = lin(color); m.node_tree.nodes.clear(); q = m.node_tree.nodes.new('ShaderNodeGroup'); q.node_tree = g; q.width = 240; q.location = (-300, 0); x = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(q.outputs[0], x.inputs[0]); return m
