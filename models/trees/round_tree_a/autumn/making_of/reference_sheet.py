"""Round tree A in autumn: the reference drawings (single views and the sheet). Run: python reference_sheet.py
python reference_sheet.py _d1 top    redraws only these views, then the sheet. The shape comes from autumn_design.py, the ink style from the game-ready-model skill, scripts/ink.py."""
import sys, os, math, tempfile, importlib.util
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('SHEET_OUT') or os.path.join(HERE, '..', 'references'); IMG = os.path.join(HERE, '..', '..', '..', 'leaf_shader', 'images')
sys.path.insert(0, HERE); sys.modules.pop('reference_sheet', None) if __name__ != '__main__' else None
_s = importlib.util.spec_from_file_location('reference_sheet', os.path.join(HERE, '..', '..', 'making_of', 'reference_sheet.py')); summer = importlib.util.module_from_spec(_s); sys.modules['reference_sheet'] = summer; _s.loader.exec_module(summer)
from autumn_design import build, RED as REDT, GOLD, HEAP
from ink import Drawing, BG, INK
RED, SOFT, TINT = summer.RED, summer.SOFT, {3: (232, 150, 122), 4: (250, 219, 110), 5: (240, 172, 104), 7: (253, 224, 190)}; S = build(); V, FACES, PART, TONE, CARD, NEAR = (S[k] for k in ('V', 'F', 'part', 'tone', 'card', 'near')); ALL = np.arange(len(FACES)); un = lambda v: v/np.linalg.norm(v)
def solid(kinds):   # points on what can be seen, for the real size
    p = []
    for path, k in (('leaf_clump_round', 2),):
        im = np.asarray(Image.open(f'{IMG}/{path}.png'))[..., 3] > 127; n = len(im); g = [(a, b) for a in np.linspace(0, 1, 24) for b in np.linspace(0, 1, 24) if im[min(n-1, int((1-b)*n)), min(n-1, int(a*n))]]
        for f in ALL[NEAR & (CARD == k)]: q = V[FACES[f]]; p.append(np.array([q[0]+a*(q[1]-q[0])+b*(q[3]-q[0]) for a, b in g]))
    p = np.concatenate(p); return p.min(0), p.max(0)
LO, HI = solid(0); W, DP, H = HI[0]-LO[0], HI[1]-LO[1], HI[2]; C = ((HI[0]+LO[0])/2, (HI[1]+LO[1])/2, H/2-.03); A = 14; CA = (C[0]+.10, C[1], C[2]-.16)
fal = ALL[PART == S['FALL']]; heap = ALL[PART == S['HEAP']]; mc = np.array([V[FACES[p[0]]].mean(0) for p in S['pairs']]); nn = np.array([un(S['N'][p[0]]) for p in S['pairs']])
face_ = lambda f: abs(un(np.cross(V[FACES[f][1]]-V[FACES[f][0]], V[FACES[f][2]]-V[FACES[f][0]]))[2]); LF = min(range(0, len(fal), 2), key=lambda i: np.linalg.norm(V[FACES[fal[i]]].mean(0)-[.7, -1.3, 0])); LC = tuple(V[FACES[fal[LF]]].mean(0)); HP = min(range(0, len(heap), 2), key=lambda i: np.linalg.norm(V[FACES[heap[i]]].mean(0)-[.1, -.5, 0])); HC = tuple(V[FACES[heap[HP]]].mean(0))
def at(kind, want): i = min((i for i in S['seeds'] if S['kind'][i] == kind), key=lambda i: np.linalg.norm(mc[i]-want)); return tuple(mc[i]), math.degrees(math.atan2(mc[i][0], -mc[i][1]))
GP, GT = at(GOLD, [.3, -1.2, 3.6]); RP, RT = at(REDT, [-.9, -1.1, 2.5])
def make(kind):
    pick = {'tree': NEAR, 'leaf': np.isin(ALL, fal[LF:LF+2]), 'heap': np.isin(ALL, heap[HP:HP+2]), 'map': NEAR & ~((CARD == 2) & (TONE == 7)), 'far': ~NEAR}[kind]; ix = ALL[pick]; nr = S['N'][ix]*(kind in ('tree', 'heap'))
    if kind == 'map': nr = nr+S['N'][ix]*(CARD[ix] == 2)[:, None]
    return Drawing(V, [FACES[f] for f in ix], PART[ix], TONE[ix], summer.marks() if kind in ('tree', 'map') else (), dict(face=np.isin(CARD[ix], (2, HEAP)), uv=S['uv'][ix], normal=nr, image=f'{IMG}/leaf_clump_round.png'), TINT)
S4 = (1600, 1600); S3 = (1400, 1400); Z = (760, 560); TMP = os.path.join(tempfile.gettempdir(), 'round_tree_a_autumn_details'); os.makedirs(TMP, exist_ok=True)
JOBS = {'front': (0, 0, S4, 5.0, C), 'right': (90, 0, S4, 5.0, C), 'back': (180, 0, S4, 5.0, C), 'left': (270, 0, S4, 5.0, C), 'top': (0, 90, S4, 5.0, C),
        'angle_front_right': (35, 22, S3, 6.0, CA, A), 'angle_back_right': (145, 22, S3, 6.0, CA, A), 'angle_back_left': (215, 22, S3, 6.0, CA, A), 'angle_front_left': (325, 22, S3, 6.0, CA, A),
        '_map': (25, 14, S3, 6.0, CA, A, 1.1, 'map'),
        '_d1': (30, 68, Z, .42, LC, A, 1.7, 'leaf'), '_d2': (0, 50, Z, .85, HC, A, 1.6, 'heap'), '_d3': (0, 34, Z, 2.0, (0, -.2, .12), A, 1.4, 'tree'), '_d4': (18, 46, Z, 4.4, (.25, -.1, .1), A, 1.2, 'tree'),
        '_d5': (GT, 25, Z, 1.6, GP, A, 1.4, 'tree'), '_d6': (RT, 12, Z, 1.6, RP, A, 1.4, 'tree'), '_d7': (25, 14, Z, 2.1, (1.45, .55, 2.9), A, 1.4, 'tree'), '_d8': (10, 62, Z, 2.9, (-.1, -.1, 3.9), A, 1.3, 'tree'),
        '_d9': (-15, 14, Z, 2.0, (0, 0, 1.15), A, 1.3, 'tree'), '_d10': (25, -38, Z, 3.2, (0, 0, 2.2), A, 1.2, 'tree'), '_d11': (25, 14, Z, 6.8, C, A, .9, 'far'), '_d12': (150, 12, Z, 2.4, (.4, .9, 2.8), A, 1.3, 'tree')}
path = lambda n: f'{TMP}/{n}.png' if n[0] == '_' else f'{OUT}/round_tree_a_autumn_{n}.jpg'
def draw(n):
    j = JOBS[n]; im, pr = make(j[7] if len(j) > 7 else 'tree').view(*j[:5], persp=j[5] if len(j) > 5 else 0, line=j[6] if len(j) > 6 else 1.25)
    if j[-1] == 'heap':
        d = ImageDraw.Draw(im)
        for f in heap[HP:HP+2]: d.line([pr(V[v]) for v in FACES[f]+FACES[f][:1]], fill=RED, width=3)
    im.save(path(n), quality=93); return n
F = summer.F
def main():
    with ProcessPoolExecutor(4) as ex: list(ex.map(draw, sys.argv[1:] or JOBS))
    I = {n: Image.open(path(n)).convert('RGB') for n in JOBS}; X = 2400; im = Image.new('RGB', (X, 4840), BG); d = ImageDraw.Draw(im)
    def text(x, y, t, n, c=INK, b=True, a='la'): d.text((x, y), t, font=F(n, b), fill=c, anchor=a)
    def head(x, y, t, x1): text(x, y, t, 38); d.line([x, y+48, x1, y+48], fill=INK, width=2)
    def put(n, x, y, s): q = I[n]; im.paste(q.resize((s, round(s*q.height/q.width)), Image.LANCZOS), (x, y))
    def hbar(x0, x1, y, t): d.line([x0, y, x1, y], fill=RED, width=3); [d.line([x, y-9, x, y+9], fill=RED, width=3) for x in (x0, x1)]; text((x0+x1)/2, y+12, t, 27, RED, a='ma')
    def vbar(x, y0, y1, t, a='rm'): d.line([x, y0, x, y1], fill=RED, width=3); [d.line([x-9, y, x+9, y], fill=RED, width=3) for y in (y0, y1)]; text(x+(-14 if a == 'rm' else 14), (y0+y1)/2, t, 27, RED, a=a)
    text(50, 34, 'ROUND TREE A: AUTUMN', 72); text(X-50, 64, 'Modeling reference sketch', 32, SOFT, False, 'ra')
    head(50, 132, 'STRAIGHT VIEWS (SAME SCALE)', X-50); s = 580; k = s/5.0; y = 192; g = y+s/2+C[2]*k
    for i, n in enumerate(('front', 'right', 'back', 'left')): put(n, 85+i*575, y, s); text(85+i*575+s/2, y+s+56, n.upper(), 32, a='ma')
    x = 85+s/2; hbar(x-W*k/2, x+W*k/2, g+24, f'{W:.1f} m'); vbar(x-W*k/2-26, g-H*k, g, f'{H:.1f} m'); x += 575; hbar(x-DP*k/2, x+DP*k/2, g+24, f'{DP:.1f} m')
    y = 890; head(50, y, 'ANGLED VIEWS', X-50)
    for i, (n, t) in enumerate((('angle_front_right', 'FRONT + RIGHT'), ('angle_back_right', 'BACK + RIGHT'), ('angle_back_left', 'BACK + LEFT'), ('angle_front_left', 'FRONT + LEFT'))): put(n, 60+i*575, y+58, 570); text(60+i*575+285, y+640, t, 32, a='ma')
    y = 1600; head(50, y, 'TOP', 640); put('top', 45, y+90, 600); text(345, y+710, 'FRONT IS DOWN', 26, SOFT, a='ma')
    head(690, y, 'WHERE THE COLORS CHANGE', 1490); put('_map', 740, y+62, 690); text(1090, y+752, 'Gold sits high, red sits low. The rest is orange', 28, SOFT, False, 'ma')
    head(1540, y, 'PARTS', X-50); s = 700; X0, Y0 = 1600, y+75; put('angle_front_left', X0, Y0, s); pr = summer.projector(325, 22, s, 6.0, CA, A); a_, e_ = math.radians(325), math.radians(22); eye = np.array([math.sin(a_)*math.cos(e_), -math.cos(a_)*math.cos(e_), math.sin(e_)]); mid = lambda n: (summer.SIZE[n][:3]+summer.SIZE[n][3:])/2
    see = lambda k, x, y_: min((mc[i]+nn[i]*.1 for i in range(len(mc)) if S['kind'][i] == k and nn[i]@eye > .5), key=lambda v: (pr(v)[0]-x)**2+(pr(v)[1]-y_)**2); pp = min((V[FACES[f]].mean(0) for f in fal), key=lambda v: (pr(v)[0]-600)**2+(pr(v)[1]-590)**2); hh = max((V[FACES[f]].mean(0) for f in heap), key=lambda v: v@eye)
    for p, (lx, ly), t in ((see(GOLD, 330, 150), (1650, y+110), 'Gold group'), (see(REDT, 170, 330), (1625, y+400), 'Red group'), (see(0, 500, 300), (2262, y+130), 'Orange leaves'), (mid('knot_hole'), (1640, y+560), 'Knot hole'), (hh, (1640, y+735), 'Leaf heap'), (mid('broken_branch')+[.05, -.05, .03], (2262, y+520), 'Same wood'), (pp, (2262, y+735), 'Fallen leaf')):
        a, b = pr(p); a += X0; b += Y0; bx = F(29).getlength(t)/2+8; e = lx+(bx if a > lx else -bx); d.line([a, b, e, ly], fill=RED, width=3); d.ellipse([a-7, b-7, a+7, b+7], fill=RED); text(lx, ly, t, 29, RED, a='mm')
    y = 2430; head(50, y, 'DETAILS', X-50)
    for i, t in enumerate(('One fallen leaf: two triangles, folded', 'One leaf heap: two flat cards', 'Heaps between the roots', 'The wind blows more leaves to the right', 'A gold group near the top', 'A red group near the bottom', 'Same leafy outline as summer', 'From above', 'Trunk and broken branch stay the same', 'From below', 'Far-away tree: only new colors', 'The back has color groups too')):
        x = 50+i % 4*580; yy = y+70+i//4*490; put(f'_d{i+1}', x, yy, 560); d.rectangle([x, yy, x+560, yy+412], outline=INK, width=4); text(x+280, yy+424, t, 30, a='ma')
    y = 4000; head(50, y, 'WHAT IS NEW IN AUTUMN', 1060); head(1120, y, 'BUILD ORDER', X-50); tri = 2468+2*S['fallen']+4*S['heaps']   # 2468: the summer tree without the triangles nobody can see
    rows = [('Leaves', 'same bunches as summer, only the colors change'), ('Orange', f"{len(S['pairs'])-S['red']-S['gold']} bunches, red-brown below, golden on top"), ('Gold', f"{S['gold']} bunches in 9 groups, mostly high up"), ('Red', f"{S['red']} bunches in 13 groups, mostly low and outside"), ('Fallen leaves', f"{S['fallen']}, about 0.2 m long, up to 1.9 m from the trunk"), ('Leaf heaps', f"{S['heaps']}, one in every corner between the roots, 0.5 m wide"), ('Wood, wind', 'same as summer. Leaves on the ground stay still'), ('Triangles', f'about {tri:,} near, 340 far away')]
    for i, (n, t) in enumerate(rows): text(60, y+66+i*46, n, 30); text(270, y+64+i*46, t, 28, b=False)
    for i, t in enumerate(('1. Copy the summer tree', '2. Fallen leaves', '3. Leaf heaps', '4. UVs for the new parts', '5. Orange in the leaf shader', '6. Gold and red groups', '7. Far-away tree', '8. Wind and final check')):
        x = 1120+(i % 2)*620; yy = y+72+(i//2)*78; d.rounded_rectangle([x, yy, x+610, yy+62], 10, outline=INK, width=3); text(x+24, yy+31, t, 32, a='lm')
    y = 4460; head(50, y, 'COLORS', X-50)
    for i, (h, t) in enumerate((('A8502C', 'Leaves, low'), ('DE8234', 'Leaves, middle'), ('F6B64A', 'Leaves, top'), ('F5CF52', 'Gold group'), ('C2452C', 'Red group'), ('D9742F', 'Fallen leaf'), ('9A5B35', 'Old fallen leaf'), ('A57A59', 'Wood, as summer'))):
        x = 50+i*290; d.rounded_rectangle([x, y+70, x+270, y+150], 10, fill=tuple(int(h[j:j+2], 16) for j in (0, 2, 4)), outline=INK, width=3); text(x+135, y+160, t, 28, a='ma')
    text(50, 4690, 'Thick lines are the outlines of parts. Thin lines are leaves: they are painted, not modeled. Hatching marks shade.', 28, b=False); text(50, 4732, 'Grey is wood, pale orange is normal leaves, yellow is a gold group, red is a red group.', 28, b=False); text(50, 4782, 'Our own design, based on our approved season picture.', 27, SOFT, False)
    im.save(OUT+'/round_tree_a_autumn_sheet.jpg', quality=93); print('counts', S['groups'], S['red'], S['gold'], 'size', round(W, 2), round(DP, 2), round(H, 2), 'triangles near', tri)
if __name__ == '__main__': main()
