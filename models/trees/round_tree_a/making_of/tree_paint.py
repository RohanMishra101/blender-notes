"""Paints a joined round tree: colors, bark cracks and leaf strokes from design.py, plus soft shade in the corners.
paint(object, part names, size, folder, name) writes the images and gives the object one material. Everything is computed from the 3D position, so seams do not show."""
import bpy, os, math
import numpy as np
from design import build
LEAF = ((.10, .27, .05), (.42, .62, .10)); BARK, BARKD, CUT, HOLE = (.19, .075, .04), (.10, .04, .025), (.66, .42, .21), (.022, .009, .006)
RANGE = {'big_ball': (.2, 1), 'left_ball': (0, .72), 'right_ball': (.05, .78), 'front_ball': (0, .66), 'back_ball': (0, .66), 'twig_leaves': (.05, .5)}
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def noise(p, seed):   # soft 3D noise, -1 to 1
    i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f); r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); q = i+o; h = np.sin(q[:, 0]*127.1+q[:, 1]*311.7+q[:, 2]*74.7+seed*53.3)*43758.5453; r = r+(h-np.floor(h))*np.prod(np.where(o, f, 1-f), axis=1)
    return r*2-1
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def grow(a, on, n):   # spread the colors past the edge of each piece
    a, on = a.copy(), on.copy()
    for _ in range(n):
        s = np.zeros_like(a); k = np.zeros(on.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): m = np.roll(on, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1))*m[..., None]; k += m
        new = ~on & (k > 0); a[new] = s[new]/k[new][:, None]; on |= new
    return a
def bake_ao(o, size):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = t; pr.get_devices(); S.cycles.device = 'GPU'; break
        except Exception: pass
    for d in pr.devices: d.use = True
    if not S.world: S.world = bpy.data.worlds.new('World')
    was = S.world.light_settings.distance; S.world.light_settings.distance = .8; S.cycles.samples = 160
    im = bpy.data.images.new('ao_tmp', size, size, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('ao_tmp'); nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; m.node_tree.nodes.active = nd
    o.data.materials.clear(); o.data.materials.append(m); hid = [(x, x.hide_render) for x in bpy.data.objects]
    for x, _ in hid: x.hide_render = x != o
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', margin=0, use_clear=True)
    a = np.empty(size*size*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)[..., 0].copy(); o.data.materials.clear(); bpy.data.materials.remove(m); bpy.data.images.remove(im); S.world.light_settings.distance = was
    for x, h in hid: x.hide_render = h
    return a
def paint(o, parts, size, folder, name, lines=1., full=True, leaf=LEAF):
    me = o.data; me.calc_loop_triangles(); uv = np.array([l.uv[:] for l in me.uv_layers.active.data]); V = np.array([v.co[:] for v in me.vertices]); pid = [x.value for x in me.attributes['part'].data]; fresh = np.array([x.value for x in me.attributes['fresh'].data]); ao = bake_ao(o, size)
    pos = np.zeros((size, size, 3), np.float32); poly = np.full((size, size), -1, np.int32); T = sorted(me.loop_triangles, key=lambda t: 0)
    for t in T:
        q = uv[list(t.loops)]*size; c = V[list(t.vertices)]; a = np.maximum(np.floor(q.min(0)).astype(int)-1, 0); b = np.minimum(np.ceil(q.max(0)).astype(int)+1, size); X, Y = np.meshgrid(np.arange(a[0], b[0])+.5, np.arange(a[1], b[1])+.5)
        d = (q[1, 0]-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(q[1, 1]-q[0, 1])
        if abs(d) < 1e-9: continue
        w1 = ((X-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(Y-q[0, 1]))/d; w2 = ((q[1, 0]-q[0, 0])*(Y-q[0, 1])-(X-q[0, 0])*(q[1, 1]-q[0, 1]))/d; m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1+w2 <= 1+1e-6)
        s = (slice(a[1], b[1]), slice(a[0], b[0])); pos[s][m] = (c[0]+w1[..., None]*(c[1]-c[0])+w2[..., None]*(c[2]-c[0]))[m]; poly[s][m] = t.polygon_index
    on = poly >= 0; P = pos[on].astype(float); F = poly[on]; pt = np.array(pid)[F]; shade = ao[on]; col = np.zeros((len(P), 3)); rough = np.full(len(P), .85); line = np.zeros(len(P)); rnd = np.random.default_rng(12); per = rnd.uniform(-1, 1, len(me.polygons)); nz = np.array([p.normal.z for p in me.polygons]); a, b = map(np.array, leaf)
    # the drawn lines: bark cracks and leaf strokes, thick in the middle and thin at the ends
    DV, DF, dp, tone, marks, names = build(); cnt = {}; obj = {}
    for k, n in names.items(): cnt.setdefault(n, []).append(k)
    for n, ks in cnt.items():
        for i, k in enumerate(ks, 1): obj[k] = n.replace(' ', '_')+(f'_{i}' if len(ks) > 1 else '')
    kept, ok = [], []   # leaf strokes that would lie on top of each other become scribbles: keep one
    for k, pts in marks:
        c = np.mean(pts, 0); l = 'ball' in obj[k]
        if l and any(np.linalg.norm(c-x) < .13 for x in kept): continue
        ok.append((k, pts)); kept += [c] if l else []
    print('LINES', len(marks), 'kept', len(ok)); marks = ok
    for i, n in enumerate(parts):
        here = np.where(pt == i)[0]
        if not len(here): continue
        p = P[here]; f = F[here]; isleaf = 'ball' in n or 'leaf' in n or 'leaves' in n; L = np.zeros(len(p))
        for k, pts in marks:
            if obj[k] != n: continue
            q = np.array(pts); w = .013 if not isleaf else .012; near = np.where(np.all((p > q.min(0)-.03) & (p < q.max(0)+.03), 1))[0]; best = np.zeros(len(near)); tot = len(q)-1
            for j in range(tot):
                u = q[j+1]-q[j]; s = np.clip(((p[near]-q[j])@u)/max(u@u, 1e-9), 0, 1); d = np.linalg.norm(p[near]-q[j]-s[:, None]*u, axis=1); along = (j+s)/tot; ww = w*(.35+.65*np.sin(np.pi*np.clip(along, 0, 1))); best = np.maximum(best, 1-smooth(ww*.55, ww*1.15, d))
            L[near] = np.maximum(L[near], best)
        if isleaf:
            z0, z1 = np.array([v.co.z for v in bpy.data.objects[n].data.vertices])[[0, 0]] if n not in bpy.data.objects else (min(v.co.z for v in bpy.data.objects[n].data.vertices), max(v.co.z for v in bpy.data.objects[n].data.vertices)); h = (p[:, 2]-z0)/(z1-z0)
            lo, hi = RANGE.get(n, (.42, .98) if z0 > 3.2 else (.05, .62)); t = lo+(hi-lo)*h+per[f]*(.10 if 'ball' in n or 'mass' in n else .03)
            if n.startswith('leaf_') and 'mass' not in n: t = (.92 if z0 > 3.2 else .62)+per[f[0]]*.08-.18*(nz[f] < 0)
            t = np.clip(t, 0, 1)[:, None]; c = a+(b-a)*t; c = c*(1-.42*lines*L)[:, None]
        else:
            c = np.tile(np.array(BARK), (len(p), 1)); k = 1+.14*(per[f] if n in ('trunk', 'left_branch', 'right_branch', 'twig') or n.startswith('root') else per[f[0]]); up = np.clip(p[:, 2]/2.2, 0, 1); streak = noise(np.c_[p[:, 0]*22, p[:, 1]*22, p[:, 2]*2.2], 3)*.10
            if n.startswith('loose_bark'): k = 1.28+.10*per[f[0]]
            c = c*(k*(1.15-.25*up)*(1+streak))[:, None]; g = fresh[f] > 0; c[g] = np.array(CUT)*(1+.10*per[f[g]])[:, None]*(1+noise(np.c_[p[g][:, 0]*40, p[g][:, 1]*40, p[g][:, 2]*40], 5)*.07)[:, None]
            if n == 'knot_hole':
                kv = DV[[v for fc, q in zip(DF, dp) if names[q] == 'knot hole' for v in fc]]; cc = kv.mean(0); fc = max((fc for fc, q in zip(DF, dp) if names[q] == 'knot hole' and len(fc) == 6), key=len); e = np.cross(DV[fc[1]]-DV[fc[0]], DV[fc[2]]-DV[fc[0]]); e /= np.linalg.norm(e); q = p-cc; high = q@e+.0045; q = q-np.outer(q@e, e); r = np.hypot(np.hypot(q[:, 0], q[:, 1]), q[:, 2]/1.25)/.075; c = c*1.18; c = c+(np.array(HOLE)-c)*np.maximum(1-smooth(.50, .62, r), (1-smooth(.008, .024, high))*(r < .85))[:, None]
            c = c*(1-.62*lines*L)[:, None]; under = (nz[f] < -.9) & (p[:, 2] < .06); c[under] = BARKD; L[under] = 0
        col[here] = c; line[here] = L; rough[here] = .85+.1*L
    col *= (.52+.48*np.clip(shade, 0, 1)**.8)[:, None]
    os.makedirs(folder, exist_ok=True); m = bpy.data.materials.get(name) or bpy.data.materials.new(name); N, W = m.node_tree.nodes, m.node_tree.links.new; [N.remove(x) for x in list(N) if x.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]; bs = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = .85; bs.inputs['Metallic'].default_value = 0
    def save(tag, val, space, back, n=12):
        A = np.zeros((size, size, 3), np.float32); A[on] = val; A = grow(A, on, n); far = ~(grow(on[..., None].astype(np.float32), on, n)[..., 0] > 0); A[far] = back; nm = f'{name}_{tag}.png'; im = bpy.data.images.get(nm)
        if im: bpy.data.images.remove(im)
        im = bpy.data.images.new(nm, size, size, alpha=False); im.colorspace_settings.name = space; im.pixels.foreach_set(np.dstack([A, np.ones((size, size), np.float32)]).astype(np.float32).ravel()); im.filepath_raw = os.path.join(folder, nm); im.file_format = 'PNG'; im.save(); im.source = 'FILE'; im.filepath = f'//textures/{nm}'; x = N.new('ShaderNodeTexImage'); x.image = im; return x
    x = save('basecolor', srgb(col), 'sRGB', srgb(np.array(leaf[0]))); W(x.outputs[0], bs.inputs['Base Color']); x.location = (-600, 300)
    if full:
        H = np.zeros((size, size, 1), np.float32); wood = np.array([not ('ball' in n or 'leaf' in n or 'leaves' in n) for n in parts])[pt]; H[on, 0] = -np.where(wood, .010, .004)*line; H = grow(H, on, 4)[..., 0]; me_px = math.sqrt(sum(p.area for p in me.polygons)/on.sum()); gy, gx = np.gradient(H, me_px); n3 = np.dstack([-gx, -gy, np.ones_like(H)]); n3 /= np.linalg.norm(n3, axis=2, keepdims=True)
        x = save('normal', (n3*.5+.5)[on], 'Non-Color', (.5, .5, 1)); x.location = (-600, -300); q = N.new('ShaderNodeNormalMap'); q.location = (-250, -300); W(x.outputs[0], q.inputs['Color']); W(q.outputs[0], bs.inputs['Normal'])
        x = save('roughness_metallic', np.c_[np.ones(len(P)), rough, np.zeros(len(P))], 'Non-Color', (1, .85, 0)); x.location = (-600, 0); q = N.new('ShaderNodeSeparateColor'); q.location = (-250, 0); W(x.outputs[0], q.inputs[0]); W(q.outputs[1], bs.inputs['Roughness']); W(q.outputs[2], bs.inputs['Metallic'])
    me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.material_index = 0
    print('PAINTED', name, size, 'px, ambient shade from %.2f to %.2f' % (shade.min(), shade.max()))
