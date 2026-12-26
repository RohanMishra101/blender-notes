"""Round tree A: the reference drawings (single views and the sheet). Run: python reference_sheet.py
python reference_sheet.py _d1 top    redraws only these views, then the sheet. A changed design needs all of them.
The shape is the finished model: sheet_shape.npz, saved by sheet_dump.py. The bark lines come from design.py. The ink style is in the game-ready-model skill, scripts/ink.py."""
import sys, os, math, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('SHEET_OUT') or os.path.join(HERE, '..', 'references'); sys.path.insert(0, os.path.expanduser('~/.claude/skills/game-ready-model/scripts'))
from ink import Drawing, BG, INK
RED, SOFT = (178, 64, 44), (125, 120, 112); LEAF = os.path.join(HERE, '..', '..', 'leaf_shader', 'images', 'leaf_clump_round.png')
sys.path.insert(0, HERE); from design import build
Q = np.load(os.path.join(HERE, 'sheet_shape.npz')); NAMES = [str(n) for n in Q['names']]; NR = int(Q['near']); ID = {n: i for i, n in enumerate(NAMES)}; SIZE = {str(n): v for n, v in zip(Q['size_names'], Q['size'])}
V = Q['V'].astype(float); FACES = [[int(i) for i in f if i >= 0] for f in Q['F']]; PART, CARD = Q['part'], Q['card']; TONE = (CARD == 0).astype(int)
for i in np.where((np.isin(PART, [ID['broken_branch']])) & (np.arange(len(PART)) < NR))[0]:   # the broken end is fresh, light wood
    if V[FACES[i]][:, 2].mean() > SIZE['broken_branch'][5]-.17 and len(FACES[i]) == 3: TONE[i] = 0
kf = [i for i in range(NR) if PART[i] == ID['knot_hole']]; kv = sorted({v for i in kf for v in FACES[i]}); kn = V[kv[:6]].mean(0)-V[kv[18:24]].mean(0); V[kv[18:24]] += kn/np.linalg.norm(kn)*(.066 if kn[1] < 0 else -.066)   # in the real mesh the trunk is cut open here
for i in kf:
    if sum(v in kv[18:24] for v in FACES[i]) >= 2: TONE[i] = 2
def marks():
    old = build(); names, cnt, m = old[5], {}, {}
    for k in sorted(names):
        n = names[k].replace(' ', '_')
        if n in ('root', 'loose_bark'): cnt[n] = cnt.get(n, 0)+1; n = f'{n}_{cnt[n]}'
        if n in ID and 'leaf' not in n and 'leaves' not in n and 'ball' not in n: m[k] = ID[n]
    return [(m[p], q) for p, q in old[4] if p in m]
def make(kind):
    """tree: the near tree. balls: the leaf balls under the leaves. bunch: one bunch of two cards. far: the light tree"""
    i = np.arange(len(FACES)); pick = {'tree': i < NR, 'balls': (i < NR) & (CARD < 2), 'far': i >= NR, 'bunch': np.isin(i, np.where(CARD == 2)[0][BUNCH:BUNCH+2])}[kind]; ix = np.where(pick)[0]; nr = Q['N'][ix]*(kind in ('tree', 'bunch'))
    mk = marks() if kind in ('tree', 'balls') else ()
    return Drawing(V, [FACES[f] for f in ix], PART[ix], TONE[ix], mk, dict(face=CARD[ix] == 2, uv=Q['UV'][ix], normal=nr, image=LEAF) if kind in ('tree', 'bunch') else None)
c2 = np.where(CARD == 2)[0]; NC = lambda f: np.cross(V[FACES[f][1]]-V[FACES[f][0]], V[FACES[f][2]]-V[FACES[f][0]]); FRONT = np.array([.35, -.87, .34]); un = lambda v: v/np.linalg.norm(v)
BUNCH = max(range(0, len(c2)-1, 2), key=lambda i: min(abs(un(NC(c2[i]))@FRONT), abs(un(NC(c2[i+1]))@FRONT)) if np.linalg.norm(V[FACES[c2[i]]].mean(0)-V[FACES[c2[i+1]]].mean(0)) < .3 else 0); BC = tuple(V[[v for f in c2[BUNCH:BUNCH+2] for v in FACES[f]]].mean(0))
def extent():   # the real outline: only the solid parts of the leaf cards count
    im = np.asarray(Image.open(LEAF))[..., 3] > 127; n = len(im); p = [V[[v for f in np.where((CARD < 2) & (np.arange(len(CARD)) < NR))[0] for v in FACES[f]]]]; g = [(a, b) for a in np.linspace(0, 1, 24) for b in np.linspace(0, 1, 24) if im[min(n-1, int((1-b)*n)), min(n-1, int(a*n))]]
    for f in c2: q = V[FACES[f]]; p.append(np.array([q[0]+a*(q[1]-q[0])+b*(q[3]-q[0]) for a, b in g]))
    p = np.concatenate(p); return p.min(0), p.max(0)
LO, HI = extent(); W, DP, H = HI[0]-LO[0], HI[1]-LO[1], HI[2]; C = ((HI[0]+LO[0])/2, (HI[1]+LO[1])/2, H/2)
WOOD = [i for i, n in enumerate(NAMES) if n in SIZE and 'ball' not in n and 'lea' not in n]; WC = (.0, 0, 1.2); A = 14; TMP = os.path.join(tempfile.gettempdir(), 'round_tree_a_details'); os.makedirs(TMP, exist_ok=True); Z = (760, 560); S4 = (1600, 1600); S3 = (1400, 1400); S2 = (1200, 1200)
JOBS = {'front': (0, 0, S4, 5.0, C), 'right': (90, 0, S4, 5.0, C), 'back': (180, 0, S4, 5.0, C), 'left': (270, 0, S4, 5.0, C), 'top': (0, 90, S4, 5.0, C),
        'angle_front_right': (35, 22, S3, 5.0, C, A), 'angle_back_right': (145, 22, S3, 5.0, C, A), 'angle_back_left': (215, 22, S3, 5.0, C, A), 'angle_front_left': (325, 22, S3, 5.0, C, A),
        'wood_front': (0, 0, S2, 2.9, WC, 0, WOOD), 'wood_right': (90, 0, S2, 2.9, WC, 0, WOOD), 'wood_back': (180, 0, S2, 2.9, WC, 0, WOOD), 'wood_angle': (325, 20, S2, 2.9, WC, A, WOOD),
        '_d1': (-20, 24, Z, 1.75, (0, 0, .22), A, None, 1.4), '_d2': (15, 12, Z, .95, (.30, -.30, 1.08), A, None, 1.6), '_d3': (-25, 5, Z, .55, (-.08, -.18, .82), A, None, 1.8), '_d4': (68, 6, Z, .85, (.18, .02, .68), A, None, 1.7),
        '_d5': (22, 20, Z, .95, BC, A, None, 1.6, 'bunch'), '_d6': (38, 8, Z, 1.9, (.62, -.75, 2.45), A, None, 1.4), '_d7': (10, 2, Z, 1.25, (.90, -.25, 1.86), A, None, 1.5), '_d8': (25, -38, Z, 2.9, (0, 0, 2.1), A, None, 1.2),
        '_d9': (-30, 14, Z, 1.6, (-1.25, -.35, 2.35), A, None, 1.4), '_d10': (25, 14, Z, 6.8, C, A, None, .9, 'balls'), '_d11': (25, 14, Z, 6.8, C, A, None, .9, 'far'), '_d12': (-30, 60, Z, 2.4, (-.1, -.1, 3.9), A, None, 1.3)}
def draw(n):
    j = JOBS[n]; im, pr = make(j[8] if len(j) > 8 else 'tree').view(*j[:5], persp=j[5] if len(j) > 5 else 0, only=j[6] if len(j) > 6 else None, line=j[7] if len(j) > 7 else 1.25)
    if j[-1] == 'bunch':   # the edges of the two cards
        d = ImageDraw.Draw(im)
        for f in c2[BUNCH:BUNCH+2]: d.line([pr(V[v]) for v in FACES[f]+FACES[f][:1]], fill=RED, width=3)
    im.save(path(n), quality=93); return n
path = lambda n: f'{TMP}/{n}.png' if n[0] == '_' else f'{OUT}/round_tree_a_{n}.jpg'
F = lambda n, b=True: ImageFont.truetype('C:/Windows/Fonts/'+('ARIALNB.TTF' if b else 'segoeui.ttf'), n)
def main():
    with ProcessPoolExecutor(4) as ex: list(ex.map(draw, sys.argv[1:] or JOBS))
    I = {n: Image.open(path(n)).convert('RGB') for n in JOBS}
    X = 2400; im = Image.new('RGB', (X, 4780), BG); d = ImageDraw.Draw(im)
    def text(x, y, t, n, c=INK, b=True, a='la'): d.text((x, y), t, font=F(n, b), fill=c, anchor=a)
    def head(x, y, t, x1): text(x, y, t, 38); d.line([x, y+48, x1, y+48], fill=INK, width=2)
    def put(n, x, y, s, box=None): q = I[n].crop(box) if box else I[n]; im.paste(q.resize((s, round(s*q.height/q.width)), Image.LANCZOS), (x, y))
    def hbar(x0, x1, y, t):
        d.line([x0, y, x1, y], fill=RED, width=3); [d.line([x, y-9, x, y+9], fill=RED, width=3) for x in (x0, x1)]; text((x0+x1)/2, y+12, t, 27, RED, a='ma')
    def vbar(x, y0, y1, t, side='l'):
        d.line([x, y0, x, y1], fill=RED, width=3); [d.line([x-9, y, x+9, y], fill=RED, width=3) for y in (y0, y1)]; text(x+(-14 if side == 'l' else 14), (y0+y1)/2, t, 27, RED, a='rm' if side == 'l' else 'lm')
    text(50, 34, 'ROUND TREE A: CLASSIC', 72); text(X-50, 64, 'Modeling reference sketch', 32, SOFT, False, 'ra')
    # straight views
    head(50, 132, 'STRAIGHT VIEWS (SAME SCALE)', X-50); s = 580; k = s/5.0; y = 192; g = y+s/2+C[2]*k
    for i, n in enumerate(('front', 'right', 'back', 'left')): put(n, 85+i*575, y, s); text(85+i*575+s/2, y+s+56, n.upper(), 32, a='ma')
    x = 85+s/2; hbar(x-W*k/2, x+W*k/2, g+24, f'{W:.1f} m'); vbar(x-W*k/2-26, g-H*k, g, f'{H:.1f} m'); x += 575; hbar(x-DP*k/2, x+DP*k/2, g+24, f'{DP:.1f} m')
    under = min(v[2] for n, v in SIZE.items() if n.endswith('_ball')); vbar(x+DP*k/2-60, g-under*k, g, f'{under:.1f} m', 'r')
    # angled views
    y = 890; head(50, y, 'ANGLED VIEWS', X-50)
    for i, (n, t) in enumerate((('angle_front_right', 'FRONT + RIGHT'), ('angle_back_right', 'BACK + RIGHT'), ('angle_back_left', 'BACK + LEFT'), ('angle_front_left', 'FRONT + LEFT'))): put(n, 60+i*575, y+58, 570); text(60+i*575+285, y+640, t, 32, a='ma')
    # top, wood, parts
    y = 1600; head(50, y, 'TOP', 640); put('top', 45, y+90, 600); text(345, y+710, 'FRONT IS DOWN', 26, SOFT, a='ma')
    head(690, y, 'WOOD WITHOUT THE LEAVES', 1490); s = 640; k = s/2.9; y0 = y+75; g = y0+s/2+WC[2]*k; cx = 720+s/2
    put('wood_front', 720, y0, s); nw = [f for f in range(NR) if CARD[f] == 0]; T = V[[v for f in nw if PART[f] == ID['trunk'] for v in FACES[f]]]; R = V[[v for f in nw for v in FACES[f]]]; R = R[R[:, 2] < .1]
    hbar(cx+R[:, 0].min()*k, cx+R[:, 0].max()*k, g+22, f'{R[:, 0].max()-R[:, 0].min():.1f} m over the roots'); vbar(1395, g-T[:, 2].max()*k, g, f'{T[:, 2].max():.1f} m', 'r')
    y1 = g-.60*k; d.line([cx+.24*k, y1, cx+.62*k, y1], fill=RED, width=3); text(cx+.65*k, y1, '0.4 m thick', 27, RED, a='lm')
    head(1540, y, 'PARTS', X-50); s = 700; X0, Y0 = 1600, y+75; put('angle_front_left', X0, Y0, s); pr = projector(325, 22, s, 5.0, C, A)
    mid = lambda n: (SIZE[n][:3]+SIZE[n][3:])/2
    for p, (lx, ly), t in ((mid('big_ball')+[-.55, -.75, .55], (1640, y+95), 'Big ball'), (mid('left_ball')+[-.55, -.55, .1], (1610, y+300), 'Side ball'), (mid('leaf_mass_2')+[-.15, -.35, 0], (1625, y+520), 'Leaf mass'), (mid('right_ball')+[.2, -.6, -.45], (2262, y+500), 'Leaf bunches'),
                           (mid('knot_hole'), (1650, y+620), 'Knot hole'), (mid('root_1')+[0, -.1, .02], (1640, y+735), 'Root'), (mid('broken_branch')+[.05, -.05, .03], (2255, y+600), 'Broken branch'), (T.mean(0)+[.05, -.2, -.45], (2275, y+680), 'Trunk')):
        a, b = pr(p); a += X0; b += Y0; bx = F(29).getlength(t)/2+8; e = lx+(bx if a > lx else -bx); d.line([a, b, e, ly], fill=RED, width=3); d.ellipse([a-7, b-7, a+7, b+7], fill=RED); text(lx, ly, t, 29, RED, a='mm')
    # details
    y = 2430; head(50, y, 'DETAILS', X-50)
    for i, t in enumerate(('Five uneven roots', 'Broken branch with splinters', 'Knot hole', 'Bark cracks', 'One leaf bunch: two crossed cards', 'Leaf mass fills the gap between balls', 'Twig with its own leaves', 'From below: branches end in the leaves', 'Leafy outline', 'Leaf balls under the bunches', 'Far-away tree without cards', 'Bunches seen from above')):
        x = 50+i % 4*580; yy = y+70+i//4*490; put(f'_d{i+1}', x, yy, 560); d.rectangle([x, yy, x+560, yy+412], outline=INK, width=4); text(x+280, yy+424, t, 30, a='ma')
    # sizes and build order
    y = 4000; head(50, y, 'SIZES', 1060); head(1120, y, 'BUILD ORDER', X-50); rows = []
    for k, n in (('big_ball', 'Big ball'), ('left_ball', 'Left ball'), ('right_ball', 'Right ball'), ('front_ball', 'Front ball'), ('back_ball', 'Back ball')): w = SIZE[k][3:]-SIZE[k][:3]; rows.append((n, f'{w[0]:.1f} m wide, {w[2]:.1f} m tall, starts {SIZE[k][2]:.1f} m up'))
    rows += [('Leaf masses', '7 lumps, 1.0 to 1.2 m wide, half sunk in'), ('Leaf bunches', f'{len(c2)//2} bunches of 2 cards, a card is about 0.6 m wide'), ('Trunk', '7 sides, 0.4 m thick, 0.3 m at the top'), ('Branches', '6 sides, they start 1.2 m and 1.5 m up'), ('Roots', '5 roots, 0.4 to 0.6 m long'), ('Soft wind', 'the top leans up to 9 cm, leaves wave 6 cm, 10 s loop')]
    for i, (n, t) in enumerate(rows): text(60, y+66+i*46, n, 30); text(270, y+64+i*46, t, 28, b=False)
    for i, t in enumerate(('1. Trunk with a wide foot', '2. Five roots', '3. Two branches', '4. Broken branch and twig', '5. Big ball on top', '6. Four smaller balls', '7. Leaf masses in the gaps', '8. Knot hole', '9. Remove hidden faces', '10. Leaf bunches and leaf shader', '11. Plain bark colors', '12. Far-away tree, wind and final check')):
        x = 1120+(i % 2)*620; yy = y+72+(i//2)*78; d.rounded_rectangle([x, yy, x+610, yy+62], 10, outline=INK, width=3); text(x+24, yy+31, t, 32, a='lm')
    text(50, 4620, 'Thick lines are the outlines of parts. Thin lines are the flat faces. Small grey lines are bark cracks and leaves: they are painted, not modeled.', 28, b=False)
    text(50, 4662, 'Hatching marks shade. Grey is wood, white is leaves.', 28, b=False); text(50, 4712, 'Our own design, inspired by low-poly trees on Pinterest.', 27, SOFT, False)
    im.save(OUT+'/round_tree_a_sheet.jpg', quality=93); print('size', round(W, 2), round(DP, 2), round(H, 2), 'balls from', round(under, 2), 'triangles', sum(len(FACES[f])-2 for f in range(NR)))
def projector(turn, up, s, across, target, persp):
    a, e = math.radians(turn), math.radians(up); dd = np.array([math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(dd, r)
    def f(p): q = np.array(p, float)-target; k = persp/(persp-q@dd)*s/across; return s/2+q@r*k, s/2-q@u*k
    return f
if __name__ == '__main__': main()
