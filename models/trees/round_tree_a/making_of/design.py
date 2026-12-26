"""Round tree A: the shape of the design. Base shape from design_shape.json (the approved Classic look), plus the details that give it character.
build() returns verts, faces, part, tone, marks for ink.py, and the names of the parts."""
import json, os, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TRUNK, LEFT, RIGHT, BIG, BL, BR, BF, BB = range(8); PHI = (1+5**.5)/2
unit = lambda v: np.array(v, float)/np.linalg.norm(v)
def build():
    m = json.load(open(HERE+'/design_shape.json')); V = np.array(m['v']); F = [list(f) for f in m['f']]; key = {}; ids = [key.setdefault(tuple(np.round(p, 4)), len(key)) for p in V]; par = list(range(len(key)))
    def find(a):
        while par[a] != a: a = par[a]
        return a
    for f in F:
        for i in f[1:]: par[find(ids[i])] = find(ids[f[0]])
    r = [find(ids[f[0]]) for f in F]; o = list(dict.fromkeys(r)); part = [o.index(x) for x in r]; of = {i: p for f, p in zip(F, part) for i in f}; P = np.array([of[i] for i in range(len(V))]); tone = [1 if p < 3 else 0 for p in part]
    normal = lambda f: unit(np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]]))
    V[(P == TRUNK) & (V[:, 2] < .15), 2] = 0; V[(P == TRUNK) & (V[:, 2] > 1.8)] += [.03, 0, .4]
    depth = lambda q, ball: min(min(-np.dot(normal(f), x-V[f[0]]) for f, k in zip(F, part) if k == ball) for x in q)
    for p, ball, b in ((LEFT, BL, (-.72, .05, 2.05)), (RIGHT, BR, (.75, -.05, 2.15))):
        b = np.array(b); e = (P == p) & (np.linalg.norm(V-b, axis=1) < .13); d = unit(V[P == ball].mean(0)-b); V[e] += d*.15
        while depth(V[e], ball) < .10: V[e] += d*.02
    VV = [list(map(float, v)) for v in V]; names = {i: n for i, n in enumerate(('trunk', 'left branch', 'right branch', 'big ball', 'left ball', 'right ball', 'front ball', 'back ball'))}; marks = []; rnd = random.Random(12)
    base = [(list(f), p) for f, p in zip(F, part)]
    def add(name, vs, fs, tn):
        k = max(names)+1; names[k] = name; o = len(VV); VV.extend([list(map(float, v)) for v in vs])
        for i, f in enumerate(fs): F.append([o+x for x in f]); part.append(k); tone.append(tn[i] if isinstance(tn, list) else tn)
        return k
    # roots: five uneven toes that run out from the foot
    for a, L, w, h in ((-1.95, .50, .15, .30), (-.75, .36, .13, .26), (.35, .56, .16, .32), (1.75, .40, .14, .27), (3.05, .52, .15, .31)):
        d = np.array([math.cos(a), math.sin(a), 0]); e = np.array([-d[1], d[0], 0]); vs = []
        for q, ww, hh, side in ((.12, w, h+.16, 0), (.33, w, h*.72, .01), (.33+L*.55, w*.62, h*.30, .04), (.33+L, w*.16, .015, .10)): c = d*q+e*side*(1 if L > .45 else -1); vs += [c-e*ww, c-e*ww*.45+[0, 0, hh], c+e*ww*.45+[0, 0, hh], c+e*ww]
        fs = [[i*4+k, i*4+k+1, i*4+k+5, i*4+k+4][::-1] for i in range(3) for k in range(3)]+[[12, 13, 14, 15][::-1]]; k = add('root', vs, fs, 1); v = np.array(vs)
        marks.append((k, [v[5]*.6+v[6]*.4, v[9]*.45+v[10]*.55, (v[9]+v[10]+v[13]+v[14])/4]))
    # a broken branch: a short stub with a slanted, splintered end
    a0 = np.array([.10, -.10, .92]); d = unit([.62, -.62, .55]); s1 = unit(np.cross(d, [0, 0, 1])); u1 = np.cross(s1, d); n = 6; vs = []
    for q, rr in ((0, .105), (.22, .085)): vs += [a0+d*q+(s1*math.cos(math.tau*k/n)+u1*math.sin(math.tau*k/n))*rr for k in range(n)]
    ends = [.30, .42, .36, .52, .33, .29]; vs += [a0+d*ends[k]+(s1*math.cos(math.tau*k/n)+u1*math.sin(math.tau*k/n))*.08 for k in range(n)]+[a0+d*.30]
    k = add('broken branch', vs, [[i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j] for i in range(2) for j in range(n)]+[[2*n+j, 2*n+(j+1) % n, 3*n] for j in range(n)], [1]*12+[0]*6)
    # on the trunk: a point and directions on one of its faces
    def on(face, u, v):   # u around, v up, both 0 to 1
        q = V[F[face]]; return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v
    T = [i for i, (f, p) in enumerate(base) if p == TRUNK and len(f) == 4]; ring = lambda i: T[i*7:i*7+7]; faces = {round(math.degrees(math.atan2(*normal(F[i])[[0, 1]]*[1, -1]))) % 360: i for i in ring(1)}
    near = lambda i, deg: min(ring(i), key=lambda f: abs((math.degrees(math.atan2(normal(F[f])[0], -normal(F[f])[1]))-deg+180) % 360-180))
    def knot(face, u, v, R):
        c = on(face, u, v); nn = normal(F[face]); e = unit(on(face, 1, v)-on(face, 0, v)); up = np.cross(nn, e); n = 6; vs = []
        for rr, hh in ((R*1.25, -.015), (R, .035), (R*.55, .028), (R*.42, -.03)): vs += [c+nn*hh+(e*math.cos(math.tau*k/n+.3)+up*1.25*math.sin(math.tau*k/n+.3))*rr*(1+.10*math.sin(k*2.3)) for k in range(n)]
        add('knot hole', vs, [[i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j] for i in range(3) for j in range(n)]+[[3*n+j for j in range(n)]], 1)
    knot(near(1, -25), .5, .62, .075)
    # loose bark: thin plates that stand off the trunk
    def plate(face, u0, u1, v0, v1, bend):
        nn = normal(F[face]); q = [(u0, v0+.06), ((u0+u1)/2, v0), (u1, v0+.09), (u1-.05, (v0+v1)/2), (u1, v1-.1), ((u0+u1)/2-.06, v1), (u0+.04, v1-.14)]; low = [on(face, *p)-nn*.01 for p in q]; top = [on(face, *p)+nn*(.028+bend*max(0, .5-p[1])) for p in q]; n = len(q)
        k = add('loose bark', low+top, [[n+i for i in range(n)]]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)], 1); marks.append((k, [on(face, (u0+u1)/2, v0+(v1-v0)*t)+nn*(.03+bend*max(0, .5-(v0+(v1-v0)*t))) for t in (.25, .5, .72)]))
    plate(near(1, 65), .12, .72, .10, .58, .05); plate(near(2, -5), .25, .85, .04, .42, .02); plate(near(1, 190), .2, .82, .35, .88, .0); plate(near(1, 260), .15, .7, .05, .5, .04); plate(near(2, 150), .2, .75, .10, .46, .02)
    # bark cracks: long, slightly bent lines, two or three on a face
    for i in range(3):
        for f in ring(i):
            for _ in range(2 if i else 1):
                u, v0, L = rnd.uniform(.2, .8), rnd.uniform(.08, .5), rnd.uniform(.2, .42); marks.append((TRUNK, [on(f, min(.93, max(.07, u+rnd.uniform(-.07, .07))), v0+L*t) for t in (0, .35, .7, 1)]))
    for p in (LEFT, RIGHT):
        for f, q in base:
            if q == p and len(f) == 4: c = V[f]; u = rnd.uniform(.3, .7); marks.append((p, [(c[0]*(1-u)+c[1]*u)*(1-t)+(c[3]*(1-u)+c[2]*u)*t for t in (rnd.uniform(.1, .3), rnd.uniform(.5, .8))]))
    # leaf masses: smaller lumps, sunk deep where the balls meet and along the rim, so the crown looks grown and not like five balls
    ico = [unit(v) for v in [(s1*1, s2*PHI, 0) for s1 in (-1, 1) for s2 in (-1, 1)]+[(0, s1*1, s2*PHI) for s1 in (-1, 1) for s2 in (-1, 1)]+[(s2*PHI, 0, s1*1) for s1 in (-1, 1) for s2 in (-1, 1)]]
    tri = [(a, b, c) for a in range(12) for b in range(a+1, 12) for c in range(b+1, 12) if all(np.linalg.norm(ico[x]-ico[y]) < 1.1 for x, y in ((a, b), (b, c), (a, c)))]; tri = [t if np.dot(np.cross(ico[t[1]]-ico[t[0]], ico[t[2]]-ico[t[0]]), ico[t[0]]) > 0 else t[::-1] for t in tri]
    cen = {b: V[P == b].mean(0) for b in (BIG, BL, BR, BF, BB)}
    def surf(ball, d):
        d = unit(d); best = 9
        for f, p in base:
            if p == ball:
                nn = normal(f); k = np.dot(nn, d)
                if k > 1e-6: best = min(best, np.dot(nn, V[f[0]]-cen[ball])/k)
        return cen[ball]+d*best
    mid = {}; vs2 = [np.array(v) for v in ico]; tri2 = []
    def half(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: mid[k] = len(vs2); vs2.append(unit(vs2[a]+vs2[b]))
        return mid[k]
    for a, b, c in tri: x, y, z = half(a, b), half(b, c), half(a, c); tri2 += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
    def clump(c, R, name='leaf mass', fine=True, flat=.78):
        A = np.array(c); t = rnd.uniform(0, 6); M = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]); vs = []
        for v in (vs2 if fine else ico): q = (M@v)*R*rnd.uniform(.91, 1.09)*np.array([1.12, 1.12, flat]); q[2] = max(q[2], -R*flat*.5+(q[2]+R*flat*.5)*.3); vs.append(A+q)
        return add(name, vs, tri2 if fine else tri, 0)
    for c, R in (((.66, -.70, 2.42), .47), ((-.52, -.72, 2.62), .45), ((.60, .66, 2.55), .50), ((-.66, .62, 2.42), .48)): clump(c, R)                       # in the gaps between the balls
    for ball, d, R, deep in ((BIG, (-.90, -.05, .42), .52, .58), (BIG, (.72, -.12, .72), .55, .62), (BIG, (.05, .85, .55), .52, .60)): clump(surf(ball, d)-unit(d)*R*deep, R)   # on the outline
    # a small twig with its own leaves hangs out under the crown
    p0, p1, p2 = np.array([.47, -.05, 1.86]), np.array([.86, -.22, 1.80]), np.array([1.12, -.30, 1.88]); vs = []; n = 5; d = unit(p2-p0); s1 = unit(np.cross(d, [0, 0, 1])); u1 = np.cross(s1, d)
    for c, rr in ((p0, .05), (p1, .04), (p2, .03)): vs += [c+(s1*math.cos(math.tau*k/n)+u1*math.sin(math.tau*k/n))*rr for k in range(n)]
    add('twig', vs, [[i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j] for i in range(2) for j in range(n)]+[[2*n+j for j in range(n)]], 1); clump(p2+[.08, -.03, .04], .20, 'twig leaves', False, .85)
    # leaf fans: three folded leaves that stick out together, at the lower edges and on the twig
    def leaf(b, out, L, w):
        e = unit(np.cross(out, [0, 0, 1.])); up = np.cross(e, out); b = b-out*.08; droop = np.array([0, 0, -.22*L])
        k = add('leaf', [b-e*w*.25, b+out*L*.35-e*w, b+out*L*.72-e*w*.72+droop*.5, b+out*L+droop, b+out*L*.72+e*w*.72+droop*.5, b+out*L*.35+e*w, b+e*w*.25, b+up*.03, b+out*L*.5+up*.06], [[0, 1, 8, 7], [1, 2, 8], [2, 3, 8], [3, 4, 8], [4, 5, 8], [5, 6, 7, 8], [0, 6, 5, 4, 3, 2, 1]], 0)
    for ball, d in ((BL, (-.95, -.15, -.38)), (BF, (.30, -.92, -.40)), (BR, (.92, .10, -.36)), (BB, (.35, .90, -.38)), (BIG, (-.62, .10, .95))):
        c = surf(ball, d); a0_ = math.atan2(d[1], d[0])
        for da, L in ((-.62, .27), (0, .36), (.62, .28)): a = a0_+da; side = np.array([-math.sin(a0_), math.cos(a0_), 0]); leaf(c+side*math.sin(da)*.10, unit([math.cos(a), math.sin(a), -.30 if d[2] < 0 else .75]), L*1.1, L*.36)
    # leaf strokes: little hooked lines, a few on the balls, more toward the shade
    for f, p in base:
        if p < 3: continue
        q = V[f]; c = q.mean(0); nn = normal(f); e = unit(np.cross([0, 0, 1.], nn)+1e-6); up = np.cross(nn, e); size = math.sqrt(np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0]))/2)
        if rnd.random() < (.75 if nn[2] < .1 else .42):
            for _ in range(rnd.choice((1, 2, 2, 3))):
                a, b = rnd.random(), rnd.random(); a, b = (1-a, 1-b) if a+b > 1 else (a, b); z = c*.45+(q[0]+a*(q[1]-q[0])+b*(q[2]-q[0]))*.55; w = min(.075, size*.16)*rnd.uniform(.8, 1.2); marks.append((p, [z-e*w+up*w*.5+nn*.004, z-e*w*.35-up*w*.35+nn*.004, z+e*w*.35-up*w*.35+nn*.004, z+e*w+up*w*.5+nn*.004]))
    # every face must point outward, or the shading is wrong: make neighbours agree inside a part, then turn the part if its volume is negative
    VV = np.array(VV)
    for k in names:
        ix = [i for i, p in enumerate(part) if p == k]; key = {}; vid = lambda v: key.setdefault(tuple(np.round(VV[v], 4)), len(key)); E = {}
        for i in ix:
            for a, b in zip(F[i], F[i][1:]+F[i][:1]): E.setdefault(frozenset((vid(a), vid(b))), []).append(i)
        way = lambda i, e: next(1 if (vid(a) < vid(b)) else -1 for a, b in zip(F[i], F[i][1:]+F[i][:1]) if frozenset((vid(a), vid(b))) == e); left = set(ix)
        while left:
            stack = [left.pop()]; shell = list(stack)
            while stack:
                i = stack.pop()
                for e in [frozenset((vid(a), vid(b))) for a, b in zip(F[i], F[i][1:]+F[i][:1])]:
                    for j in E[e]:
                        if j in left:
                            if way(j, e) == way(i, e): F[j] = F[j][::-1]
                            left.discard(j); stack.append(j); shell.append(j)
            c = np.mean([VV[v] for i in shell for v in F[i]], 0)
            if sum(np.dot(VV[F[i][0]]-c, np.cross(VV[F[i][q]]-c, VV[F[i][q+1]]-c)) for i in shell for q in range(1, len(F[i])-1)) < 0:
                for i in shell: F[i] = F[i][::-1]
    return VV, F, part, tone, marks, names
