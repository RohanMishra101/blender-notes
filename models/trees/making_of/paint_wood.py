"""Paints the wood picture of any tree: the approved bark of round tree A (look 9 in round_tree_a/making_of/wood_looks_paint.py), now also for pale birch, grey dead wood, palm rings,
logs that lie on the ground, year rings, flat moss, mushrooms and hollow insides. Everything is computed in 3D, so no seams show.
python paint_wood.py WOOD.npz INFO.json OUT.png      (build_kit.bark() writes the two input files and starts this)"""
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
d = np.load(sys.argv[1]); I = json.load(open(sys.argv[2])); size = int(d['size']); on = d['on']; P = d['P'].astype(np.float32); F = d['F']; ao = np.clip(d['ao'], 0, 1); tone = d['tone'][F]; pt = d['part'][F]; N = d['nrm'].astype(np.float32)[F]; names = I['names']; kind = I['kind']
PAPER, WOOD, DARK, SNOW, MOSS, SHROOM, FRESH = 0, 1, 2, 8, 9, 11, 12; fresh = tone == FRESH; shroom = np.array([n.startswith(('mushroom', 'shelf')) for n in names])[pt]
hx = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], np.float32); G = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32); un = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def nz(p):
    i = np.floor(p).astype(np.int32); f = (p-i).astype(np.float32); f = f*f*(3-2*f); r = 0
    for c in range(8): o = [c & 1, c >> 1 & 1, c >> 2 & 1]; r = r+G[(i[:, 0]+o[0]) % 64, (i[:, 1]+o[1]) % 64, (i[:, 2]+o[2]) % 64]*np.prod([f[:, k] if o[k] else 1-f[:, k] for k in range(3)], 0)
    return r
# ---- the direction of the wood at every pixel: L = place in the wood (across, across, along), S T AX = the same three directions in the world. It bends with the branch
L = np.zeros_like(P); S = np.zeros_like(P); T = np.zeros_like(P); AX = np.zeros_like(P); SEG = np.zeros(len(P), np.float32); base = np.array(I['foot'], np.float32)
def frames(Q):
    D = np.array([un(un(Q[min(i+1, len(Q)-1)]-Q[i])+un(Q[i]-Q[max(i-1, 0)])) for i in range(len(Q))]); s = un(np.cross(D[0], (.13, 1, .07))); out = []
    for v in D: s = un(s-v*(s@v)); out.append(s)
    return D, np.array(out)
for i, n in enumerate(names):
    h = np.where(pt == i)[0]
    if not len(h): continue
    tb = I['tubes'].get(n, []); off = 0 if n == 'trunk' else i*3.7
    if tb:
        best = np.full(len(h), 9e9, np.float32); p = P[h]
        for j, t in enumerate(tb):
            Q = np.array(t['P'], np.float32); D, s0 = frames(Q); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
            for k in range(len(Q)-1):
                v = Q[k+1]-Q[k]; raw = (p-Q[k])@v/max(v@v, 1e-9); u = np.clip(raw, 0, 1); e = np.linalg.norm(p-Q[k]-u[:, None]*v, axis=1)-t['R'][k]*(1-u)-t['R'][k+1]*u; m = e < best-1e-5
                if not m.any(): continue
                best[m] = e[m]; w = u[m][:, None]; a = un(D[k]*(1-w)+D[k+1]*w); s = s0[k]*(1-w)+s0[k+1]*w; s = un(s-a*(s*a).sum(1, keepdims=True)); q = np.cross(a, s); r = p[m]-Q[k]-w*v; g = h[m]
                L[g] = np.c_[(r*s).sum(1), (r*q).sum(1), cum[k]+raw[m].clip(-.5, 1.5)*(cum[k+1]-cum[k])]+[off+j*2.3]*3; S[g], T[g], AX[g] = s, q, a; SEG[g] = k+u[m]
    else:
        q = d['V'][d['vp'] == i]; ce = q.mean(0); a = np.linalg.svd(q-ce)[2][0] if len(q) > 3 else np.array([0, 0, 1.]); a = un(a if a[2] >= 0 else -a).astype(np.float32)
        if n in I['on']: a = np.array(I['on'][n], np.float32)   # knot holes go along the wood they sit on
        s = un(np.cross(a, (.13, 1, .07))); q = np.cross(a, s); r = P[h]-ce; L[h] = np.c_[r@s, r@q, r@a]+off; S[h], T[h], AX[h] = s, q, a
hole = np.zeros(len(P), np.float32)
for n, v in I['knots'].items():
    h = np.where(pt == names.index(n))[0]; v = np.array(v)
    if not len(h): continue
    c = v.mean(0); na = un(v[:6].mean(0)-v[18:].mean(0)); o = v[:6]-v[:6].mean(0); o = o-np.outer(o@na, na); mj = np.array(I['on'][n]); mj = un(mj-na*(mj@na)); mi = np.cross(mj, na); k = np.hypot(o@mi, o@mj/1.3).mean()/.10; o = P[h]-c; o = o-np.outer(o@na, na); rr = np.hypot(o@mi, o@mj/1.25)/k
    deep = (P[h]-v[18:].mean(0))@na; hole[h] = np.maximum(1-sm(.049, .055, rr), (rr < .062)*(1-sm(.078, .086, deep/k)))
al = lambda stretch: L*np.array([1, 1, 1/stretch], np.float32)
def cells(size_, stretch, wob, seed):
    """bark plates: distance to the nearest gap measured on the surface, a number per plate, which side of the plate this is (light from the upper left)"""
    p = al(stretch); q = al(3)*9; p = p+wob*size_*(np.c_[nz(q+3), nz(q+21), nz(q+40)]-.5); u = np.unique(np.floor(p[::3]/size_).astype(np.int32), axis=0); nb = np.stack(np.meshgrid(*[(-1, 0, 1)]*3, indexing='ij'), -1).reshape(-1, 3); g = (np.unique((u[:, None]+nb).reshape(-1, 3), axis=0)+.5)*size_
    g = g+np.random.default_rng(seed).uniform(-.45, .45, g.shape)*size_; D, J = cKDTree(g).query(p, k=2, workers=2); w = np.linalg.norm(g[J[:, 1]]-g[J[:, 0]], axis=1); e = p-g[J[:, 0]]; side = ((e[:, :1]*S+e[:, 1:2]*T+e[:, 2:]*AX)@np.array([-.45, -.45, .75], np.float32))/size_; gap = (D[:, 1]**2-D[:, 0]**2)/(2*w)
    u = (g[J[:, 1]]-g[J[:, 0]])/w[:, None]; u = u[:, :1]*S+u[:, 1:2]*T+u[:, 2:]*AX/stretch; u = u-(u*N).sum(1, keepdims=True)*N; gap = gap/np.maximum(np.linalg.norm(u, axis=1), .02); return gap.astype(np.float32), np.random.default_rng(seed+1).random(len(g))[J[:, 0]].astype(np.float32), np.clip(side, -1, 1).astype(np.float32)
edge = np.full(len(P), 9, np.float32); order = np.argsort(F, kind='stable'); st = np.searchsorted(F[order], np.arange(len(d['part'])+1))
for (a, b), f in zip(d['E'], d['EF']):   # painted light edges
    h = order[st[f]:st[f+1]]; v = b-a; t = np.clip((P[h]-a)@v/(v@v), 0, 1); edge[h] = np.minimum(edge[h], np.linalg.norm(P[h]-a-t[:, None]*v, axis=1))
mix = lambda a, b, t: a+(b-a)*np.reshape(t, (-1, 1))
def ramp(t, *c): t = np.clip(t, 0, 1)*(len(c)-1); i = np.minimum(t.astype(int), len(c)-2); K = np.array([hx(x) for x in c]); return mix(K[i], K[i+1], t-i)
soft = .6*nz(al(2.5)*7)+.4*nz(P*3+9); foot = (1-sm(0, .55, P[:, 2])) if kind != 'log' else np.zeros(len(P), np.float32); streak = nz(al(9)*34); g, k, s = cells(.075, 8, .8, 14); t = .56+.24*(k-.5)*.55+.36*(soft-.5)+.10*s*.55-.10*foot; line = .62*.55*(1-sm(0, .009, g)); rim = (1-sm(.2, 1, edge/(.013*(.4+1.2*nz(P*14+7)))))*sm(.25, .6, nz(P*8+2))
LOOK = dict(brown=(('6A4937', '8A6248', 'A57A59', 'BC936D'), '553A2D', 'D2AC82'), grey=(('5C534C', '776E65', '8E857B', 'A79E92'), '463E38', 'C0B7AA'), birch=(('B9AFA0', 'D6CEBF', 'E9E4D8', 'F4F0E6'), 'A79C8C', 'FBF8F0'), twig=(('857B6E', '9F9586', 'B0A797', 'C3BBAC'), '6E655A', 'D5CEC1'))
def wood(n, w=1.): c, gapc, e = LOOK[n]; x = mix(ramp(t, *c), hx(gapc), line*w); return mix(x, hx(e), .55*rim)
if kind == 'birch': C = np.where((tone == PAPER)[:, None], wood('birch', .8), wood('twig'))
else: C = wood('grey' if kind == 'dead' else 'brown')
if kind == 'palm':   # ring after ring: light and wide at the top of each ring, darker between
    tr = np.array(['trunk' in n for n in names])[pt]; j = SEG.astype(int); u = SEG-j; q = np.where(j % 2 == 0, sm(.15, .95, u+.25*(soft-.5)), 0.); q = .55+0*u if I['far'] else q; R = ramp(np.clip(q+.22*(k-.5)*.5, 0, 1), '745338', '8A6647', 'A07A56', 'B08A62'); R = mix(R, hx('5E4330'), line*.7); R = mix(R, hx('CDA87C'), .7*rim*(q > .6)); C[tr] = R[tr]
    nut = np.array([n == 'coconut' for n in names])[pt]; C[nut] = ramp(.5+.6*(soft-.5)+.25*(streak-.5), '4E3222', '6E4A33', '86603F')[nut]
C = np.where(fresh[:, None], hx('E8C892')*(.94+.12*streak[:, None]), C)
for a, n, r in I['caps']:   # a clean cut: year rings and two or three thin cracks from the middle
    a, n = np.array(a), np.array(n); h = np.where(fresh & (np.abs((P-a)@n) < .02) & (np.linalg.norm(P-a, axis=1) < r*1.4))[0]
    if not len(h): continue
    e = un(np.cross(n, (.13, 1, .07))); o = P[h]-a; x, y = o@e, o@np.cross(n, e); an = np.arctan2(y, x); q = np.hypot(x, y)/r*(1+.05*np.sin(an*2+1)+.03*np.sin(an*5+2)); c = np.tile(hx('E8C892'), (len(h), 1))*(.95+.10*nz(P[h]*30))[:, None]; c = mix(c, hx('DDB47A'), .55*sm(.5, .05, q)) if 0 else mix(c, hx('DDB47A'), .5*(1-sm(.05, .5, q)))
    for z in (.18, .36, .53, .69, .83): c = mix(c, hx('BE8E58'), .75*(1-sm(.004, .010, np.abs(q-z)*r)))
    for z in (.6, 2.5, 4.4): da = np.abs((an-z+.12*np.sin(q*7)+np.pi) % (2*np.pi)-np.pi)*q*r; c = mix(c, hx('A8764A'), .8*(1-sm(.002, .007+.002*(1-q), da))*(q > .08)*(q < .72))
    C[h] = c
C = np.where((tone == SHROOM)[:, None], ramp(.5+.5*(soft-.5)+.55*N[:, 2]*(N[:, 2] > 0)-.2, 'C0752F', 'D98E4A', 'E9A866'), C); C = np.where(((tone == PAPER) & shroom)[:, None], hx('F3E6CF')*(.95+.08*streak[:, None]), C); C = np.where((tone == MOSS)[:, None], ramp(.35+.5*(soft-.5)+.3*N[:, 2], '558033', '6E9A3C', '9CC658'), C)
inner = (tone == DARK) & ~np.array([n in I['knots'] for n in names])[pt]; dk = ('332C28', '453C36', '5A5048') if kind == 'dead' else ('33221A', '4A3226', '634636'); C = np.where(inner[:, None], ramp(.45+.6*(streak-.5)+.4*(soft-.5), *dk), C)
C = mix(C, hx('2A1912'), hole)
def inside(Q, tris, reach):
    """which pixels lie under a flat painted patch"""
    got = np.zeros(len(Q), bool); lo, hi = tris.reshape(-1, 3).min(0)-reach, tris.reshape(-1, 3).max(0)+reach; h = np.where(np.all((Q > lo) & (Q < hi), 1))[0]; q = Q[h]; r = np.zeros(len(h), bool)
    for a, b, c in tris:
        n = np.cross(b-a, c-a); w = n@n
        if w < 1e-14: continue
        m = np.where(np.linalg.norm(q-(a+b+c)/3, axis=1) < max(np.linalg.norm(x-(a+b+c)/3) for x in (a, b, c))+reach)[0]; v = q[m]-a; z = np.abs(v@n)/w**.5 < reach; w1 = np.cross(b-a, v)@n/w; w2 = np.cross(v, c-a)@n/w; r[m[z & (w1 >= -.08) & (w2 >= -.08) & (w1+w2 <= 1.08)]] = True
    got[h] = r; return got
bark_ = (tone == WOOD) | (tone == PAPER) | fresh
for name, tn, V_, T_ in I['patches']:
    tris = np.array(V_, np.float32)[np.array(T_)]; amp = .010 if tn == DARK else .05; w = np.c_[nz(P*(60 if tn == DARK else 16)+5), nz(P*(60 if tn == DARK else 16)+25), nz(P*(60 if tn == DARK else 16)+45)]-.5; ok = np.array([n.split(' ')[0] in ('trunk', 'branch', 'root', 'limb', 'winter') for n in names])[pt] & bark_; Q = P+w*amp
    m = inside(Q, tris, .035 if tn == DARK else .06) & ok
    if tn == DARK: C[m] = mix(C, hx('4A443E'), np.full(len(P), .92))[m]
    else:
        sh = inside(Q+np.array([0, 0, .014]), tris, .06) & ok & ~m; C[sh] *= .74; mm = ramp(.5+1.0*(nz(P*9+70)-.5)+.5*(nz(P*34+11)-.5)+.25*N[:, 2], '557F30', '6E9A3C', '8DB852'); C[m] = mm[m]
if kind != 'palm': C[(N[:, 2] < -.9) & (P[:, 2] < .06)] *= .55
C = C*(.70+.30*ao**.8)[:, None]; J = np.zeros((size, size, 3), np.float32); J[on] = np.clip(C, 0, 1); ix = distance_transform_edt(~on, return_distances=False, return_indices=True); Image.fromarray((J[ix[0], ix[1]][::-1]*255+.5).astype(np.uint8)).save(sys.argv[3], optimize=True)
