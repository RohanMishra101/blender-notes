"""Writes the web files of one tree, all seasons: finished models, separate parts, cover, wood picture, UV drawing, edges, numbers. The .blend files are never saved.
blender -b --factory-startup --python export_app.py -- TREE OUT_FOLDER SLUG TURN [SHAPE.json]     (the shape comes from export_shape.py, round tree A has its parts in the .blend)
The colors of the leaf, blossom and snow shader are worked out here for every corner. The site only adds the leaf picture and the wind (app/viewer.js)."""
import bpy, sys, os, json, math, re, struct
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TREES = os.path.dirname(HERE); D = bpy.data
TREE, OUT, SLUG, TURN, *more = sys.argv[sys.argv.index('--')+1:]; os.makedirs(OUT, exist_ok=True)
lin = lambda h: np.array([((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)])
SUN = np.array([-.38, -.62, .72]); SUN /= np.linalg.norm(SUN); clip = lambda x: np.clip(x, 0, 1); mix = lambda f, a, b: a+(b-a)*np.asarray(f)[:, None]
up = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)   # Blender to glTF

class Glb:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)])
    def view(s, data, **k):
        while len(s.b) % 4: s.b.append(0)
        s.j['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(data), **k)); s.b += data; return len(s.j['bufferViews'])-1
    def acc(s, a, comp, kind, norm=False, target=34962):
        a = np.ascontiguousarray(a); w = a.shape[1] if a.ndim > 1 else 1; size = a.itemsize*w; pad = -size % 4 if target == 34962 else 0
        raw = a if not pad else np.concatenate([a.view(np.uint8).reshape(len(a), -1), np.zeros((len(a), pad), np.uint8)], 1); k = dict(target=target, **(dict(byteStride=size+pad) if target == 34962 else {}))
        x = dict(bufferView=s.view(raw.tobytes(), **k), componentType=comp, count=len(a), type=kind)
        if norm: x['normalized'] = True
        if comp == 5126 and kind == 'VEC3': x.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        s.j['accessors'].append(x); return len(s.j['accessors'])-1
    def material(s, **k): s.j['materials'].append(k); return len(s.j['materials'])-1
    def picture(s, file): s.j['images'].append(dict(bufferView=s.view(open(file, 'rb').read()), mimeType='image/webp')); s.j['textures'].append(dict(source=len(s.j['images'])-1, sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(s.j['images'])-1)))); s.j['extensionsUsed'] = s.j.get('extensionsUsed', [])+['EXT_texture_webp']; return len(s.j['textures'])-1
    def prim(s, mat, P, N, uv=None, col=None, wind=None, plain=False):
        """P, N, uv, col, wind: one row per corner, three corners per triangle. Equal corners are stored once"""
        rows = [np.asarray(P, np.float32), np.asarray(N, np.float32) if plain else (np.asarray(N)*127).round().astype(np.int8)]   # plain: stages.js reads the parts as simple lists of numbers
        if uv is not None: rows.append(np.asarray(uv, np.float32))
        if col is not None: rows.append((clip(np.asarray(col)/2)*65535).round().astype(np.uint16))
        if wind is not None: rows.append(np.asarray(wind, np.float32))
        key = np.concatenate([r.view(np.uint8).reshape(len(P), -1) for r in rows], 1); key = np.ascontiguousarray(key).view(np.dtype((np.void, key.shape[1]))).ravel(); _, first, inv = np.unique(key, return_index=True, return_inverse=True); o = np.argsort(first); rank = np.empty_like(o); rank[o] = np.arange(len(o)); first = first[o]; it = iter(rows); A = dict(POSITION=s.acc(next(it)[first], 5126, 'VEC3'), NORMAL=s.acc(next(it)[first], *((5126, 'VEC3') if plain else (5120, 'VEC3', True))))
        if uv is not None: A['TEXCOORD_0'] = s.acc(next(it)[first], 5126, 'VEC2')
        if col is not None: A['COLOR_0'] = s.acc(next(it)[first], 5123, 'VEC3', True)
        if wind is not None: A['_WIND'] = s.acc(next(it)[first], 5126, 'VEC3')
        assert len(first) < 65535; return dict(attributes=A, indices=s.acc(rank[inv.ravel()].astype(np.uint16), 5123, 'SCALAR', target=34963), material=mat)
    def node(s, name, prims): s.j['meshes'].append(dict(primitives=prims)); s.j['nodes'].append(dict(name=name, mesh=len(s.j['meshes'])-1)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def save(s, file):
        s.j['buffers'] = [dict(byteLength=len(s.b))]; j = {k: v for k, v in s.j.items() if v != []}
        if any('KHR_materials_unlit' in m.get('extensions', {}) for m in j['materials']): j.setdefault('extensionsUsed', []).append('KHR_materials_unlit')
        j.setdefault('extensionsUsed', []).append('KHR_mesh_quantization'); t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); b = bytes(s.b)+b'\0'*(-len(s.b) % 4); open(file, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(b))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(b), b'BIN\0')+b)

def group_inputs(m): u = next((n for n in m.node_tree.nodes if n.type == 'GROUP'), None); return {i.name: (np.array(i.default_value[:3]) if hasattr(i.default_value, '__len__') else i.default_value) for i in u.inputs} if u else None
def corners(o):
    me = o.data; me.calc_loop_triangles(); T = me.loop_triangles; L = np.array([t.loops[:] for t in T]).ravel(); v = np.array([t.vertices[:] for t in T]).ravel(); f = np.repeat([t.polygon_index for t in T], 3)
    V = np.array([x.co[:] for x in me.vertices]) @ np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation); N = np.array([p.normal[:] for p in me.polygons]); uv = np.array([x.uv[:] for x in me.uv_layers[0].data])[L] if me.uv_layers else None
    if uv is not None: uv = np.stack([uv[:, 0], 1-uv[:, 1]], 1)
    return V[v], N[f], uv, v, f
def light(g, ln, sky): return (clip(ln@SUN*.62+.38)*g['Sun strength']+g['Shade'])*(1-g['Corner shade']*(1-sky))
hexes = lambda c: [round(float(x), 5) for x in c]

def finished(col, file, wood_webp):
    """the finished tree. wood: lit, with its picture. All other surfaces carry their own light, as in Blender"""
    G = Glb(); unlit = dict(extensions=dict(KHR_materials_unlit={}), doubleSided=True); order = {'wood': 0, 'leaves': 1, 'blossoms': 2, 'snow': 3, 'ground': 4, 'petals': 5}
    for o in sorted((o for o in col.objects if o.type == 'MESH'), key=lambda o: order[o.name.rsplit('_', 1)[1]]):
        kind = o.name.rsplit('_', 1)[1]; P, N, uv, v, f = corners(o); m = o.data.materials[0]; g = group_inputs(m); P, N3 = up(P), up(N); at = o.data.attributes; mod = o.modifiers.get('Soft wind'); x = {}
        if mod: k = next(s.identifier for s in mod.node_group.interface.items_tree if s.name == 'Sway'); x['sway'] = round(float(getattr(mod.properties.inputs, k).value), 4)
        w = np.array([d.vector[:] for d in at['wind'].data])[v] if 'wind' in at else None
        if w is not None: w = np.stack([w[:, 0], w[:, 1], np.ones(len(w))], 1)
        if not mod: w = None
        if kind == 'wood': G.node('wood', [G.prim(G.material(name='wood', extras=dict(x, kind='wood'), pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.picture(wood_webp)), metallicFactor=0, roughnessFactor=.9)), P, N3, uv, None, w)]); continue
        if kind == 'snow':
            q = N@SUN; c = mix(clip((q+.25)/.8), g['Shade color'], g['Snow color']); c = mix(clip((q-.6)/.4), c, g['Sun color']); G.node('snow', [G.prim(G.material(name='snow', extras=dict(x, kind='snow'), **unlit), P, N3, None, c, w)]); continue
        l = np.array([d.color[:] for d in at['leaf'].data])[v]; ln = np.array([d.vector[:] for d in at['light_normal'].data])[v]; lit = light(g, ln, l[:, 2]); card = l[:, 3] > .5
        if 'Blossom color' in g:
            t = (l[:, 1]-.5)*2*g['Difference']+.86*3.1-2.1; c = mix(clip(t*2-1), mix(clip(t*2), g['Shade color'], g['Blossom color']), g['Light color'])*lit[:, None]
            pic = 'tassel' if any(i.name.startswith('tassel') for i in D.images if i.users) else 'blossom_clump'; look = dict(picture=pic, colors=[hexes(g[k]) for k in ('Shade color', 'Blossom color', 'Light color', 'Flower middle')], difference=round(float(g['Difference']), 4)); on = np.stack([lit, l[:, 1]*2, lit*0], 1)
        else:
            t = (l[:, 1]*2-1)*g['Difference']+l[:, 0]; c = mix(clip(t*2-1), mix(clip(t*2), g['Bottom color'], g['Middle color']), g['Top color'])
            if 'First group' in g and 'group' in at:
                gr = np.array([d.value for d in at['group'].data])[f]
                for k, n in ((1, 'First group'), (2, 'Second group')): q = abs(gr-k) < .1; c[q] = (g[n]*(l[:, 1]*.3+.84)[:, None])[q]
            c = c*lit[:, None]*1.34; on = c.copy(); c = c*.74; pic = next(os.path.splitext(i.name)[0] for i in D.images if i.users and re.match('leaf_clump|needle|palm', i.name)); look = dict(picture=pic)
        pick = lambda q, *a: [None if y is None else y[q] for y in a]
        if (~card).any(): p_, n_, c_, w_ = pick(~card, P, N3, c, w); G.node('core' if kind == 'leaves' else kind, [G.prim(G.material(name=kind+'_solid', extras=dict(x, kind='solid'), **unlit), p_, n_, None, c_, w_)])
        if card.any(): p_, n_, u_, c_, w_ = pick(card, P, N3, uv, on, w); G.node('cards' if kind == 'leaves' else kind+'_cards', [G.prim(G.material(name=kind+'_cards', extras=dict(x, kind='cards', **look), **unlit), p_, n_, u_, c_, w_)])
    G.save(file)

def separate(file, shape):
    """every part by itself, in plain colors. They slide apart on the site"""
    G = Glb(); tones = {}; TONE = {1: 'A57A59', 2: '3B2A20', 12: 'E3BE8A', 11: 'D98E4A', 9: '6E9A3C', 10: 'C29A5B'}; names = []
    def tone(key, h, rough, two=False):
        if key not in tones: tones[key] = G.material(name=key, pbrMetallicRoughness=dict(baseColorFactor=[*lin(h).tolist(), 1], metallicFactor=0, roughnessFactor=rough), **(dict(doubleSided=True) if two else {}))
        return tones[key]
    def put(name, groups):
        pr = []
        for m, tris in groups.items(): P = np.array(tris).reshape(-1, 3); n = np.cross(P[1::3]-P[::3], P[2::3]-P[::3]); l = np.linalg.norm(n, axis=1); P, n = P.reshape(-1, 3, 3)[l > 1e-10].reshape(-1, 3), (n[l > 1e-10]/l[l > 1e-10, None]); pr.append(G.prim(m, up(P), up(np.repeat(n, 3, 0)), plain=True))
        G.node(name, pr); names.append(name)
    if shape:
        Z = json.load(open(shape)); S = Z['near']; V = np.array(S['V']); leaf = Z['colors']['leaf']; fam = Z['family']; bark = {'dead': leaf[0], 'palm': 'A07B57'}.get(fam, leaf[0] if fam in ('log', 'stump') else 'E2DCCF' if Z['kind'] == 'birch' else 'A57A59'); parts = {}
        balls = [i for i, c in enumerate(S['card']) if c == 1]; zs = V[[x for i in balls for x in S['F'][i]], 2] if balls else V[:, 2]; lo, hi = zs.min(), zs.max(); mid = {}
        for f, p, t, c in zip(S['F'], S['part'], S['tone'], S['card']):
            if c not in (0, 1, 9): continue
            nm = re.sub(r'\W+', '_', S['names'][p]); green = c in (1, 9) or (fam == 'palm' and t in (0, 10)) or t == 9
            if green and t not in (9, 10): z = mid.setdefault(p, np.mean([V[i, 2] for q, r in zip(S['F'], S['part']) if r == p for i in q])); k = clip((z-lo)/(hi-lo)); h = [int(leaf[1][i:i+2], 16)*(1-abs(2*k-1))+int(leaf[0 if k < .5 else 2][i:i+2], 16)*abs(2*k-1) for i in (0, 2, 4)]; q = ''.join(f'{int(x):02X}' for x in h); m = tone('leaf '+q, q, .8, True)
            elif t in (9, 10): m = tone(f't{t}', TONE[t], .8, True)
            else: h = 'F3E6CF' if t == 0 and 'mushroom' in nm else bark if t in (0, 1) else '6B4A33' if t == 2 and nm == 'trunk' else TONE[t]; m = tone(h, '6E4A33' if nm == 'coconut' else h, .9) if nm != 'coconut' else tone('nut', '6E4A33', .9)
            for i in range(1, len(f)-1): parts.setdefault(nm, {}).setdefault(m, []).append(V[[f[0], f[i], f[i+1]]])
        for n, g in parts.items(): put(n, g)
    else:   # round tree A keeps its parts in a hidden collection
        for o in D.objects:
            if o.type != 'MESH' or o.name.startswith('round_tree') or o.name == 'twig_leaves': continue
            P, _, _, _, f = corners(o); ball = bool(re.search('ball|mass', o.name)); g = {}; k = clip((P[:, 2].mean()-1.7)/2.6); q = [int('2F6B35'[i:i+2], 16)*(1-k)+int('7FC447'[i:i+2], 16)*k for i in (0, 2, 4)]
            for t, i in zip(P.reshape(-1, 3, 3), f[::3]):
                mt = o.data.materials[o.data.polygons[i].material_index].name if o.data.materials else ''
                g.setdefault(tone('leaf '+o.name, ''.join(f'{int(x):02X}' for x in q), .8, True) if ball else tone('3B2A20', '3B2A20', .9) if o.name == 'knot_hole' and re.search('dark|hole', mt) else tone('E3BE8A', 'E3BE8A', .9) if re.search('fresh|broken|light', mt) else tone('A57A59', 'A57A59', .9), []).append(t)
            put(o.name, g)
    G.save(file); return names

def webp(img, to, side, q=84):
    c = img.copy(); k = min(1, side/max(c.size)); k < 1 and c.scale(round(c.size[0]*k), round(c.size[1]*k)); c.filepath_raw = to; c.file_format = 'WEBP'; c.save(quality=q); D.images.remove(c)
def view(objs, lo, hi, file, w=1200, h=900, turn=float(TURN), e=16):
    S = D.scenes.new('site'); bpy.context.window.scene = S; [S.collection.objects.link(o) for o in objs]; [setattr(o, 'hide_render', False) for o in objs]; c = Vector(((lo+hi)/2).tolist()); R = float(np.linalg.norm(hi-lo))/2; a, e = math.radians(turn), math.radians(e); cam = D.objects.new('cam', D.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
    d = R/math.sin(math.radians(15))*1.1; way = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); cam.location = c+way*d; cam.rotation_euler = way.to_track_quat('Z', 'Y').to_euler(); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(30); cam.data.clip_end = d*10
    for at, power, col in (((-1.1, -1.5, 1.9), 2.7, (1, .95, .9)), ((2, 2, 1), 1., (.8, .88, 1))): s = D.objects.new('sun', D.lights.new('sun', 'SUN')); s.data.energy = power; s.data.color = col; s.data.angle = .15; s.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(s)
    S.world = D.worlds.new('w'); bg = next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.45, .45, .45, 1); r = S.render; r.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 32; r.film_transparent = True; r.resolution_x, r.resolution_y = w, h; S.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'WEBP'; r.image_settings.color_mode = 'RGBA'; r.image_settings.quality = 86; r.filepath = file; bpy.ops.render.render(write_still=True)

near = lambda n: [o for o in D.collections[n].objects if o.type == 'MESH']
tris = lambda col: sum(len(p.vertices)-2 for o in D.collections[col].objects if o.type == 'MESH' for p in o.data.polygons)
info = dict(seasons={}); jobs = [('summer', TREE, f'{TREES}/{TREE}/{TREE}.blend')]+[(s, f'{TREE}_{s}', f'{TREES}/{TREE}/{s}/{TREE}_{s}.blend') for s in ('spring', 'autumn', 'winter', 'snow')]
for season, name, file in jobs:
    if not os.path.exists(file): continue
    bpy.ops.wm.open_mainfile(filepath=file); lc = bpy.context.view_layer.layer_collection.children
    for c in lc: c.exclude = False; c.hide_viewport = False
    bpy.context.view_layer.update(); O = near(name); wood = D.objects[name+'_wood']; bn = next(n for n in wood.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); tmp = f'{OUT}/_wood.webp'; webp(bn.image, tmp, 1024)
    os.makedirs(f'{OUT}/seasons', exist_ok=True); finished(D.collections[name], f'{OUT}/{SLUG}.glb' if season == 'summer' else f'{OUT}/seasons/{season}.glb', tmp); info['seasons'][season] = [tris(name), tris(name+'_light')]
    if season == 'summer':
        os.makedirs(f'{OUT}/stages', exist_ok=True); os.makedirs(f'{OUT}/textures', exist_ok=True); os.replace(tmp, f'{OUT}/textures/{SLUG}-wood.webp'); info['parts'] = separate(f'{OUT}/stages/parts.glb', more[0] if more else None)
        V, E, n = [], [], 0; m = dict(verts=0, edges=0, faces=0, tris=0, quads=0, triangles=0, ngons=0); q = []
        for o in O:
            me = o.data; v = np.array([x.co[:] for x in me.vertices]); e = np.array([x.vertices[:] for x in me.edges]); V.append(v); E.append(e+n); n += len(v); k = np.array([len(p.vertices) for p in me.polygons]); m['verts'] += len(v); m['edges'] += len(e); m['faces'] += len(k); m['tris'] += int((k-2).sum()); m['quads'] += int((k == 4).sum()); m['triangles'] += int((k == 3).sum()); m['ngons'] += int((k > 4).sum())
            q.append(dict(name=re.sub(TREE+'_', '', o.name).capitalize(), size=[round(float(x), 3) for x in np.ptp(v, 0)], faces=len(k), modifiers=[]))
        V = np.concatenate(V); lo, hi = V.min(0), V.max(0); open(f'{OUT}/wire.bin', 'wb').write(up(V).astype('<f4').tobytes()+np.concatenate(E).astype('<u4').tobytes())
        u = wood.data.uv_layers[0].data; d = ''.join('M'+'L'.join('%.1f %.1f' % (u[i].uv[0]*512, 512-u[i].uv[1]*512) for i in p.loop_indices)+'z' for p in wood.data.polygons); open(f'{OUT}/uv.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><path fill="#e87d1e" fill-opacity=".18" stroke="#e87d1e" stroke-width=".8" d="{d}"/></svg>')
        pics = sorted({os.path.splitext(i.name)[0] for i in D.images if i.users and re.match('leaf_clump|needle|palm', i.name)}); tx = [dict(name=bn.image.name, use=['Bark' if 'log' not in TREE and 'stump' not in TREE else 'Wood'], size=list(bn.image.size), file=f'textures/{SLUG}-wood.webp')]+[dict(name=p, use=['Needle picture' if 'needle' in p else 'Leaf picture'], size=[1024, 1024], file=f'../../leaves/{p}.webp') for p in pics]
        mats = [dict(name=x) for x in ['Wood']+(['Leaves'] if pics else [])]; mats[0]['color'] = None
        det = dict(blender=bpy.app.version_string, size=[round(float(x), 3) for x in hi-lo], mesh=m, smooth=0.0, far=tris(name+'_light'), objects=q, materials=mats, textures=tx, uv=dict(objects=1, of=1, file='uv.svg'), wire=dict(verts=len(V), edges=int(sum(len(x) for x in E)))); info['wood'] = [round(float(x), 2) for x in hi-lo]
        view(O, lo, hi, f'{OUT}/cover.webp')
    else: view(O, lo, hi, f'{OUT}/stages/{season}.webp', 800, 600)
    if os.path.exists(tmp): os.remove(tmp)
det['seasons'] = {k: v[0] for k, v in info['seasons'].items()}; json.dump(det, open(f'{OUT}/details.json', 'w'), indent=1)
# pictures of the parts, for browsers without 3D
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/stages/parts.glb'); objs = [o for o in D.objects if o.type == 'MESH']
view(objs, lo, hi, f'{OUT}/stages/parts.webp', 800, 600)
json.dump(info, open(f'{OUT}/_info.json', 'w')); print('@@done', TREE, info['seasons'], len(info['parts']), 'parts')
