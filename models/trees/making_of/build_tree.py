"""Builds one finished tree from its approved drawing shape: wood, leaves, blossoms, fallen leaves, snow, far-away version, soft wind.
blender -b ../round_tree_a/round_tree_a.blend --python build_tree.py -- SKILL_SCRIPTS SHAPE.json NAME OUT.blend [SUMMER.json SUMMER.blend]     (the .json files come from export_shape.py)
The round tree A file is only the start: it brings the soft wind, the leaf shader and the empties for the reference pictures.
With SUMMER the wood is taken from the finished summer tree when it has the same shape, so both seasons share one bark picture. The leaf pictures lie in leaf_shader/images for all trees."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[sys.argv.index('--')+1:]; TOOLS, SHAPE, NAME, OUT = ARG[:4]; sys.dont_write_bytecode = True; sys.path += [TOOLS, HERE, os.path.join(HERE, '..', 'round_tree_a', 'making_of')]; import bpy, uv_tools; from build_kit import *; from tree_paint import bake_ao
Z = json.load(open(SHAPE)); C, fam, season = Z['colors'], Z['family'], Z['season']; TEX = os.path.join(os.path.dirname(OUT), 'textures'); PIC = os.path.join(HERE, '..', 'leaf_shader', 'images'); D.node_groups['Soft wind'].use_fake_user = D.node_groups['Leaf shader'].use_fake_user = True
sway = None if fam not in ('round', 'tall', 'pine', 'palm') else .06 if season in ('winter', 'snow') else .09
for c in [c for c in D.collections if c.name != 'references']:
    for o in list(c.objects): D.objects.remove(o)
    D.collections.remove(c)
for m in list(D.materials): D.materials.remove(m)
bpy.context.view_layer.update(); SC = bpy.context.scene; vl = bpy.context.view_layer.layer_collection.children
WOODY = (WOOD, DARK, FRESH, 9, 11)+(() if fam == 'palm' else (0,)); iswood = lambda S: [([round(x, 4) for i in f for x in S['V'][i]], t) for f, t, c in zip(S['F'], S['tone'], S['card']) if (not c and t in WOODY) or c == 8]
for S in (Z['near'], Z['far']):   # the small new leaves on a stump get an underside, so every leaf is a closed thin shape
    if 'sprout leaf' in S['names']:
        k = S['names'].index('sprout leaf'); I = [i for i, p in enumerate(S['part']) if p == k]
        for i, j in zip(I[::2], I[1::2]):
            a, b, c = S['F'][i]; d = S['F'][j][2]; q = [np.array(S['V'][v]) for v in (a, b, c)]; b, d = (b, d) if np.cross(q[1]-q[0], q[2]-q[0])[2] > 0 else (d, b); m = len(S['V']); S['V'].append(((q[0]+q[2])/2-[0, 0, .014]).tolist()); S['F'][i], S['F'][j] = [a, b, c], [a, c, d]
            for f in ([b, a, m], [c, b, m], [a, d, m], [d, c, m]): S['F'].append(f); [S[x].append(S[x][i]) for x in ('part', 'tone', 'card', 'N', 'uv')]
share = len(ARG) > 4 and all(iswood(Z[k]) == iswood(json.load(open(ARG[4]))[k]) for k in ('near', 'far')); base = NAME.replace('_'+season, ''); leaf = None
if share:
    with D.libraries.load(ARG[5], link=False) as (a, b): b.objects = [base+'_wood', base+'_light_wood']
g = D.node_groups['Leaf shader']; pic = Z['near']['pic']; has = any(c in (1, 2, 9) for c in Z['near']['card'])
if has:
    picture(g.nodes['Leaf image'], os.path.join(PIC, pic+'.png')); flat_balls(g); k = {}; l = C['leaf']
    if season == 'autumn': color_groups(g, C['first'], C['second'])
    elif fam == 'palm': color_groups(g, C['dry'], C['dry'])
    leaf = leaf_material(NAME+'_leaves', g, *l, l[1]); u = next(x for x in leaf.node_tree.nodes if x.type == 'GROUP')
    for a, b in (('First group', C['first'] or C['dry']), ('Second group', C['second'] or C['dry'])):
        if a in u.inputs and b: u.inputs[a].default_value = lin(b)
if C['bloom']: dark = {'round_tree_b': 'D9B45A', 'round_tree_c': 'A3315A', 'tall_tree_a': '8E63C2'}.get(base, C['bloom'][0]); bloom = blossom_material(NAME+'_blossoms', os.path.join(PIC, ('tassel' if C['tassel'] else 'blossom_clump')+'.png'), *C['bloom'][:2], C['bloom'][2] if not C['tassel'] else ''.join(f'{int(a*.72+b*.28):02X}' for a, b in zip(bytes.fromhex(C['bloom'][1]), bytes.fromhex(C['bloom'][2]))), dark)
size = {'stump': 1024}.get(fam, 2048) if base != 'pine_tree_d' else 1024; paint = patches(Z['near']); crown = None
for k, x, px, margin in (('near', '', size, .0035 if size > 1024 else .005), ('far', '_light', 512 if fam != 'stump' else 256, .005 if fam != 'stump' else .010)):
    S = Z[k]; col = D.collections.new(NAME+x); SC.collection.children.link(col); wn = NAME+x+'_wood'
    if share:
        w = D.objects[base+x+'_wood']; col.objects.link(w); w.name = w.data.name = wn; w.data.materials[0].name = wn
    else:
        w = solid(wn, S, lambda t: t in WOODY, col, uv_tools); bpy.context.view_layer.update(); along_uvs(w, S, uv_tools, margin); bark(w, S, px, TEX, Z['kind'], bake_ao, paint, k == 'far')
    if SNOW in S['tone']: s = solid(NAME+x+'_snow', S, lambda t: t == SNOW, col, uv_tools, w); bpy.context.view_layer.update(); faceted_uvs(s, uv_tools, .008); s.data.materials.append(D.materials.get(NAME+'_snow') or snow_material(NAME+'_snow')); has and attrs(s.data, wind=('FLOAT_VECTOR', 'POINT', [(0, 0, 0)]*len(s.data.vertices)))
    if has:
        c = Crown(S, crown)
        if fam == 'palm': X = c.fronds()
        else: X = c.core((.45 if fam != 'pine' else .12) if k == 'near' else .85, .14 if fam == 'pine' and k == 'near' else 0); X = join(X, c.cards(CARD)) if k == 'near' else X
        o = leaf_object(NAME+x+'_leaves', X, col, leaf); bpy.context.view_layer.update()
        if any(l[3] < .5 for l in X[3]): ball_uvs(o, 1. if k == 'near' else 0., uv_tools)
        if BLOOM in S['card']: X = c.cards(BLOOM); leaf_object(NAME+x+'_blossoms', X, col, bloom)
        if k == 'far' and C['bloom'] and not C['tassel']: far_blossoms(NAME+x+'_blossoms', c, crown, col, bloom)
        crown = c
    fl = [f for f, q in zip(S['F'], S['card']) if q == 4]
    if fl:
        V = np.array(S['V']); hp = [f for f, q in zip(S['F'], S['card']) if q == 7]; gm = bloom if season == 'spring' else leaf_material(NAME+'_ground', g, *C['fallen'], C['fallen'][1], Difference=.12); ground(NAME+x+('_petals' if season == 'spring' else '_ground'), V, fl, V, hp, col, gm)
    for o in col.objects:
        for a in ('part', 'tone'): o.data.attributes.remove(o.data.attributes[a]) if a in o.data.attributes else None
        if sway and not o.name.endswith(('_ground', '_petals')): wind(o, sway)
        elif not sway:
            for m in list(o.modifiers): o.modifiers.remove(m)
    col.hide_render = k == 'far'; vl[col.name].hide_viewport = k == 'far'
references(NAME, Z['center'])
for r in D.objects:
    if r.type == 'EMPTY': r.empty_display_size = Z['across']
up = '//../' if season == 'summer' else '//../../'
for i in D.images:
    if i.name.endswith('_basecolor.png'): i.filepath = ('//../textures/' if share else '//textures/')+i.name
    elif os.path.basename(i.filepath) in os.listdir(PIC): i.filepath = up+'leaf_shader/images/'+os.path.basename(i.filepath)
for x in bpy.context.view_layer.objects: x.select_set(False)
bpy.context.view_layer.objects.active = D.objects[NAME+'_wood']; D.node_groups['Soft wind'].use_fake_user = g.use_fake_user = False
for m in D.node_groups:
    if m.name.startswith('Soft wind.'): m.user_remap(D.node_groups['Soft wind'])
D.orphans_purge(do_recursive=True)
for i in D.images:
    if 'leaf_shader' in i.filepath: i.name = os.path.basename(i.filepath)
if 'part_names' in SC: del SC['part_names']
print('SHARED' if share else 'OWN', 'wood'); print('NEAR', count(D.collections[NAME])); print('LIGHT', count(D.collections[NAME+'_light'])); print('materials', [m.name for m in D.materials], 'groups', [x.name for x in D.node_groups], [(i.name, i.filepath) for i in D.images if 'references' not in i.filepath]); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
