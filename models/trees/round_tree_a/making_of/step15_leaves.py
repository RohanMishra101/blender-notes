"""Round tree A, step 15: wood and leaves become two objects. The leaves are cards with a leaf image, colored by the leaf shader and moved by the wind.
blender -b --factory-startup IN.blend --python step15_leaves.py -- SKILL_SCRIPTS_FOLDER MAKING_OF_FOLDER OUT.blend
After this run step16_paint_wood.py. Images are read from textures/ beside OUT.blend."""
import bpy, bmesh, sys, math, random, os, re
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; SK, HERE, OUT = sys.argv[sys.argv.index('--')+1:]; sys.path += [SK, HERE]; import uv_tools as uv; from tree_paint import bake_ao
S = bpy.context.scene; D = bpy.data; names = list(S['part_names']); TEX = os.path.join(os.path.dirname(OUT), 'textures'); isleaf = lambda n: 'ball' in n or 'mass' in n or n == 'twig_leaves'; leafy = [n for n in names if isleaf(n)]
R = {'big_ball': (.3, 1), 'left_ball': (.08, .74), 'right_ball': (.12, .8), 'front_ball': (.05, .68), 'back_ball': (.05, .68), 'twig_leaves': (.12, .45)}
# --- the leaf balls: where the bunches go
P, T, own = [], [], []
for k, n in enumerate(leafy):
    me = D.objects[n].data; me.calc_loop_triangles(); o = len(P); P += [v.co.copy() for v in me.vertices]; T += [tuple(o+i for i in t.vertices) for t in me.loop_triangles]; own += [k]*len(me.loop_triangles)
bv = BVHTree.FromPolygons(P, T); VS = [[v.co for v in D.objects[n].data.vertices] for n in leafy]; ctr = [sum(v, Vector())/len(v) for v in VS]; zr = [(min(c.z for c in v), max(c.z for c in v)) for v in VS]
fib = [Vector((math.sqrt(1-z*z)*math.cos(i*2.4), math.sqrt(1-z*z)*math.sin(i*2.4), z)) for i in range(40) for z in [1-2*(i+.5)/40]]
def open_sky(q, n): ds = [d for d in fib if d.dot(n) > .1]; return sum(bv.ray_cast(q+n*.02, d, .9)[0] is None for d in ds)/len(ds)
def tone(q, k): lo, hi = R.get(leafy[k], (.5, .98) if zr[k][0] > 3.2 else (.12, .66)); return max(0, min(1, lo+(hi-lo)*(q.z-zr[k][0])/(zr[k][1]-zr[k][0])))
def scatter(gap, rnd):
    A = [(P[b]-P[a]).cross(P[c]-P[a]).length/2 for a, b, c in T]; pts = []; cell = {}
    for i in rnd.choices(range(len(T)), A, k=int(sum(A)/gap**2*9)):
        a, b, c = (P[j] for j in T[i]); u, v = rnd.random(), rnd.random(); u, v = (1-u, 1-v) if u+v > 1 else (u, v); q = a+(b-a)*u+(c-a)*v; n = (b-a).cross(c-a).normalized(); key = tuple(int(math.floor(x/gap)) for x in q)
        if any((q-x).length < gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for x in cell.get((key[0]+dx, key[1]+dy, key[2]+dz), ())): continue
        s = open_sky(q, n)
        if s > .06: cell.setdefault(key, []).append(q); pts.append((q, n, own[i], s))
    return pts
def leaves(name, gap, size, ratio, crossed, mat, col, full_=.95, lift=.13, lean=.38):
    rnd = random.Random(4); vs, fs, us, info, ln, wind = [], [], [], [], [], []
    for k, n in enumerate(leafy):   # the core: simple dark balls that fill the gaps. Its UVs sit on one solid spot of the leaf image
        if not gap and n in ('leaf_mass_1', 'leaf_mass_2', 'leaf_mass_3', 'leaf_mass_4'): continue   # the light tree keeps only the three on the outline
        t = D.objects.new('t', D.objects[n].data.copy()); S.collection.objects.link(t); m = t.modifiers.new('d', 'DECIMATE'); m.ratio = 1 if n == 'twig_leaves' else ratio['mass' in n]; ev = t.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); o = len(vs)
        for v in me.vertices: p = ctr[k]+(v.co-ctr[k])*full_; q = (v.co-ctr[k]).normalized(); vs.append(p); info.append((tone(p, k), .5, open_sky(v.co, q)**1.5*(.45 if crossed else .85), 0)); ln.append(q); wind.append((0, 0, 0))
        for p in me.polygons: fs.append([o+i for i in p.vertices]); us += [SOLID]*len(p.vertices)
        ev.to_mesh_clear(); D.objects.remove(t)
    cards = 0
    for q, n, k, s in (scatter(gap, rnd) if gap else ()):
        small = .6 if leafy[k] == 'twig_leaves' else 1; j, ph = rnd.random(), rnd.random(); a0 = rnd.random()*math.tau; e = n.orthogonal().normalized(); e = Matrix.Rotation(a0, 3, n) @ e; g = n.cross(e); tilt = rnd.uniform(-lean, lean)
        # one card lies on the ball, one stands up: together they look full from the front and give a leafy outline from the side
        for X, Y, up in [(e, (g*math.cos(tilt)+n*math.sin(tilt)).normalized(), lift)]+([(g, (n*.94+e*.34).normalized(), .06)] if crossed else []):
            h = size*small*rnd.uniform(.85, 1.15)/2*(1 if up == lift else .92); a = rnd.random()*math.tau; X, Y = X*math.cos(a)+Y*math.sin(a), Y*math.cos(a)-X*math.sin(a); c = q+n*size*up*small; o = len(vs); fs.append((o, o+1, o+2, o+3)); cards += 1
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = c+X*u*h+Y*v*h; m = ((p-ctr[k]).normalized()*.7+n*.3).normalized(); vs.append(p); us.append(((u+1)/2, (v+1)/2)); info.append((tone(p, k), j, s**1.5, 1)); ln.append(m); wind.append((ph, 1, 0))
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [x for q in us for x in q])
    for nm, ty, dat in (('leaf', 'FLOAT_COLOR', info), ('light_normal', 'FLOAT_VECTOR', ln), ('wind', 'FLOAT_VECTOR', wind)): at = me.attributes.new(nm, ty, 'POINT'); at.data.foreach_set('color' if ty == 'FLOAT_COLOR' else 'vector', [x for q in dat for x in q])
    me.materials.append(mat); me.shade_flat(); o = D.objects.new(name, me); col.objects.link(o); print('LEAVES', name, 'cards', cards, 'triangles', sum(len(p.vertices)-2 for p in me.polygons)); return o
# --- the shader
def shader():
    g = D.node_groups.new('Leaf shader', 'ShaderNodeTree'); I = g.interface; N, W = g.nodes, g.links.new; lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))+(1,)
    for n, t, v in (('Bottom color', 'NodeSocketColor', lin('2F6B35')), ('Middle color', 'NodeSocketColor', lin('62A03C')), ('Top color', 'NodeSocketColor', lin('B4D65A')), ('Difference', 'NodeSocketFloat', .07), ('Sun direction', 'NodeSocketVector', (-.38, -.62, .72)), ('Sun strength', 'NodeSocketFloat', .62), ('Shade', 'NodeSocketFloat', .50), ('Corner shade', 'NodeSocketFloat', .45)): s = I.new_socket(n, in_out='INPUT', socket_type=t); s.default_value = v
    I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); gi.location = (-1300, 0); go.location = (900, 0)
    def math_(op, a, b=None, c=None, clamp=False, at=(0, 0)):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; n.location = at
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: W(x, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, at): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.location = at; W(f, n.inputs[0]); W(a, n.inputs[6]); W(b, n.inputs[7]); return n.outputs[2]
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'leaf'; at.location = (-1300, 500); sp = N.new('ShaderNodeSeparateColor'); sp.location = (-1100, 500); W(at.outputs['Color'], sp.inputs[0]); height, rand, sky = sp.outputs
    # 1 and 2: color by height, every bunch a little different
    t = math_('MULTIPLY_ADD', math_('MULTIPLY_ADD', rand, 2, -1, at=(-900, 420)), gi.outputs['Difference'], height, at=(-700, 420)); c = mix(math_('MULTIPLY', t, 2, clamp=True, at=(-500, 500)), gi.outputs['Bottom color'], gi.outputs['Middle color'], (-300, 500)); c = mix(math_('MULTIPLY_ADD', t, 2, -1, True, (-500, 300)), c, gi.outputs['Top color'], (-100, 400))
    # 3 and 4: sun on the round ball, not on the flat card, and shade where balls meet
    nm = N.new('ShaderNodeAttribute'); nm.attribute_name = 'light_normal'; nm.location = (-1300, -300); vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; vt.location = (-1100, -300); W(nm.outputs['Vector'], vt.inputs[0])
    no = N.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'; no.location = (-1100, -500); W(gi.outputs['Sun direction'], no.inputs[0]); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.location = (-900, -300); W(vt.outputs[0], dt.inputs[0]); W(no.outputs[0], dt.inputs[1])
    sun = math_('MULTIPLY_ADD', math_('MULTIPLY_ADD', dt.outputs['Value'], .62, .38, True, (-700, -300)), gi.outputs['Sun strength'], gi.outputs['Shade'], at=(-500, -300)); corner = math_('SUBTRACT', 1, math_('MULTIPLY', gi.outputs['Corner shade'], math_('SUBTRACT', 1, sky, at=(-700, -550)), at=(-500, -550)), at=(-300, -550))
    # 5: the leaf image. Grey shades the leaves, the see-through part cuts the card
    im = N.new('ShaderNodeTexImage'); im.image = D.images.load(os.path.join(TEX, 'leaf_clump_round.png'), check_existing=True); im.image.filepath = '//textures/leaf_clump_round.png'; im.image.colorspace_settings.name = 'Non-Color'; im.location = (-500, -800); im.name = 'Leaf image'
    grey = N.new('ShaderNodeSeparateColor'); grey.location = (-200, -750); W(im.outputs[0], grey.inputs[0]); k = math_('MULTIPLY', math_('MULTIPLY', sun, corner, at=(-100, -350)), math_('MULTIPLY', grey.outputs[0], 1.34, at=(0, -650)), at=(100, -350)); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.location = (250, 200); W(c, sc.inputs[0]); W(k, sc.inputs['Scale'])
    e = N.new('ShaderNodeEmission'); e.location = (430, 200); W(sc.outputs[0], e.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); tr.location = (430, 60); ms = N.new('ShaderNodeMixShader'); ms.location = (650, 100); W(math_('GREATER_THAN', im.outputs[1], .5, at=(430, -100)), ms.inputs[0]); W(tr.outputs[0], ms.inputs[1]); W(e.outputs[0], ms.inputs[2]); W(ms.outputs[0], go.inputs[0])
    m = D.materials.new('round_tree_a_leaves'); m.surface_render_method = 'DITHERED'; m.diffuse_color = (.13, .35, .05, 1); m.node_tree.nodes.clear(); u = m.node_tree.nodes.new('ShaderNodeGroup'); u.node_tree = g; u.width = 240; u.location = (-300, 0); x = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(u.outputs[0], x.inputs[0]); return m
# --- the wind
def wind():
    g = D.node_groups.new('Leaf wind', 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; N, W = g.nodes, g.links.new; I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    for n, v in (('Wind strength', .05), ('Wind speed', 1.)): s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = v; s.min_value = 0
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); gi, go, sp, tm = (N.new(x) for x in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeSetPosition', 'GeometryNodeInputSceneTime')); at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_VECTOR'; at.inputs[0].default_value = 'wind'; xyz = N.new('ShaderNodeSeparateXYZ'); W(at.outputs[0], xyz.inputs[0]); ps = N.new('GeometryNodeInputPosition'); pz = N.new('ShaderNodeSeparateXYZ'); W(ps.outputs[0], pz.inputs[0])
    def m(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: W(x, n.inputs[i])
        return n.outputs[0]
    sec = m('MULTIPLY', tm.outputs['Seconds'], gi.outputs['Wind speed']); amp = m('MULTIPLY', gi.outputs['Wind strength'], xyz.outputs[1]); own_ = m('MULTIPLY', xyz.outputs[0], math.tau); wave = m('MULTIPLY_ADD', pz.outputs[0], 1.1, m('MULTIPLY', sec, 1.6))   # a slow wave that runs through the crown, and a quick small shake of each bunch
    a = m('SINE', wave); b = m('SINE', m('MULTIPLY_ADD', sec, 3.1, own_)); c = m('SINE', m('MULTIPLY_ADD', sec, 2.3, m('MULTIPLY', own_, 1.7))); v = N.new('ShaderNodeCombineXYZ'); W(m('MULTIPLY', amp, m('MULTIPLY_ADD', b, .45, a)), v.inputs[0]); W(m('MULTIPLY', amp, m('MULTIPLY', c, .45)), v.inputs[1]); W(m('MULTIPLY', amp, m('MULTIPLY', b, .30)), v.inputs[2])
    W(gi.outputs[0], sp.inputs[0]); W(v.outputs[0], sp.inputs['Offset']); W(sp.outputs[0], go.inputs[0])
    for i, n in enumerate(N): n.location = ((i % 6)*200-600, -(i//6)*180)
    return g
import shutil; img = D.images.load(os.path.join(TEX, 'leaf_clump_round.png')); px = np.empty(img.size[0]*img.size[1]*4, np.float32); img.pixels.foreach_get(px); px = px.reshape(img.size[1], img.size[0], 4); n = 24; best = None
for y in range(300, 724, 12):   # a spot inside one leaf that is completely solid and middle grey
    for x in range(300, 724, 12):
        b = px[y-n//2:y+n//2, x-n//2:x+n//2]; q = b[..., 3].min() > .99 and (b[..., 0].std(), abs(b[..., 0].mean()-.74))
        if q and q[0] < .01 and (best is None or q[1] < best[0]): best = (q[1], (x/img.size[0], y/img.size[1]))
SOLID = best[1]; print('SOLID spot', SOLID); D.images.remove(img)
mat, wn = shader(), wind(); full = D.objects['round_tree_a']; lite = D.objects['round_tree_a_light']
# --- the trunk side around the knot hole was cut badly: five points instead of six, and one triangle ran across the hole. Rebuild the ring between the hole and the corners of that side
k = D.objects['knot_hole'].data; cap = min((p for p in k.polygons if len(p.vertices) == 6), key=lambda p: p.area); n = cap.normal.copy(); c = cap.center.copy(); e = n.orthogonal().normalized(); g = n.cross(e); tr = names.index('trunk')
for o in (full, D.objects['trunk']):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); lay = bm.faces.layers.int.get('part'); lu = bm.loops.layers.uv.active; flat = lambda v: (v.co-c)-n*(v.co-c).dot(n); mine = [f for f in bm.faces if not lay or f[lay] == tr]
    hole = {v for f in mine for v in f.verts if flat(v).length < .09 and .02 < (v.co-c).dot(n) < .12}; bad = [f for f in mine if any(v in hole for v in f.verts)]; outer = {v for f in bad for v in f.verts}-hole; print('KNOT', o.name, 'hole points', len(hole), 'corners', len(outer), 'faces', len(bad)); assert len(outer) == 4
    if lu: A = np.array([[*l.vert.co, 1] for f in bad for l in f.loops]); M = np.linalg.lstsq(A, np.array([l[lu].uv[:] for f in bad for l in f.loops]), rcond=None)[0]
    rim = sorted(k.vertices, key=lambda v: flat(v).length); r1, r2 = rim[6:12], rim[12:18]; pn = sum((f.normal for f in bad if f.normal.dot(n) > .9), Vector()).normalized(); po = sum((v.co for v in outer), Vector())/4   # six new points under the middle of the rim, on the trunk surface
    turn = lambda v: math.atan2((v.co-c).dot(g), (v.co-c).dot(e)) % math.tau; newp = []
    for a, b in zip(sorted(r1, key=turn), sorted(r2, key=turn)): q = (a.co+b.co)/2; newp.append(q-n*((q-po).dot(pn)/n.dot(pn)))
    mid = sum(newp, Vector())/6; ang = lambda v: math.atan2((v.co-mid).dot(g), (v.co-mid).dot(e)) % math.tau; os_ = sorted(outer, key=ang); bmesh.ops.delete(bm, geom=bad, context='FACES_ONLY'); [bm.verts.remove(v) for v in hole]; hs = sorted((bm.verts.new(q) for q in newp), key=ang); new = []; H_ = [ang(v) for v in hs]; Q = [ang(v) for v in os_]; gap_ = lambda a, b: abs((a-b+math.pi) % math.tau-math.pi)
    apex = [min(range(4), key=lambda q: gap_(Q[q], H_[i]+((H_[(i+1) % 6]-H_[i]) % math.tau)/2)) for i in range(6)]; steps = 0   # every hole edge joins the corner in its own direction
    for i in range(6):
        a, b = apex[i], apex[(i+1) % 6]; new.append((hs[i], os_[a], hs[(i+1) % 6]))
        while a != b: new.append((os_[a], os_[(a+1) % 4], hs[(i+1) % 6])); a = (a+1) % 4; steps += 1
    assert steps == 4, steps
    for t in new:
        f = bm.faces.new(t); f.normal_update()
        if f.normal.dot(n) < 0: f.normal_flip()
        if lay: f[lay] = tr
        for l in f.loops:
            if lu: l[lu].uv = np.array([*l.vert.co, 1])@M
    for x in [x for x in bm.edges if not x.link_faces]: bm.edges.remove(x)
    bm.to_mesh(me); bm.free(); me.shade_flat()
# --- wood only
def wood(o, name, size, margin):
    o.name = o.data.name = name; me = o.data; bm = bmesh.new(); bm.from_mesh(me); lay = bm.faces.layers.int['part']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if isleaf(names[f[lay]])], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    part = [x.value for x in me.attributes['part'].data]; U = me.uv_layers.active.data   # each side of the trunk, branches and twig is cut at its bends, so no strip lies in a curve
    for p in me.polygons:
        n = names[part[p.index]]
        if len(p.vertices) != 4 or not (n in ('trunk', 'twig') or n in ('left_branch', 'right_branch') or n.startswith('root')): continue
        q = [me.vertices[me.loops[l].vertex_index].co for l in p.loop_indices]; mids = [(q[i]+q[(i+1) % 4])/2 for i in range(4)]; long = max((mids[2]-mids[0], mids[3]-mids[1]), key=lambda v: v.length).normalized(); side = p.normal.cross(long)
        for l, c in zip(p.loop_indices, q): U[l].uv = (c.dot(long)+20*(p.index+1), c.dot(side))
    uv.even_detail(me); uv.pack(o, margin, True); me = o.data; o.hide_set(False); ao = bake_ao(o, size); me = o.data; me.calc_loop_triangles(); U = np.array([l.uv[:] for l in me.uv_layers.active.data]); V = np.array([v.co[:] for v in me.vertices]); pos = np.zeros((size, size, 3), np.float32); poly = np.full((size, size), -1, np.int32)
    for t in me.loop_triangles:
        q = U[list(t.loops)]*size; c = V[list(t.vertices)]; a = np.maximum(np.floor(q.min(0)).astype(int)-1, 0); b = np.minimum(np.ceil(q.max(0)).astype(int)+1, size); X, Y = np.meshgrid(np.arange(a[0], b[0])+.5, np.arange(a[1], b[1])+.5); d = (q[1, 0]-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(q[1, 1]-q[0, 1])
        if abs(d) < 1e-9: continue
        w1 = ((X-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(Y-q[0, 1]))/d; w2 = ((q[1, 0]-q[0, 0])*(Y-q[0, 1])-(X-q[0, 0])*(q[1, 1]-q[0, 1]))/d; s = (slice(a[1], b[1]), slice(a[0], b[0])); m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1+w2 <= 1+1e-6); pos[s][m] = (c[0]+w1[..., None]*(c[1]-c[0])+w2[..., None]*(c[2]-c[0]))[m]; poly[s][m] = t.polygon_index
    np.savez(os.path.join(os.path.dirname(OUT), name+'.npz'), pos=pos, poly=poly, ao=ao, part=[x.value for x in me.attributes['part'].data], fresh=[x.value for x in me.attributes['fresh'].data], nrm=[p.normal[:] for p in me.polygons], names=names, V=np.concatenate([[v.co[:] for v in D.objects[n].data.vertices] if n in D.objects else np.zeros((1, 3)) for n in names]), vp=np.concatenate([[i]*(len(D.objects[n].data.vertices) if n in D.objects else 1) for i, n in enumerate(names)]))
    m = D.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15; i = D.images.new(name+'_basecolor.png', 8, 8); i.source = 'FILE'; i.filepath = f'//textures/{name}_basecolor.png'; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; t.location = (-400, 200); m.node_tree.links.new(t.outputs[0], b.inputs[0]); me.materials.clear(); me.materials.append(m); print('WOOD', name, 'triangles', sum(len(p.vertices)-2 for p in me.polygons), '| image used %.0f%%' % (100*(poly >= 0).mean()))
old = [m for m in D.materials if m.name in ('round_tree_a', 'round_tree_a_light')]
wood(full, 'round_tree_a_wood', 2048, .005); lc = D.collections['round_tree_a_light']; vl = bpy.context.view_layer.layer_collection.children; vl[lc.name].hide_viewport = False; lc.hide_render = False; bpy.context.view_layer.update(); wood(lite, 'round_tree_a_light_wood', 512, .012)
for m in old: D.materials.remove(m)
for i in list(D.images):
    if re.match(r'round_tree_a_(light_)?(basecolor|normal|roughness_metallic)', i.name): D.images.remove(i)
a = leaves('round_tree_a_leaves', .235, .56, (.55, .4), True, mat, D.collections['round_tree_a']); b = leaves('round_tree_a_light_leaves', 0, 0, (.5, .3), False, mat, lc, 1.07)
for o in (a, b): md = o.modifiers.new('Leaf wind', 'NODES'); md.node_group = wn
vl[lc.name].hide_viewport = True; lc.hide_render = True; S.frame_start, S.frame_end, S.render.fps = 1, 240, 24
for x in bpy.context.view_layer.objects: x.select_set(False)
bpy.context.view_layer.objects.active = full; bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
