"""Round tree A in autumn: the design. Same tree as summer. Some groups of leaf bunches turn red or gold, and leaves lie on the ground.
build() returns the shape. python autumn_design.py OUT.npz saves what the build needs. The summer shape comes from ../../making_of/sheet_shape.npz."""
import os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'making_of'))
import reference_sheet as summer
RED, GOLD, FALLEN, HEAP, ORANGE = 3, 4, 5, 6, 7; un = lambda v: v/np.linalg.norm(v)
def build(seed=11):
    b = summer; V = b.V.copy(); F = [list(f) for f in b.FACES]; part = b.PART.astype(int).copy(); card = b.CARD.astype(int).copy(); N = b.Q['N'].astype(float).copy(); uv = b.Q['UV'].copy(); tone = b.TONE.copy(); near = np.arange(len(F)) < b.NR; r = random.Random(seed); names = list(b.NAMES); c2 = b.c2
    tone[card > 0] = ORANGE
    # color groups: round patches of 4 to 9 bunches. Gold sits high, red sits low and on the outside. Both cards of a bunch have one color
    pairs = [(int(c2[i]), int(c2[i+1])) for i in range(0, len(c2)-1, 2)]; mid = np.array([V[F[p[0]]].mean(0) for p in pairs]); kind = np.zeros(len(pairs), int); seeds = []; order = list(range(len(pairs))); r.shuffle(order)
    for want, count, ok in ((GOLD, 9, lambda m: m[2] > 3.1), (RED, 13, lambda m: m[2] < 3.7 and np.linalg.norm(m[:2]) > .8)):
        k = 0
        for i in order:
            if k == count: break
            if not ok(mid[i]) or any(np.linalg.norm(mid[i]-mid[s]) < .85 for s in seeds): continue
            seeds.append(i); k += 1; R = r.uniform(.30, .46); kind[(np.linalg.norm(mid-mid[i], axis=1) < R) & (kind == 0)] = want
    for p, k in zip(pairs, kind):
        if k: tone[list(p)] = k
    # leaves on the ground: two folded triangles each. The wind comes from the left, so more of them lie on the right
    roots = np.concatenate([V[F[f]] for f in range(b.NR) if card[f] == 0]); roots = roots[roots[:, 2] < .35][:, :2]; vs, fs, mids = [], [], []; o = len(V); n = 0
    while n < 40:
        a, q = r.random()*math.tau, .60+1.25*r.random()**.85; x, y = math.cos(a)*q, math.sin(a)*q
        if x < 0 and r.random() < .55: continue
        c = np.array([x, y, .006]); L, w = r.uniform(.17, .23), r.uniform(.052, .070); t = r.random()*math.tau; e = np.array([math.cos(t), math.sin(t), 0]); g = np.array([-e[1], e[0], 0]); up = r.uniform(.03, .05)
        if np.linalg.norm(roots-c[:2], axis=1).min() < .20 or any(np.linalg.norm(c-m) < .22 for m in mids): continue
        k = o+len(vs); mids.append(c); vs += [c-e*L*.5, c-e*L*.05-g*w+[0, 0, up], c+e*L*.5+[0, 0, up*.4], c-e*L*.05+g*w+[0, 0, up]]; fs += [[k, k+1, k+2], [k, k+2, k+3]]; n += 1
    # small heaps in the corners between the roots: two flat leaf cards on top of each other
    hv, hf, hn = [], [], 0; o2 = o+len(vs); ang = [math.atan2(*(b.SIZE[f'root_{i}'][:3]+b.SIZE[f'root_{i}'][3:])[[1, 0]]) % math.tau for i in range(1, 6)]; ang.sort()
    for i, a in enumerate(ang):
        m = a+((ang[(i+1) % 5]-a) % math.tau)/2; c = np.array([math.cos(m), math.sin(m), 0])*.47
        for j, s in enumerate((.25, .22)):
            t = r.random()*math.tau; e = np.array([math.cos(t), math.sin(t), 0]); g = np.array([-e[1], e[0], 0]); out = un(c); h = c+out*(.04-.05*j)+[0, 0, .035+.035*j]; k = o2+len(hv)
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): d = (e*p+g*q)*s; hv.append(h+d-np.array([0, 0, 1])*(d@out)*.13)
            hf.append([k, k+1, k+2, k+3])
        hn += 1
    m, mh = len(fs), len(hf); V = np.concatenate([V, vs, hv]); F += fs+hf; z = lambda a, v: np.concatenate([a, v]); A = len(names); names += ['fallen leaf', 'leaf heap']; part = z(part, [A]*m+[A+1]*mh); tone = z(tone, [FALLEN]*(m+mh)); card = z(card, [4]*m+[HEAP]*mh); N = z(N, [(0, 0, 0)]*m+[(-.2, -.2, 1.)]*mh); uv = z(uv, np.concatenate([np.zeros((m, 4, 2)), np.tile(np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float), (mh, 1, 1))])); near = z(near, [True]*(m+mh))
    return dict(V=V, F=F, part=part, tone=tone, card=card, N=N, uv=uv, near=near, names=names, FALL=A, HEAP=A+1, pairs=pairs, kind=kind, red=int((kind == RED).sum()), gold=int((kind == GOLD).sum()), groups=len(seeds), seeds=seeds, fallen=n, heaps=hn, fall_v=np.array(vs), fall_f=np.array(fs)-o, heap_v=np.array(hv), heap_f=np.array(hf)-o2)
def center(s):   # the middle of the drawing views
    import importlib.util as u; q = u.spec_from_file_location('autumn_sheet', os.path.join(HERE, 'reference_sheet.py')); m = u.module_from_spec(q); q.loader.exec_module(m); return m.C
if __name__ == '__main__':
    s = build(); print({k: s[k] for k in ('groups', 'red', 'gold', 'fallen', 'heaps')}); np.savez_compressed(sys.argv[1], cards=np.array([[s['V'][s['F'][c]].mean(0) for c in p] for p in s['pairs']]), center=center(s), **{k: s[k] for k in ('kind', 'fall_v', 'fall_f', 'heap_v', 'heap_f')})
