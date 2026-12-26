"""Design sketches of every tree variant. These are quick studies, not the final models.
blender -b --factory-startup --python designs.py -- OUT_FOLDER [names,with,commas] [view]
view: sheet (default), mesh (the shape as a json file) or turn (front, right, back, left, top and two angled views)"""
import bpy, math, random, sys, json, os
from mathutils import Vector as V, Matrix, noise
A = sys.argv[sys.argv.index('--')+1:]
OUT = A[0]; ONLY = A[1].split(',') if len(A) > 1 and A[1] != 'all' else None; VIEW = A[2] if len(A) > 2 else 'sheet'
tau = math.tau
G = {'leaf': ((.10,.27,.05), (.42,.62,.10)), 'dark': ((.03,.15,.07), (.10,.36,.12)), 'pine': ((.04,.19,.05), (.24,.50,.09)),
     'fresh': ((.16,.36,.05), (.60,.74,.14)), 'palm': ((.08,.28,.06), (.38,.62,.10)),
     'spring': ((.20,.42,.09), (.62,.78,.25)), 'autumn': ((.42,.07,.02), (.88,.42,.05))}
PINK, SNOW = (.90,.42,.55), (.86,.91,.97)
BARK, BARKD, GREY, PALE, CUT, RING, MOSS = (.19,.075,.04), (.10,.04,.025), (.27,.22,.18), (.72,.68,.58), (.66,.42,.21), (.42,.23,.10), (.20,.38,.06)

class Mesh:
    def __init__(s, seed): s.v = []; s.f = []; s.c = []; s.r = random.Random(seed)
    def add(s, vs, fs, col):
        o = len(s.v); s.v += [V(p) for p in vs]
        for i, f in enumerate(fs):
            s.f.append([o+k for k in f]); s.c.append(col[i] if isinstance(col, list) else col)
    def wob(s, col, a=.10): k = 1+s.r.uniform(-a, a); return tuple(min(1, x*k) for x in col)
    def green(s, pal, t): a, b = G[pal]; t = max(0, min(1, t+s.r.uniform(-.13, .13))); return tuple(x+(y-x)*t for x, y in zip(a, b))
    def ball(s, c, r, pal='leaf', scale=(1, 1, 1), t=(0, 1), jit=.09, sub=2):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); ob = bpy.context.object; me = ob.data
        rot = Matrix.Rotation(s.r.uniform(0, tau), 3, V((s.r.random(), s.r.random(), s.r.random()+.1)).normalized())
        vs = []
        for v in me.vertices:
            p = rot @ v.co; p *= 1+s.r.uniform(-jit, jit)
            if p.z < -.55: p.z = -.55+(p.z+.55)*.35
            vs.append(V((p.x*scale[0], p.y*scale[1], p.z*scale[2]))*r+V(c))
        fs = [list(f.vertices) for f in me.polygons]
        cols = []
        for f in fs:
            z = sum(vs[i].z for i in f)/len(f); k = (z-c[2])/(r*scale[2])*.5+.5; cols.append(pal if isinstance(pal, tuple) else s.green(pal, t[0]+(t[1]-t[0])*k))
        s.add(vs, fs, cols); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    def tube(s, pts, n=7, col=BARK, cap=None, jit=.06, flare=None, hollow=0):
        """pts: list of (x, y, z, radius)"""
        P = [V(p[:3]) for p in pts]; R = [p[3] for p in pts]; vs = []; side = None
        for i, p in enumerate(P):
            d = ((P[i+1]-p).normalized() if i+1 < len(P) else V()) + ((p-P[i-1]).normalized() if i else V()); d.normalize()
            if side is None: side = d.cross(V((.13, 1, .07))).normalized()
            side = (side-d*side.dot(d)).normalized(); up = d.cross(side)
            for k in range(n):
                a = tau*k/n; r = R[i]*(1+s.r.uniform(-jit, jit))
                if flare and i == 0: r *= flare[k % len(flare)]
                vs.append(p+side*math.cos(a)*r+up*math.sin(a)*r)
        fs = []; cs = []; m = len(P)
        for i in range(m-1):
            for k in range(n): fs.append([i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k]); cs.append(s.wob(col, .16))
        s.add(vs, fs, cs)
        for e, ring in ((0, vs[:n]), (1, vs[-n:])):
            c = cap or col; ctr = sum(ring, V())/n
            if hollow:
                d = (P[1]-P[0] if e == 0 else P[-2]-P[-1]); inn = [ctr+(q-ctr)*hollow for q in ring]; deep = [q+d*.49 for q in inn]
                s.add(ring+inn+deep, [[k, (k+1) % n, n+(k+1) % n, n+k] for k in range(n)]+[[n+k, n+(k+1) % n, 2*n+(k+1) % n, 2*n+k] for k in range(n)], [CUT]*n+[s.wob(BARKD) for _ in range(n)])
            elif cap and R[-e] > .06:
                k2 = [ctr+(q-ctr)*.86 for q in ring]; k3 = [ctr+(q-ctr)*.5 for q in ring]; k4 = [ctr+(q-ctr)*.36 for q in ring]
                q4 = lambda a, b: [[a+k, a+(k+1) % n, b+(k+1) % n, b+k] for k in range(n)]
                s.add(ring+k2+k3+k4, q4(0, n)+q4(n, 2*n)+q4(2*n, 3*n)+[[3*n+k for k in range(n)]], [col]*n+[cap]*n+[RING]*n+[cap])
            else: s.add(ring, [list(range(n))], c)
    def tier(s, z0, z1, r0, r1, n=9, pal='pine', t=.5, off=(0, 0), rag=.12, turn=0):
        """a skirt: wide ragged rim at z0, narrow at z1"""
        rim = [V((off[0]+math.cos(tau*k/n+turn)*r0*(1+s.r.uniform(-.07, .07)), off[1]+math.sin(tau*k/n+turn)*r0*(1+s.r.uniform(-.07, .07)), z0+s.r.uniform(-rag, rag))) for k in range(n)]
        top = [V((off[0]+math.cos(tau*k/n+turn)*r1, off[1]+math.sin(tau*k/n+turn)*r1, z1)) for k in range(n)]
        c = V((off[0], off[1], z0+(z1-z0)*.22))
        s.add(rim+top+[c], [[k, (k+1) % n, n+(k+1) % n, n+k] for k in range(n)]+[[2*n, (k+1) % n, k] for k in range(n)]+[[n+k for k in range(n)]],
              [s.green(pal, t) for _ in range(n)]+[s.green(pal, t-.45) for _ in range(n)]+[s.green(pal, t)])
    def spindle(s, prof, n=8, pal='dark', off=(0, 0), lean=(0, 0), jit=.08):
        zt = prof[-1][0]; zb = prof[0][0]; vs = []
        for i, (z, r) in enumerate(prof):
            h = (z-zb)/(zt-zb); cx = off[0]+lean[0]*h*h; cy = off[1]+lean[1]*h*h
            for k in range(n):
                a = tau*(k+.5*(i % 2))/n; q = max(r, .01)*(1+s.r.uniform(-jit, jit)); vs.append(V((cx+math.cos(a)*q, cy+math.sin(a)*q, z+(s.r.uniform(-.05, .05) if 0 < i < len(prof)-1 else 0))))
        fs = []; m = len(prof)
        for i in range(m-1):
            for k in range(n):
                a, b, c, d = i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k
                fs += [[a, b, d], [b, c, d]] if i % 2 == 0 else [[a, b, c], [a, c, d]]
        fs += [list(range(n))]
        s.add(vs, fs, [s.green(pal, .05+.9*(sum(vs[i].z for i in f)/len(f)-zb)/(zt-zb)) for f in fs])
    def strips(s, z, h, r_in, r_out, n, w, pal='pine', t=.5, turn=0):
        """a ring of hanging needle strips"""
        for k in range(n):
            a = tau*k/n+turn+s.r.uniform(-.09, .09); d = V((math.cos(a), math.sin(a), 0)); e = V((-d.y, d.x, 0)); q = s.r.uniform(.86, 1.12)
            p = [d*r_in+V((0, 0, z+h*.55)), d*(r_in+(r_out-r_in)*.55)*1+V((0, 0, z+h*.18)), d*r_out*q+V((0, 0, z-h*.5*q))]
            W = [w*.55, w, w*.72]; u = V((0, 0, .035)); vs = []
            for P, x in zip(p, W): vs += [P-e*x/2+u, P+e*x/2+u, P+e*x/2-u, P-e*x/2-u]
            fs = [[0, 1, 5, 4], [4, 5, 9, 8], [3, 7, 6, 2], [7, 11, 10, 6], [0, 4, 7, 3], [4, 8, 11, 7], [1, 2, 6, 5], [5, 6, 10, 9], [8, 9, 10, 11]]
            g = s.green(pal, t); s.add(vs, fs, [g, s.wob(g, .06)]+[tuple(x*.6 for x in g)]*2+[tuple(x*.85 for x in g)]*5)
    def frond(s, c, a, L, lift=.35, drop=.75, w=.62, n=5, pal='palm'):
        d = V((math.cos(a), math.sin(a), 0)); e = V((-d.y, d.x, 0)); c = V(c)
        P = [c+d*L*(i/n)*(1-.12*(i/n)**2)+V((0, 0, L*(lift*2*(i/n)-(lift+drop)*(i/n)**2))) for i in range(n+1)]
        for i in range(n):
            q = (i+.7)/n; wd = w*math.sin(math.pi*min(1, .18+.80*q))**.7*L/2.0; f = (P[i+1]-P[i])
            for sg in (-1, 1):
                m = P[i]+f*.86; tip = P[i]+f*1.15+e*sg*wd+V((0, 0, -wd*.42)); t2 = P[i]+f*.45+e*sg*wd*.9+V((0, 0, -wd*.42)); u = V((0, 0, -.02))
                vs = [P[i], m, tip, t2]; g = s.green(pal, .30+.55*(1-q)+(.12 if sg > 0 else 0))
                s.add(vs+[x+u for x in vs], [[0, 1, 2, 3], [4, 7, 6, 5], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], [g]+[tuple(x*.6 for x in g)]*4)
        s.tube([(*p, .035*(1-i/n)+.012) for i, p in enumerate(P)], 4, G[pal][0])
    def moss(s, c, r, sc=(1, 1, .3)): s.ball(c, r, MOSS, sc, jit=.13, sub=1)
    def shards(s, c, r, h, n=7, col=CUT, bark=BARK):
        for k in range(n):
            a = tau*k/n; b = a+tau/n; p = V(c); q = s.r.uniform(.25, 1)*h; e = [p+V((math.cos(x)*r*m, math.sin(x)*r*m, 0)) for x, m in ((a, 1), (b, 1), (b, .45), (a, .45))]
            tip = p+V((math.cos((a+b)/2)*r*.85, math.sin((a+b)/2)*r*.85, q)); s.add(e+[tip], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], [bark, col, col, col])
        s.add([V(c)+V((math.cos(tau*k/n)*r, math.sin(tau*k/n)*r, .01)) for k in range(n)], [list(range(n))], RING)
    def roots(s, n, r, L, col=BARK, turn=.3, h=.35, x0=0):
        for k in range(n):
            a = tau*k/n+turn+s.r.uniform(-.2, .2); d = V((math.cos(a), math.sin(a), 0)); l = L*s.r.uniform(.8, 1.15)
            s.tube([(x0+d.x*r*.3, d.y*r*.3, h, r*.42), (x0+d.x*(r+l*.35), d.y*(r+l*.35), h*.33, r*.30), (x0+d.x*(r+l), d.y*(r+l), -.02, r*.08)], 5, col)

D = {}
def tree(name, seed=1):
    def w(f): D[name] = (f, seed); return f
    return w
# ---------------------------------------------------------------- round
def round_a(m, pal='leaf'):
    m.tube([(0, 0, 0, .34), (.02, 0, .35, .22), (.0, 0, 1.1, .18), (.06, 0, 1.9, .16)], 7, flare=[1.25, .95, 1.1])
    m.tube([(.0, 0, 1.15, .13), (-.38, .05, 1.65, .10), (-.72, .05, 2.05, .08)], 6); m.tube([(.04, 0, 1.45, .11), (.45, -.05, 1.85, .09), (.75, -.05, 2.15, .07)], 6)
    B = [((0, .05, 3.15), 1.28, (.2, 1), (1, 1, .95)), ((-.98, -.12, 2.55), .88, (.0, .72), (1, 1, 1)), ((1.0, .0, 2.65), .92, (.05, .78), (1, 1, 1)), ((.12, -.82, 2.45), .80, (0, .66), (1, 1, 1)), ((-.05, .88, 2.5), .82, (0, .66), (1, 1, 1))]
    for c, q, t, sc in B: m.ball(c, q, pal, t=t, scale=sc)
    return B
@tree('round-a', 3)
def _(m): round_a(m)
@tree('season-b', 3)
def _(m): round_a(m)
@tree('season-a', 3)
def _(m):
    B = round_a(m, 'spring'); done = []; tries = 0
    while len(done) < 34 and tries < 4000:   # blossoms sit on the outside of the crown, spread out
        tries += 1; c, q, _t, sc = B[m.r.randrange(5)]; d = V((m.r.gauss(0, 1), m.r.gauss(0, 1), m.r.gauss(.35, 1))).normalized(); p = V(c)+V((d.x*sc[0], d.y*sc[1], d.z*sc[2]))*q*.95
        if d.z < -.3 or any((p-V(b[0])).length < b[1]*1.0 for b in B if b[0] != c) or any((p-x).length < .48 for x in done): continue
        done.append(p); m.ball(p, m.r.uniform(.11, .19), m.wob(PINK, .12), sub=1, jit=.12)
@tree('season-c', 3)
def _(m):
    round_a(m, 'autumn')
    for _i in range(34):   # fallen leaves around the foot
        a = m.r.uniform(0, tau); q = .5+1.5*m.r.random()**.8; c = V((math.cos(a)*q, math.sin(a)*q, .03)); b = m.r.uniform(0, tau); e = V((math.cos(b), math.sin(b), 0))*.13; g = V((-e.y, e.x, 0))*.6
        m.add([c-e, c-g+V((0, 0, .03)), c+e, c+g+V((0, 0, .03))], [[0, 1, 2], [0, 2, 3]], m.green('autumn', m.r.random()))
@tree('season-d', 3)
def _(m):
    m.tube([(0, 0, 0, .34), (.02, 0, .35, .22), (.0, 0, 1.1, .18), (.06, 0, 1.9, .15), (.0, 0, 2.7, .10), (.14, 0, 3.4, .05), (.10, 0, 3.95, .015)], 7, flare=[1.25, .95, 1.1])
    L = [[(.0, 0, 1.15, .13), (-.38, .05, 1.65, .10), (-.85, .05, 2.2, .07), (-1.05, .05, 2.8, .04), (-1.4, .05, 3.2, .012)], [(.04, 0, 1.45, .11), (.45, -.05, 1.85, .09), (.98, -.05, 2.35, .06), (1.2, -.05, 2.95, .035), (1.5, 0, 3.3, .012)],
         [(.03, 0, 2.0, .09), (-.05, -.5, 2.5, .055), (.05, -.85, 3.0, .012)], [(.03, 0, 2.1, .09), (.0, .5, 2.6, .055), (-.1, .9, 3.05, .012)], [(-.85, .05, 2.2, .05), (-1.35, -.05, 2.35, .03), (-1.65, -.05, 2.6, .01)], [(.98, -.05, 2.35, .05), (1.5, .05, 2.4, .03), (1.75, .05, 2.65, .01)],
         [(.0, 0, 2.7, .06), (-.42, 0, 3.15, .035), (-.5, 0, 3.6, .01)], [(.08, 0, 3.0, .05), (.5, 0, 3.4, .03), (.6, 0, 3.75, .01)]]
    for p in L: m.tube(p, 6 if p[0][3] > .1 else 5)
    for x, y, z, q, sc in ((0, 0, 2.02, .24, (1, 1, .5)), (-.42, .05, 1.80, .20, (1.2, .8, .5)), (-.86, .05, 2.30, .22, (1.2, .85, .5)), (.50, -.05, 1.98, .20, (1.2, .8, .5)), (1.0, -.05, 2.44, .22, (1.2, .85, .5)), (0, -.5, 2.57, .16, (.8, 1.2, .5)), (0, .5, 2.67, .16, (.8, 1.2, .5)), (.02, 0, 2.80, .19, (1, 1, .55)), (-1.32, -.04, 2.40, .12, (1.3, .8, .5)), (1.45, .04, 2.45, .12, (1.3, .8, .5))): m.ball((x, y, z), q, SNOW, sc, sub=1, jit=.1)
    m.ball((.05, .05, .0), .75, SNOW, (1.15, 1, .24), jit=.08)
@tree('round-b', 8)
def _(m):
    m.tube([(0, 0, 0, .27), (.03, 0, .4, .17), (-.04, 0, 1.6, .14), (.05, 0, 3.0, .10), (0, 0, 4.1, .06)], 7, flare=[1.3, .9, 1.1])
    for z, a, L, up, r, t in ((1.15, .2, 1.15, .65, .52, .15), (1.6, 3.3, 1.25, .75, .62, .3), (2.2, 5.1, 1.1, .5, .58, .35), (2.3, .9, 1.25, .75, .66, .55), (2.9, 2.6, 1.05, .6, .62, .65), (3.1, 6.0, .85, .6, .56, .75)):
        d = (math.cos(a), math.sin(a)); m.tube([(0, 0, z, .085), (d[0]*L*.55, d[1]*L*.55, z+up*.35, .065), (d[0]*L, d[1]*L, z+up, .05)], 5); m.ball((d[0]*L, d[1]*L, z+up+.2), r, t=(t-.25, t+.3))
    m.ball((0, 0, 4.35), .66, t=(.4, 1))
@tree('round-c', 5)
def _(m):
    m.tube([(-.45, 0, 0, .25), (-.30, 0, .45, .16), (.02, 0, 1.0, .14), (.10, 0, 1.7, .12), (.0, 0, 2.2, .1)], 6, flare=[1.3, .95])
    m.tube([(.06, 0, 1.2, .10), (.6, 0, 1.6, .08), (1.0, 0, 1.95, .06)], 5)
    m.ball((-.25, 0, 2.65), 1.02, t=(.1, 1), scale=(1.1, 1, .82)); m.ball((1.1, -.05, 2.25), .72, t=(.05, .85), scale=(1.1, 1, .82))
@tree('round-d', 11)
def _(m):
    m.tube([(0, 0, 0, .55), (0, 0, .5, .38), (.04, 0, 1.2, .34), (0, 0, 1.7, .36)], 8, flare=[1.15, .95, 1.1]); m.roots(5, .42, .5)
    for a, L, z, r in ((.1, 1.6, 2.6, .95), (1.35, 1.45, 2.75, .9), (2.6, 1.6, 2.6, .98), (3.8, 1.55, 2.5, .92), (5.05, 1.6, 2.55, .95)):
        d = (math.cos(a), math.sin(a)); m.tube([(0, 0, 1.45, .22), (d[0]*L*.5, d[1]*L*.5, 1.95, .15), (d[0]*L*.9, d[1]*L*.9, z, .1)], 6); m.ball((d[0]*L, d[1]*L, z+.35), r, t=(0, .62), scale=(1.12, 1.12, .66))
    m.tube([(0, 0, 1.6, .24), (0, 0, 3.1, .13)], 6); m.ball((-.45, .1, 3.75), 1.15, t=(.25, .95), scale=(1.1, 1.1, .7)); m.ball((.62, -.1, 3.6), 1.0, t=(.25, .9), scale=(1.1, 1.1, .7)); m.ball((.05, 0, 4.4), .8, t=(.5, 1), scale=(1.15, 1.15, .65))
# ---------------------------------------------------------------- tall thin
@tree('tall-a', 4)
def _(m):
    m.tube([(0, 0, 0, .28), (0, 0, .4, .18), (0, 0, 2.0, .14)], 6, flare=[1.3, .95])
    for i in range(15):
        h = i/14; a = i*2.4; q = .62*(1-h)**.6; m.ball((math.cos(a)*q, math.sin(a)*q, 1.5+h*4.0), .66-.36*h, 'fresh', t=(h*.55-.05, h*.55+.42))
@tree('tall-b', 6)
def _(m): m.tube([(0, 0, 0, .24), (0, 0, .3, .16), (0, 0, 1, .13)], 6, flare=[1.3, .95]); m.spindle([(.55, .22), (1.0, .56), (1.8, .74), (2.7, .72), (3.7, .56), (4.7, .34), (5.5, .14), (6.0, .01)], 9, lean=(.18, 0))
@tree('tall-c', 7)
def _(m):
    m.tube([(0, 0, 0, .27), (0, 0, .4, .17), (0, 0, 2.2, .13)], 6, flare=[1.3, .95])
    for x, y, b, t, r in ((0, .1, 1.1, 6.0, .60), (-.42, -.12, 1.0, 4.4, .50), (.42, -.08, 1.25, 5.0, .50), (.05, -.42, .95, 3.5, .44)):
        H = t-b; m.spindle([(b, r*.35), (b+H*.16, r*.9), (b+H*.4, r), (b+H*.68, r*.72), (b+H*.88, r*.36), (t, .01)], 7, 'leaf', (x, y), (x*.25, 0))
@tree('tall-d', 9)
def _(m):
    P = [(0, 0, 0, .19), (.02, 0, .35, .135), (-.03, 0, 1.6, .12), (.05, 0, 3.2, .10), (0, 0, 4.6, .06)]; m.tube(P, 7, PALE, flare=[1.3, .95])
    for z, a in ((.55, 4.5), (.95, 5.6), (1.35, 4.0), (1.75, 5.1), (2.15, 4.4), (2.6, 5.5)):
        d = V((math.cos(a), math.sin(a), 0)); e = V((-d.y, d.x, 0)); c = V((-.02 if z < 2.4 else .03, 0, z))+d*.115; m.add([c-e*.07+V((0, 0, -.03)), c+e*.07+V((0, 0, -.02)), c+e*.06+V((0, 0, .03)), c-e*.05+V((0, 0, .025))]+[c-d*.08]*1, [[0, 1, 2, 3], [0, 3, 4], [1, 4, 2]], BARKD)
    for x, y, z, r, t in ((.55, .1, 2.55, .42, .1), (-.55, -.1, 3.05, .50, .2), (.48, -.2, 3.55, .52, .4), (-.35, .25, 3.95, .50, .5), (.1, 0, 4.6, .60, .65), (.05, 0, 5.2, .40, .85)):
        m.tube([(0, 0, z-.55, .05), (x, y, z-.05, .035)], 5, PALE); m.ball((x, y, z), r, 'fresh', t=(t-.15, t+.3), scale=(1, 1, .86))
# ---------------------------------------------------------------- pine
@tree('pine-a', 2)
def _(m):
    m.tube([(0, 0, 0, .26), (0, 0, .3, .17), (0, 0, 1.2, .14)], 6, flare=[1.3, .95])
    m.tier(.75, 1.75, 1.15, .55, 9, t=.12); m.tier(1.45, 2.45, .98, .45, 9, t=.32, turn=.3, off=(.02, 0)); m.tier(2.1, 3.1, .80, .30, 8, t=.55, turn=.1, off=(.04, 0))
    m.spindle([(2.8, .60), (3.45, .36), (4.05, .16), (4.5, .01)], 7, 'fresh', (.05, 0), (.28, 0))
@tree('pine-b', 5)
def _(m):
    m.tube([(0, 0, 0, .27), (0, 0, .35, .17), (0, 0, 3, .11), (0, 0, 5.0, .04)], 6, flare=[1.3, .95])
    for i in range(6):
        h = i/5; r = 1.5-1.02*h; z = 1.15+h*3.0; n = round(13-5*h); m.tier(z-.10, z+.80, r*.62, .12, 7, t=.05+.4*h, turn=i); m.strips(z, .78-.12*h, .10+.10*(1-h), r, n, .50-.18*h, t=.2+.6*h, turn=i*.4)
    m.spindle([(4.2, .36), (4.75, .22), (5.25, .10), (5.7, .01)], 6, 'fresh')
@tree('pine-c', 8)
def _(m):
    m.tube([(0, 0, 0, .27), (.02, 0, .4, .18), (-.05, 0, 2.2, .15), (.04, 0, 4.2, .11), (0, 0, 6.1, .04)], 7, flare=[1.3, .95])
    for z, a, L in ((1.5, .4, .42), (2.05, 3.4, .5)): m.tube([(-.02, 0, z, .06), (math.cos(a)*L, math.sin(a)*L, z+.16, .03)], 5, BARKD, cap=CUT)
    for z, r, x, y, t in ((2.85, .98, .16, 0, .05), (3.5, .92, -.14, .05, .2), (4.15, .78, .10, 0, .4), (4.8, .60, -.05, 0, .55), (5.4, .42, .02, 0, .75)): m.tier(z, z+.62, r, r*.22, 9, t=t, off=(x, y), turn=z, rag=.09)
    m.spindle([(5.85, .27), (6.2, .13), (6.6, .01)], 6, 'fresh')
@tree('pine-d', 3)
def _(m):
    m.tube([(0, 0, 0, .15), (0, 0, .5, .10)], 6, flare=[1.3, .95]); m.tier(.30, 1.0, .74, .32, 8, t=.35); m.tier(.80, 1.45, .58, .22, 8, t=.6, turn=.35); m.spindle([(1.25, .42), (1.65, .2), (2.05, .01)], 7, 'fresh', lean=(-.10, 0))
# ---------------------------------------------------------------- palm
def palmtop(m, c, L, n=8, nut=True, turn=0, w=.62):
    for k in range(n): m.frond(c, tau*k/n+turn+m.r.uniform(-.15, .15), L*m.r.uniform(.9, 1.08), .30+.10*(k % 2), .72+.15*(k % 2), w)
    if nut:
        for k in range(3): a = 4.0+k*.8; m.ball((c[0]+math.cos(a)*.21, c[1]+math.sin(a)*.21, c[2]-.17), .14, (.24, .11, .05), sub=1, jit=.03)
def palmtrunk(m, P, r0, r1, n=9):
    P = [V(p) for p in P]
    def B(t): a, b, c, d = P; u = 1-t; return a*u**3+b*3*u*u*t+c*3*u*t*t+d*t**3
    for i in range(n):
        p, q = B(i/n), B((i+1.08)/n); r = r0+(r1-r0)*i/n; m.tube([(*p, r*(.86 if i else 1.25)), (*q, r*1.1)], 7, (.36, .20, .10) if i % 2 else (.30, .16, .08), jit=.04)
@tree('palm-a', 4)
def _(m): palmtrunk(m, [(-.8, 0, 0), (.1, 0, .9), (.55, 0, 2.4), (.45, 0, 4.1)], .20, .12); palmtop(m, (.45, 0, 4.12), 2.0)
@tree('palm-b', 6)
def _(m): palmtrunk(m, [(0, 0, 0), (.06, 0, 1.8), (-.08, 0, 3.6), (0, 0, 5.4)], .22, .12, 12); palmtop(m, (0, 0, 5.42), 1.85, 9)
@tree('palm-c', 7)
def _(m): palmtrunk(m, [(-.12, 0, 0), (-.5, 0, 1.2), (-1.0, 0, 2.6), (-1.25, .1, 3.9)], .19, .11); palmtop(m, (-1.25, .1, 3.92), 1.6, 7); palmtrunk(m, [(.15, -.05, 0), (.5, -.05, .7), (.95, -.1, 1.6), (1.05, -.1, 2.6)], .17, .10, 7); palmtop(m, (1.05, -.1, 2.62), 1.4, 7, turn=.4)
@tree('palm-d', 9)
def _(m): palmtrunk(m, [(0, 0, 0), (0, 0, .3), (.03, 0, .7), (0, 0, 1.15)], .36, .27, 4); palmtop(m, (0, 0, 1.18), 1.6, 9, False, w=.7)
# ---------------------------------------------------------------- dead
@tree('dead-a', 3)
def _(m):
    m.tube([(0, 0, 0, .34), (.02, 0, .4, .22), (0, 0, 1.4, .18)], 7, GREY, flare=[1.3, .95, 1.1]); m.tube([(0, 0, 1.25, .17), (-.45, 0, 2.1, .12), (-.6, .05, 3.0, .07), (-.95, .05, 3.7, .015)], 6, GREY); m.tube([(0, 0, 1.25, .16), (.5, 0, 2.0, .11), (.95, -.05, 2.6, .06), (1.05, 0, 3.3, .015)], 6, GREY)
    m.tube([(-.5, 0, 2.4, .07), (-1.0, -.1, 2.75, .04), (-1.4, -.1, 3.1, .01)], 5, GREY); m.tube([(.62, 0, 2.15, .06), (1.15, .1, 2.3, .035), (1.6, .1, 2.65, .01)], 5, GREY); m.tube([(-.58, 0, 2.85, .05), (-.2, 0, 3.3, .03), (-.1, 0, 3.75, .01)], 5, GREY)
@tree('dead-b', 5)
def _(m):
    m.tube([(0, 0, 0, .48), (.02, 0, .45, .33), (-.02, 0, 1.5, .29), (.04, 0, 2.5, .27)], 8, GREY, flare=[1.25, .95, 1.1]); m.shards((.04, 0, 2.5), .27, .75, 8, bark=GREY)
    m.tube([(0, 0, 1.5, .12), (.55, 0, 1.75, .09), (.85, 0, 2.15, .07)], 6, GREY, cap=CUT); m.tube([(0, 0, 1.05, .09), (-.42, -.1, 1.2, .07)], 6, GREY, cap=CUT)
@tree('dead-c', 8)
def _(m):
    P = [(-.5, 0, 0, .32), (-.3, 0, .5, .22), (.05, 0, 1.0, .19), (.0, .1, 1.6, .16), (.35, 0, 2.1, .13), (.95, 0, 2.45, .09), (1.6, 0, 2.55, .05), (2.1, 0, 2.85, .012)]; m.tube(P, 7, GREY, flare=[1.3, .95, 1.1]); m.roots(5, .30, .45, GREY, .8, .3, -.5)
    for a in (((.0, .08, 1.5, .10), (-.5, 0, 2.0, .07), (-.6, 0, 2.7, .035), (-1.0, 0, 3.0, .01)), ((.4, 0, 2.12, .08), (.45, 0, 2.7, .05), (.8, 0, 3.2, .01)), ((1.0, 0, 2.46, .05), (1.2, -.1, 2.95, .03), (1.55, -.1, 3.2, .01)), ((-.55, 0, 2.3, .05), (-1.0, .1, 2.25, .03), (-1.35, .1, 2.45, .01))): m.tube(a, 5, GREY)
@tree('dead-d', 2)
def _(m):
    n = 9; R = [(0, .72), (.35, .5), (1.2, .43), (2.1, .40)]; open_ = {6, 7}; vs = []; inn = []
    for i, (z, r) in enumerate(R):
        for k in range(n):
            a = tau*k/n+.25; q = r*(1+m.r.uniform(-.08, .08)); zz = z+(m.r.uniform(-.35, .5) if i == 3 else 0); vs.append(V((math.cos(a)*q, math.sin(a)*q, zz))); inn.append(V((math.cos(a)*q*.72, math.sin(a)*q*.72, zz)))
    N = len(vs); fs = []; cs = []
    for i in range(3):
        for k in range(n):
            if i < 2 and k in ({5, 6, 7} if i == 0 else {6}) and True:
                if k in (6,) or i == 0 and k == 6: 
                    for e in (k, (k+1) % n): fs.append([i*n+e, N+i*n+e, N+(i+1)*n+e, (i+1)*n+e]); cs.append(CUT)
                    if i == 1: fs.append([2*n+k, 2*n+(k+1) % n, N+2*n+(k+1) % n, N+2*n+k]); cs.append(CUT)
                    continue
            q = [i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k]; fs.append(q); cs.append(m.wob(GREY, .16)); fs.append([N+x for x in q[::-1]]); cs.append(m.wob(BARKD))
    for k in range(n): fs.append([3*n+k, 3*n+(k+1) % n, N+3*n+(k+1) % n, N+3*n+k]); cs.append(CUT)
    m.add(vs+inn, fs, cs); m.tube([(.3, 0, 1.7, .13), (.85, .1, 2.0, .09), (1.05, .1, 2.6, .05), (1.4, .1, 2.9, .012)], 6, GREY); m.roots(4, .5, .45, GREY, .5)
# ---------------------------------------------------------------- stump
@tree('stump-a', 3)
def _(m): m.tube([(0, 0, 0, .46), (0, 0, .16, .36), (0, 0, .55, .33)], 9, cap=CUT, flare=[1.2, .95, 1.1])
@tree('stump-b', 4)
def _(m): m.tube([(0, 0, 0, .44), (0, 0, .16, .34), (0, 0, .42, .32)], 9, flare=[1.2, .95, 1.1]); m.shards((0, 0, .42), .32, .55, 9)
@tree('stump-c', 6)
def _(m): m.tube([(0, 0, 0, .55), (0, 0, .2, .45), (0, 0, .48, .42)], 10, cap=CUT); m.roots(6, .42, .55, h=.26)
@tree('stump-d', 7)
def _(m):
    m.tube([(0, 0, 0, .46), (0, 0, .16, .36), (.03, 0, .62, .34)], 9, cap=CUT, flare=[1.2, .95, 1.1]); m.moss((-.17, -.08, .63), .26, (1, 1, .28)); m.moss((-.33, -.12, .42), .17, (.5, .9, 1.2)); m.moss((.28, -.34, .07), .16, (1.1, .8, .6))
    m.tube([(.16, .05, .6, .025), (.2, .05, .95, .018)], 5, (.2, .4, .08))
    for a in (.3, 2.4, 4.4): d = V((math.cos(a), math.sin(a), 0)); e = V((-d.y, d.x, 0)); c = V((.2, .05, .93)); m.add([c, c+d*.13+e*.07+V((0, 0, .08)), c+d*.27+V((0, 0, .08)), c+d*.13-e*.07+V((0, 0, .08))], [[0, 1, 2], [0, 2, 3]], G['fresh'][1])
# ---------------------------------------------------------------- log
@tree('log-a', 3)
def _(m): m.tube([(-1.15, 0, .27, .29), (-.4, 0, .27, .27), (.4, .02, .26, .27), (1.15, 0, .25, .25)], 8, cap=CUT); m.tube([(.35, 0, .4, .09), (.5, -.05, .68, .075)], 6, cap=CUT)
@tree('log-b', 5)
def _(m): m.tube([(-1.15, 0, .37, .42), (-.35, 0, .37, .37), (.45, 0, .37, .37), (1.2, 0, .36, .39)], 9, hollow=.72)
@tree('log-c', 6)
def _(m):
    m.tube([(-1.3, 0, .30, .33), (-.4, 0, .29, .30), (.5, 0, .27, .27), (1.3, 0, .25, .24)], 8, cap=CUT); m.tube([(-.35, 0, .42, .10), (-.55, -.1, .82, .07)], 6, cap=CUT)
    for x, y, z, r in ((-.85, -.02, .56, .30), (.15, .02, .52, .34), (.75, -.05, .47, .24)): m.moss((x, y, z), r, (1.25, .75, .34))
    m.moss((.05, -.24, .38), .16, (1, .5, 1.1))
    for x, z, r in ((.62, .28, .13), (.85, .38, .10)): m.tube([(x, -.22, z, r*.8), (x, -.36, z+.01, r*1.15), (x, -.37, z+.06, r*.5)], 6, (.78, .36, .12))
@tree('log-d', 8)
def _(m):
    m.tube([(-1.5, .06, .27, .29), (-.85, .03, .27, .28), (-.22, 0, .26, .27)], 8, cap=CUT); m.tube([(.38, -.02, .25, .26), (.9, -.1, .25, .25), (1.45, -.22, .24, .23)], 8, cap=CUT)
    for x0, sg, r, y in ((-.22, 1, .24, 0), (.38, -1, .23, -.02)):
        for k in range(6): a = tau*k/6+.3; c = V((x0-sg*.03, y+math.cos(a)*r*.62, .26+math.sin(a)*r*.62)); l = m.r.uniform(.10, .27); m.add([c+V((0, .08, 0)), c+V((0, -.05, .07)), c+V((0, -.05, -.07)), c+V((sg*l, 0, 0))], [[0, 1, 3], [1, 2, 3], [2, 0, 3]], [CUT, m.wob(CUT), RING])

# ================================================================ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.render.use_persistent_data = True; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print('cpu', e)
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.80, .88, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
mat = bpy.data.materials.new('m'); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; at = mat.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; mat.node_tree.links.new(at.outputs[0], b.inputs['Base Color'])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.5; sun.data.angle = .12; sun.data.color = (1, .95, .84); sun.rotation_euler = (math.radians(42), 0, math.radians(-38)); sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=60); pl = bpy.context.object; pl.is_shadow_catcher = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
SIZE = {'round': 6.3, 'season': 6.3, 'tall': 7.0, 'pine': 7.6, 'palm': 7.6, 'dead': 4.9, 'stump': 2.6, 'log': 3.7}
info = {}
for name, (f, seed) in D.items():
    if ONLY and name not in ONLY: continue
    m = Mesh(seed); f(m); me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for pg, c in zip(me.polygons, m.c):
        for l in pg.loop_indices: col.data[l].color = (*c, 1)
    if VIEW == 'mesh': json.dump(dict(v=[list(v) for v in m.v], f=m.f, c=m.c), open(os.path.join(OUT, name+'_mesh.json'), 'w')); continue   # for the ink drawings
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    xs, ys, zs = zip(*[tuple(v) for v in m.v]); info[name] = dict(w=max(xs)-min(xs), d=max(ys)-min(ys), h=max(zs), tris=sum(len(q)-2 for q in m.f), cx=(max(xs)+min(xs))/2, cy=(max(ys)+min(ys))/2)
    S = SIZE[name.split('-')[0]]; H = S; cx, cy = info[name]['cx'], info[name]['cy']
    if VIEW == 'turn': shots = [('front', 0, 0), ('right', 90, 0), ('back', 180, 0), ('left', 270, 0), ('top', 0, 90), ('angle1', 35, 28), ('angle2', 215, 28)]; S = info[name]['h']*1.2; pl.hide_render = False
    else: shots = [('', 24, 16)]
    for tag, az, el in shots:
        a, e = math.radians(az), math.radians(el); d = V((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
        up = V((0, 0, 1)) if el < 89 else V((0, 1, 0)); r = up.cross(d).normalized(); u = d.cross(r)
        R = Matrix((r, u, d)).transposed()
        look = V((cx, cy, info[name]['h']/2)) if VIEW == 'turn' else V((cx, cy, 0))+V((0, 0, 1))*S*.40/math.cos(e)
        sun.rotation_euler = (R.to_euler() if False else (math.radians(42), 0, math.radians(-38)+a)); pl.hide_render = el == 0
        cam.matrix_world = Matrix.Translation(look+d*30) @ R.to_4x4(); cam.data.ortho_scale = S; sc.render.resolution_x = sc.render.resolution_y = 900 if VIEW == 'turn' else 560
        sc.render.filepath = os.path.join(OUT, name+('_'+tag if tag else '')+'.png'); bpy.ops.render.render(write_still=True)
    if VIEW == 'turn': info[name]['scale'] = S
    ob.hide_render = True
if info and VIEW != 'mesh': json.dump(info, open(os.path.join(OUT, f'info_{VIEW}_{next(iter(info))}.json'), 'w'), indent=1)
