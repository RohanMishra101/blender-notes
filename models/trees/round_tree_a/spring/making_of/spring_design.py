"""Round tree A in spring: the design. Same tree as summer. On some leaf bunches sits a blossom bunch, and petals lie on the ground.
build() returns the shape with the blossoms. The summer shape comes from ../../making_of/sheet_shape.npz."""
import os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'making_of'))
import reference_sheet as summer
SIZES = (.80, .66, .56); un = lambda v: v/np.linalg.norm(v)
def build(seed=7):
    b = summer; V = b.V.copy(); F = [list(f) for f in b.FACES]; part = b.PART.astype(int).copy(); card = b.CARD.astype(int).copy(); N = b.Q['N'].astype(float).copy(); uv = b.Q['UV'].copy(); tone = b.TONE.copy(); near = np.arange(len(F)) < b.NR; r = random.Random(seed); names = list(b.NAMES); c2 = b.c2
    # which bunches: small groups of one to three, more on top and on the outside, none on the underside
    pairs = [(c2[i], c2[i+1]) for i in range(0, len(c2)-1, 2)]; mid = np.array([V[F[p[0]]].mean(0) for p in pairs]); nr = np.array([un(N[p[0]]) for p in pairs]); size = np.array([np.linalg.norm(V[F[p[0]][1]]-V[F[p[0]][0]]) for p in pairs]); seeds, taken = [], {}
    order = list(range(len(pairs))); r.shuffle(order); out = lambda i: np.linalg.norm(mid[i][:2]) > .55 or mid[i][2] > 3.2
    for i in order:
        if nr[i][2] < -.30 or not out(i) or size[i] < .45: continue
        if all(np.linalg.norm(mid[i]-mid[s]) > (.62 if mid[i][2] > 3 else .74) for s in seeds): seeds.append(i); taken[i] = 0
    for s in seeds:
        near_ = [j for j in np.argsort(np.linalg.norm(mid-mid[s], axis=1)) if j not in taken and .20 < np.linalg.norm(mid[j]-mid[s]) < .42 and nr[j]@nr[s] > .5 and size[j] > .45]
        for k in range(min(len(near_), r.choice((0, 1, 1, 2)))): taken[near_[k]] = k+1
    B = len(names); names.append('blossom'); PET = B+1; names.append('petal')
    # the flat leaf card stays, so no bald spot shows. The standing card becomes blossom, and one new flat blossom card lies on top
    top, tops = [], []
    for i, k in taken.items():
        a, f = pairs[i]; c = V[F[a]].mean(0); top.append(c+(V[F[a]]-c)*SIZES[k]+nr[i]*.085); c = V[F[f]].mean(0); V[F[f]] = c+(V[F[f]]-c)*SIZES[k]+nr[i]*.085; part[f] = B; tone[f] = 3; card[f] = 3; tops.append(a)
    o = len(V); q = len(F); V = np.concatenate([V]+top); F += [[o+4*j+x for x in range(4)] for j in range(len(top))]; ex = lambda a, v: np.concatenate([a, v]); part = ex(part, [B]*len(top)); tone = ex(tone, [3]*len(top)); card = ex(card, [3]*len(top)); N = ex(N, N[tops]); uv = ex(uv, uv[tops]); near = ex(near, [True]*len(top)); pairs = {i: (q+j, pairs[i][1]) for j, i in enumerate(taken)}
    roots = np.concatenate([V[F[f]] for f in range(b.NR) if card[f] == 0]+[V[F[f]].mean(0)[None] for f in range(b.NR) if card[f] == 0]); roots = roots[roots[:, 2] < .35][:, :2]
    # fallen petals: two folded triangles each, under the crown
    vs, fs = [], []; o = len(V); n = 0
    while n < 26:
        a, q = r.random()*math.tau, .62+1.15*r.random()**.8; x, y = math.cos(a)*q, math.sin(a)*q; t = r.random()*math.tau; L, w = r.uniform(.075, .10), r.uniform(.05, .065); e = np.array([math.cos(t), math.sin(t), 0]); g = np.array([-e[1], e[0], 0]); c = np.array([x, y, .006])
        if np.linalg.norm(roots-c[:2], axis=1).min() < .17 or any(np.linalg.norm(c-v) < .20 for v in vs[::4]): continue
        k = o+len(vs); vs += [c-e*L, c-g*w+[0, 0, .03], c+e*L*.9, c+g*w+[0, 0, .03]]; fs += [[k, k+1, k+2], [k, k+2, k+3]]; n += 1
    # far-away tree: small three-sided pink points on the balls, only where a blossom group is
    far = np.where(~near & (card == 1))[0]; fc = np.array([V[F[f]].mean(0) for f in far]); fn = np.array([un(np.cross(V[F[f][1]]-V[F[f][0]], V[F[f][2]]-V[F[f][0]])) for f in far]); vf, ff = [], []; o2 = o+len(vs)
    for s in seeds[::2][:24]:
        d = nr[s]; best = None
        for f, nn in zip(far, fn):   # where a line from outside meets the ball
            a, p1, p2 = V[F[f][0]], V[F[f][1]], V[F[f][2]]; k = nn@-d
            if abs(k) < 1e-6: continue
            t = nn@(a-(mid[s]+d))/k; h = mid[s]+d-d*t
            if t > 0 and all(np.cross(q-p, h-p)@nn >= -1e-9 for p, q in ((a, p1), (p1, p2), (p2, a))) and (best is None or t < best[0]): best = (t, h, nn)
        if best is None: continue
        h, nn = best[1], best[2]; nn = nn if nn@d > 0 else -nn; e = un(np.cross(nn, [.3, .2, 1.])); g = np.cross(nn, e); R = r.uniform(.25, .32); t0 = r.random()*6; k = o2+len(vf); vf += [h-nn*.02+(e*math.cos(t0+j*math.tau/3)+g*math.sin(t0+j*math.tau/3))*R for j in range(3)]+[h+nn*.15]; ff += [[k, k+1, k+3], [k+1, k+2, k+3], [k+2, k, k+3]]
    m, mf = len(fs), len(ff); V = np.concatenate([V, vs, vf]); F += fs+ff; z = lambda a, v: np.concatenate([a, v]); part = z(part, [PET]*m+[len(names)]*mf); names.append('far blossom'); tone = z(tone, [3]*(m+mf)); card = z(card, [4]*m+[5]*mf); N = z(N, np.zeros((m+mf, 3))); uv = z(uv, np.zeros((m+mf, 4, 2))); near = z(near, [True]*m+[False]*mf)
    return dict(V=V, F=F, part=part, tone=tone, card=card, N=N, uv=uv, near=near, names=names, B=B, PET=PET, groups=len(seeds), bunches=len(taken), petals=n, pairs=[pairs[i] for i, k in taken.items() if k == 0], far=mf//3,
                quads=np.array([V[F[f]] for i in taken for f in pairs[i]]), source=np.array([c2.tolist().index(f) for i in taken for f in (tops[list(taken).index(i)], pairs[i][1])]), petal_v=np.array(vs), petal_f=np.array(fs), far_v=np.array(vf), far_f=np.array(ff))
if __name__ == '__main__':   # python spring_design.py OUT.npz    saves what build_spring.py needs
    s = build(); print({k: s[k] for k in ('groups', 'bunches', 'petals', 'far')}); np.savez_compressed(sys.argv[1], **{k: s[k] for k in ('quads', 'source', 'petal_v', 'petal_f', 'far_v', 'far_f')})
