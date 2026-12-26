"""Round tree A in spring: the reference drawings (single views and the sheet). Run: python reference_sheet.py
python reference_sheet.py _d1 top    redraws only these views, then the sheet. The shape comes from spring_design.py, the ink style from the game-ready-model skill, scripts/ink.py."""
import sys, os, math, tempfile, importlib.util
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('SHEET_OUT') or os.path.join(HERE, '..', 'references'); IMG = os.path.join(HERE, '..', '..', '..', 'leaf_shader', 'images')
sys.path.insert(0, HERE); sys.modules.pop('reference_sheet', None) if __name__ != '__main__' else None
_s = importlib.util.spec_from_file_location('reference_sheet', os.path.join(HERE, '..', '..', 'making_of', 'reference_sheet.py')); summer = importlib.util.module_from_spec(_s); sys.modules['reference_sheet'] = summer; _s.loader.exec_module(summer)
from spring_design import build
from ink import Drawing, BG, INK
RED, SOFT, PINK = summer.RED, summer.SOFT, (249, 196, 209); S = build(); V, FACES, PART, TONE, CARD, NEAR = (S[k] for k in ('V', 'F', 'part', 'tone', 'card', 'near')); ALL = np.arange(len(FACES)); un = lambda v: v/np.linalg.norm(v)
def solid(kinds):   # points on what can be seen, for the real size
    p = []
    for path, k in (('leaf_clump_round', 2), ('blossom_clump', 3)):
        im = np.asarray(Image.open(f'{IMG}/{path}.png'))[..., 3] > 127; n = len(im); g = [(a, b) for a in np.linspace(0, 1, 24) for b in np.linspace(0, 1, 24) if im[min(n-1, int((1-b)*n)), min(n-1, int(a*n))]]
        for f in ALL[NEAR & (CARD == k)]: q = V[FACES[f]]; p.append(np.array([q[0]+a*(q[1]-q[0])+b*(q[3]-q[0]) for a, b in g]))
    p = np.concatenate(p); return p.min(0), p.max(0)
LO, HI = solid(0); W, DP, H = HI[0]-LO[0], HI[1]-LO[1], HI[2]; C = ((HI[0]+LO[0])/2, (HI[1]+LO[1])/2, H/2-.03); A = 14; CA = (C[0], C[1], C[2]-.12)
FR = un(np.array([.35, -.87, .34])); nrm = lambda f: un(np.cross(V[FACES[f][1]]-V[FACES[f][0]], V[FACES[f][2]]-V[FACES[f][0]])); ONE = max(S['pairs'], key=lambda p: min(abs(nrm(p[0])@FR), abs(nrm(p[1])@FR))); OC = tuple(V[[v for f in ONE for v in FACES[f]]].mean(0))
pet = ALL[PART == S['PET']]; LEAFP = min(range(0, len(pet), 2), key=lambda i: np.linalg.norm(V[FACES[pet[i]]].mean(0)-[.4, -1.3, 0])); PC = tuple(V[FACES[pet[LEAFP]]].mean(0)); BP = min(S['pairs'], key=lambda p: np.linalg.norm(V[FACES[p[0]]].mean(0)-[-.35, -1.35, 3.4])); GC = tuple(V[FACES[BP[0]]].mean(0))
def make(kind):
    if kind == 'flower': return Drawing([(-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1)], [[0, 1, 2, 3]], [0], [3], (), dict(face=[True], uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], normal=[(-.5, -.5, .7)], image=f'{IMG}/blossom_single.png'), {3: PINK})
    pick = {'tree': NEAR, 'one': np.isin(ALL, ONE), 'petal': np.isin(ALL, pet[LEAFP:LEAFP+2]), 'map': NEAR & (CARD != 2), 'far': ~NEAR}[kind]; ix = ALL[pick]; nr = S['N'][ix]*(kind in ('tree', 'one'))
    if kind == 'map': nr = nr+S['N'][ix]*(CARD[ix] == 3)[:, None]
    return Drawing(V, [FACES[f] for f in ix], PART[ix], TONE[ix], summer.marks() if kind in ('tree', 'map') else (), dict(face=np.isin(CARD[ix], (2, 3)), uv=S['uv'][ix], normal=nr, image=[f'{IMG}/leaf_clump_round.png', f'{IMG}/blossom_clump.png'], pick=(CARD[ix] == 3).astype(int)), {3: PINK})
S4 = (1600, 1600); S3 = (1400, 1400); Z = (760, 560); TMP = os.path.join(tempfile.gettempdir(), 'round_tree_a_spring_details'); os.makedirs(TMP, exist_ok=True)
JOBS = {'front': (0, 0, S4, 5.0, C), 'right': (90, 0, S4, 5.0, C), 'back': (180, 0, S4, 5.0, C), 'left': (270, 0, S4, 5.0, C), 'top': (0, 90, S4, 5.0, C),
        'angle_front_right': (35, 22, S3, 5.5, CA, A), 'angle_back_right': (145, 22, S3, 5.5, CA, A), 'angle_back_left': (215, 22, S3, 5.5, CA, A), 'angle_front_left': (325, 22, S3, 5.5, CA, A),
        '_map': (25, 14, S3, 5.5, CA, A, 1.1, 'map'),
        '_d1': (0, 0, Z, 1.45, (0, 0, .5), 0, 1.5, 'flower'), '_d2': (22, 20, Z, .80, OC, A, 1.6, 'one'), '_d3': (math.degrees(math.atan2(GC[0], -GC[1])), 32, Z, 1.25, GC, A, 1.5, 'tree'), '_d4': (25, 14, Z, 2.1, (1.45, .55, 3.0), A, 1.4, 'tree'),
        '_d5': (10, 62, Z, 2.6, (-.1, -.1, 3.9), A, 1.3, 'tree'), '_d6': (25, -38, Z, 3.2, (0, 0, 2.2), A, 1.2, 'tree'), '_d7': (15, 38, Z, 3.0, (0, -.35, .05), A, 1.3, 'tree'), '_d8': (30, 35, Z, .30, PC, A, 1.7, 'petal'),
        '_d9': (-15, 14, Z, 2.0, (0, 0, 1.15), A, 1.3, 'tree'), '_d10': (12, 2, Z, 1.4, (.95, -.25, 1.95), A, 1.5, 'tree'), '_d11': (25, 14, Z, 6.8, C, A, .9, 'far'), '_d12': (150, 12, Z, 1.9, (.4, .9, 2.7), A, 1.4, 'tree')}
path = lambda n: f'{TMP}/{n}.png' if n[0] == '_' else f'{OUT}/round_tree_a_spring_{n}.jpg'
def draw(n):
    j = JOBS[n]; im, pr = make(j[7] if len(j) > 7 else 'tree').view(*j[:5], persp=j[5] if len(j) > 5 else 0, line=j[6] if len(j) > 6 else 1.25)
    if j[-1] == 'one':
        d = ImageDraw.Draw(im)
        for f in ONE: d.line([pr(V[v]) for v in FACES[f]+FACES[f][:1]], fill=RED, width=3)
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
    text(50, 34, 'ROUND TREE A: SPRING', 72); text(X-50, 64, 'Modeling reference sketch', 32, SOFT, False, 'ra')
    head(50, 132, 'STRAIGHT VIEWS (SAME SCALE)', X-50); s = 580; k = s/5.0; y = 192; g = y+s/2+C[2]*k
    for i, n in enumerate(('front', 'right', 'back', 'left')): put(n, 85+i*575, y, s); text(85+i*575+s/2, y+s+56, n.upper(), 32, a='ma')
    x = 85+s/2; hbar(x-W*k/2, x+W*k/2, g+24, f'{W:.1f} m'); vbar(x-W*k/2-26, g-H*k, g, f'{H:.1f} m'); x += 575; hbar(x-DP*k/2, x+DP*k/2, g+24, f'{DP:.1f} m')
    y = 890; head(50, y, 'ANGLED VIEWS', X-50)
    for i, (n, t) in enumerate((('angle_front_right', 'FRONT + RIGHT'), ('angle_back_right', 'BACK + RIGHT'), ('angle_back_left', 'BACK + LEFT'), ('angle_front_left', 'FRONT + LEFT'))): put(n, 60+i*575, y+58, 570); text(60+i*575+285, y+640, t, 32, a='ma')
    y = 1600; head(50, y, 'TOP', 640); put('top', 45, y+90, 600); text(345, y+710, 'FRONT IS DOWN', 26, SOFT, a='ma')
    head(690, y, 'WHERE THE BLOSSOMS SIT', 1490); put('_map', 740, y+62, 690); text(1090, y+752, 'Small groups of 1 to 3, none on the underside', 28, SOFT, False, 'ma')
    head(1540, y, 'PARTS', X-50); s = 700; X0, Y0 = 1600, y+75; put('angle_front_left', X0, Y0, s); pr = summer.projector(325, 22, s, 5.5, CA, A); a_, e_ = math.radians(325), math.radians(22); eye = np.array([math.sin(a_)*math.cos(e_), -math.cos(a_)*math.cos(e_), math.sin(e_)]); mid = lambda n: (summer.SIZE[n][:3]+summer.SIZE[n][3:])/2
    vis = [V[FACES[p[0]]].mean(0) for p in S['pairs'] if S['N'][p[0]]@eye > .6*np.linalg.norm(S['N'][p[0]])]; up = min(vis, key=lambda v: (pr(v)[0]-300)**2+(pr(v)[1]-150)**2); pp = min((V[FACES[f]].mean(0) for f in pet), key=lambda v: (pr(v)[0]-560)**2+(pr(v)[1]-640)**2)
    for p, (lx, ly), t in ((up, (1660, y+110), 'Blossom bunch'), (mid('left_ball')+[-.55, -.55, .1], (1625, y+330), 'Leaf bunches'), (mid('knot_hole'), (1640, y+600), 'Knot hole'), (mid('root_1')+[0, -.1, .02], (1640, y+700), 'Same roots'), (mid('broken_branch')+[.05, -.05, .03], (2255, y+560), 'Broken branch'), (np.array([.08, -.2, .62]), (2275, y+630), 'Same trunk'), (pp, (2262, y+745), 'Fallen petal')):
        a, b = pr(p); a += X0; b += Y0; bx = F(29).getlength(t)/2+8; e = lx+(bx if a > lx else -bx); d.line([a, b, e, ly], fill=RED, width=3); d.ellipse([a-7, b-7, a+7, b+7], fill=RED); text(lx, ly, t, 29, RED, a='mm')
    y = 2430; head(50, y, 'DETAILS', X-50)
    for i, t in enumerate(('One flower: five petals with a notch', 'One blossom bunch: two crossed cards', 'A group of blossoms on the leaves', 'Blossoms on the outline', 'Most blossoms are on top', 'From below: only a few blossoms', 'Fallen petals around the roots', 'One petal: two triangles, folded', 'Trunk and broken branch stay the same', 'Twig under the crown', 'Far-away tree: simple pink points', 'The back has blossoms too')):
        x = 50+i % 4*580; yy = y+70+i//4*490; put(f'_d{i+1}', x, yy, 560); d.rectangle([x, yy, x+560, yy+412], outline=INK, width=4); text(x+280, yy+424, t, 30, a='ma')
    y = 4000; head(50, y, 'WHAT IS NEW IN SPRING', 1060); head(1120, y, 'BUILD ORDER', X-50); nb = S['bunches']; tri = sum(len(FACES[f])-2 for f in ALL[NEAR])
    rows = [('Blossoms', f"{nb} bunches in {S['groups']} groups"), ('Bunch size', '0.45, 0.37 and 0.31 m wide, the biggest in the middle'), ('One bunch', '2 crossed cards with 10 flowers and 5 buds'), ('Petals', f"{S['petals']} on the ground, up to 1.8 m from the trunk"), ('Leaves', 'same bunches as summer, lighter green'), ('Wood', 'same as summer, nothing changes'), ('Wind', 'same soft wind, the blossoms move with the leaves'), ('Far-away tree', f"{S['far']} pink points with 3 triangles each")]
    for i, (n, t) in enumerate(rows): text(60, y+66+i*46, n, 30); text(270, y+64+i*46, t, 28, b=False)
    for i, t in enumerate(('1. Copy the summer tree', '2. Lighter green in the shader', '3. Blossom image', '4. Blossom bunches in groups', '5. Pink in the shader', '6. Fallen petals', '7. Far-away tree with pink points', '8. Wind and final check')):
        x = 1120+(i % 2)*620; yy = y+72+(i//2)*78; d.rounded_rectangle([x, yy, x+610, yy+62], 10, outline=INK, width=3); text(x+24, yy+31, t, 32, a='lm')
    y = 4460; head(50, y, 'COLORS', X-50)
    for i, (h, t) in enumerate((('4F8F3C', 'Leaves, low'), ('83BF4C', 'Leaves, middle'), ('ABDD6A', 'Leaves, top'), ('D9809B', 'Blossom, shade'), ('F4A9BE', 'Blossom'), ('FFDCE5', 'Blossom, light'), ('C9566F', 'Flower middle'), ('A57A59', 'Wood, as summer'))):
        x = 50+i*290; d.rounded_rectangle([x, y+70, x+270, y+150], 10, fill=tuple(int(h[j:j+2], 16) for j in (0, 2, 4)), outline=INK, width=3); text(x+135, y+160, t, 28, a='ma')
    text(50, 4690, 'Thick lines are the outlines of parts. Thin lines are leaves and flowers: they are painted, not modeled. Hatching marks shade.', 28, b=False); text(50, 4732, 'Grey is wood, white is leaves, pink is blossom.', 28, b=False); text(50, 4782, 'Our own design, based on our approved season picture.', 27, SOFT, False)
    im.save(OUT+'/round_tree_a_spring_sheet.jpg', quality=93); print('size', round(W, 2), round(DP, 2), round(H, 2), 'triangles near', tri, 'far', sum(len(FACES[f])-2 for f in ALL[~NEAR]), 'bunches', nb, 'groups', S['groups'])
if __name__ == '__main__': main()
