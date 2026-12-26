"""Every tree of the planet as a recipe for tree_kit.py. shape('round_tree_b', 'autumn') gives the finished shape.
Seasons: leafy trees have summer, spring, autumn and winter. Pines, the cypress, dead trees, stumps and logs have summer (their normal look) and snow. Palms have summer only."""
import os, math
import numpy as np
from tree_kit import *
HERE = os.path.dirname(os.path.abspath(__file__)); LEAFY, GREEN, ONE = ('summer', 'spring', 'autumn', 'winter'), ('summer', 'snow'), ('summer',)
T = {}
def tree(name, title, seasons, **k):
    def w(f): T[name] = dict(f=f, title=title, seasons=seasons, **k); return f
    return w
def finish(t, gap=.235, size=.56, spring=lambda t: t.blossoms(), autumn={}, winter={}, **k):
    if t.bare: t.branches(); t.snow(**winter); return
    t.leaves(gap, size, **k)
    if t.season == 'spring': spring(t)
    if t.season == 'autumn': t.colors(**autumn)
def polar(r, turn): a = math.radians(turn); return r*math.sin(a), -r*math.cos(a)   # turn 0 is the front, 90 the right side
# ================================================================ round
@tree('round_tree_a', 'ROUND TREE A', ('winter',), seed=3)
def _(t):   # the wood is the finished summer model
    import sys; sys.path.insert(0, os.path.join(HERE, '..', 'round_tree_a', 'making_of'))
    Q = np.load(os.path.join(HERE, '..', 'round_tree_a', 'making_of', 'sheet_shape.npz')); nm = [str(n) for n in Q['names']]; V = Q['V'].astype(float); near = int(Q['near'])
    if t.far:
        i = [f for f in range(near, len(Q['F'])) if nm[Q['part'][f]] == 'far wood']; t.raw('trunk', V, [[int(v) for v in Q['F'][f] if v >= 0] for f in i], WOOD); ring = lambda c, r, d: np.array([A(*c)+(ortho(un(A(*d)))*math.cos(a)+np.cross(un(A(*d)), ortho(un(A(*d))))*math.sin(a))*r for a in np.arange(5)*tau/5])
    else:
        import reference_sheet as S
        mk = S.marks()
        for n in ('trunk', 'root_1', 'root_2', 'root_3', 'root_4', 'root_5', 'left_branch', 'right_branch', 'twig', 'broken_branch', 'knot_hole'):
            i = [f for f in range(near) if nm[Q['part'][f]] == n]; F = [[int(v) for v in Q['F'][f] if v >= 0] for f in i]; u = sorted({v for f in F for v in f}); mp = {v: k for k, v in enumerate(u)}; t.raw(n.replace('_', ' '), S.V[u], [[mp[v] for v in f] for f in F], [int(S.TONE[f]) if S.TONE[f] != 0 else FRESH for f in i], [p for q, p in mk if q == S.ID[n]])
    top = V[[v for f in range(near) if nm[Q['part'][f]] == 'trunk' for v in Q['F'][f] if v >= 0]]
    def end(n, pt):   # the open end of a part: the ring of points that lies farthest along it
        P = V[sorted({int(v) for f in range(near) if nm[Q['part'][f]] == n for v in Q['F'][f] if v >= 0})]; P = np.unique(P.round(5), axis=0); d = un(A(*pt)); k = P[P@d > (P@d).max()-.10]; c = k.mean(0); e = ortho(d); g = np.cross(d, e); return c, d, k[np.argsort([math.atan2((p-c)@g, (p-c)@e) for p in k])]
    for n, d, w, far_c, r in (('trunk', (0, 0, 1), 'top', (.05, .02, 3.35), .72), ('left branch', (-.72, .02, .72), 'left', (-1.05, -.08, 2.72), .72), ('right branch', (.68, -.05, .74), 'right', (1.08, -.02, 2.78), .74)):
        c, dd, G = end(n.replace(' ', '_'), d); R = np.linalg.norm(G-c, axis=1).mean(); t.tubes[n] = dict(G=np.array([G-dd*.5, G]), P=np.array([c-dd*.5, c]), R=A(R*1.1, R), D=np.array([dd, dd])); t.stems.append((w, A(*far_c), r, (1, 1, 1), n, 4))
    t.tubes['trunk'].update(P=A(0, 0, 0, .05, 0, 2.45).reshape(2, 3), R=A(.24, .16)); t.stems += [('front', A(.10, -.66, 2.42), .60, (1, 1, 1), 'trunk', 3), ('back', A(-.12, .74, 2.95), .60, (1, 1, 1), 'trunk', 3)]
    if not t.far:   # these get their snow like all other wood
        for n, P in (('broken branch', [(.12, -.10, .92), (.40, -.29, 1.12)]), ('twig', [(.50, -.06, 1.84), (.85, -.18, 1.80), (1.08, -.27, 1.86)])): R = (.085, .055) if n[0] == 'b' else (.06, .05, .035); G = np.zeros((len(P), 6, 3)); t.tubes[n] = dict(G=G, P=np.array(P), R=A(*R), D=np.array([un(A(*P[-1])-A(*P[0]))]*len(P)))
    t.branches(); t.snow(lumps=False)   # no snow lumps in the forks: they looked like blocks stuck on the trunk
@tree('round_tree_b', 'ROUND TREE B: BALL BRANCHES', LEAFY, seed=8, bloom='F6F1E4', look='white')
def _(t):
    t.tube('trunk', [(0, 0, 0, .29), (.02, 0, .35, .19), (-.05, 0, 1.0, .165), (-.03, .02, 1.7, .15), (.06, 0, 2.6, .125), (.0, -.02, 3.35, .10), (0, 0, 3.95, .08)], 7, flare=[1.2, .95, 1.1], cracks=14); t.roots(4, .22, .40, h=.30, turn=.5)
    for i, (z, tu, L, up, r, zz) in enumerate(((1.15, 78, 1.18, .72, .52, .95), (1.62, 262, 1.22, .80, .64, .9), (2.15, 22, 1.05, .55, .56, .92), (2.35, 128, 1.22, .72, .66, .88), (2.75, 212, 1.02, .66, .60, .9), (3.0, 318, .92, .66, .56, .95))):
        x, y = polar(1, tu); e = polar(1, tu+90); b = .10*(-1)**i; t.tube(f'branch {i+1}', [(0, 0, z, .095), (x*L*.42+e[0]*b, y*L*.42+e[1]*b, z+up*.22, .078), (x*L*.8+e[0]*b, y*L*.8+e[1]*b, z+up*.62, .062), (x*L, y*L, z+up*.92, .05)], 6, cracks=2); t.ball(f'ball {i+1}', (x*L, y*L, z+up+.26), r, (1.02, 1.02, zz), f'branch {i+1}'); q = polar(r*.62, tu+(70 if i % 2 else -70)); t.ball(f'small ball {i+1}', (x*L+q[0], y*L+q[1], z+up+.10), r*.52, (1, 1, .85), f'branch {i+1}', sub=1, twigs=1)
    t.ball('top ball', (.02, -.03, 4.35), .74, (1.05, 1, .9), 'trunk'); t.ball('small top ball', (.45, .28, 4.12), .42, (1, 1, .85), 'trunk', sub=1, twigs=1)
    t.tube('broken branch', [(0, 0, 1.38, .075), (*polar(.32, 338), 1.50, .062), (*polar(.52, 332), 1.70, .05)], 6, cap='broken'); t.knot('knot hole', 'trunk', .27, 14, .08); finish(t, .215, .55, autumn=dict(first=.16, second=.26))
@tree('round_tree_c', 'ROUND TREE C: LEANING', LEAFY, seed=5, bloom='E56A8E', look='deep pink')
def _(t):
    t.tube('trunk', [(-.62, 0, 0, .28), (-.52, 0, .28, .20), (-.28, .02, .72, .175), (.04, .02, 1.12, .165), (.14, 0, 1.58, .15), (.02, -.02, 2.02, .13), (-.14, 0, 2.38, .11)], 7, flare=[1.2, .95, 1.1], cracks=13); t.roots(4, .22, .46, h=.26, at=(-.62, 0), turn=2.2)
    t.tube('branch 1', [(.06, .02, 1.18, .11), (.42, -.04, 1.42, .09), (.74, -.02, 1.62, .078), (1.0, 0, 1.92, .06)], 6, cracks=3); t.tube('branch 2', [(.10, 0, 1.72, .085), (-.20, .22, 1.98, .068), (-.52, .30, 2.22, .055)], 6, cracks=2)
    t.ball('big ball', (-.18, 0, 2.72), 1.0, (1.12, 1.02, .82), 'trunk', twigs=5); t.ball('side ball', (1.12, -.05, 2.22), .72, (1.12, 1, .82), 'branch 1', twigs=4); t.ball('leaf mass 1', (-.82, .30, 2.45), .52, (1, 1, .85), 'branch 2'); t.ball('leaf mass 2', (.42, -.52, 2.46), .46, (1, 1, .8), 'trunk', sub=1, twigs=1); t.ball('leaf mass 3', (.48, .50, 2.58), .50, (1, 1, .8), 'trunk', sub=1, twigs=1)
    t.tube('broken branch', [(-.25, .02, .82, .08), (-.45, -.14, 1.06, .066), (-.52, -.22, 1.26, .055)], 6, cap='broken'); t.knot('knot hole', 'trunk', .66, -28, .08); finish(t, .225, .58, spring=lambda t: t.blossoms(share=.85, petals=40), autumn=dict(first=.18, second=.12, fallen=36))
@tree('round_tree_d', 'ROUND TREE D: OLD OAK', LEAFY, seed=11, bloom='D9CE62', look='yellow tassels')
def _(t):
    t.tube('trunk', [(0, 0, 0, .62), (.02, 0, .30, .50), (.04, 0, .80, .42), (.0, .02, 1.30, .40), (0, 0, 1.75, .40)], 9, flare=[1.12, .95, 1.06], cracks=34); t.roots(6, .48, .62, h=.46, turn=.2, n=6)
    for i, (tu, L, z, r) in enumerate(((84, 1.62, 2.55, .88), (12, 1.50, 2.70, .84), (300, 1.62, 2.55, .92), (232, 1.55, 2.45, .86), (160, 1.60, 2.50, .90))):
        x, y = polar(1, tu); e = polar(1, tu+90); b = .16*(-1)**i; t.tube(f'limb {i+1}', [(x*.14, y*.14, 1.42, .25), (x*L*.36+e[0]*b, y*L*.36+e[1]*b, 1.86, .19), (x*L*.66+e[0]*b, y*L*.66+e[1]*b, 2.08, .145), (x*L*.92, y*L*.92, z-.02, .10)], 7, cracks=5); t.ball(f'side ball {i+1}', (x*L, y*L, z+.38), r, (1.14, 1.14, .70), f'limb {i+1}', twigs=4)
    t.tube('limb 6', [(0, 0, 1.6, .28), (.05, .03, 2.3, .20), (-.04, 0, 3.05, .13)], 7, cracks=4); t.ball('top ball 1', (-.50, .12, 3.62), 1.12, (1.1, 1.1, .72), 'limb 6', twigs=4); t.ball('top ball 2', (.66, -.14, 3.52), .98, (1.1, 1.1, .72), 'limb 6'); t.ball('top ball 3', (.05, .02, 4.30), .78, (1.15, 1.15, .66), 'limb 6')
    t.tube('broken branch', [(*polar(.2, 45), 1.05, .15), (*polar(.62, 48), 1.22, .115), (*polar(.86, 44), 1.48, .095)], 7, cap='broken', cracks=2); t.knot('knot hole', 'trunk', .52, -8, .16); t.knot('small knot', 'trunk', .74, 195, .09); finish(t, .315, .82, spring=lambda t: t.catkins(60, 'tassel', .50), autumn=dict(first=.10, second=.24, fallen=60, leaf=.24))
# ================================================================ tall and thin
@tree('tall_tree_a', 'TALL TREE A: STACKED BALLS', LEAFY, seed=4, bloom='C7A6E8', look='lilac')
def _(t):
    t.tube('trunk', [(0, 0, 0, .28), (.02, 0, .35, .185), (-.03, 0, 1.0, .16), (.02, .02, 1.9, .14)]+([(-.03, 0, 2.9, .11), (.03, 0, 4.0, .075), (.0, 0, 5.0, .045)] if t.bare else [(0, 0, 2.6, .12)]), 7, flare=[1.2, .95, 1.1], cracks=12); t.roots(4, .21, .36, h=.28, turn=.1)
    for i in range(13): h = i/12; a = i*2.4+.4; q = .60*(1-h)**.65; t.ball(f'ball {i+1}', (math.cos(a)*q, math.sin(a)*q, 1.62+h*3.72), .66-.33*h, (1.04, 1.04, .88), 'trunk', twigs=2 if h < .8 else 1)
    t.tube('broken branch', [(0, 0, .82, .075), (*polar(.30, 62), .93, .06), (*polar(.46, 60), 1.12, .05)], 6, cap='broken'); t.knot('knot hole', 'trunk', .42 if not t.bare else .24, -12, .08); finish(t, .20, .56, autumn=dict(first=.2, second=.2, fallen=34))
@tree('tall_tree_b', 'TALL TREE B: CYPRESS', GREEN, seed=6)
def _(t):
    t.tube('trunk', [(0, 0, 0, .25), (.02, 0, .28, .17), (-.02, 0, .7, .15), (0, 0, 1.3, .13)], 7, flare=[1.2, .95, 1.1], cracks=7); t.roots(4, .19, .34, h=.24, turn=.6)
    t.spindle('body', [(.62, .30), (.95, .58), (1.6, .72), (2.5, .74), (3.5, .60), (4.5, .38), (5.3, .19), (6.0, .0)], 9, lean=(.24, .04)); t.spindle('side flame 1', [(1.0, .16), (1.35, .30), (2.0, .34), (2.7, .20), (3.25, 0)], 6, at=polar(.55, 60), lean=polar(.10, 60)); t.spindle('side flame 2', [(1.5, .16), (1.9, .30), (2.6, .32), (3.4, .18), (4.0, 0)], 6, at=polar(.52, 285), lean=polar(.06, 285)); t.spindle('side flame 3', [(.85, .14), (1.2, .28), (1.8, .30), (2.4, .17), (2.9, 0)], 6, at=polar(.55, 175), lean=polar(.10, 175))
    t.tube('broken branch', [(0, 0, .42, .06), (*polar(.26, 25), .50, .05), (*polar(.40, 22), .64, .04)], 6, cap='broken'); t.leaves(.215, .54)
    if t.snowy: t.clumps(26, .21); t.dome('snow on the top', (.235, .04, 5.92) if not t.far else (.218, .04, 5.72), .19 if not t.far else .115, .17, 8); t.snow(h=.12)
@tree('tall_tree_c', 'TALL TREE C: POPLAR', LEAFY, seed=7, bloom='C65B4B', look='red tassels')
def _(t):
    t.tube('trunk', [(0, 0, 0, .29), (.02, 0, .32, .19), (-.02, 0, .8, .165), (0, .02, 1.6, .14)]+([(.02, .06, 2.8, .10), (0, .10, 4.0, .065)] if t.bare else [(0, .05, 2.3, .12)]), 7, flare=[1.2, .95, 1.1], cracks=12); t.roots(5, .21, .36, h=.28)
    for i, (x, y, b, top, r) in enumerate(((0, .10, 1.05, 6.0, .60), (-.44, -.10, 1.0, 4.5, .47), (.44, -.06, 1.25, 5.1, .48), (.04, -.44, .92, 3.7, .42), (.08, .52, 1.15, 4.2, .42))): H = top-b; t.spindle(f'flame {i+1}', [(b, r*.40), (b+H*.14, r*.88), (b+H*.36, r), (b+H*.62, r*.78), (b+H*.84, r*.42), (top, 0)], 8, (x, y), (x*.30, y*.3), 'trunk', twigs=6)
    t.tube('broken branch', [(0, 0, .62, .07), (*polar(.28, 300), .74, .058), (*polar(.42, 300), .92, .046)], 6, cap='broken'); t.knot('knot hole', 'trunk', .36 if not t.bare else .3, 18, .075); finish(t, .235, .58, spring=lambda t: t.catkins(48, 'tassel', .38), autumn=dict(first=.3, second=.08, fallen=36))
@tree('tall_tree_d', 'TALL TREE D: BIRCH', LEAFY, seed=9, bloom='CDBB4A', look='yellow tassels', bark='E9E4D8')
def _(t):
    t.tube('trunk', [(0, 0, 0, .21), (.02, 0, .30, .145), (-.04, 0, 1.0, .13), (.02, .02, 1.9, .12), (.07, 0, 2.9, .10), (.0, 0, 3.9, .078), (0, 0, 4.55, .06)], 8, flare=[1.2, .95, 1.1], tone=PAPER); t.roots(4, .16, .26, h=.2, tone=PAPER); r = t.rnd('birch')
    for k in range(22): z = .06+.86*(k+.5)/22; t.patch('bark mark', 'trunk', z, r.random(), (r.uniform(.028, .055), r.uniform(.10, .26)), DARK, .22, .005)
    for i, (z, tu, L, up, r_) in enumerate(((2.05, 82, .62, .52, .44), (2.50, 262, .62, .55, .52), (2.95, 18, .56, .52, .50), (3.30, 158, .55, .55, .52), (3.65, 300, .42, .55, .46))):
        x, y = polar(1, tu); t.tube(f'branch {i+1}', [(.02, 0, z, .055), (x*L*.55, y*L*.55, z+up*.35, .045), (x*L, y*L, z+up*.85, .034)], 5, tone=PAPER); t.patch('bark mark', f'branch {i+1}', .62, .3, (.03, .12), DARK, .2, .004); t.ball(f'ball {i+1}', (x*L*1.05, y*L*1.05, z+up+.16), r_, (1.05, 1.05, .84), f'branch {i+1}')
    t.ball('top ball 1', (.06, 0, 4.72), .60, (1.02, 1.02, .9), 'trunk'); t.ball('top ball 2', (.0, .04, 5.32), .40, (1, 1, .95), 'trunk', sub=1, twigs=2); t.knot('knot hole', 'trunk', .28, 8, .06); finish(t, .20, .50, spring=lambda t: t.catkins(42, 'tassel', .38), autumn=dict(first=.35, second=.0, fallen=32, leaf=.15))
# ================================================================ pine
def pine(t, snow=.45, h=.14, mound=None, **k):
    t.pic = 'needle_clump'; t.leaves(snow=snow if t.snowy else None, **k)
    if t.snowy: t.snow(lumps=False, h=h, mound=mound)
@tree('pine_tree_a', 'PINE TREE A: SOFT LAYERS', GREEN, seed=2)
def _(t):
    t.tube('trunk', [(0, 0, 0, .30), (.02, 0, .32, .20), (-.02, 0, .9, .17), (.03, 0, 2.2, .13), (0, 0, 3.8, .08), (.03, 0, 5.1, .035)], 7, flare=[1.2, .95, 1.1], cracks=10); t.roots(5, .22, .42, h=.30)
    for j, (z, n, L, w) in enumerate(((1.22, 7, 1.50, .92), (1.95, 7, 1.28, .84), (2.68, 6, 1.06, .78), (3.38, 6, .84, .66), (4.02, 5, .62, .54))):
        q = t.rnd(f'layer {j}')
        for k in range(n): t.bough(f'bough {j+1}.{k+1}', (0, 0, z+q.uniform(-.09, .09)), 360*k/n+j*27+q.uniform(-8, 8), L*q.uniform(.86, 1.12), w, .30, .52, .10)
    t.spindle('tip', [(4.25, .20), (4.55, .33), (4.95, .23), (5.6, 0)], 6, lean=(.10, 0)); t.tube('dead branch', [(0, 0, .80, .05), (*polar(.36, 35), .88, .04), (*polar(.56, 30), 1.0, .03)], 5, cap='broken'); t.knot('knot hole', 'trunk', .24, -15, .075); pine(t, gap=.205, size=.56, lift=.10)
@tree('pine_tree_b', 'PINE TREE B: WINDSWEPT', GREEN, seed=15)
def _(t):
    P = [(-.55, 0, 0, .30), (-.50, 0, .32, .20), (-.36, 0, .95, .17), (-.08, .02, 1.9, .145), (.22, 0, 2.9, .11), (.50, 0, 3.8, .075), (.82, 0, 4.5, .035)]; t.tube('trunk', P, 7, flare=[1.2, .95, 1.1], cracks=12); t.roots(5, .22, .55, h=.30, at=(-.55, 0), turn=2.9)
    ax = lambda z: np.interp(z, [p[2] for p in P], [p[0] for p in P])
    for i, (z, tu, L, w) in enumerate(((1.35, 78, 1.35, .84), (1.45, 122, 1.0, .74), (1.65, 40, .92, .72), (2.0, 262, .62, .58), (2.12, 92, 1.55, .88), (2.35, 142, .95, .70), (2.45, 25, .86, .68), (2.8, 72, 1.30, .80), (3.0, 118, 1.05, .70), (3.05, 285, .50, .52), (3.35, 88, 1.12, .72), (3.5, 30, .66, .58), (3.6, 150, .66, .56), (3.9, 84, .92, .62), (4.05, 200, .40, .44), (4.1, 330, .42, .46))): t.bough(f'bough {i+1}', (ax(z), 0, z), tu, L, w, .10, .52, .14)
    t.bough('tip', (.70, 0, 4.36), 88, .86, .52, -.18, .7, .1)
    t.tube('dead branch', [(ax(1.05), 0, 1.05, .06), (ax(1.05)-.42, -.10, 1.16, .045), (ax(1.05)-.66, -.12, 1.34, .032)], 5, cap='broken'); t.tube('dead branch 2', [(ax(2.6), 0, 2.6, .045), (ax(2.6)-.40, .08, 2.78, .032), (ax(2.6)-.58, .10, 2.96, .012)], 5); t.knot('knot hole', 'trunk', .28, 10, .08); pine(t, gap=.20, size=.54, lift=.10)
@tree('pine_tree_c', 'PINE TREE C: CLOUD PINE', GREEN, seed=21)
def _(t):
    P = [(.10, 0, 0, .32), (.10, 0, .35, .22), (-.02, 0, 1.0, .19), (-.22, .02, 1.9, .165), (-.10, .02, 2.8, .14), (.16, 0, 3.6, .115), (.12, 0, 4.4, .08)]; t.tube('trunk', P, 7, flare=[1.2, .95, 1.1], cracks=18); t.roots(5, .24, .48, h=.32, at=(.10, 0))
    ax = lambda z: np.interp(z, [p[2] for p in P], [p[0] for p in P])
    for i, (z, tu, L, up, r) in enumerate(((1.75, 96, 1.10, .42, .62), (2.25, 268, 1.02, .42, .66), (2.75, 15, .86, .40, .54), (3.05, 172, .92, .42, .60), (3.35, 84, .98, .46, .60), (3.70, 286, .80, .46, .56))):
        x, y = polar(1, tu); t.tube(f'branch {i+1}', [(ax(z), 0, z, .085), (ax(z)+x*L*.45, y*L*.45, z+up*.05, .070), (ax(z)+x*L*.8, y*L*.8, z+up*.45, .055), (ax(z)+x*L, y*L, z+up*.9, .045)], 6, cracks=2); t.ball(f'cloud {i+1}', (ax(z)+x*L, y*L, z+up+.12), r, (1.12, 1.12, .50), flat=.25)
    t.ball('top cloud 1', (.12, 0, 4.62), .80, (1.12, 1.1, .50), flat=.25); t.ball('top cloud 2', (.24, .04, 5.02), .48, (1.1, 1.05, .56), sub=1, flat=.25); t.tube('dead branch', [(ax(1.25), 0, 1.25, .065), (ax(1.25)-.34, -.14, 1.36, .05), (ax(1.25)-.52, -.20, 1.54, .038)], 6, cap='broken'); t.knot('knot hole', 'trunk', .26, 12, .09); t.knot('small knot', 'trunk', .42, 200, .07); pine(t, .30, gap=.205, size=.56, lift=.10)
@tree('pine_tree_d', 'PINE TREE D: YOUNG PINE', GREEN, seed=33)
def _(t):
    t.tube('trunk', [(0, 0, 0, .13), (.01, 0, .20, .085), (-.01, 0, .7, .06), (.03, 0, 1.6, .025)], 6, flare=[1.2, .95, 1.1], cracks=4); t.roots(4, .10, .20, h=.13)
    for j, (z, n, L, w) in enumerate(((.42, 6, .70, .52), (.80, 5, .55, .46), (1.16, 5, .40, .36))):
        q = t.rnd(f'layer {j}')
        for k in range(n): t.bough(f'bough {j+1}.{k+1}', (0, 0, z+q.uniform(-.05, .05)), 360*k/n+j*31+q.uniform(-9, 9), L*q.uniform(.85, 1.14), w, .22, .56, .16)
    t.spindle('tip', [(1.28, .12), (1.44, .19), (1.66, .13), (2.05, 0)], 6, lean=(-.09, 0)); t.tube('old twig', [(0, 0, .26, .022), (*polar(.18, 40), .32, .016), (*polar(.27, 40), .40, .008)], 4); pine(t, gap=.125, size=.35, lift=.10, h=.07, mound=.42)
# ================================================================ palm
def palmtrunk(t, name, P, r0, r1, n, sides=8, part=None):
    P = [A(*p) for p in P]; B = lambda u: P[0]*(1-u)**3+P[1]*3*u*(1-u)**2+P[2]*3*u*u*(1-u)+P[3]*u**3; pts = []; q = t.rnd('ring '+name)   # ring after ring: each one is wider at its top
    for i in range(n): r = (r0+(r1-r0)*i/n)*q.uniform(.96, 1.05); pts += [(*B((i+.03)/n), r*(.84 if i else 1.32)), (*B((i+.97)/n), r*1.10)]
    if t.far: pts = pts[::4]+[pts[-1]]
    t.tube(name, pts, sides, cap='flat', jit=.035, cracks=n*2); return B(1.)
def crown(t, name, c, L, n, w=.95, nuts=3, dry=2, turn=0, **k):
    t.pic = 'palm_leaf'; c = A(*c); t.fronds(name, c+A(0, 0, .02), n, L, w, turn=turn, **k); t.fronds(name.replace('leaf', 'young leaf'), c+A(0, 0, .05), 3, L*.55, w*.8, lift=1.25, drop=.5, turn=turn+.5)
    if dry: t.fronds(name.replace('leaf', 'dry leaf'), c-A(0, 0, .05), dry, L*(.72 if c[2] > 1.5 else .55), w*(.72 if c[2] > 1.5 else .9), lift=-.35 if c[2] > 1.5 else -.05, drop=1.5 if c[2] > 1.5 else .85, turn=turn+1.9, tone=DRY)
    for i in range(nuts if not t.far else 0): a = 4.0+i*.95; q = t.rnd(f'nut {name} {i}'); V, F = ico(2 if not t.far else 1); r = q.uniform(.115, .14); t.add('coconut', V*np.array([1+q.uniform(-.03, .03) for _ in V])[:, None]*r*A(1, 1, 1.12)+c+A(math.cos(a)*.21, math.sin(a)*.21, -.19-.05*(i % 2)), F, WOOD)
@tree('palm_tree_a', 'PALM TREE A: CURVED', ONE, seed=4)
def _(t): e = palmtrunk(t, 'trunk', [(-.95, 0, 0), (.0, 0, .75), (.62, 0, 2.3), (.45, 0, 4.0)], .19, .115, 11); t.roots(5, .17, .24, h=.16, at=(-.95, 0)); crown(t, 'leaf', e, 1.95, 9)
@tree('palm_tree_b', 'PALM TREE B: STRAIGHT', ONE, seed=6)
def _(t): e = palmtrunk(t, 'trunk', [(0, 0, 0), (.14, 0, 1.8), (-.16, 0, 3.6), (.04, 0, 5.3)], .21, .115, 14); t.roots(6, .20, .26, h=.18); crown(t, 'leaf', e, 1.75, 10, nuts=4, dry=3)
@tree('palm_tree_c', 'PALM TREE C: TWINS', ONE, seed=7)
def _(t): e = palmtrunk(t, 'trunk', [(-.12, 0, 0), (-.42, 0, 1.2), (-1.0, .05, 2.5), (-1.22, .1, 3.9)], .18, .11, 10); f = palmtrunk(t, 'small trunk', [(.16, -.05, 0), (.52, -.05, .7), (1.0, -.1, 1.5), (1.08, -.1, 2.5)], .155, .10, 7); t.roots(5, .24, .24, h=.15); crown(t, 'leaf', e, 1.65, 9); crown(t, 'small tree leaf', f, 1.35, 8, turn=.4, nuts=2, dry=1)
@tree('palm_tree_d', 'PALM TREE D: SHORT', ONE, seed=9)
def _(t): e = palmtrunk(t, 'trunk', [(0, 0, 0), (.02, 0, .3), (.03, 0, .6), (0, 0, 1.0)], .33, .24, 5, 9); t.roots(6, .32, .2, h=.16); crown(t, 'leaf', e, 1.6, 11, w=1.0, nuts=0, dry=3)
# ================================================================ dead trees
def bare(t, **k):
    if t.snowy: t.snow(**k)
def limbs(t, L, n=6):
    for i, (p, cap) in enumerate(L): t.tube(f'limb {i+1}', p, n if p[0][3] > .08 else 5, cap=cap, cracks=3 if p[0][3] > .08 else 1)
@tree('dead_tree_a', 'DEAD TREE A: FORKED', GREEN, seed=3, bark='8E857B')
def _(t):
    t.tube('trunk', [(0, 0, 0, .36), (.02, 0, .32, .25), (-.03, 0, .85, .21), (0, 0, 1.30, .195), (0, 0, 1.40, .11), (0, 0, 1.44, .02)], 8, flare=[1.2, .95, 1.1], cracks=16); t.roots(5, .27, .46, h=.34)
    limbs(t, [([(-.02, 0, 1.25, .17), (-.36, .03, 1.75, .14), (-.52, .02, 2.35, .105), (-.62, .05, 2.95, .07), (-.98, .06, 3.7, .012)], None), ([(.03, 0, 1.25, .16), (.40, -.04, 1.72, .125), (.78, -.03, 2.12, .095), (.98, -.05, 2.7, .055), (1.06, 0, 3.4, .010)], None), ([(-.50, .02, 2.25, .075), (-.92, -.10, 2.58, .05), (-1.18, -.12, 2.72, .034), (-1.42, -.10, 3.12, .008)], None), ([(.62, -.03, 1.98, .07), (1.12, .10, 2.22, .045), (1.36, .12, 2.28, .03), (1.62, .10, 2.66, .008)], None), ([(-.60, .05, 2.80, .055), (-.24, .02, 3.22, .034), (-.12, 0, 3.72, .008)], None), ([(-.05, .05, 1.55, .09), (-.08, .48, 1.98, .062), (-.02, .74, 2.18, .045), (.05, .82, 2.70, .010)], None), ([(.96, -.05, 2.60, .045), (.84, -.36, 2.92, .028), (.92, -.5, 3.22, .008)], None), ([(.08, -.10, 1.05, .085), (.22, -.42, 1.22, .07), (.28, -.58, 1.42, .056)], 'broken')])
    t.knot('knot hole', 'trunk', .336, -22, .11); t.knot('small knot', 'trunk', .45, 165, .07); bare(t)
@tree('dead_tree_b', 'DEAD TREE B: SNAPPED', GREEN, seed=5, bark='8E857B')
def _(t):
    t.tube('trunk', [(0, 0, 0, .48), (.02, 0, .35, .36), (-.03, 0, .95, .32), (.02, .01, 1.7, .30), (.06, 0, 2.45, .28)], 10, flare=[1.15, .95, 1.06], cap='broken', cracks=32); t.roots(6, .38, .48, h=.40)
    limbs(t, [([(0, 0, 1.45, .13), (.46, 0, 1.62, .105), (.74, -.02, 1.84, .085), (.84, 0, 2.14, .072)], 'broken'), ([(0, 0, 1.0, .10), (-.36, -.10, 1.12, .085), (-.52, -.14, 1.24, .076)], 'broken'), ([(0, .05, 1.85, .08), (-.10, .48, 2.05, .05), (-.05, .72, 2.36, .012)], None)], 7)
    t.knot('owl hole', 'trunk', .72, 4, .15); t.knot('knot hole', 'trunk', .30, 200, .10)
    for i, (h, tu, r) in enumerate(((.24, 42, .17), (.33, 58, .14), (.41, 40, .11), (.52, 232, .13), (.60, 246, .10))): t.shelf(f'shelf mushroom {i+1}', 'trunk', h, tu, r)
    bare(t)
@tree('dead_tree_c', 'DEAD TREE C: TWISTED', GREEN, seed=8, bark='8E857B')
def _(t):
    t.tube('trunk', [(-.55, 0, 0, .34), (-.48, 0, .28, .25), (-.24, .02, .66, .22), (.06, .06, 1.0, .20), (.08, .10, 1.42, .175), (-.01, .07, 1.68, .155), (-.01, .06, 1.73, .09), (-.01, .06, 1.77, .02)], 8, flare=[1.2, .95, 1.1], cracks=18); t.roots(6, .26, .55, h=.32, at=(-.55, 0), turn=.8)
    limbs(t, [([(-.01, .07, 1.62, .145), (.30, .02, 2.02, .125), (.72, -.04, 2.28, .10), (1.18, .02, 2.36, .075), (1.62, .04, 2.52, .05), (2.10, 0, 2.88, .009)], None), ([(-.01, .07, 1.60, .115), (-.40, 0, 1.98, .09), (-.62, .02, 2.38, .062), (-.62, 0, 2.70, .044), (-1.02, 0, 3.05, .009)], None), ([(.40, .0, 2.08, .08), (.42, .06, 2.48, .058), (.56, .02, 2.74, .042), (.84, 0, 3.22, .008)], None), ([(1.08, 0, 2.35, .055), (1.20, -.16, 2.78, .036), (1.55, -.18, 3.10, .008)], None), ([(-.52, .02, 2.18, .055), (-.92, .12, 2.24, .038), (-1.12, .12, 2.24, .028), (-1.38, .10, 2.52, .008)], None), ([(.0, .10, 1.45, .075), (-.14, .52, 1.72, .052), (.02, .82, 1.90, .034), (.08, .95, 2.28, .008)], None), ([(.10, -.02, 1.28, .08), (.28, -.34, 1.36, .064), (.34, -.50, 1.54, .052)], 'broken')])
    t.knot('knot hole', 'trunk', .371, 15, .11); bare(t)
@tree('dead_tree_d', 'DEAD TREE D: HOLLOW', GREEN, seed=2, bark='8E857B')
def _(t):
    n = 10; H = [k for k in range(n)]; t.tube('trunk', [(0, 0, 0, .66), (0, 0, .34, .50), (0, 0, 1.05, .44), (0, 0, 1.6, .42), (0, 0, 2.15, .42)], n, mesh=False); k0 = max(range(n if not t.far else 8), key=lambda k: un(t.tubes['trunk']['G'][1][k]+t.tubes['trunk']['G'][1][(k+1) % len(t.tubes['trunk']['G'][1])]-2*t.tubes['trunk']['P'][1])@A(.25, -1, 0))
    t.shell('trunk', [(0, 0, 0, .66), (0, 0, .34, .50), (0, 0, 1.05, .44), (0, 0, 1.6, .42), (0, 0, 2.15, .42)], n, .74, holes=[(0, k0), (1, k0), (0, k0+1), (1, k0+1)] if not t.far else [(0, k0), (1, k0)], jag=(-.38, .52), flare=[1.1, .95, 1.05], cracks=34); t.roots(6, .46, .50, h=.36, turn=.20, inner=.86)
    limbs(t, [([(.30, .02, 1.62, .13), (.66, .08, 1.80, .105), (.92, .10, 2.10, .075), (1.08, .10, 2.52, .05), (1.44, .12, 2.90, .009)], None), ([(1.0, .10, 2.30, .045), (1.34, .0, 2.42, .03), (1.6, -.02, 2.66, .008)], None), ([(-.28, .05, 1.40, .10), (-.60, .02, 1.56, .082), (-.76, 0, 1.78, .07)], 'broken')])
    t.knot('knot hole', 'trunk', .80, 335, .10)
    for i, (h, tu, r) in enumerate(((.30, 318, .15), (.40, 306, .12), (.52, 70, .12))): t.shelf(f'shelf mushroom {i+1}', 'trunk', h, tu, r)
    bare(t)
# ================================================================ stumps
@tree('stump_a', 'STUMP A: CLEAN CUT', GREEN, seed=3)
def _(t):
    t.tube('trunk', [(0, 0, 0, .46), (0, 0, .15, .37), (.01, 0, .34, .345), (.0, 0, .56, .335)], 10, cap='cut', flare=[1.12, .95, 1.06], cracks=22); t.roots(5, .36, .26, h=.20); t.knot('knot hole', 'trunk', .60, -28, .065); t.tube('small branch', [(.20, -.02, .30, .05), (.42, -.06, .38, .042), (.50, -.08, .46, .038)], 6, cap='cut'); t.mushroom('mushroom 1', (-.42, -.36, 0), .13, .08); t.mushroom('mushroom 2', (-.52, -.26, 0), .08, .055)
    if t.snowy: t.dome('snow on the cut', (.0, 0, .565), .33, .13, 10); t.snow(lumps=False, h=.08)
@tree('stump_b', 'STUMP B: BROKEN', GREEN, seed=4)
def _(t):
    n = 10; t.tube('trunk', [(0, 0, 0, .46), (0, 0, .15, .37), (.01, 0, .30, .345), (.02, 0, .46, .335)], n, flare=[1.12, .95, 1.06], cracks=20); G = t.tubes['trunk']['G'][-1]; n = len(G); q = t.rnd('spikes'); c = G.mean(0)   # tall splinters all around, the middle is broken lower
    hi = [q.uniform(.10, .22) if k % 3 else q.uniform(.38, .62) for k in range(n)]; vs = list(G)+[(G[k]+G[(k+1) % n])/2*.96+c*.04+A(0, 0, hi[k]) for k in range(n)]+[c+(G[k]-c)*.62+A(0, 0, q.uniform(-.02, .06)) for k in range(n)]+[c+A(0, 0, .02)]
    t.add('splinters', vs, [[k, (k+1) % n, n+k] for k in range(n)], WOOD); t.add('splinters', vs, [f for k in range(n) for f in ([n+k, 2*n+(k+1) % n, 2*n+k], [k, n+k, 2*n+k], [n+k, (k+1) % n, 2*n+(k+1) % n])]+[[2*n+k, 2*n+(k+1) % n, 3*n] for k in range(n)], FRESH)
    for i in range(3 if not t.far and not t.snowy else 0): a = i*2.2+.6; b = c+A(math.cos(a)*.13, math.sin(a)*.13, 0); h = q.uniform(.16, .30); t.add('splinters', [b+A(math.cos(x)*.06, math.sin(x)*.06, 0) for x in (0, 2.1, 4.2)]+[b+A(.02, 0, h)], [[0, 1, 3], [1, 2, 3], [2, 0, 3]], FRESH)
    t.roots(5, .36, .32, h=.22); t.knot('knot hole', 'trunk', .55, 20, .06)
    for i, (x, y, L, a) in enumerate(((.62, -.42, .26, .5), (.80, -.22, .17, 1.9), (-.70, -.30, .20, 2.6)) if not t.far and not t.snowy else ()): d = A(math.cos(a), math.sin(a), 0)*L/2; e = A(-d[1], d[0], 0)*.24; p = A(x, y, 0); t.add('wood chip', [p-d, p+e, p+d, p-e, p+A(0, 0, .05)], [[0, 3, 4], [3, 2, 4], [2, 1, 4], [1, 0, 4]], FRESH)
    if t.snowy: t.dome('snow in the middle', (.02, 0, .46), .22, .10, 9); t.snow(lumps=False, h=.08)
@tree('stump_c', 'STUMP C: BIG ROOTS', GREEN, seed=6)
def _(t):
    t.tube('trunk', [(0, 0, 0, .56), (0, 0, .16, .48), (.02, 0, .34, .435), (.02, 0, .52, .42)], 11, cap='cut', flare=[1.1, .95, 1.05], cracks=24); q = t.rnd('big roots')
    for k in range(7):
        tu = 360*k/7+q.uniform(-13, 13)+10; L = q.uniform(.62, 1.05); b = q.uniform(-26, 26); p = [polar(.22, tu), polar(.50, tu), polar(.50+L*.4, tu+b*.4), polar(.50+L*.75, tu+b), polar(.50+L, tu+b*.6)]; t.tube(f'root {k+1}', [(*p[0], .30, .20), (*p[1], .19, .165), (*p[2], .085, .115), (*p[3], .045, .075), (*p[4], 0, .02)], 6, cracks=4); t.roots_.append((math.atan2(*p[1][::-1]), .5+L))
    t.knot('knot hole', 'trunk', .74, 142, .06); t.shelf('shelf mushroom 1', 'trunk', .55, 300, .12); t.shelf('shelf mushroom 2', 'trunk', .74, 312, .09); t.mushroom('mushroom 1', (.38, -.60, 0), .14, .085)
    if t.snowy: t.dome('snow on the cut', (.02, 0, .525), .415, .14, 11); t.snow(lumps=False, h=.07, mound=.95)
@tree('stump_d', 'STUMP D: MOSSY', GREEN, seed=7)
def _(t):
    t.tube('trunk', [(0, 0, 0, .47), (0, 0, .15, .38), (.02, 0, .36, .355), (.03, 0, .64, .345)], 10, cap='cut', flare=[1.12, .95, 1.06], cracks=18); t.roots(5, .37, .32, h=.22, turn=.7)
    if not t.snowy: t.patch('moss', 'trunk', -.10, .10, (.40, .34), cap=1); t.patch('moss', 'trunk', .74, t.facing('trunk', .74, 322), (.34, .46)); t.patch('moss', 'trunk', .34, t.facing('trunk', .3, 32), (.20, .30)); t.patch('moss', 'trunk', .42, t.facing('trunk', .4, 190), (.36, .52)); [t.patch('moss', f'root {k}', .48, t.facing(f'root {k}', .5, 0), (.20, .12)) for k in (1, 3, 5)]
    t.mushroom('mushroom 1', (.46, -.34, 0), .16, .10); t.mushroom('mushroom 2', (.58, -.24, 0), .10, .065)
    if not t.far and not t.snowy:   # a new tree grows out of the old one
        t.tube('sprout', [(.14, .05, .62, .026), (.17, .06, .80, .021), (.15, .05, .98, .014)], 5, tone=MOSS)
        for a, z, l in ((.3, .97, .24), (2.4, .98, .22), (4.4, .96, .25), (1.4, .82, .16)): d = A(math.cos(a), math.sin(a), 0); e = A(-d[1], d[0], 0); c = A(.155, .055, z); t.add('sprout leaf', [c, c+d*l*.5-e*l*.28+A(0, 0, .07), c+d*l+A(0, 0, .05), c+d*l*.5+e*l*.28+A(0, 0, .07)], [[0, 1, 2], [0, 2, 3]], MOSS)
    if t.snowy: t.dome('snow on the cut', (.03, 0, .645), .34, .13, 10); t.snow(lumps=False, h=.08)
# ================================================================ fallen logs
@tree('log_a', 'LOG A: PLAIN', GREEN, seed=3)
def _(t):
    t.tube('trunk', [(-1.18, .02, .28, .30), (-.62, -.01, .275, .275), (.0, .03, .27, .268), (.62, 0, .262, .262), (1.18, -.03, .255, .252)], 9, cap='cut', foot='cut', cracks=26, jit=.06); t.tube('branch 1', [(.30, .02, .38, .10), (.42, -.04, .60, .085), (.50, -.05, .74, .078)], 7, cap='cut'); t.tube('branch 2', [(-.55, -.10, .30, .075), (-.62, -.34, .40, .062), (-.68, -.44, .52, .052)], 6, cap='broken'); t.knot('knot hole', 'trunk', .70, 8, .075); t.knot('small knot', 'trunk', .32, 188, .06)
    if t.snowy: t.snow(lumps=False, mound=0)
@tree('log_b', 'LOG B: HOLLOW', GREEN, seed=5)
def _(t):
    P = [(-1.2, 0, .40, .42), (-.70, .02, .385, .385), (-.15, 0, .375, .37), (.45, -.02, .375, .372), (1.2, 0, .385, .395)]; n = 11 if not t.far else 7; t.tube('trunk', P, 11, mesh=False); G = t.tubes['trunk']['G'][2]; n = len(G); k0 = max(range(n), key=lambda k: (G[k]+G[(k+1) % n]-2*G.mean(0))@A(0, -.55, 1))
    t.shell('trunk', P, 11, .76, holes=[(2, k0), (2, k0+1)] if not t.far else [], jag=(-.05, .24), foot_jag=.16, cracks=30); t.tube('branch 1', [(-.52, .05, .62, .10), (-.60, .10, .88, .085), (-.66, .10, 1.02, .076)], 7, cap='broken'); t.knot('knot hole', 'trunk', .30, 0, .08)
    for i, (h, tu, r) in enumerate(((.80, 6, .12), (.87, -6, .09))): t.shelf(f'shelf mushroom {i+1}', 'trunk', h, tu, r)
    if t.snowy: t.snow(lumps=False, mound=0)
@tree('log_c', 'LOG C: MOSSY', GREEN, seed=6)
def _(t):
    t.tube('trunk', [(-1.32, 0, .31, .335), (-.70, .03, .30, .31), (.0, 0, .29, .285), (.70, -.02, .27, .262), (1.32, 0, .255, .24)], 9, cap='cut', foot='broken', cracks=22, jit=.06); t.tube('branch 1', [(-.42, .02, .44, .11), (-.52, -.05, .70, .092), (-.60, -.08, .88, .082)], 7, cap='broken'); t.tube('branch 2', [(.55, .08, .34, .07), (.66, .34, .44, .056), (.76, .46, .58, .012)], 6)
    top = lambda u: max(np.linspace(0, 1, 60, False), key=lambda a: t.surf('trunk', u, a)[1][2])
    if not t.snowy:
        for u, da, s in ((.16, .02, (.66, .52)), (.47, -.06, (.62, .60)), (.74, .03, (.46, .40)), (.60, .16, (.36, .28)), (.92, -.04, (.20, .22))): t.patch('moss', 'trunk', u, top(u)+da, s, off=.022)
    for i, (h, tu, r) in enumerate(((.71, 0, .15), (.79, 5, .12), (.64, -4, .10))): t.shelf(f'shelf mushroom {i+1}', 'trunk', h, tu, r)
    t.mushroom('mushroom 1', (.35, -.44, 0), .15, .09); t.mushroom('mushroom 2', (.22, -.38, 0), .09, .06); t.knot('knot hole', 'trunk', .28, 4, .08)
    if t.snowy: t.snow(lumps=False, mound=0)
@tree('log_d', 'LOG D: BROKEN IN TWO', GREEN, seed=8)
def _(t):
    t.tube('trunk', [(-1.55, .08, .28, .30), (-1.05, .05, .275, .285), (-.60, .02, .27, .275), (-.24, 0, .265, .265)], 9, cap='broken', foot='cut', cracks=18, jit=.06); t.tube('small half', [(1.55, -.30, .24, .235), (1.15, -.17, .245, .245), (.78, -.06, .25, .255), (.50, .0, .25, .262)], 9, cap='broken', foot='cut', cracks=14, jit=.06); t.tube('branch 1', [(-1.0, .02, .42, .09), (-1.08, -.08, .64, .076), (-1.18, -.10, .78, .068)], 7, cap='broken'); t.knot('knot hole', 'trunk', .72, 0, .075); t.shelf('shelf mushroom 1', 'small half', .45, 0, .11); t.shelf('shelf mushroom 2', 'small half', .62, -4, .085)
    for i, (x, y, L, a) in enumerate(((.12, -.30, .30, .4), (.30, .26, .20, 2.0), (.02, .30, .16, 1.0), (.42, -.42, .15, 2.6)) if not t.far else ()): d = A(math.cos(a), math.sin(a), 0)*L/2; e = A(-d[1], d[0], 0)*.24; p = A(x, y, 0); t.add('wood chip', [p-d, p+e, p+d, p-e, p+A(0, 0, .05)], [[0, 3, 4], [3, 2, 4], [2, 1, 4], [1, 0, 4]], FRESH)
    if t.snowy: t.snow(lumps=False, mound=0)
def shape(name, season='summer', far=False): t = Tree(T[name]['seed'], season, far); T[name]['f'](t); return t.done()
if __name__ == '__main__':
    import sys, traceback
    for n in sys.argv[1:] or T:
        for s in T[n]['seasons']:
            try: a, b = shape(n, s), shape(n, s, True); V = a['V'][[v for f in a['F'] for v in f]]; lo, hi = V.min(0), V.max(0); print(f"{n:14s} {s:7s} {tris(a):5d} far {tris(b):4d}  size {np.round(hi-lo, 1)} low {lo[2]:.2f} bunches {len(a['pairs'])}", {k: v for k, v in a['info'].items() if k != 'groups'})
            except Exception: print(n, s, traceback.format_exc()[-700:])
