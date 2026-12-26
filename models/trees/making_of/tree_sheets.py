"""The reference drawings of all trees: one sheet and nine single views for every tree and season. Same layout and ink style as round tree A.
python tree_sheets.py round_tree_b            all seasons of one tree
python tree_sheets.py round_tree_b winter     one season.   SHEET_OUT=folder writes everything there instead of the tree's references folder
The shapes come from tree_recipes.py, the ink style from the game-ready-model skill, scripts/ink.py."""
import sys, os, math, tempfile, re, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.expanduser('~/.claude/skills/game-ready-model/scripts')]
from ink import Drawing, BG, INK
from tree_kit import *
from tree_recipes import T, shape
import sheet_text as TX
IMG = os.path.join(HERE, '..', 'leaf_shader', 'images'); RED, SOFT = (178, 64, 44), (125, 120, 112)
F = lambda n, b=True: ImageFont.truetype('C:/Windows/Fonts/'+('ARIALNB.TTF' if b else 'segoeui.ttf'), n)
hexc = lambda h: tuple(int(h[j:j+2], 16) for j in (0, 2, 4)); soft = lambda h, k: tuple(int(255-(255-x)*k) for x in hexc(h))
def look(name, season):
    P = TX.palette(name, season, T[name]); t = {C1: (246, 200, 208), C2: (250, 219, 110), FALLEN: (240, 172, 104), MAIN: (253, 224, 190), SNOW: (226, 238, 248), MOSS: (196, 214, 160), DRY: (226, 200, 160), SHROOM: (240, 190, 140), FRESH: (250, 228, 190)}
    if season == 'spring': t[C1] = soft(T[name].get('bloom', 'F4A9BE'), .62) if name != 'round_tree_b' else (255, 232, 158)   # white blossoms would not show on white paper
    if season == 'autumn': t[MAIN], t[C2], t[C1], t[FALLEN] = (soft(h, k) for h, k in zip(P['autumn'], (.46, .62, .66, .60)))
    return P, t
class Sheet:
    def __init__(s, name, season):
        s.name, s.season = name, season; s.S = shape(name, season); s.R = shape(name, season, True); S = s.S; s.V, s.F, s.P, s.C = S['V'], S['F'], S['part'], S['card']; s.names = S['names']; s.tints = look(name, season)[1]; s.ix = np.arange(len(s.F)); s.leafy = np.isin(s.C, (CORE, CARD, BLOOM, FROND)).any()
        p = [s.V[[v for f, c in zip(s.F, s.C) if c not in (CARD, BLOOM, HEAP, FROND, GROUND) for v in f]]]; g = {}
        for k in (CARD, BLOOM, FROND):   # the real outline: only the solid parts of the pictures count
            for f in s.ix[s.C == k]:
                n = s.picof(f)
                if n not in g: im = np.asarray(Image.open(f'{IMG}/{n}.png'))[..., 3] > 127; g[n] = (im, [(a, b) for a in np.linspace(.02, .98, 18) for b in np.linspace(.02, .98, 18)])
                im, gr = g[n]; q = s.V[s.F[f]]; u = S['uv'][f]; p.append(np.array([q[0]+a*(q[1]-q[0])+b*(q[3]-q[0]) for a, b in gr if im[int((1-(u[0, 1]+a*(u[1, 1]-u[0, 1])+b*(u[3, 1]-u[0, 1])))*1023), int((u[0, 0]+a*(u[1, 0]-u[0, 0])+b*(u[3, 0]-u[0, 0]))*1023)]]).reshape(-1, 3))
        p = np.concatenate(p); s.lo, s.hi = p.min(0), p.max(0); s.lo[2] = 0; s.size = s.hi-s.lo; allp = s.V[[v for f in s.F for v in f]]; a, b = np.minimum(allp.min(0), s.lo), np.maximum(allp.max(0), s.hi); s.c = (s.lo+s.hi)/2; s.big = max(s.size.max(), 2*max(abs(a[0]-s.c[0]), abs(b[0]-s.c[0]))*.98, 2*max(abs(a[1]-s.c[1]), abs(b[1]-s.c[1]))*.98)*1.10
        s.fc = np.array([s.V[f].mean(0) for f in s.F]); s.fn = np.array([un(np.cross(s.V[f[1]]-s.V[f[0]], s.V[f[2]]-s.V[f[0]])) if len(f) > 2 else (0, 0, 1) for f in s.F]); s.persp = s.big*2.9; s.jobs()
    def picof(s, f): return ('tassel' if s.names[s.P[f]] == 'tassel' else 'blossom_clump') if s.C[f] == BLOOM else s.S['pic']
    def drawing(s, kind):
        S = s.S; C = s.C
        if kind == 'far': R = s.R; return Drawing(R['V'], R['F'], R['part'], R['tone'], (), dict(face=np.isin(R['card'], (CARD, BLOOM, FROND)), uv=R['uv'], normal=R['N'], soft=R['card'] == FROND, image=f"{IMG}/{S['pic']}.png") if (R['card'] == FROND).any() else None, s.tints)
        pick = {'tree': C >= 0, 'wood': ((C == 0) | (C == PAINT)) & (S['tone'] != SNOW) & ~np.isin(s.P, [i for i, n in enumerate(s.names) if 'leaf' in n and 'sprout' not in n]), 'cores': ((C == CORE) | (C == 0) | (C == PAINT)), 'snow': np.ones(len(C), bool), 'map': ~((C == CARD) & np.isin(S['tone'], (PAPER, MAIN))), 'noground': ~np.isin(C, (GROUND, HEAP))}
        if kind.startswith('only:'): want = [int(x) for x in kind[5:].split(',')]; keep = np.isin(s.ix, want)
        else: keep = pick[kind]
        ix = s.ix[keep]; pics = sorted({s.picof(f) for f in ix if C[f] in (CARD, BLOOM, HEAP, FROND)}); N = S['N'][ix]; mk = S['marks'] if not kind.startswith('only') else ()
        P = s.P.copy()
        if 'hang' in S['info']: f = s.ix[P == s.names.index('tassel')]; P[f] = np.repeat([s.names.index(n) for n in S['info']['hang']], 2)   # a tassel belongs to the ball it hangs from
        return Drawing(s.V, [s.F[f] for f in ix], P[ix], S['tone'][ix], mk, dict(face=np.isin(C[ix], (CARD, BLOOM, HEAP, FROND)), uv=S['uv'][ix], normal=N, soft_w=4.4 if s.name.startswith('pine') else 2.6, soft=np.isin(C[ix], (FROND,)) | (s.name.startswith('pine') & (C[ix] == CARD)) | (s.P[ix] == (s.names.index('tassel') if 'tassel' in s.names else -1)), image=[f'{IMG}/{n}.png' for n in pics], pick=np.array([pics.index(s.picof(f)) if C[f] in (CARD, BLOOM, HEAP, FROND) else 0 for f in ix])) if pics else None, s.tints)
    # ------------------------------------------------ where to look
    def faces(s, part): r = re.compile(part); k = [i for i, n in enumerate(s.names) if r.fullmatch(n)]; return s.ix[np.isin(s.P, k)]
    def box(s, part):   # middle, outward direction and size of a part
        f = s.faces(part)
        if not len(f): return None
        one = [i for i in f if s.P[i] == s.P[f[0]]]; f = np.array(one); p = s.V[[v for i in f for v in s.F[i]]]; return (p.min(0)+p.max(0))/2, p.max(0)-p.min(0), f
    def jobs(s):
        S4, S3, Z = (1440, 1440), (1240, 1240), (760, 560); C = tuple(s.c[:2])+(s.size[2]/2,); B = s.big; A_ = s.persp; s.J = {'front': (0, 0, S4, B, C), 'right': (90, 0, S4, B, C), 'back': (180, 0, S4, B, C), 'left': (270, 0, S4, B, C), 'top': (0, 90, S4, B, C)}
        wide = B*(1.16 if np.isin(s.C, (GROUND,)).any() or s.name[:4] in ('dead', 'stum', 'log_') or s.name in ('round_tree_c', 'pine_tree_b') else 1.07)
        solid = s.V[[v for f, k in zip(s.F, s.C) if k not in (CARD, BLOOM, HEAP) for v in f]]-np.array(C)
        def fit(a, up):   # nothing may be cut off at the edge
            a, e = math.radians(a), math.radians(up); D = A(math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)); r = A(math.cos(a), math.sin(a), 0); f = A_/(A_-solid@D); return 2.07*max(np.abs(solid@r*f).max(), np.abs(solid@np.cross(D, r)*f).max())
        wide = max([wide]+[fit(a, 22) for a in (35, 145, 215, 325)])
        for n, a in (('angle_front_right', 35), ('angle_back_right', 145), ('angle_back_left', 215), ('angle_front_left', 325)): s.J[n] = (a, 22, S3, wide, C, A_)
        s.pa = (325, 20, (900, 900), max(B*(1.16 if s.name[:4] != 'log_' else 1.42), fit(325, 20)), C, A_); s.J['_parts'] = s.pa; m = TX.middle(s.name, s.season, T[s.name]); s.mid = m; s.J['_mid'] = (m[3] if len(m) > 3 else 25, m[4] if len(m) > 4 else 14, S3, wide*.99, C, A_, 1.1, m[0]); s.cap = []
        for i, (cap, sel, turn, up, across, *kind) in enumerate(TX.details(s)): s.J[f'_d{i+1}'] = (turn, up, Z, across, tuple(sel), max(A_, across*4) if across > 2 else 14, float(np.clip(1.75-.16*across, 1.0, 1.7)), kind[0] if kind else 'tree'); s.cap.append(cap)
    def path(s, n): return f'{s.tmp()}/{n}.png' if n[0] == '_' else f'{s.out()}/{s.file()}_{n}.jpg'
    def file(s): return s.name+('' if s.season == 'summer' else '_'+s.season)
    def out(s): d = os.environ.get('SHEET_OUT') or os.path.join(HERE, '..', s.name, *([] if s.season == 'summer' else [s.season]), 'references'); os.makedirs(d, exist_ok=True); return d
    def tmp(s): d = os.path.join(tempfile.gettempdir(), 'tree_sheets', s.file()); os.makedirs(d, exist_ok=True); return d
    def draw(s, n):
        j = s.J[n]; k = j[7] if len(j) > 7 else 'tree'; d = s.drawing(k); im, pr = d.view(*j[:5], persp=j[5] if len(j) > 5 else 0, line=j[6] if len(j) > 6 else 1.25)
        if k.startswith('only:') and len(k.split(',')) < 4:
            dr = ImageDraw.Draw(im)
            for f in map(int, k[5:].split(',')):
                if s.C[f] in (CARD, BLOOM, HEAP): dr.line([pr(s.V[v]) for v in s.F[f]+s.F[f][:1]], fill=RED, width=3)
        im.save(s.path(n), quality=93); return n
    def labels(s):
        """a point on every named part that can really be seen in the picture of the parts"""
        turn, up, (w, h), across, tg, A_ = s.pa; d = s.drawing('tree'); a, e = math.radians(turn), math.radians(up); D = A(math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)); r = A(math.cos(a), math.sin(a), 0); u = np.cross(D, r); q = d.V-np.array(tg); f = A_/(A_-q@D); k = w/across; zb, ib, _ = d.raster(w/2+q@r*f*k, h/2-q@u*f*k, f, w, h, ~d.card | (np.abs(d.flat@D) > .22)); out = []
        from scipy.ndimage import distance_transform_edt
        pt = np.where(ib >= 0, s.P[ib], -1); tn = np.where(ib >= 0, s.S['tone'][ib], -1)
        for text, part, *tone in TX.labels(s.name, s.season, T[s.name]):
            rx = re.compile(part); ks = [i for i, n in enumerate(s.names) if rx.fullmatch(n)]; best = None
            for k_ in ks:
                m = pt == k_
                if tone: m &= tn == tone[0]
                if m.sum() < 12: continue
                t = distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; i = np.unravel_index(t.argmax(), t.shape)
                if best is None or t[i] > best[0]: best = (t[i], i[1], i[0])
            if best: out.append((text, best[1]/w, best[2]/h))
        return out[:10]
    def sheet(s):
        I = {n: Image.open(s.path(n)).convert('RGB') for n in s.J}; X = 2400; im = Image.new('RGB', (X, 4840), BG); d = ImageDraw.Draw(im); S = s.S; W, DP, H = s.size; info = T[s.name]; P = look(s.name, s.season)[0]
        def text(x, y, t, n, c=INK, b=True, a='la'): d.text((x, y), t, font=F(n, b), fill=c, anchor=a)
        def head(x, y, t, x1): text(x, y, t, 38); d.line([x, y+48, x1, y+48], fill=INK, width=2)
        def put(n, x, y, z): q = I[n]; im.paste(q.resize((z, round(z*q.height/q.width)), Image.LANCZOS), (x, y))
        def hbar(x0, x1, y, t): d.line([x0, y, x1, y], fill=RED, width=3); [d.line([x, y-9, x, y+9], fill=RED, width=3) for x in (x0, x1)]; text((x0+x1)/2, y+12, t, 27, RED, a='ma')
        def vbar(x, y0, y1, t, a='rm'): d.line([x, y0, x, y1], fill=RED, width=3); [d.line([x-9, y, x+9, y], fill=RED, width=3) for y in (y0, y1)]; text(x+(-14 if a == 'rm' else 14), (y0+y1)/2, t, 27, RED, a=a)
        text(50, 34, info['title']+TX.SUFFIX[s.season], 72); text(X-50, 64, 'Modeling reference sketch', 32, SOFT, False, 'ra')
        head(50, 132, 'STRAIGHT VIEWS (SAME SCALE)', X-50); z = 575; k = z/s.big; y = 192; g = y+z/2+H/2*k
        for i, n in enumerate(('front', 'right', 'back', 'left')): put(n, 85+i*575, y, z)
        x = 85+z/2; gb = g+24; hbar(x-W*k/2, x+W*k/2, gb, f'{W:.1f} m'); vbar(max(105, x-W*k/2-26), g-H*k, g, f'{H:.1f} m'); x += 575; hbar(x-DP*k/2, x+DP*k/2, gb, f'{DP:.1f} m')
        ty = max(gb+58, y+z*.5+110)
        for i, n in enumerate(('front', 'right', 'back', 'left')): text(85+i*575+z/2, min(ty, 836), n.upper(), 32, a='ma')
        y = 890; head(50, y, 'ANGLED VIEWS', X-50)
        for i, (n, t) in enumerate((('angle_front_right', 'FRONT + RIGHT'), ('angle_back_right', 'BACK + RIGHT'), ('angle_back_left', 'BACK + LEFT'), ('angle_front_left', 'FRONT + LEFT'))): put(n, 60+i*575, y+56, 575); text(60+i*575+285, y+640, t, 32, a='ma')
        y = 1600; head(50, y, 'TOP', 640); put('top', 45, y+90, 600); text(345, y+710, 'FRONT IS DOWN', 26, SOFT, a='ma'); head(690, y, s.mid[1], 1490); put('_mid', 740, y+62, 690); text(1090, y+752, s.mid[2], 28, SOFT, False, 'ma')
        head(1540, y, 'PARTS', X-50); X0, Y0, z = 1595, y+75, 700; put('_parts', X0, Y0, z); L = s.labels()
        L = sorted(L, key=lambda l: l[1]); half = (len(L)+1)//2
        for side, Q in ((0, sorted(L[:half], key=lambda l: l[2])), (1, sorted(L[half:], key=lambda l: l[2]))):   # sorted by height, so no two lines cross
            ys = [Y0+q[2]*z for q in Q]
            for _ in range(200):
                for i in range(len(ys)-1):
                    if ys[i+1]-ys[i] < 58: c = (58-(ys[i+1]-ys[i]))/2; ys[i] -= c; ys[i+1] += c
                ys = [min(max(v, Y0+20), Y0+z-10) for v in ys]
            for (t, a, b), ly in zip(Q, ys): a, b = X0+a*z, Y0+b*z; w = F(29).getlength(t); lx = 1545 if side == 0 else X-50; e = lx+w+10 if side == 0 else lx-w-10; d.line([a, b, e, ly], fill=RED, width=3); d.ellipse([a-7, b-7, a+7, b+7], fill=RED); d.rectangle([min(lx, e), ly-18, max(lx, e), ly+18], fill=BG); text(lx, ly, t, 29, RED, a='lm' if side == 0 else 'rm')
        y = 2430; head(50, y, 'DETAILS', X-50)
        for i, t in enumerate(s.cap): x = 50+i % 4*580; yy = y+70+i//4*490; put(f'_d{i+1}', x, yy, 560); d.rectangle([x, yy, x+560, yy+412], outline=INK, width=4); text(x+280, yy+424, t, 30, a='ma')
        y = 4000; head(50, y, TX.ROWS[s.season], 1060); head(1120, y, 'BUILD ORDER', X-50)
        for i, (n, t) in enumerate(TX.rows(s)[:9]): text(60, y+66+i*45, n, 30); text(270, y+64+i*45, t, 28, b=False)
        for i, t in enumerate(TX.order(s.name, s.season, info, s)): x = 1120+(i % 2)*620; yy = y+72+(i//2)*78; d.rounded_rectangle([x, yy, x+610, yy+62], 10, outline=INK, width=3); text(x+24, yy+31, f'{i+1}. {t}', 32, a='lm')
        y = 4500; head(50, y, 'COLORS', X-50)
        for i, (h, t) in enumerate(P['swatch'][:8]): x = 50+i*290; d.rounded_rectangle([x, y+66, x+270, y+140], 10, fill=hexc(h), outline=INK, width=3); text(x+135, y+148, t, 28, a='ma')
        a, b = TX.notes(s); text(50, 4702, a, 28, b=False); text(50, 4742, b, 28, b=False); text(50, 4790, 'Our own design.', 27, SOFT, False)
        im.save(f'{s.out()}/{s.file()}_sheet.jpg', quality=93); print(s.file(), 'size', np.round(s.size, 1), 'near', tris(S), 'far', tris(s.R), flush=True)
_c = {}
def work(a):
    n, se, v = a
    if (n, se) not in _c: _c.clear(); _c[n, se] = Sheet(n, se)
    return _c[n, se].draw(v)
def main():
    names = [a for a in sys.argv[1:] if a in T]; se = [a for a in sys.argv[1:] if a in TX.SUFFIX]; only = [a for a in sys.argv[1:] if a not in T and a not in TX.SUFFIX]
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 4))) as ex:
        for n in names:
            for x in T[n]['seasons']:
                if se and x not in se: continue
                t = time.time(); s = Sheet(n, x); list(ex.map(work, [(n, x, v) for v in sorted(only or s.J, key=lambda v: v[0] == '_')])); s.sheet(); print(round(time.time()-t), 's', flush=True)
if __name__ == '__main__': main()
