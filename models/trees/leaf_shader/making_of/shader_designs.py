"""Pictures of the leaf shader designs on round tree A. The light on the leaves is computed here with the same simple formula the real shader will use, so the pictures show what a game can show.
blender -b --factory-startup LOOKS.blend --python shader_designs.py -- IMAGES_FOLDER WOOD_TEXTURE OUT_FOLDER 1|2|3|4"""
import bpy, sys, math, random, re
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
IMG, WOOD, OUT, KIND = sys.argv[-4:]; S = bpy.context.scene; D = bpy.data; names = list(S['part_names']); tree = D.objects['round_tree_a']; rnd = random.Random(4)
leafy = [n for n in names if 'ball' in n or 'mass' in n or n == 'twig_leaves']; R = {'big_ball': (.3, 1), 'left_ball': (.08, .74), 'right_ball': (.12, .8), 'front_ball': (.05, .68), 'back_ball': (.05, .68), 'twig_leaves': (.12, .45)}
lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)]; STOPS = [lin('2F6B35'), lin('62A03C'), lin('B4D65A')]; SUN = Vector((-.38, -.62, .72)).normalized()
def ramp(t): t = max(0, min(1, t))*2; i = min(1, int(t)); return [a+(b-a)*(t-i) for a, b in zip(STOPS[i], STOPS[i+1])]
P, T, own = [], [], []
for k, n in enumerate(leafy):
    me = D.objects[n].data; me.calc_loop_triangles(); o = len(P); P += [v.co.copy() for v in me.vertices]; T += [tuple(o+i for i in t.vertices) for t in me.loop_triangles]; own += [k]*len(me.loop_triangles)
bv = BVHTree.FromPolygons(P, T); ctr = [sum((v.co for v in D.objects[n].data.vertices), Vector())/len(D.objects[n].data.vertices) for n in leafy]; zr = [(min(v.co.z for v in D.objects[n].data.vertices), max(v.co.z for v in D.objects[n].data.vertices)) for n in leafy]
fib = [Vector((math.sqrt(1-z*z)*math.cos(i*2.4), math.sqrt(1-z*z)*math.sin(i*2.4), z)) for i in range(40) for z in [1-2*(i+.5)/40]]
def buried(q, k):   # inside another ball?
    c, n, i, d = bv.find_nearest(q); return any((q-c2).length < 0 for c2 in ctr)
def open_sky(q, n): ds = [d for d in fib if d.dot(n) > .1]; return sum(bv.ray_cast(q+n*.02, d, .9)[0] is None for d in ds)/len(ds)
def light(n, ao, bands=0):
    l = max(0, n.dot(SUN)*.62+.38); l = l if not bands else math.floor(l*bands+.5)/bands; return (.50+.62*l)*(.55+.45*ao)
def tone(q, k): lo, hi = R.get(leafy[k], (.5, .98) if zr[k][0] > 3.2 else (.12, .66)); return lo+(hi-lo)*(q.z-zr[k][0])/(zr[k][1]-zr[k][0])
def scatter(gap):   # even random points on the part of the balls that can be seen
    A = [(P[b]-P[a]).cross(P[c]-P[a]).length/2 for a, b, c in T]; pts = []; cell = {}; picks = rnd.choices(range(len(T)), A, k=int(sum(A)/gap**2*9))
    for i in picks:
        a, b, c = (P[j] for j in T[i]); u, v = rnd.random(), rnd.random(); u, v = (1-u, 1-v) if u+v > 1 else (u, v); q = a+(b-a)*u+(c-a)*v; n = (b-a).cross(c-a).normalized(); key = tuple(int(math.floor(x/gap)) for x in q)
        if any((q-x).length < gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for x in cell.get((key[0]+dx, key[1]+dy, key[2]+dz), ())): continue
        s = open_sky(q, n)
        if s > .04: cell.setdefault(key, []).append(q); pts.append((q, n, own[i], s))
    return pts
def mesh(name, vs, fs, cols, uvs, mat):
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [x for q in uvs for x in q]); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', [x for q in cols for x in (*q, 1)]); me.materials.append(mat); o = D.objects.new(name, me); S.collection.objects.link(o); return o
def material(image=None):   # color from the mesh, times the grey leaf image, cut out by its alpha
    m = D.materials.new('leaf'); N, W = m.node_tree.nodes, m.node_tree.links.new; N.clear(); out = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; W(c.outputs[0], e.inputs[0])
    if image:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); cut = N.new('ShaderNodeMath'); cut.operation = 'GREATER_THAN'; W(cut.outputs[0], mx.inputs[0]); W(tr.outputs[0], mx.inputs[1]); W(e.outputs[0], mx.inputs[2]); W(mx.outputs[0], out.inputs[0])
    if image:
        t = N.new('ShaderNodeTexImage'); t.image = D.images.load(f'{IMG}/{image}.png', check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = 1.34; sp = N.new('ShaderNodeSeparateColor'); W(t.outputs[0], sp.inputs[0]); W(sp.outputs[0], g.inputs[0]); W(c.outputs[0], k.inputs[0]); W(g.outputs[0], k.inputs['Scale']); W(k.outputs[0], e.inputs[0]); W(t.outputs[1], cut.inputs[0]); cut.inputs[1].default_value = .5
    else: W(e.outputs[0], out.inputs[0])
    return m
def core(dark, bands=0, facets=True):   # the balls themselves, under the leaves
    vs, fs, cs, us = [], [], [], []
    for t, k in zip(T, own):
        q = [P[i] for i in t]; n = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); o = len(vs); vs += q; fs.append((o, o+1, o+2))
        for p in q: m = n if facets else (p-ctr[k]).normalized(); s = open_sky(p*.98+(q[0]+q[1]+q[2])/3*.02, n); l = light(m, s, bands)*dark; cs.append([x*l for x in ramp(tone(p, k))]); us.append((0, 0))
    return mesh('core', vs, fs, cs, us, material())
def cards(pts, size, image, cam, bands=0):   # 1 and 3: every bunch turns to the camera. Light comes from the round ball, so all bunches together look like one soft ball
    vs, fs, cs, us = [], [], [], []
    for q, n, k, s in pts:
        r = random.Random(hash(tuple(round(x, 4) for x in q))); view = (cam-q).normalized(); side = view.cross(Vector((0, 0, 1))).normalized(); up = side.cross(view); a = r.random()*math.tau; X = side*math.cos(a)+up*math.sin(a); Y = -side*math.sin(a)+up*math.cos(a); h = size*r.uniform(.8, 1.15)/2*(.55 if leafy[k] == 'twig_leaves' else 1); c = q+n*size*.10+view*size*.18; o = len(vs); fs.append((o, o+1, o+2, o+3)); j = r.uniform(-.07, .07)
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = c+X*u*h+Y*v*h; m = ((p-ctr[k]).normalized()*.7+n*.3).normalized(); l = light(n if bands else m, s**1.5, bands); vs.append(p); us.append(((u+1)/2, (v+1)/2)); cs.append([x*l for x in ramp(tone(q if bands else p, k)+j*(1.6 if bands else 1))])
    return mesh('cards', vs, fs, cs, us, material(image))
def shingles(pts, size):   # 2: single leaves that lie over each other like roof tiles and keep the flat faces
    vs, fs, cs, us = [], [], [], []
    for q, n, k, s in pts:
        d = Vector((0, 0, -1)); d = d-n*d.dot(n); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) if d.length < .3 else d; d = (d-n*d.dot(n)).normalized(); d = Matrix.Rotation(rnd.uniform(-.45, .45), 3, n) @ d; w = n.cross(d); L = size*rnd.uniform(.85, 1.2)*(.7 if leafy[k] == 'twig_leaves' else 1); tip = (d*.93+n*.34).normalized(); o = len(vs); fs.append((o, o+1, o+2, o+3)); b = q-d*L*.35+n*.012; j = rnd.uniform(-.12, .12); m = (n+d*-.12).normalized()
        for u, v in ((-.5, 0), (.5, 0), (.5, 1), (-.5, 1)): p = b+w*u*L+tip*v*L; l = light(m, s, 4)*(.72+.34*v); vs.append(p); us.append((u+.5, 1-v)); cs.append([x*l for x in ramp(tone(q, k)+j)])
    return mesh('shingles', vs, fs, cs, us, material('leaf_single'))
# --- wood with the look from the board (B), leaves of the old model off
import bmesh; bm = bmesh.new(); bm.from_mesh(tree.data); lay = bm.faces.layers.int['part']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f[lay]] in leafy or re.fullmatch(r'leaf_\d+', names[f[lay]])], context='FACES'); bm.to_mesh(tree.data); bm.free()
m = D.materials.new('wood_look'); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(WOOD); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15; m.node_tree.links.new(t.outputs[0], b.inputs[0]); tree.data.materials.clear(); tree.data.materials.append(m)
for x in D.objects: x.hide_render = x != tree
S.render.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.use_denoising = False; S.cycles.transparent_max_bounces = 64; S.cycles.max_bounces = 3; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = True
S.cycles.device = 'GPU'; S.view_settings.view_transform = 'Standard'; w = S.world = D.worlds.new('w'); g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (.62, .68, .76, 1); g.inputs[1].default_value = .75
l = D.lights.new('s', 'SUN'); l.energy = 2.7; l.angle = .1; q = D.objects.new('s', l); S.collection.objects.link(q); q.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler(); c = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(c); S.camera = c; S.render.resolution_x = S.render.resolution_y = 760; tris = 0
if KIND in '123': pts = scatter({'1': .21, '2': .135, '3': .27}[KIND])
for i, (a, f, lens) in enumerate((((0, 0, 2.2), (3.2, -9.2, 3.0), 68), ((.35, -.7, 2.75), (.9, -4.3, 2.7), 60))):
    f, a = Vector(f), Vector(a); c.location = f; c.data.lens = lens; c.rotation_euler = (a-f).to_track_quat('-Z', 'Y').to_euler()
    if KIND in '13' and i: [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('cards')]
    if KIND == '1': o = cards(pts, .56, 'leaf_clump_round', f); tris = 2*len(o.data.polygons); (core(.62, facets=False) if not i else None)
    if KIND == '2' and not i: o = shingles(pts, .25); tris = 2*len(o.data.polygons); core(.6, 4)
    if KIND == '3': o = cards(pts, .74, 'leaf_clump_cut', f, 5); tris = 2*len(o.data.polygons); (core(.6, 5) if not i else None)
    if KIND == '4' and not i: core(1, 5); tris = 0
    S.render.filepath = f'{OUT}/s{KIND}{i}.png'; bpy.ops.render.render(write_still=True)
print('SHADER', KIND, 'extra triangles', tris)
