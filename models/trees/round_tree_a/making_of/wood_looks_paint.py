"""Round tree A: six wood looks to choose from. python wood_looks_paint.py WOOD.npz EDGES.npz OUT_DIR [numbers]
WOOD.npz comes from step15_leaves.py, EDGES.npz from wood_looks_edges.py. All patterns are made in 3D, so no seams show.
Installed: look 9, the chosen look 8 with all lines equally thin. In look 8 the lines across the wood were 8 times thicker, so the bark looked stretched."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
d = np.load(sys.argv[1]); ed = np.load(sys.argv[2]); OUT = sys.argv[3]; todo = sys.argv[4:] or list('123456')
poly = d['poly']; on = poly >= 0; P = d['pos'][on].astype(np.float32); F = poly[on]; pt = d['part'][F]; names = list(d['names']); N = np.array(d['nrm'], np.float32)[F]; ao = np.clip(d['ao'][on], 0, 1); fresh = d['fresh'][F] > 0
hx = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], np.float32); G = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def nz(p):
    i = np.floor(p).astype(np.int32); f = (p-i).astype(np.float32); f = f*f*(3-2*f); r = 0
    for c in range(8): o = [c & 1, c >> 1 & 1, c >> 2 & 1]; r = r+G[(i[:, 0]+o[0]) % 64, (i[:, 1]+o[1]) % 64, (i[:, 2]+o[2]) % 64]*np.prod([f[:, k] if o[k] else 1-f[:, k] for k in range(3)], 0)
    return r
# every part gets its own direction: AL = meters along it, Q = position across it
AL = np.zeros(len(P), np.float32); Q = np.zeros_like(P); hole = np.zeros(len(P), np.float32); AX = np.zeros_like(P); OFF = np.zeros((len(P), 1), np.float32)
for i, n in enumerate(names):
    h = np.where(pt == i)[0]
    if not len(h): continue
    q = d['V'][d['vp'] == i]; ce = q.mean(0); up = n in ('trunk', 'knot_hole') or n.startswith('loose'); ax = np.array([0, 0, 1.]) if up else np.linalg.svd(q-ce)[2][0]
    if n.startswith('root'): ax = np.array([ce[0], ce[1], -.12]); ax /= np.linalg.norm(ax)
    elif ax[2] < 0: ax = -ax
    if up: ce = np.zeros(3)
    r = P[h]-ce; al = r@ax; AL[h] = al; AX[h] = ax; Q[h] = r-np.outer(al, ax); OFF[h] = 0 if up else i*3.7
    if n == 'knot_hole':
        na = q[:6].mean(0)-q[18:].mean(0); na /= np.linalg.norm(na); o2 = P[h]-q.mean(0); o2 = o2-np.outer(o2@na, na); rr = np.hypot(np.hypot(o2[:, 0], o2[:, 1]), o2[:, 2]/1.25); deep = (P[h]-q[18:].mean(0))@na
        hole[h] = np.maximum(1-sm(.049, .055, rr), (rr < .062)*(1-sm(.078, .086, deep)))
def along(stretch, twist=0):
    a = AL[:, None]*AX/stretch; q = Q
    if twist: t = AL*twist; c, s = np.cos(t)[:, None], np.sin(t)[:, None]; q = Q*c+np.cross(AX, Q)*s
    return q+a+OFF
def cells(size, stretch, wob, seed, twist=0, even=False):
    """Bark plates: distance to the nearest gap, a number per plate, and which side of the plate this is (light from the upper left)."""
    p = along(stretch, twist); p = p+wob*size*(np.c_[nz(along(3)*9+3), nz(along(3)*9+21), nz(along(3)*9+40)]-.5)
    u = np.unique(np.floor(p[::3]/size).astype(np.int32), axis=0); nb = np.stack(np.meshgrid(*[(-1, 0, 1)]*3, indexing='ij'), -1).reshape(-1, 3); g = (np.unique((u[:, None]+nb).reshape(-1, 3), axis=0)+.5)*size   # only cells that touch the tree
    g = g+np.random.default_rng(seed).uniform(-.45, .45, g.shape)*size; D, I = cKDTree(g).query(p, k=2, workers=2); w = np.linalg.norm(g[I[:, 1]]-g[I[:, 0]], axis=1)
    side = np.einsum('ij,ij->i', p-g[I[:, 0]], (N*0+np.array([-.45, -.45, .75])))/size
    gap = (D[:, 1]**2-D[:, 0]**2)/(2*w)
    if even:   # the pattern is long along the wood, so a line across the wood came out as many times thicker. Measure the real distance on the surface instead
        u = (g[I[:, 1]]-g[I[:, 0]])/w[:, None]; ua = np.einsum('ij,ij->i', u, AX)[:, None]*AX; u = u-ua+ua/stretch; u = u-np.einsum('ij,ij->i', u, N)[:, None]*N; gap = gap/np.maximum(np.linalg.norm(u, axis=1), .02)
    return gap.astype(np.float32), np.random.default_rng(seed+1).random(len(g))[I[:, 0]].astype(np.float32), np.clip(side, -1, 1).astype(np.float32)
# distance to the outer sharp edges of the shape, for painted light edges
edge = np.full(len(P), 9, np.float32); order = np.argsort(F, kind='stable'); st = np.searchsorted(F[order], np.arange(len(d['part'])+1))
for (a, b), f in zip(ed['E'], ed['F']):
    h = order[st[f]:st[f+1]]; v = b-a; t = np.clip((P[h]-a)@v/(v@v), 0, 1); edge[h] = np.minimum(edge[h], np.linalg.norm(P[h]-a-t[:, None]*v, axis=1))
mix = lambda a, b, t: a+(b-a)*np.reshape(t, (-1, 1))
def ramp(t, *c):
    t = np.clip(t, 0, 1)*(len(c)-1); i = np.minimum(t.astype(int), len(c)-2); K = np.array([hx(x) for x in c]); return mix(K[i], K[i+1], t-i)
soft = .6*nz(along(2.5)*7)+.4*nz(P*3+9); foot = 1-sm(0, .55, P[:, 2]); streak = nz(along(9)*34)
def edges(c, col, amt, wd=.011): return mix(c, hx(col), amt*(1-sm(.2, 1, edge/(wd*(.4+1.2*nz(P*14+7)))))*sm(.25, .6, nz(P*8+2)))
def cracks(count, seed=4):
    """Single short cracks along the wood, thin at both ends."""
    rng = np.random.default_rng(seed); a = np.zeros(len(P), np.float32); ok = np.where((hole < .1) & ~fresh & (N[:, 2] > -.6))[0]; got = []
    for i in rng.choice(ok, count*12):
        if len(got) >= count: break
        if got and min(np.linalg.norm(P[i]-P[g]) for g in got) < .11: continue
        got.append(i); L = rng.uniform(.05, .17); w = rng.uniform(.006, .012); near = np.where((OFF[:, 0] == OFF[i, 0]) & (np.abs(AL-AL[i]) < L) & (N@N[i] > .2))[0]; t = (AL[near]-AL[i])/L; side = np.cross(AX[i], N[i]); side /= np.linalg.norm(side)
        x = (Q[near]-Q[i])@side-rng.uniform(-.012, .012)*np.sin(t*2.6); y = np.linalg.norm(Q[near]-Q[i], axis=1); a[near] = np.maximum(a[near], (1-sm(.55, 1, np.abs(x)/np.maximum(w*(1-t*t), 1e-4)))*(y < .08))
    return a
def look(n):
    if n == '1':   # long uneven ridges with soft valleys that open and close
        g, k, s = cells(.062, 9, .8, 3); op = sm(.25, .62, nz(along(3)*8+60)); c = ramp(.56+.34*(k-.5)+.30*(soft-.5)+.12*s, '573C2E', '78543D', '946A4A', 'AE8159'); v = 1-sm(0, .004+.009*op, g); c = mix(c, hx('46302A'), (.25+.5*op)*v)
        return edges(c, 'BE946A', .55), 'E2BE86'
    if n == '2':   # big bark plates, the gaps fade out in places
        g, k, s = cells(.10, 3.6, .5, 8); op = sm(.30, .60, nz(P*5+33)); c = ramp(.56+(.10+.26*op)*(k-.5)+.25*(soft-.5)+.16*s, '573C2E', '7A563F', '966C4C', 'B28660'); c = mix(c, hx('4C342B'), .8*op*(1-sm(.0010, .0045+.003*op, g)))
        return edges(c, 'BE946A', .5), 'E2BE86'
    if n == '3':   # no lines at all, only soft paint and light edges
        c = ramp(.52+.75*(soft-.5)+.12*(streak-.5)-.22*foot, '513528', '74503A', '94694B', 'B08560'); return edges(c, 'CFA67A', .75, .016), 'E6C48E'
    if n == '4':   # nearly clean, a few short tapered cracks
        c = ramp(.56+.45*(soft-.5)-.15*foot, '6A4937', '8A6248', 'A57A59', 'BC936D'); c = mix(c, hx('4E3429'), .85*cracks(120))
        return edges(c, 'D2AC82', .6, .013), 'E8C892'
    if n == '5':   # old grey-brown oak with flat painted moss
        g, k, s = cells(.075, 8, .8, 14); c = ramp(.55+.30*(k-.5)+.30*(soft-.5)+.14*s, '433A34', '64574C', '82725F', 'A08E76'); c = mix(c, hx('322A27'), .60*(1-sm(0, .009, g))); c = edges(c, 'B3A188', .45)
        m = .62*foot+.55*np.clip(N[:, 2], 0, 1)*(P[:, 2] < 2.2)+.26*sm(-.2, .9, N@np.array([-.8, .55, .1], np.float32))*(1-sm(.6, 1.9, P[:, 2]))+.62*(nz(P*7+50)-.5)+.25*(nz(P*22+5)-.5); m = m-.29; a = sm(.55, .575, m); mc = ramp(.45+.9*(nz(P*9+70)-.5)+.5*(m-.65), '3E5426', '536E2D', '6F8A3A'); c = mix(c, c*.72, sm(.50, .55, m)); return np.where(a[:, None] > 0, mix(c, mc, a), c), 'D9C39A'
    if n == '6':   # twisting bands in a few flat tones
        w = nz(along(7, 1.1)*15+1.0*(nz(P*3+60)-.5)[:, None])*.75+.25*nz(along(6, 1.1)*31+8); t = np.zeros(len(P), np.float32)
        for a in (.36, .47, .58, .68): t += sm(a-.008, a+.008, w)/4
        return edges(ramp(t, '5E4132', '74513C', '876047', '986F51', 'AB805D'), 'C99E74', .5), 'E2BE86'
def chosen(strength, stretch=8, even=False):   # the user's choice: the bark of 5 in the color of 4, plain, no moss. even: all lines equally thin, also across the wood
    g, k, s = cells(.075, stretch, .8, 14, even=even); c = ramp(.56+.24*(k-.5)*strength+.36*(soft-.5)+.10*s*strength-.10*foot, '6A4937', '8A6248', 'A57A59', 'BC936D'); c = mix(c, hx('553A2D'), .62*strength*(1-sm(0, .009, g))); return edges(c, 'D2AC82', .55, .013), 'E8C892'
look_ = look; look = lambda n: chosen({'7': 1., '8': .55}[n]) if n in ('7', '8') else chosen(.55, {'9': 8, '10': 4.5}[n], True) if n in ('9', '10') else look_(n)
ix = distance_transform_edt(~on, return_distances=False, return_indices=True)
for n in todo:
    C, fr = look(n); C = np.where(fresh[:, None], hx(fr)*(.94+.12*streak[:, None]), C); C = mix(C, hx('2A1912'), hole); C[(N[:, 2] < -.9) & (P[:, 2] < .06)] = hx('4A3226')
    C = C*(.70+.30*ao**.8)[:, None]; I = np.zeros((*poly.shape, 3), np.float32); I[on] = np.clip(C, 0, 1); Image.fromarray((I[ix[0], ix[1]][::-1]*255+.5).astype(np.uint8)).save(f'{OUT}/{n}.png'); print('painted', n)
