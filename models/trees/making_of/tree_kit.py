"""The building set for all trees: wood, leaves, seasons. Plain numpy, so the ink drawings and the Blender build use exactly the same shape.
The trees themselves are in tree_recipes.py. The leaf numbers (gap, card size, lift, lean) come from round tree A.
Every part has its own random numbers, taken from its name. So a tree keeps its shape in all seasons and in the far-away version."""
import math, random
import numpy as np
tau = math.tau; A = lambda *v: np.array(v, float); un = lambda v: v/max(np.linalg.norm(v), 1e-12)
PAPER, WOOD, DARK, C1, C2, FALLEN, MAIN, SNOW, MOSS, DRY, SHROOM, FRESH = 0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12   # tones for the drawing
CORE, CARD, BLOOM, GROUND, HEAP, PAINT, FROND = 1, 2, 3, 4, 7, 8, 9   # kinds of faces: 0 is solid wood, snow and so on. PAINT is only color on the texture
def ico(sub):
    p = (1+5**.5)/2; V = [un(A(*v)) for v in ((-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub-1):
        mid, G = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(V); V.append(un(V[a]+V[b]))
            return mid[k]
        for a, b, c in F: x, y, z = m(a, b), m(b, c), m(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), F
def rot(axis, a): x, y, z = un(np.asarray(axis, float)); c, s = math.cos(a), math.sin(a); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3)+s*K+(1-c)*K@K
def ortho(n): return un(np.cross(n, A(.3, .2, 1) if abs(n[2]) < .9 else A(1, .2, .1)))

class Tree:
    def __init__(s, seed, season='summer', far=False):
        s.seed, s.season, s.far = seed, season, far; s.V, s.F, s.part, s.tone, s.card, s.N, s.uv = [], [], [], [], [], [], []; s.names, s.marks, s.tubes, s.blobs, s.pairs, s.stems, s.roots_ = [], [], {}, [], [], [], []; s.pic = 'leaf_clump_round'; s.info = {}
    bare = property(lambda s: s.season == 'winter'); snowy = property(lambda s: s.season in ('winter', 'snow'))
    def rnd(s, name): return random.Random(f'{s.seed} {name}')
    def add(s, name, vs, fs, tone=WOOD, card=0, N=None, uv=None):
        if name not in s.names: s.names.append(name)
        o = len(s.V); s.V += [np.asarray(v, float) for v in vs]; k = s.names.index(name); first = len(s.F)
        for i, f in enumerate(fs):
            s.F.append([o+int(j) for j in f]); s.part.append(k); s.tone.append(tone[i] if isinstance(tone, (list, tuple)) else tone); s.card.append(card); s.N.append(N[i] if N is not None else (0, 0, 0)); s.uv.append(uv[i] if uv is not None else np.zeros((4, 2)))
        return first
    # ------------------------------------------------ wood
    def tube(s, name, pts, n=6, flare=None, cap=None, start=None, jit=.05, cracks=0, tone=WOOD, foot=None, ring=None, floor=True, part=None, mesh=True):
        """pts: (x, y, z, radius). cap / foot: None open, cut, broken, flat. start: ring of another tube that this one goes on from"""
        r = s.rnd(name); n = max(4, n-2) if s.far and start is None else n; P = [A(*p[:3]) for p in pts]; R = [p[3] for p in pts]; rings = []; D = []; side = None; m = len(P); n = len(start) if start is not None else n
        for i, p in enumerate(P):
            d = un((un(P[i+1]-p) if i+1 < m else 0)+(un(p-P[i-1]) if i else 0)); side = un(np.cross(d, A(.13, 1, .07))) if side is None else side
            if start is not None and i == 0: side = un(start[0]-start.mean(0))
            side = un(side-d*(side@d)); up = np.cross(d, side); q = []
            for k in range(n):
                a = tau*k/n; w = R[i]*(1+r.uniform(-jit, jit))*(flare[k % len(flare)] if flare and i == 0 else 1); v = p+side*math.cos(a)*w+up*math.sin(a)*w
                if floor: v[2] = max(v[2], 0)
                q.append(v)
            rings.append(np.array(start) if start is not None and i == 0 else np.array(q)); D.append(d)
        if cap is None and R[-1] < .0135 and m > 1: rings[-1] = np.repeat(rings[-1].mean(0)[None], n, 0)   # a thin end closes in a real point
        G = np.array(rings); s.tubes[name] = dict(G=G, P=np.array(P), R=np.array(R), D=np.array(D), tone=tone); vs = G.reshape(-1, 3); pn = part or name
        if not mesh: return s.tubes[name]
        s.add(pn, vs, [[i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k] for i in range(m-1) for k in range(n)], tone)
        for e, kind in ((0, foot), (m-1, cap)):
            if kind: s.end(pn, G[e], D[e]*(1 if e else -1), kind, r, R[e], tone)
        if cracks and not s.far: s.crack(name, cracks, pn)
        return s.tubes[name]
    def end(s, name, ring, d, kind, r, R, tone=WOOD):
        n = len(ring); c = ring.mean(0); q4 = lambda a, b: [[a+k, a+(k+1) % n, b+(k+1) % n, b+k] for k in range(n)]; fl = lambda F, turn: [f[::-1] for f in F] if turn else F; back = np.cross(ring[0]-c, ring[1]-c)@d < 0
        if kind == 'flat': s.add(name, ring, fl([list(range(n))], back), tone)
        elif kind == 'cut':   # bark edge, then the light wood with year rings
            k2 = c+(ring-c)*.86; s.add(name, list(ring)+list(k2), fl(q4(0, n), back), tone); s.add(name, k2, fl([list(range(n))], back), FRESH); pt = s.names.index(name)
            if not s.far:
                for z in (.62, .42, .2): k = c+(ring-c)*z*r.uniform(.95, 1.05)+d*.004; s.marks.append((pt, [*k, k[0]]))
                for _ in range(3): a = r.randrange(n); s.marks.append((pt, [c+(ring[a]-c)*r.uniform(.05, .3)+d*.004, c+(ring[a]-c)*r.uniform(.6, .8)+d*.004]))
        elif kind == 'broken':   # splinters: on every side one spike, uneven in height
            h = R*2.2; vs = list(ring)+[(ring[k]+ring[(k+1) % n])/2*.94+c*.06+d*h*(r.uniform(.15, .45) if k % 2 else r.uniform(.55, 1.05)) for k in range(n)]+[c-d*R*.25]
            s.add(name, vs, fl([[k, (k+1) % n, n+k] for k in range(n)], back), tone); s.add(name, vs, fl([f for k in range(n) for f in ([k, n+k, 2*n], [n+k, (k+1) % n, 2*n])], back), FRESH)
    def surf(s, tube, t, a):
        """a point on a tube. t: 0 to 1 along it, a: 0 to 1 around it. Gives the point and the direction outward"""
        T = s.tubes[tube]; G = T['G']; m, n = G.shape[:2]; i = min(int(t*(m-1)), m-2); u = t*(m-1)-i; a = a % 1*n; k = int(a) % n; v = a-int(a); p = (G[i, k]*(1-v)+G[i, (k+1) % n]*v)*(1-u)+(G[i+1, k]*(1-v)+G[i+1, (k+1) % n]*v)*u
        return p, un(np.cross(G[i, (k+1) % n]-G[i, k], G[i+1, k]-G[i, k]) if np.linalg.norm(G[i, (k+1) % n]-G[i, k]) > 1e-6 else p-T['P'][i])
    def facing(s, tube, t, turn):
        """the around-number a that looks to this side. 0 front, 90 right"""
        w = A(math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0); return max(np.linspace(0, 1, 60, False), key=lambda a: s.surf(tube, t, a)[1]@w)
    def crack(s, tube, count, name=None):
        r = s.rnd('crack '+tube); k = s.names.index(name or tube)
        for _ in range(round(count*2.3)):
            a, t = r.random(), r.uniform(.02, .9); L = r.uniform(.08, .30); p = []
            for j in range(4): q, n = s.surf(tube, min(.995, t+L*j/3), a+r.uniform(-.006, .006)); p.append(q+n*.004)
            s.marks.append((k, p))
    def roots(s, count, r, L, h=.34, at=(0, 0), turn=.3, n=5, tone=WOOD, inner=.35):
        for k in range(count):
            q = s.rnd(f'root {k}'); a = tau*k/count+turn+q.uniform(-.24, .24); d = A(math.cos(a), math.sin(a), 0); l = L*q.uniform(.72, 1.28); e = A(-d[1], d[0], 0)*q.uniform(-.16, .16)*l; c = A(*at, 0); f = lambda x, z, w, j=0: (*(c+d*x+e*j+A(0, 0, z)), w)
            s.tube(f'root {k+1}', [f(r*inner, h, r*.42), f(r+l*.25, h*.42, r*.33, .3), f(r+l*.7, h*.13, r*.2, 1), f(r+l*1.05, .0, r*.05, .8)], n, cracks=3, tone=tone, foot='flat' if inner > .5 else None); s.roots_.append((a, r+l))
    def knot(s, name, tube, t, turn, r=.10):
        if s.far: return
        a = s.facing(tube, t, turn); p, n = s.surf(tube, t, a); d = s.tubes[tube]['D'][0]; u = un(d-n*(d@n)); e = np.cross(u, n); q = s.rnd(name); vs = []
        for w, z in ((1, -.055 if r < .13 else -.12), (.88, .035), (.56, .03), (.5, .012)): vs += [p+(e*math.cos(tau*k/6+.3)*w+u*math.sin(tau*k/6+.3)*w*1.3)*r*q.uniform(.93, 1.07)+n*z for k in range(6)]
        s.add(name, vs, [[j*6+k, j*6+(k+1) % 6, j*6+6+(k+1) % 6, j*6+6+k] for j in range(3) for k in range(6)]+[list(range(18, 24))], [WOOD]*12+[DARK]*7)
    def patch(s, name, tube, t, a, size, tone=MOSS, wob=.28, off=.008, cap=None):
        """painted on the texture, not modeled: moss, birch marks. size: meters along and around the tube. cap: 1 top end, 0 bottom end"""
        if s.far: return
        q = s.rnd(name); K = 26; ph = [q.random()*tau for _ in range(3)]; out = lambda b: 1+wob*(.42*math.sin(2*b+ph[0])+.42*math.sin(5*b+ph[1])+.40*math.sin(8*b+ph[2])); T = s.tubes[tube]; L = np.linalg.norm(np.diff(T['P'], axis=0), axis=1).sum(); R = T['R'].mean(); vs = []
        for j in range(5):
            for k in range(K):
                b = tau*k/K; x, y = math.cos(b)*out(b)*j/4*size[0]/2, math.sin(b)*out(b)*j/4*size[1]/2
                if cap is None: p, n = s.surf(tube, min(.999, max(.001, t+x/L)), a+y/(tau*R)); vs.append(p+n*off)
                else: G = T['G'][-1 if cap else 0]; c = G.mean(0); d = T['D'][-1 if cap else 0]*(1 if cap else -1); e = ortho(d); g = np.cross(d, e); vs.append(c+e*(t+x)+g*(a+y)+d*off)
        s.add(name, vs, [[j*K+k, (j+1)*K+k, (j+1)*K+(k+1) % K, j*K+(k+1) % K] for j in range(4) for k in range(K)], tone, PAINT)
    def shelf(s, name, tube, t, turn, r=.13):
        """a shelf mushroom on the side of the wood"""
        if s.far: return
        p, n = s.surf(tube, t, s.facing(tube, t, turn)); n = un(A(n[0], n[1], 0)); e = A(-n[1], n[0], 0); q = s.rnd(name); K = 6; an = [math.pi*k/K-math.pi/2 for k in range(K+1)]; f = lambda w, z: [p-n*.03+(n*math.cos(a)*.95+e*math.sin(a)*1.1)*r*w*q.uniform(.94, 1.06)+A(0, 0, z) for a in an]
        vs = f(1, 0)+f(.94, r*.22)+f(.45, r*.42)+[p-n*.02+A(0, 0, r*.46), p-n*.02-A(0, 0, r*.10)]; m = K+1
        s.add(name, vs, [[j*m+k, j*m+k+1, j*m+m+k+1, j*m+m+k] for j in range(2) for k in range(K)]+[[2*m+k, 2*m+k+1, 3*m] for k in range(K)]+[[k+1, k, 3*m+1] for k in range(K)], [SHROOM]*(3*K)+[PAPER]*K)
    def mushroom(s, name, at, h=.16, r=.10):
        if s.far: return
        q = s.rnd(name); c = A(*at); lean = A(q.uniform(-.03, .03), q.uniform(-.03, .03), 0); s.tube(name, [(*(c-A(0, 0, .02)), r*.34), (*(c+lean+A(0, 0, h)), r*.24)], 5, tone=PAPER); K = 7; rg = lambda w, z: [c+lean+A(math.cos(tau*k/K)*w, math.sin(tau*k/K)*w, z)*q.uniform(.96, 1.04) for k in range(K)] if 0 else [c+lean+A(math.cos(tau*k/K)*r*w, math.sin(tau*k/K)*r*w, h+r*z) for k in range(K)]
        vs = rg(.95, -.25)+rg(1, 0)+rg(.62, .5)+[c+lean+A(0, 0, h+r*.68), c+lean+A(0, 0, h-r*.05)]
        s.add(name, vs, [[j*K+k, j*K+(k+1) % K, j*K+K+(k+1) % K, j*K+K+k] for j in range(2) for k in range(K)]+[[2*K+k, 2*K+(k+1) % K, 3*K] for k in range(K)]+[[(k+1) % K, k, 3*K+1] for k in range(K)], [SHROOM]*(3*K)+[PAPER]*K)
    def shell(s, name, pts, n=9, thick=.72, holes=(), jag=(0, 0), foot_jag=0, flare=None, turn=0, floor=True, tone=WOOD, cracks=0):
        """a hollow trunk. pts like tube, holes: (row, side) pairs that stay open, jag: how much the far end is broken"""
        n = 7 if s.far else n; r = s.rnd(name); T = s.tube(name, pts, n, flare=flare, floor=floor, mesh=False); G = T['G']; n = G.shape[1]
        m = len(G); d = T['D'][-1]; G[-1] += np.array([d*r.uniform(*jag) for _ in range(n)]) if jag != (0, 0) else 0
        if foot_jag: G[0] -= np.array([T['D'][0]*r.uniform(0, foot_jag) for _ in range(n)])
        I = np.array([G[i].mean(0)*0+T['P'][i]+(G[i]-T['P'][i]-(((G[i]-T['P'][i])@T['D'][i])[:, None]*T['D'][i]))*thick+(((G[i]-T['P'][i])@T['D'][i])[:, None]*T['D'][i]) for i in range(m)]); vs = list(G.reshape(-1, 3))+list(I.reshape(-1, 3)); N = m*n; F, C = [], []; H = {(i, k % n) for i, k in holes}; at = lambda i, k: i*n+k % n
        for i in range(m-1):
            for k in range(n):
                if (i, k) in H:
                    if (i, (k-1) % n) not in H: F.append([at(i, k), at(i+1, k), N+at(i+1, k), N+at(i, k)][::-1]); C.append(FRESH)
                    if (i, (k+1) % n) not in H: F.append([at(i, k+1), N+at(i, k+1), N+at(i+1, k+1), at(i+1, k+1)][::-1]); C.append(FRESH)
                    if (i+1, k) not in H and i+1 < m-1: F.append([at(i+1, k), at(i+1, k+1), N+at(i+1, k+1), N+at(i+1, k)][::-1]); C.append(FRESH)
                    if i and (i-1, k) not in H: F.append([at(i, k), N+at(i, k), N+at(i, k+1), at(i, k+1)][::-1]); C.append(FRESH)
                    continue
                F.append([at(i, k), at(i, k+1), at(i+1, k+1), at(i+1, k)]); C.append(tone); F.append([N+at(i, k), N+at(i+1, k), N+at(i+1, k+1), N+at(i, k+1)]); C.append(DARK)
        for k in range(n):
            if (m-2, k) not in H: F.append([at(m-1, k), at(m-1, k+1), N+at(m-1, k+1), N+at(m-1, k)]); C.append(FRESH)
            if foot_jag or not floor: F.append([at(0, k+1), at(0, k), N+at(0, k), N+at(0, k+1)]); C.append(FRESH)
        s.add(name, vs, F, C)
        if cracks and not s.far:
            s.crack(name, cracks); keep = []
            for pt, p in s.marks:   # no crack lines in the air where the wall is open
                if pt == s.names.index(name):
                    c = np.mean(p, 0); q = [np.mean([vs[j] for j in f], 0) for f, t in zip(F, C) if t == tone];
                    if min(np.linalg.norm(c-x) for x in q) > .33: continue
                keep.append((pt, p))
            s.marks = keep
    def raw(s, name, V, F, tone, marks=()):
        """a finished part of another model"""
        s.add(name, V, F, tone); s.marks += [(s.names.index(name), p) for p in marks]
    # ------------------------------------------------ leaves
    def ball(s, name, c, r, scale=(1, 1, .9), stem=None, jit=.09, sub=2, flat=.55, twigs=3):
        c = A(*c)
        if s.bare: s.stems.append((name, c, r, scale, stem, twigs)); return
        if s.far and r < .75: sub = 1
        q = s.rnd(name); V, F = ico(sub); V = V@rot((q.random(), q.random(), q.random()+.1), q.random()*tau).T; V = V*np.array([1+q.uniform(-jit, jit) for _ in V])[:, None]; low = V[:, 2] < -flat; V[low, 2] = -flat+(V[low, 2]+flat)*.35
        s.blobs.append(dict(name=name, V=V*np.array(scale)*r+c, F=[list(f) for f in F], c=c, tall=0))
    def spindle(s, name, prof, n=8, at=(0, 0), lean=(0, 0), stem=None, jit=.07, twigs=6):
        """a tall pointed leaf shape. prof: (height, radius)"""
        z0, z1 = prof[0][0], prof[-1][0]; ax = lambda z: A(at[0]+lean[0]*((z-z0)/(z1-z0))**2, at[1]+lean[1]*((z-z0)/(z1-z0))**2, z)
        if s.bare: s.stems.append((name, [ax(z0+(z1-z0)*k/4) for k in range(5)], max(p[1] for p in prof), (1, 1, 1), stem, twigs)); return
        q = s.rnd(name); vs, fs = [], []
        for i, (z, r) in enumerate(prof[:-1]):
            for k in range(n): a = tau*(k+.5*(i % 2))/n; w = r*(1+q.uniform(-jit, jit)); vs.append(ax(z)+A(math.cos(a)*w, math.sin(a)*w, q.uniform(-.05, .05)))
        m = len(prof)-1; vs += [ax(z1), ax(z0)]
        for i in range(m-1):
            for k in range(n): a, b, c, d = i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k; fs += [[a, b, d], [b, c, d]] if i % 2 == 0 else [[a, b, c], [a, c, d]]
        fs += [[(m-1)*n+k, (m-1)*n+(k+1) % n, m*n] for k in range(n)]+[[(k+1) % n, k, m*n+1] for k in range(n)]; s.blobs.append(dict(name=name, V=np.array(vs), F=fs, c=ax((z0+z1)/2), tall=1, ax=ax))
    def bough(s, name, root, turn, L, w, drop=.35, thick=.55, up=.0):
        """one hanging branch of a pine: a flat long lump, thick in the middle, pointed at the end"""
        q = s.rnd(name); a = math.radians(turn); d = A(math.sin(a), -math.cos(a), 0); e = A(-d[1], d[0], 0); root = A(*root); vs = []; K = 4 if s.far else 5; st = ((.02, .42), (.62, .95)) if s.far else ((.02, .42), (.38, .95), (.72, .80)); m = len(st)
        for u, x in st:
            p = root+d*L*u+A(0, 0, up*L*math.sin(u*2.2)-drop*L*u**1.7); W = w/2*x*q.uniform(.92, 1.08)
            vs += [p+e*math.cos(tau*k/K+math.pi/2)*W+A(0, 0, math.sin(tau*k/K+math.pi/2)*W*thick)+d*q.uniform(-.03, .03) for k in range(K)]
        vs += [root+d*L+A(0, 0, up*L*.8-drop*L*1.05), root-d*.02]; fs = [[i*K+k, i*K+(k+1) % K, i*K+K+(k+1) % K, i*K+K+k] for i in range(m-1) for k in range(K)]; fs = [t for f in fs for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])]+[[(m-1)*K+k, (m-1)*K+(k+1) % K, m*K] for k in range(K)]+[[(k+1) % K, k, m*K+1] for k in range(K)]
        V = np.array(vs); c = V[:m*K].mean(0); n = np.array([np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])@(V[f].mean(0)-c) for f in fs]); fs = [f[::-1] if k < 0 else f for f, k in zip(fs, n)]; s.blobs.append(dict(name=name, V=V, F=fs, c=c-A(0, 0, w*.3), tall=0))
    def inside(s, P, T):
        """is a point inside one of the leaf shapes? T: all triangles"""
        out = np.zeros(len(P))
        for i in range(0, len(P), 400):
            a, b, c = (T[None, :, k]-P[i:i+400, None] for k in range(3)); x, y, z = (np.linalg.norm(q, axis=2) for q in (a, b, c)); out[i:i+400] = np.arctan2((a*np.cross(b, c)).sum(2), x*y*z+(a*b).sum(2)*z+(b*c).sum(2)*x+(c*a).sum(2)*y).sum(1)/(2*math.pi)
        return out > .5
    def leaves(s, gap=.235, size=.56, lift=.13, lean=.38, seed=4, snow=None, tone=PAPER):
        """fills the leaf shapes: a simple core and bunches of two crossed cards. snow: how flat a face must be to carry snow"""
        if not s.blobs: return
        for b in s.blobs:   # snow makes a pointed tip blunt
            if snow is not None and b['tall']: a = b['V'][-2]; w = b['V'][-10:-2]; a[2] -= .70*(a[2]-w[:, 2].max())
        T = np.array([b['V'][f] for b in s.blobs for f in b['F']]); own = [k for k, b in enumerate(s.blobs) for _ in b['F']]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); ar = np.linalg.norm(n, axis=1)/2; n /= np.maximum(ar*2, 1e-9)[:, None]; white = np.zeros(len(T), bool)
        if snow is not None:
            r = s.rnd('snow'); on = {k for k in range(len(s.blobs)) if r.random() < .86 or not s.blobs[k]['name'].startswith('bough')}; white = np.array([k in on for k in own]) & np.where([s.blobs[k]['tall'] for k in own], (n[:, 2] > .08) & (T.mean(1)[:, 2] > np.array([s.blobs[k]['c'][2] for k in own])+.05), n[:, 2] > snow)
        hid = np.min([s.inside(T.mean(1)*.2+T[:, k]*.8+n*.02, T) for k in range(3)], 0) & s.inside(T.mean(1)+n*.02, T); s.info['hidden'] = int(hid.sum()); j = 0
        for b in s.blobs:
            f = b['F']; h = hid[j:j+len(f)]; w = white[j:j+len(f)]; j += len(f); g = 1.05 if s.far else .95; ax = b['ax'](0) if b['tall'] else None; V = b['V']; V = b['c']+(V-b['c'])*g if not b['tall'] else V+0; keep = [x for x, y in zip(f, h) if not y]; used = sorted({i for x in keep for i in x}); mp = {i: k for k, i in enumerate(used)}
            s.add(b['name'], V[used], [[mp[i] for i in x] for x in keep], tone, CORE)
            if w.any(): s.cap_(b, [f[i] for i in np.where(w & ~h)[0]])
        if s.far: return
        r = random.Random(seed); C = r.choices(range(len(T)), ar, k=int(ar.sum()/gap**2*9)); uv = [(r.random(), r.random()) for _ in C]; uv = np.array([(1-a, 1-b) if a+b > 1 else (a, b) for a, b in uv]); C = np.array(C); Q = T[C, 0]+(T[C, 1]-T[C, 0])*uv[:, :1]+(T[C, 2]-T[C, 0])*uv[:, 1:]; bad = s.inside(Q+n[C]*.05, T) | white[C]; cell = {}
        for i, q, b in zip(C, Q, bad):
            if b: continue
            key = tuple(int(math.floor(x/gap)) for x in q)
            if any(np.linalg.norm(q-x) < gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for x in cell.get((key[0]+dx, key[1]+dy, key[2]+dz), ())): continue
            cell.setdefault(key, []).append(q); B = s.blobs[own[i]]; s.bunch(B['name'], q, n[i], size, B['ax'](q[2]-.12) if B['tall'] else B['c'], r, lift, lean, tone)
        for B in s.blobs:   # every pointed tip wears one bunch
            if B['tall'] and snow is None: q = B['V'][-2]-A(0, 0, size*.34); s.bunch(B['name'], q, un(A(r.uniform(-.3, .3), -.8, .5)), size*.95, q-A(0, 0, .2), r, .02, .2, tone)
    def bunch(s, name, q, n, size, ctr, r, lift=.13, lean=.38, tone=PAPER):
        e0 = ortho(n); a0 = r.random()*tau; e = e0*math.cos(a0)+np.cross(n, e0)*math.sin(a0); g = np.cross(n, e); t = r.uniform(-lean, lean); ids = []
        for X, Y, up in ((e, un(g*math.cos(t)+n*math.sin(t)), lift), (g, un(n*.94+e*.34), .06)):   # one card lies on the shape, one stands up
            h = size*r.uniform(.85, 1.15)/2*(1 if up == lift else .92); a = r.random()*tau; X, Y = X*math.cos(a)+Y*math.sin(a), Y*math.cos(a)-X*math.sin(a); c = q+n*size*up; m = un(un(c-ctr)*.7+n*.3)
            ids.append(s.add(name, [c+X*u*h+Y*v*h for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], tone, CARD, [m], [A(0, 0, 1, 0, 1, 1, 0, 1).reshape(4, 2)]))
        s.pairs.append((ids[0], ids[1], q, n, size))
    def cap_(s, b, fs):
        """snow that lies on a leaf shape: the flat top faces, lifted up, with a small edge around them"""
        V = b['V']; used = sorted({i for f in fs for i in f}); mp = {i: k for k, i in enumerate(used)}; m = len(used); top = [V[i]+un(V[i]-b['c'])*.05+A(0, 0, .11) for i in used]; low = [V[i]-un(V[i]-b['c'])*.03 for i in used]; E = {(f[k], f[(k+1) % 3]) for f in fs for k in range(3)}
        s.add('snow on '+b['name'], top+low, [[mp[i] for i in f] for f in fs]+[[m+mp[a], m+mp[c], mp[c], mp[a]] for a, c in E if (c, a) not in E], SNOW)
    def fronds(s, name, c, count, L, w=.95, lift=.42, drop=1.0, turn=0, tone=PAPER, seg=5):
        """palm leaves: a bent strip with a fold in the middle and the picture of one palm leaf"""
        c = A(*c); seg = 3 if s.far else seg
        for k in range(count):
            q = s.rnd(f'{name} {k}'); a = tau*k/count+turn+q.uniform(-.16, .16); l = L*q.uniform(.88, 1.1); up, dn = lift*q.uniform(.8, 1.25)+(.22 if k % 2 else 0), drop*q.uniform(.85, 1.15); d = A(math.cos(a), math.sin(a), 0); e = A(-d[1], d[0], 0); tw = q.uniform(-.25, .25); P = [c+d*l*(u-.10*u*u)+A(0, 0, l*(up*1.6*u-(up*.9+dn*.75)*u*u)) for u in np.linspace(0, 1, seg+1)]
            vs, fs, uv, N = [], [], [], []
            for i, p in enumerate(P): W = w/2*l/1.9; vs += [p+e*W-A(0, 0, W*(.55+tw)), p, p-e*W-A(0, 0, W*(.55-tw))]
            vs = [A(v[0], v[1], max(v[2], .015)) for v in vs]
            for i in range(seg):
                u0, u1 = i/seg, (i+1)/seg; o = i*3; fs += [[o+1, o+4, o+3, o], [o+2, o+5, o+4, o+1]]; uv += [A(u0, .5, u1, .5, u1, 1, u0, 1).reshape(4, 2), A(u0, 0, u1, 0, u1, .5, u0, .5).reshape(4, 2)]
                for f in fs[-2:]: x = [vs[j] for j in f]; m = un(np.cross(x[1]-x[0], x[3]-x[0])); N.append(m if m[2] > 0 else -m)
            s.add(f'{name} {k+1}', vs, fs, tone, FROND, N, uv); s.tube(f'{name} rib {k+1}', [(*(p+A(0, 0, .012)), .030*(1-i/seg)+.008) for i, p in enumerate(P)], 5 if not s.far else 4, part=f'{name} {k+1}', floor=False, tone=tone) if not s.far else None
    # ------------------------------------------------ seasons
    def middle(s): q = np.array([p[2] for p in s.pairs]); return q, np.array([p[3] for p in s.pairs]), (q[:, 2].min()+q[:, 2].max())/2
    def blossoms(s, share=.62, name='blossom', petals=26, pic=True):
        """spring: groups of one to three bunches get blossoms. The flat leaf card stays, the standing card becomes blossom, one new blossom card lies on top"""
        if s.far or not s.pairs: return
        r = s.rnd('blossom'); q, n, zm = s.middle(); c = q[:, :2].mean(0); order = list(range(len(q))); r.shuffle(order); seeds, taken = [], {}; g = s.pairs[0][4]*1.12/share*.62
        for i in order:
            if n[i][2] < -.3 or not (np.linalg.norm(q[i][:2]-c) > .3 or q[i][2] > zm): continue
            if all(np.linalg.norm(q[i]-q[k]) > g*(1 if q[i][2] > zm else 1.18) for k in seeds): seeds.append(i); taken[i] = 0
        for k in seeds:
            near = [j for j in np.argsort(np.linalg.norm(q-q[k], axis=1)) if j not in taken and np.linalg.norm(q[j]-q[k]) < g*.68 and n[j]@n[k] > .5]
            for x in range(min(len(near), r.choice((0, 1, 1, 2)))): taken[near[x]] = x+1
        for i, k in taken.items():
            a, f, _, m, _ = s.pairs[i]; z = (.80, .66, .56)[k]; P = np.array([s.V[v] for v in s.F[a]]); mid = P.mean(0); s.add(name, mid+(P-mid)*z+m*.085, [[0, 1, 2, 3]], C1, BLOOM, [s.N[a]], [s.uv[a]]); P = np.array([s.V[v] for v in s.F[f]]); mid = P.mean(0)
            for v, p in zip(s.F[f], P): s.V[v] = mid+(p-mid)*z+m*.085
            s.names.index(name); s.part[f] = s.names.index(name); s.tone[f] = C1; s.card[f] = BLOOM
        s.info.update(groups=len(seeds), blossoms=len(taken)); s.scatter('petal', petals, (.075, .10), (.05, .065), C1)
    def catkins(s, count=46, name='catkin', L=.34):
        """spring for oak, birch and poplar: small hanging tassels under the bunches"""
        if s.far: return
        r = s.rnd(name); q, n, _ = s.middle(); order = [i for i in range(len(q)) if -.75 < n[i][2] < .45]; r.shuffle(order); got = []
        for i in order:
            if len(got) == count: break
            if any(np.linalg.norm(q[i]-x) < .30 for x in got): continue
            got.append(q[i]); s.info.setdefault('hang', []).append(s.names[s.part[s.pairs[i][0]]]); l = L*r.uniform(.8, 1.2); o = un(A(n[i][0], n[i][1], 0)+A(1e-6, 0, 0)); c = q[i]+o*(.20 if n[i][2] > -.3 else .1)-A(0, 0, l*.35); t = r.uniform(-.7, .7); e = A(-o[1], o[0], 0)*math.cos(t)+o*math.sin(t)
            for z in (e, np.cross(e, A(0, 0, 1))): s.add(name, [c-z*l/2-A(0, 0, l/2), c+z*l/2-A(0, 0, l/2), c+z*l/2+A(0, 0, l/2), c-z*l/2+A(0, 0, l/2)], [[0, 1, 2, 3]], C1, BLOOM, [un(o+A(0, 0, .3))], [A(0, 0, 1, 0, 1, 1, 0, 1).reshape(4, 2)])
        s.info['catkins'] = len(got); s.soft = name
    def colors(s, first=.12, second=.15, fallen=40, heaps=True, leaf=.20):
        """autumn: every bunch gets the main color, round groups get the first color (high) or the second (low and outside)"""
        for i, c in enumerate(s.card):
            if c in (CORE, CARD): s.tone[i] = MAIN
        if s.far or not s.pairs: return
        r = s.rnd('autumn'); q, n, zm = s.middle(); c = q[:, :2].mean(0); order = list(range(len(q))); r.shuffle(order); kind = np.zeros(len(q), int); seeds = []; sz = s.pairs[0][4]
        for want, share, ok in ((C2, first, lambda p: p[2] > zm-.1), (C1, second, lambda p: p[2] < zm+.4)):
            for i in order:
                if (kind == want).sum() >= share*len(q): break
                if not ok(q[i]) or any(np.linalg.norm(q[i]-q[k]) < sz*1.5 for k in seeds): continue
                seeds.append(i); s.info.setdefault('groups', {}).setdefault(want, []).append(i); kind[(np.linalg.norm(q-q[i], axis=1) < sz*r.uniform(.56, .86)) & (kind == 0)] = want
        for p, k in zip(s.pairs, kind):
            if k: s.tone[p[0]] = s.tone[p[1]] = k
        s.info.update(first=int((kind == C2).sum()), second=int((kind == C1).sum())); s.scatter('fallen leaf', fallen, (leaf*.85, leaf*1.15), (leaf*.26, leaf*.35), FALLEN, wind=True); s.heaps() if heaps else None
    def foot(s):   # the wood that stands on the ground
        return np.array([s.V[v][:2] for f, c in zip(s.F, s.card) if c == 0 for v in f if s.V[v][2] < .35] or [(0, 0)])
    def scatter(s, name, count, L, w, tone, wind=False):
        """small things on the ground: two folded triangles each"""
        r = s.rnd(name); ft = s.foot(); q = np.array([p[2] for p in s.pairs])[:, :2]; c0 = ft.mean(0)*.35+(q.min(0)+q.max(0))/2*.65; R = np.percentile(np.linalg.norm(q-c0, axis=1), 92)*1.02+.2; r0 = .3; got = []; tries = 0
        while len(got) < count and tries < 9000:
            tries += 1; a, d = r.random()*tau, r0+(R-r0)*r.random()**.8; x, y = c0[0]+math.cos(a)*d, c0[1]+math.sin(a)*d
            if wind and x < c0[0] and r.random() < .55: continue
            c = A(x, y, .006); l, h = r.uniform(*L), r.uniform(*w); t = r.random()*tau; e = A(math.cos(t), math.sin(t), 0); g = A(-e[1], e[0], 0); up = l*.2
            if np.linalg.norm(ft-c[:2], axis=1).min() < .19 or any(np.linalg.norm(c-m) < .2 for m in got): continue
            got.append(c); s.add(name, [c-e*l*.5, c-e*l*.05-g*h+A(0, 0, up), c+e*l*.5+A(0, 0, up*.4), c-e*l*.05+g*h+A(0, 0, up)], [[0, 1, 2], [0, 2, 3]], tone, GROUND)
        s.info[name] = len(got)
    def heaps(s, n=5):
        r = s.rnd('heap'); ft = s.foot(); c0 = ft.mean(0); an = sorted(a % tau for a, _ in s.roots_) or [tau*k/3+.4 for k in range(3)]; k0 = len(an); c0 = np.array(s.tubes['trunk']['P'][0][:2]) if 'trunk' in s.tubes else c0; R = s.tubes['trunk']['R'][0]
        for i, a in enumerate(an):
            m = a+((an[(i+1) % k0]-a) % tau or tau)/2; o = A(math.cos(m), math.sin(m), 0); c = A(*c0, 0)+o*(R+.16)
            for j, z in enumerate((.25, .22)):
                t = r.random()*tau; e = A(math.cos(t), math.sin(t), 0); g = A(-e[1], e[0], 0); h = c+o*(.04-.05*j)+A(0, 0, .035+.035*j); vs = [h+(e*p+g*q)*z-A(0, 0, 1)*((e*p+g*q)*z@o)*.13 for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.add(f'leaf heap', vs, [[0, 1, 2, 3]], FALLEN, HEAP, [A(-.2, -.2, 1)], [A(0, 0, 1, 0, 1, 1, 0, 1).reshape(4, 2)])
        s.info['heaps'] = k0
    def branches(s, thin=.9):
        """winter: where a leaf shape was, the wood goes on: a long branch and thin twigs"""
        used = set(); lead = {}   # which leaf shape carries the end of the wood on
        for stem in {x[4] for x in s.stems}:
            e = s.tubes[stem]['P'][-1]; L = [x for x in s.stems if x[4] == stem]; tops = [x for x in L if not isinstance(x[1], list)]
            if tops and tops[0][1][2]+.35*tops[0][2] < e[2]: lead[stem] = min(tops, key=lambda x: np.linalg.norm(x[1]+A(0, 0, .35*x[2])-e)+(9 if x[1][2]+.35*x[2] < e[2] else 0))[0]
            for x in L:
                if isinstance(x[1], list) and np.linalg.norm(x[1][2][:2]-e[:2]) < .15 and x[1][-1][2] > e[2]+.5: lead.setdefault(stem, x[0])
        for name, c, r, sc, stem, twigs in s.stems:
            q = s.rnd('winter '+name); T = s.tubes[stem]; nm = 'winter branch '+name
            if isinstance(c, list): path = c; c = path[2]; r *= .9; tall = True
            else: tall = False
            on = lead.get(stem) == name
            if (tall or stem in used or stem in lead) and not on:   # a new branch from the side of the wood
                L = len(T['P'])-1; w = path[0]-A(0, 0, .1) if tall else c-A(0, 0, .55*np.linalg.norm(c[:2]-T['P'][-1][:2])+.1); at = lambda u, Z: Z[min(int(u), L-1)]*(1-(u-min(int(u), L-1)))+Z[min(int(u), L-1)+1]*(u-min(int(u), L-1))
                u = min(np.linspace(.12, .97, 60)*L, key=lambda u: np.linalg.norm(at(u, T['P'])-w)); p0 = at(u, T['P']); r0 = min(.62*at(u, T['R']), .10); start = None
            else: p0, r0, start = T['P'][-1], T['R'][-1], T['G'][-1]; used.add(stem)
            if tall and on: a, b = path[0], path[-1]; P = [p0]+[A(*(p0+(b-p0)*k)) for k in (.33, .66, 1.)]; W = [r0, r0*.72, r0*.42, .012]
            elif tall: P = [p0]+[A(*p) for p in path[1:]]; W = [r0]+[r0*x for x in (.8, .6, .38)]+[.012]
            else:
                o = un(c-p0+A(0, 0, .35*r)); end = c+A(o[0]*sc[0], o[1]*sc[1], max(o[2], .35)*sc[2])*r*thin; b = un(np.cross(o, A(q.uniform(-1, 1), q.uniform(-1, 1), .3)))*r*q.choice((-.16, .16)); P = [p0, p0+(end-p0)*.36+b, p0+(end-p0)*.70-b*.7, end]; W = [r0, r0*.72, r0*.42, .012]
            sides = 5 if r0 > .05 else 4; s.tube(nm, [(*p, w) for p, w in zip(P, W)], sides, start=start, part=stem if start is not None else None, cracks=4 if not s.far else 0, tone=T.get('tone', WOOD)); s.info.setdefault('grown', []).append(nm) if start is not None else None
            for k in range(twigs if not s.far else min(1, twigs)):
                u = .28+.58*(k+.5)/twigs; j = min(int(u*(len(P)-1)), len(P)-2); f = u*(len(P)-1)-j; p = P[j]+(P[j+1]-P[j])*f; w = (W[j]+(W[j+1]-W[j])*f)*.52; d = un(P[j+1]-P[j]); e = ortho(d); a = q.random()*.9+k*2.4; o = un(d*.75+(e*math.cos(a)+np.cross(d, e)*math.sin(a))*(1. if not tall else .55)+A(0, 0, .30)); l = r*(1.25-.45*u)*q.uniform(.85, 1.2)*(1 if not tall else 1.3); b = ortho(o)*l*q.uniform(-.14, .14)
                s.tube(f'twig {name} {k+1}', [(*p, max(w, .012)), (*(p+o*l*.5+b), max(w*.6, .010)), (*(p+o*l), .007)], 4)
    def snow(s, big=(), lumps=False, mound=None, h=.13):
        """snow on every branch that is not too steep and a flat heap around the foot. lumps in the forks stay off: they looked like blocks stuck on the trunk"""
        for name in list(s.tubes):
            if name.startswith('mush') or ' rib' in name or (name == 'trunk' and s.tubes[name]['P'][0][2] < .05) or (name.startswith('twig ') and T_max(s, name) < .034): continue
            T = s.tubes[name]; P, R = T['P'], T['R']; slope = [abs(un(P[i+1]-P[i])[2]) for i in range(len(P)-1)]; run = []
            for i, z in enumerate(slope+[9]):
                if z < (.80 if not name.startswith('root') else .75) and R[min(i, len(R)-1)] > .017: run.append(i)
                elif run: s.strip(name, run[0], run[-1]+1); run = []
        if lumps and not s.far:
            for name, T in list(s.tubes.items()):
                if name not in s.info.get('grown', ()) and (name.startswith('winter') or name.startswith('branch') or name.startswith('limb')) and T['P'][0][2] > .5: q = s.rnd('lump '+name); w = min(.20, T['R'][0]*1.35+.03); s.info['lumps'] = s.info.get('lumps', 0)+1; s.lump(f"snow lump {s.info['lumps']}", T['P'][0]+un(T['D'][0]*A(1, 1, 0)+A(1e-6, 0, 0))*T['R'][0]*1.3+A(0, 0, T['R'][0]*1.15), w, (1.15, 1.15, .6), q)
        if mound != 0:
            q = s.rnd('mound'); ft = s.foot(); c = (ft.min(0)+ft.max(0))/2; K = 9 if s.far else 14; R = mound or np.percentile(np.linalg.norm(ft-c, axis=1), 90)*1.0+.22; Rx = R; vs = []
            for w, z in ((1, 0), (.86, h*.62), (.48, h*1.05)): vs += [A(c[0]+math.cos(tau*k/K)*Rx*w*q.uniform(.86, 1.12), c[1]+math.sin(tau*k/K)*R*w*q.uniform(.86, 1.12), z*q.uniform(.85, 1.15)) for k in range(K)]
            s.add('snow at the foot', vs+[A(*c, h*1.2)], [[j*K+k, j*K+(k+1) % K, j*K+K+(k+1) % K, j*K+K+k] for j in range(2) for k in range(K)]+[[2*K+k, 2*K+(k+1) % K, 3*K] for k in range(K)], SNOW); s.info['mound'] = R*2
    def lump(s, name, c, r, scale, q, sub=1): V, F = ico(sub); V = V*np.array([1+q.uniform(-.1, .1) for _ in V])[:, None]*np.array(scale)*r+c; V[:, 2] = np.maximum(V[:, 2], 0); s.add(name, V, F, SNOW)
    def strip(s, name, a, b):
        T = s.tubes[name]; P, R = T['P'][a:b+1], T['R'][a:b+1]; q = s.rnd('strip '+name); m = 3 if s.far else max(4, min(7, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()/.22)+2)); us = np.linspace(.04 if a == 0 else 0, .93, m); G = []; big = T['R'].max() > .2
        for j, u in enumerate(us):
            x = u*(len(P)-1); i = min(int(x), len(P)-2); f = x-i; p = P[i]+(P[i+1]-P[i])*f; r = R[i]+(R[i+1]-R[i])*f; d = un(P[i+1]-P[i]); e = un(np.cross(d, A(0, 0, 1))); up = np.cross(e, d); k = 0 if j in (0, m-1) else q.uniform(.75, 1.2); sp = (.55 if j in (0, m-1) else 1)*q.uniform(.86, 1.06); th = min(.11, r*.75+.022)*k
            G.append([p+(e*math.sin(t*sp)+up*math.cos(t*sp))*(r*(1.0 if abs(t) < 1 else .97)+th*math.cos(t)**.8+.004) for t in (-1.15, -.6, 0, .6, 1.15)])
        n = 5; s.add('snow on '+(name if not name.startswith(('twig', 'winter', 'root')) else {'t': 'twigs', 'w': 'branches', 'r': 'roots'}[name[0]]), [v for g in G for v in g], [[i*n+k, i*n+k+1, i*n+n+k+1, i*n+n+k] for i in range(m-1) for k in range(n-1)]+[[i*n+n-1, i*n, i*n+n, i*n+n+n-1] for i in range(m-1)]+[list(range(n))[::-1], [(m-1)*n+k for k in range(n)]], SNOW); s.info.setdefault('strips', []).append((name, G[m//2][2], np.linalg.norm(G[-1][2]-G[0][2])))
    def dome(s, name, c, r, h, n=9, scale=(1, 1)):
        q = s.rnd(name); c = A(*c); vs = []
        for w, z in ((1, -.05*r), (1.02, h*.55), (.6, h)): vs += [c+A(math.cos(tau*k/n)*r*w*scale[0]*q.uniform(.92, 1.08), math.sin(tau*k/n)*r*w*scale[1]*q.uniform(.92, 1.08), z*q.uniform(.9, 1.1)) for k in range(n)]
        s.add(name, vs+[c+A(0, 0, h*1.05)], [[j*n+k, j*n+(k+1) % n, j*n+n+(k+1) % n, j*n+n+k] for j in range(2) for k in range(n)]+[[2*n+k, 2*n+(k+1) % n, 3*n] for k in range(n)]+[list(range(n))[::-1]], SNOW)
    def clumps(s, count=16, r=.2):
        """snow on steep leaves: small ledges, wide and flat on top, hanging a little at the front"""
        if s.far: return
        q = s.rnd('clumps'); P, n, _ = s.middle(); order = [i for i in range(len(P)) if n[i][2] > .02]; q.shuffle(order); got = []
        for i in order:
            if len(got) == count: break
            if any(np.linalg.norm(P[i]-x) < r*2.6 for x in got): continue
            got.append(P[i]); V, F = ico(1); m = un(n[i]*A(1, 1, 0)); e = np.cross(m, A(0, 0, 1)); z = r*q.choice((.7, .95, 1.35)); V = V*np.array([1+q.uniform(-.13, .13) for _ in V])[:, None]; s.add(f'snow clump {len(got)}', [P[i]+m*.03+(e*v[0]*1.55+m*v[1]*.95+A(0, 0, 1)*(max(v[2], -.35)*.50-.42*max(v[1], 0)**2-.22*v[0]**2))*z for v in V], F, SNOW)
        s.info['clumps'] = len(got)
    def done(s):
        return dict(V=np.array(s.V), F=s.F, part=np.array(s.part), tone=np.array(s.tone), card=np.array(s.card), N=np.array(s.N, float), uv=np.array(s.uv, float), names=s.names, marks=s.marks, tubes=s.tubes, pairs=s.pairs, info=s.info, blobs=s.blobs, roots=s.roots_, pic=s.pic, stems=s.stems)
T_max = lambda s, n: s.tubes[n]['R'].max()
def tris(S): return sum(len(f)-2 for f, c in zip(S['F'], S['card']) if c != PAINT)
