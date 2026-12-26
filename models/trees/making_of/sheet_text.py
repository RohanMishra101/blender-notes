"""The words, colors and close-ups for tree_sheets.py."""
import math, re
import numpy as np
from tree_kit import *
SUFFIX = {'summer': '', 'spring': ', SPRING', 'autumn': ', AUTUMN', 'winter': ', WINTER', 'snow': ', SNOW'}
ROWS = {'summer': 'SIZES', 'spring': 'WHAT IS NEW IN SPRING', 'autumn': 'WHAT IS NEW IN AUTUMN', 'winter': 'WHAT IS NEW IN WINTER', 'snow': 'WHAT IS NEW WITH SNOW'}
family = lambda n: n.split('_')[0]
# ---------------------------------------------------------------- colors
WOODC, FRESHC = 'A57A59', 'E3BE8A'
GREENS = {'round_tree_b': ('3A7A3A', '6BAA42', '8CCB4E'), 'round_tree_c': ('3F8038', '76AE3C', 'A2CF52'), 'round_tree_d': ('2C5F33', '558F3A', '7DB548'), 'tall_tree_a': ('4B8A36', '86B83E', 'BBD956'), 'tall_tree_b': ('1F5A44', '327A55', '56A06A'), 'tall_tree_c': ('42803A', '79AE40', 'AED253'), 'tall_tree_d': ('4F8D3A', '8FBE46', 'CBE067'),
          'pine_tree_a': ('1E5638', '317A45', '5DA656'), 'pine_tree_b': ('24583F', '3B7D52', '6AA867'), 'pine_tree_c': ('22603A', '43894A', '7DB658'), 'pine_tree_d': ('2F7042', '52994B', '8CC65C')}
AUT = {'round_tree_b': ('8E2F2A', 'C8442F', 'E8743C', 'F0A040', 'A32638', 'C9512F'), 'round_tree_c': ('A8502C', 'E07B30', 'F5AE45', 'F6D058', 'D2432E', 'E0803A'), 'round_tree_d': ('7A4A26', 'B06A2C', 'D6953C', 'E3BC4E', '9C4326', 'A8662E'), 'tall_tree_a': ('A04A5A', 'D86A45', 'F2A04A', 'F8CC5C', 'B5374A', 'D9743F'), 'tall_tree_c': ('A87A22', 'DDAA2E', 'F6D24C', 'FBE88A', 'C9862A', 'DDAE3A'), 'tall_tree_d': ('B08A22', 'E6BE34', 'FADF5E', 'D3D45A', 'E6BE34', 'E8C444')}
GROUPS = {'round_tree_b': ('Orange', 'Dark red'), 'round_tree_c': ('Gold', 'Red'), 'round_tree_d': ('Gold-brown', 'Rust red'), 'tall_tree_a': ('Gold', 'Crimson'), 'tall_tree_c': ('Pale yellow', 'Ochre'), 'tall_tree_d': ('Green-yellow', '')}
SPR = {'B': ('ECE4D2', 'white blossom'), 'C': ('D94F78', 'pink blossom'), 'D': ('C9BC4E', 'tassels')}
def palette(n, se, T):
    w = T.get('bark', WOODC); lo, mid, hi = GREENS.get(n, ('2F6B35', '62A03C', '7FC447')); fam = family(n); L = []; P = {}
    if se == 'autumn':
        a = AUT[n]; P['autumn'] = (a[1], a[3], a[4], a[5]); L = [(a[0], 'Leaves, low'), (a[1], 'Leaves, middle'), (a[2], 'Leaves, top'), (a[3], GROUPS[n][0]+' group')]+([(a[4], GROUPS[n][1]+' group')] if n != 'tall_tree_d' else [])+[(a[5], 'Fallen leaf'), ('9A5B35', 'Old fallen leaf'), (w, 'Wood, as summer')]
    elif se == 'spring': b = T['bloom']; k = 'Tassel' if 'tassel' in T['look'] else 'Blossom'; dk = lambda h, f: ''.join(f'{int(int(h[i:i+2], 16)*f):02X}' for i in (0, 2, 4)); li = lambda h: ''.join(f'{int(255-(255-int(h[i:i+2], 16))*.45):02X}' for i in (0, 2, 4)); fr = lambda h: ''.join(f'{min(255, int(int(h[i:i+2], 16)*f+a)):02X}' for i, f, a in ((0, 1.0, 30), (2, 1.0, 26), (4, 1.0, 14))); L = [(fr(lo), 'Leaves, low'), (fr(mid), 'Leaves, middle'), (fr(hi), 'Leaves, top'), (dk(b, .82), k+', shade'), (b, k), (li(b), k+', light'), (w, 'Wood, as summer')]
    elif se == 'winter': L = [('FFFFFF', 'Snow, in the sun'), ('E3EDF6', 'Snow'), ('B9CEE2', 'Snow, shade'), (w, 'Bark, as summer'), ('8A6246' if w == WOODC else 'B8B0A2', 'Thin twigs'), (FRESHC, 'Broken wood')]
    else:
        if fam in ('round', 'tall', 'pine'): L = [(lo, 'Leaves, low' if fam != 'pine' else 'Needles, low'), (mid, 'Leaves, middle' if fam != 'pine' else 'Needles, middle'), (hi, 'Leaves, top' if fam != 'pine' else 'Needles, top')]
        if fam == 'palm': L = [('2F7D3C', 'Leaf, low'), ('57A844', 'Leaf'), ('93CE58', 'Leaf, in the sun'), ('C29A5B', 'Dry leaf'), ('6E4A33', 'Coconut'), ('B08A62', 'Trunk ring'), ('8A6647', 'Trunk, between')]
        else: L += [(w, 'Bark'), (FRESHC, 'Fresh or cut wood')]
        if n == 'tall_tree_d': L += [('4A443E', 'Bark marks')]
        if n in ('dead_tree_b', 'dead_tree_d', 'stump_a', 'stump_c', 'stump_d', 'log_b', 'log_c', 'log_d'): L += [('D98E4A', 'Mushroom'), ('F3E6CF', 'Mushroom, below')]
        if n in ('stump_d', 'log_c') and se == 'summer': L += [('6E9A3C', 'Moss, painted flat')]
        if se == 'snow': L += [('E3EDF6', 'Snow'), ('B9CEE2', 'Snow, shade')]
    P['swatch'] = L; return P
# ---------------------------------------------------------------- the picture in the middle
def middle(n, se, T):
    fam = family(n)
    if se == 'autumn': return ('map', 'WHERE THE COLORS CHANGE', 'Some groups change their color. The rest is the main color')
    if se == 'spring': return ('map', 'WHERE THE NEW PARTS SIT', 'Leaf shapes with only the new parts on them')
    if se in ('winter', 'snow'): return ('wood', 'WITHOUT THE SNOW' if se == 'winter' or fam not in ('pine', 'tall') else 'WOOD WITHOUT NEEDLES AND SNOW', 'All wood parts, before the snow is added')
    if fam in ('round', 'tall', 'pine'): return ('wood', 'WOOD WITHOUT THE LEAVES' if fam != 'pine' else 'WOOD WITHOUT THE NEEDLES', 'The branches end inside the leaves')
    if fam == 'palm': return ('wood', 'TRUNK WITHOUT THE LEAVES', 'The trunk is one shape with many rings')
    return ('tree', 'FROM ABOVE, AT AN ANGLE', 'The upper side needs details too', -30, 58)
# ---------------------------------------------------------------- names
def labels(n, se, T):
    fam = family(n); wood = [('Trunk', 'trunk'), ('Root', r'root \d+'), ('Knot hole', 'knot hole')]
    if n == 'round_tree_a': wood = [('Trunk', 'trunk'), ('Root', r'root \d+'), ('Knot hole', 'knot hole'), ('Broken branch', 'broken branch'), ('Branch', 'left branch|right branch')]
    if se == 'winter': return wood+[('Snow on a branch', 'snow on branches|snow on branch.*|snow on limb.*'), ('Snow at the foot', 'snow at the foot'), ('Thin twig', 'twig .*'), ('New branch', 'winter branch.*')]
    if fam in ('round', 'tall'):
        big = {'round_tree_b': [('Top ball', 'top ball'), ('Branch ball', r'ball \d'), ('Small ball', r'small ball \d')], 'round_tree_c': [('Big ball', 'big ball'), ('Side ball', 'side ball'), ('Leaf mass', r'leaf mass \d')], 'round_tree_d': [('Top ball', r'top ball \d'), ('Side ball', r'side ball \d'), ('Thick limb', r'limb \d')], 'tall_tree_a': [('Stacked ball', r'ball \d+')], 'tall_tree_b': [('Body', 'body'), ('Side flame', r'side flame \d')], 'tall_tree_c': [('Tall flame', 'flame 1'), ('Side flame', r'flame [2-5]')], 'tall_tree_d': [('Top ball', r'top ball \d'), ('Branch ball', r'ball \d'), ('Bark mark', 'bark mark')]}[n]
        br = [('Broken branch', 'broken branch')]
        if se == 'summer': return big+wood+br+([('Branch', r'branch \d')] if n != 'round_tree_d' else [])
        if se == 'spring': return ([('Blossoms', 'blossom'), ('Petals', 'petal')] if 'tassel' not in T['look'] else [('Hanging tassel', 'tassel')])+big+wood+br
        if se == 'autumn': return [(GROUPS[n][0]+' group', '.*(ball|mass|flame).*', C2), (GROUPS[n][1]+' group', '.*(ball|mass|flame).*', C1), ('Main color', '.*(ball|mass|flame).*', MAIN), ('Fallen leaf', 'fallen leaf'), ('Leaf heap', 'leaf heap')]+wood+br
        return [('Snow clump', r'snow clump \d+'), ('Snow on the top', 'snow on the top'), ('Snow at the foot', 'snow at the foot')]+big+wood[:2]
    if fam == 'pine':
        big = {'pine_tree_a': [('Tip', 'tip'), ('Hanging bough', r'bough [23]\.\d'), ('Low layer', r'bough 1\.\d')], 'pine_tree_b': [('Wind tip', 'tip'), ('Long bough', r'bough (1|5|8|11)'), ('Short bough', r'bough (4|10)')], 'pine_tree_c': [('Top cloud', r'top cloud 1'), ('Side cloud', r'cloud \d'), ('Branch', r'branch \d')], 'pine_tree_d': [('Tip', 'tip'), ('Bough', r'bough \d\.\d')]}[n]
        return ([('Snow cap', 'snow on (bough|cloud|top cloud|tip).*'), ('Snow at the foot', 'snow at the foot')] if se == 'snow' else [])+big+wood+[('Dead branch', 'dead branch.*')]
    if fam == 'palm': return [('Palm leaf', r'(small tree )?leaf \d+'), ('Young leaf', r'(small tree )?young leaf \d+'), ('Dry leaf', r'(small tree )?dry leaf \d+'), ('Coconut', 'coconut'), ('Trunk with rings', 'trunk'), ('Small trunk', 'small trunk'), ('Root', r'root \d+')]
    x = [('Trunk' if fam == 'dead' else 'Wood', 'trunk'), ('Second half', 'small half'), ('Root', r'root \d+'), ('Knot hole', 'knot hole|owl hole'), ('Limb', r'limb [1-3]'), ('Thin limb', r'limb [4-6]'), ('Cut branch' if n in ('log_a', 'stump_a') else 'Branch', 'branch 1|small branch'), ('Second branch', 'branch 2'), ('Fresh wood', 'trunk', FRESH), ('Splinters', 'splinters'), ('Shelf mushroom', r'shelf mushroom \d'), ('Mushroom', r'mushroom \d'), ('Moss', 'moss'), ('New little tree', 'sprout leaf'), ('Wood chip', 'wood chip')]
    return ([('Snow', 'snow on (limbs|twigs|limb.*|the cut|trunk)|snow in the middle'), ('Snow at the foot', 'snow at the foot')] if se == 'snow' else [])+[q for q in x if se == 'summer' or q[0] not in ('Second branch', 'Thin limb')]
# ---------------------------------------------------------------- the twelve close-ups
def details(s):
    n, se, fam = s.name, s.season, family(s.name); S = s.S; lo, hi, c, big = s.lo, s.hi, s.c, s.big; H = s.size[2]; foot = S['tubes']['trunk']['P'][0]; out = []; pairs = S['pairs']; tp = S['tubes']['trunk']['P']; axis = lambda z: np.array([np.interp(z, tp[:, 2], tp[:, k]) for k in (0, 1)]) if fam not in ('log',) else foot[:2]
    def put(cap, sel, turn, up, across, *k):
        if sel is not None and cap not in [o[0] for o in out]: out.append((cap, sel, turn, up, across, *k))
    def part(cap, rx, up=12, zoom=2.0, turn=None, add=0, least=.45, kind='tree', most=9):
        b = s.box(rx)
        if b is None: return
        m, z, f = b; o = m[:2]-axis(m[2])
        if turn is None: turn = (0 if m[1] < c[1]+.06 else 180) if fam == 'log' else math.degrees(math.atan2(o[0], -o[1])) if np.linalg.norm(o) > .05 else 0
        put(cap, m, turn+add, up, float(np.clip(max(z[0], z[1], z[2]*1.35)*zoom, least, most)), kind)
    def hole(cap, rx, zoom=3.0):
        b = s.box(rx)
        if b: m, z, f = b; k = max(f, key=lambda i: S['tone'][i] == DARK); v = s.fn[k]; v = v if (fam != 'log' and v[:2]@(m[:2]-axis(m[2])) > 0) or (fam == 'log' and v[1]*(m[1]-c[1]) > 0) else -v; put(cap, m, (math.degrees(math.atan2(v[0], -v[1])) if abs(v[2]) < .8 else -10)+14 if fam != 'log' else (-10 if v[1] < 0 else 170), 8 if abs(v[2]) < .7 or fam == 'log' else 40, float(max(z.max()*zoom, .42)))
    def bunch(cap, want=(.35, -.87, .34), tone=None, k=2):
        ok = [p for p in pairs if tone is None or S['tone'][p[0]] == tone]
        if not ok: return
        w = un(A(*want)); p = max(ok, key=lambda p: min(abs(s.fn[p[0]]@w), abs(s.fn[p[1]]@w)*1.3)); put(cap, s.fc[p[0]]*.6+s.fc[p[1]]*.4, math.degrees(math.atan2(w[0], -w[1])), 20, p[4]*1.75, f'only:{p[0]},{p[1]}')
    def group(cap, tone, up=14, z=3.0, idx=0):
        g = S['info'].get('groups', {}).get(tone, []) if isinstance(S['info'].get('groups'), dict) else []
        g = sorted(g, key=lambda i: pairs[i][3][1]+abs(pairs[i][3][0])*.4+max(0, -pairs[i][3][2]))
        if len(g) > idx: q, m = pairs[g[idx]][2:4]; put(cap, q, math.degrees(math.atan2(m[0], -m[1])), up, pairs[0][4]*z)
    foot_r = max((np.linalg.norm(np.array(S['tubes'][k]['P'][-1])-foot) for k in S['tubes'] if k.startswith('root')), default=.5); FT = (foot[0], foot[1], .18); roots = lambda cap='Uneven roots', w=2.9: put(cap, FT, -20, 24, foot_r*w)
    bark = lambda cap='Bark cracks' if n != 'tall_tree_d' else 'Dark marks on the bark', t=.55: put(cap, S['tubes']['trunk']['P'][0]*(1-t)+S['tubes']['trunk']['P'][min(3, len(S['tubes']['trunk']['P'])-1)]*t, 60, 6, float(S['tubes']['trunk']['R'][1]*5.2), 'wood')
    if pairs: q = np.array([p[2] for p in pairs]); nn = np.array([p[3] for p in pairs]); side = q[np.argmax(q@A(math.cos(math.radians(25)), math.sin(math.radians(25)), 0))]; low = q[:, 2].min(); front = q[np.argmin(q[:, 1]+abs(q[:, 0]-c[0])*.3)]; bs = pairs[0][4]
    below = lambda cap='From below: branches end in the leaves': put(cap, (c[0], c[1], low+.1), 25, -36, float(max(s.size[:2])*.80))
    above = lambda cap='From above': put(cap, (c[0], c[1], hi[2]-.35), -25, 58, float(max(s.size[:2])*.72))
    outline = lambda cap='Leafy outline': put(cap, side+A(.06, .03, 0), 25, 12, bs*3.4)
    far = lambda cap='Far-away tree': put(cap, tuple(c[:2])+(H/2,), 25, 14, max(H*1.55, max(s.size[:2])*1.12), 'far')
    def snowed():
        L = sorted([x for x in S['info'].get('strips', []) if not x[0].startswith(('root', 'trunk', 'small half'))], key=lambda x: -x[2]); k = min(2 if n != 'tall_tree_c' else 0, len(L)-1)
        if L and n != 'log_a': o = L[k][1][:2]-foot[:2]; put('Snow on a branch', L[k][1], math.degrees(math.atan2(o[0], -o[1]))+62, 20, float(np.clip(L[k][2]*1.7, .6, 1.9)))
        j = 0 if k > 0 else min(3, len(L)-1)
        if L and n != 'log_a' and j != k: o = L[j][1][:2]-foot[:2]; put('Snow lies on the upper side only', L[j][1], math.degrees(math.atan2(o[0], -o[1]))-58, 4, float(np.clip(L[j][2]*1.4, .7, 1.8)))
    if fam in ('round', 'tall') and se != 'winter' and not (n == 'tall_tree_b'):
        X = {'round_tree_b': lambda: [part('Two balls grow together', r'small ball 3', 8, 3.4), part('Branch bends up to its ball', r'branch 1', 6, 1.7, 10)], 'round_tree_c': lambda: [put('The trunk leans, then turns back', (-.2, 0, 1.0), 0, 6, 2.9), part('Side ball on its own branch', 'side ball', 8, 1.5)], 'round_tree_d': lambda: [part('Thick limb grows out of the trunk', r'limb 2', 8, 1.5, add=60, kind='wood'), put('The crown is wide and flat', (0, 0, 3.4), 0, 6, 6.6)], 'tall_tree_a': lambda: [part('Balls sit in a spiral', r'ball 5', 8, 2.3), put('Small balls on the top', (0, 0, hi[2]-.7), 20, 20, 2.0)], 'tall_tree_c': lambda: [put('Pointed tips at different heights', (0, 0, hi[2]-1.0), 15, 10, 2.9), put('The flames grow together below', (0, 0, 1.6), -15, 6, 2.4)], 'tall_tree_d': lambda: [put('Dark marks on the pale bark', (0, 0, 1.15), 15, 6, .9, 'wood'), part('Ball on a thin branch', r'ball 2', 6, 2.0), put('Two balls make the top', (0, 0, hi[2]-.75), 20, 10, 2.1)]}[n]
        if se == 'summer':
            roots(); part('Broken branch with splinters', 'broken branch', 12, 1.9, add=35); hole('Knot hole', 'knot hole'); X(); bark() if n != 'tall_tree_d' else None; bunch('One leaf bunch: two crossed cards'); part('Branches without the leaves', r'limb 3|branch 2|trunk', 8, 1.3, 0, kind='wood', most=3.2) if n not in ('round_tree_d',) else hole('Small knot on the back', 'small knot'); below(); outline(); put('Leaf shapes under the bunches', tuple(c[:2])+(H/2,), 25, 14, max(H*1.55, max(s.size[:2])*1.12), 'cores'); far('Far-away tree without cards'); above('Bunches seen from above')
        if se == 'spring':
            if 'tassel' in s.names:
                f = s.faces('tassel'); k = min(range(0, len(f), 2), key=lambda i: s.fc[f[i]][1]+abs(s.fc[f[i]][0]-c[0])); put('One tassel: two crossed cards', s.fc[f[k]], 25, 8, float(np.ptp(s.V[s.F[f[k]]][:, 2]))*1.75, f'only:{f[k]},{f[k+1]}'); put('Tassels hang under the bunches', s.fc[f[k]], 0, 0, bs*2.6); g = f[np.argmax(s.fc[f][:, 0])]; put('They hang free at the side', s.fc[g], 20, 4, bs*2.6); g = f[np.argmin(s.fc[f][:, 2])]; put('The lowest ones, from below', s.fc[g], 0, -25, bs*3); g = f[np.argmax(s.fc[f][:, 2])]; put('Fewer near the top', s.fc[g], 0, 12, bs*4)
            else:
                f = s.faces('blossom'); f1 = f[S['card'][f] == BLOOM]; w = un(A(.3, -.9, .35)); a = [i for i in f1 if i+1 not in f1 or 1]; g = max(f1, key=lambda i: abs(s.fn[i]@w)); put('One blossom bunch', s.fc[g], 18, 20, bs*1.3, f'only:{g}'); top = [i for i in f1 if s.fc[i][2] > hi[2]-H*.35]; g = min(top or f1, key=lambda i: s.fc[i][1]); put('A blossom group near the top', s.fc[g], 0, 24, bs*3); g = min(f1, key=lambda i: s.fc[i][1]+abs(s.fc[i][2]-(low+.5))); put('Low on the front', s.fc[g], 0, 8, bs*3); g = f1[np.argmax(s.fc[f1][:, 0])]; put('Blossoms change the outline', s.fc[g], 20, 10, bs*3.2); put('Petals on the ground', (foot[0], foot[1]-.3, .05), -15, 34, foot_r*4.6)
            X(); above(); outline('Leafy outline, as summer'); below('From below'); part('Broken branch, as summer', 'broken branch', 12, 2.4, add=35); far('Far-away tree: only lighter'); roots('Roots, as summer'); hole('Knot hole, as summer', 'knot hole')
        if se == 'autumn':
            f = s.faces('fallen leaf'); k = min(range(0, len(f), 2), key=lambda i: s.fc[f[i]][1]); put('One fallen leaf: two triangles, folded', s.fc[f[k]:f[k]+2].mean(0), 30, 66, .42, f'only:{f[k]},{f[k+1]}'); f = s.faces('leaf heap'); k = min(range(0, len(f), 2), key=lambda i: s.fc[f[i]][1]); put('One leaf heap: two flat cards', s.fc[f[k]], 0, 50, .85, f'only:{f[k]},{f[k+1]}'); put('Heaps between the roots', (foot[0], foot[1]-.15, .12), 0, 34, foot_r*3.2); put('The wind blows more leaves to the right', (foot[0]+.25, foot[1]-.1, .1), 18, 48, foot_r*6.2)
            group('One group: '+GROUPS[n][0].lower(), C2, 22); group('One group: '+GROUPS[n][1].lower(), C1, 10); X(); outline('Same leafy outline as summer'); above(); below('From below'); far('Far-away tree: only new colors'); group('Another group: '+GROUPS[n][0].lower(), C2, 14, 3.4, 2); part('Broken branch, as summer', 'broken branch', 12, 2.4, add=35)
        if len(out) < 12: roots(); hole('Knot hole', 'knot hole'); part('Broken branch', 'broken branch', 12, 2.4, add=35)
    elif se == 'winter':
        snowed(); put('Snow around the foot, roots look out', (foot[0], foot[1], .12), -20, 26, foot_r*3.1); T_ = S['tubes']; tw = [k for k in T_ if k.startswith('twig ')]; k = max(tw, key=lambda k: T_[k]['P'][-1][0]); p = T_[k]['P']; put('Thin twigs end in a point', p.mean(0), 20, 8, float(np.linalg.norm(p[-1]-p[0])*2.6)); k = max(tw, key=lambda k: T_[k]['P'][-1][2]); put('The top of the tree', T_[k]['P'].mean(0)-A(0, 0, .3), 15, 14, 2.1)
        part('Snow on the broken branch' if n != 'round_tree_c' else 'Broken branch', 'broken branch', 16, 2.4, add=35); hole('Knot hole', 'knot hole', 3.6); k = [k for k in T_ if k.startswith('winter')]; b = T_[k[min(1, len(k)-1)]]['P']; put('Branch grows on where leaves were', b[0]*.6+b[1]*.4, 0, 8, 1.35); put('From above', (c[0], c[1], H*.7), -25, 62, float(max(s.size[:2])*1.05)); put('From below', (c[0], c[1], H*.55), 25, -34, float(max(s.size[:2])*1.0)); far('Far-away tree: fewer twigs'); put('The back', (c[0], c[1], H*.62), 190, 10, float(max(s.size[:2])*.8)); bark()
    elif fam in ('pine', 'tall'):
        sn = se == 'snow'
        if sn:
            part('One snow cap', 'snow on (bough 1.*|cloud 1|top cloud 1)|snow clump 5', 26, 1.8, add=25, least=.8); part('Snow on the tip', 'snow on (tip|top cloud 2|the top)', 18, 3.2, 10, least=1.0); put('Snow around the foot, roots look out', (foot[0], foot[1], .12), -20, 26, foot_r*3.1); put('Green looks out below the snow', front, 5, 4, bs*3.2)
        X = {'pine_tree_a': lambda: [part('One bough: a flat, hanging lump', r'bough 1\.1', 14, 1.6, add=60), put('Layers get shorter toward the top', (0, 0, 3.4), 15, 8, 3.2), put('Gap between two layers', (0, -.9, 1.75), 0, 2, 1.7)], 'pine_tree_b': lambda: [put('Long boughs on the side away from the wind', (1.2, 0, 2.6), 10, 8, 3.0), put('Short boughs on the wind side', (-.35, 0, 2.6), 0, 8, 2.0), part('The tip bends with the wind', 'tip', 10, 2.2, 0)], 'pine_tree_c': lambda: [part('One cloud: flat below, round on top', 'cloud 1', 4, 1.5, add=20), part('Branch carries its cloud', 'branch 2', -8, 1.8, add=20), put('The trunk bends in an S', (0, 0, 1.7), 0, 4, 3.6, 'wood')], 'pine_tree_d': lambda: [part('One small bough', r'bough 1\.1', 14, 1.8, add=60), put('Three layers', (0, 0, 1.0), 15, 8, 1.9), part('Soft tip', 'tip', 10, 1.9, 0)], 'tall_tree_b': lambda: [put('The tip leans a little', (.2, 0, 5.3), 0, 6, 2.0), part('Side flame grows out of the body', 'side flame 1', 6, 1.4, add=-40), put('The leaves start low', (0, 0, .85), -15, 4, 1.9)]}[n]
        X(); nd = 'leaf' if fam == 'tall' else 'needle'
        if not sn: roots(); part('Broken branch' if fam == 'tall' else 'Dead branch', 'broken branch|dead branch', 12, 1.9, add=35, kind='tree' if n != 'pine_tree_a' else 'wood'); part('Old twig', 'old twig', 10, 2.0, add=60, kind='wood'); hole('Knot hole', 'knot hole'); bunch(f'One {nd} bunch: two crossed cards')
        outline('Outline with needles' if fam == 'pine' else 'Leafy outline'); above(); below('From below'); put('Shapes under the bunches', tuple(c[:2])+(H/2,), 25, 14, H*1.6, 'cores'); far('Far-away tree without cards' if not sn else 'Far-away tree, with snow')
        if sn: part('Snow on the dead branch', 'dead branch|broken branch', 14, 2.2, add=35); hole('Knot hole', 'knot hole')
        bark(); put('The back', (c[0], c[1], H*.6), 190, 8, float(max(s.size[:2])*.9)); part('Dead branch 2', 'dead branch 2', 12, 2, add=35)
    elif fam == 'palm':
        e = S['tubes']['trunk']['P'][-1]; f = s.faces('leaf 8'); put('One palm leaf: a bent strip with a fold', (s.V[[v for i in f for v in s.F[i]]].min(0)+s.V[[v for i in f for v in s.F[i]]].max(0))/2, 25, 52, 2.7, 'only:'+','.join(map(str, f)))
        put('The middle of the crown', e, 20, 24, 1.5); part('Coconuts under the leaves', 'coconut', -8, 3.2, 300) if n != 'palm_tree_c' else put('Coconuts under the leaves', e-A(0, 0, .2), 20, -10, 1.7); part('Dry leaf hangs down', r'dry leaf 1', 4, 1.6, least=1.5, most=2.6, add=70); part('Young leaves stand up', r'young leaf 1', 10, 1.9, most=2.2); P = S['tubes']['trunk']['P']; R = S['tubes']['trunk']['R']; put('Trunk rings: wide on top, narrow below', P[len(P)//2], 20, 6, float(R[len(P)//2]*6.5)); roots('Foot with small roots', 4.2); put('Two leaves of a different length', e+A(.9, -.4, .1), 20, 16, 2.2); put('From below', e-A(0, 0, .2), 25, -40, 3.6); put('From above', e, -25, 62, 3.9); put('Leaf edges against the sky', A(hi[0]-.6, c[1], e[2]-.2), 10, 4, 1.9); far()
        if n == 'palm_tree_d': put('Thick, short trunk', (0, 0, .5), 40, 10, 1.7, 'wood')
        if 'small trunk' in S['tubes']: out.insert(2, ('Two trunks from one foot', (0, 0, .5), 0, 10, 2.0)); g = S['tubes']['small trunk']['P'][-1]; out.insert(3, ('The small crown', g, 20, 14, 3.0))
    else:
        sn = se == 'snow'; big_ = float(max(s.size))
        if sn: snowed(); part('Snow on the cut', 'snow (on the cut|in the middle)', 34, 1.7, 0); part('Snow along the top', 'snow on trunk', 30, .75, 0, add=-20, most=2.0); part('Snow on the second half', 'snow on small half', 30, 1.3, 20); rt = min([x for x in S['info'].get('strips', []) if x[0].startswith('root')], key=lambda x: x[1][1], default=None); put('Snow on a root', rt[1], 25, 26, .95) if rt else None; put('Snow around the foot', (foot[0], foot[1], .1), -25, 24, foot_r*3.0) if 'snow at the foot' in s.names else None
        if fam == 'dead': t = S['tubes']['trunk']['P'][-1]; X = {'a': lambda: put('The trunk splits in two', t, 0, 6, 1.7), 'b': lambda: [put('The top broke off: tall splinters', t+A(0, 0, .2), 15, 18, 1.35), hole('Owl hole', 'owl hole')], 'c': lambda: [put('The trunk turns like a screw', (-.2, 0, .95), 0, 6, 2.3), put('Limb grows far out to the right', (1.2, 0, 2.5), 0, 8, 2.2)], 'd': lambda: [put('The opening into the hollow trunk', (0, 0, .75), 14, 8, 1.7), put('Broken rim, dark inside', (0, 0, 2.2), -15, 38, 1.6)]}[n[-1]]; X()
        elif fam == 'stump': X = {'a': lambda: put('Clean cut with year rings', (0, 0, .56), 10, 52, 1.0) if not sn else None, 'b': lambda: [put('Tall splinters around the edge', (0, 0, .72), 10, 14, 1.15), put('The middle broke lower', (0, 0, .55), 10, 58, 1.05), part('Wood chip on the ground', 'wood chip', 34, 1.0, 10, least=.6)], 'c': lambda: [put('Cut with year rings', (0, 0, .52), 10, 52, 1.2) if not sn else None, put('Long roots reach over the ground', (.0, -.6, .1), 25, 28, 1.9)], 'd': lambda: [part('A new tree grows on the old one', 'sprout', 14, 2.2, 15), put('Moss on the cut', (0, 0, .62), 0, 50, 1.05), put('Moss on the side, painted flat', (-.2, -.25, .42), -38, 8, .85)] if not sn else None}[n[-1]]; X()
        else:
            r_, l_ = hi[0], lo[0]
            X = {'a': lambda: [put('Cut end with year rings', (1.15, 0, .26), 62, 10, .85), put('The other end', (-1.15, 0, .28), -62, 10, .9)], 'b': lambda: [put('Open end, dark inside', (1.2, 0, .4), 58, 10, 1.25), put('A hole in the top', (.15, 0, .7), -10, 50, 1.3) if not sn else None, put('Look through from the other end', (-1.2, 0, .4), -62, 8, 1.3)], 'c': lambda: [put('Cut end with year rings', (1.3, 0, .26), 62, 10, .85), put('Broken end', (-1.35, 0, .32), -55, 14, 1.2), put('Moss lies on top, painted flat', (-.5, 0, .55), -10, 42, 1.5) if not sn else None], 'd': lambda: [put('The break: splinters on both sides', (.13, 0, .28), 5, 26, 1.35), put('Splinters up close', (-.15, 0, .28), 48, 12, .8), put('Cut end with year rings', (1.5, -.28, .24), 70, 10, .8)]}[n[-1]]; X()
        roots() if fam != 'log' and not sn else None; hole('Knot hole', 'knot hole'); hole('Small knot', 'small knot'); part('Mushrooms', r'shelf mushroom 1', 14, 3.6, least=.5, add=20); part('Little mushrooms on the ground', r'mushroom 1', 16, 3.4, -20, least=.4)
        part('Cut branch' if n in ('log_a', 'stump_a') else 'Broken branch', r'small branch|branch 1' if fam != 'dead' else {'a': 'limb 8', 'b': 'limb 1', 'c': 'limb 7', 'd': 'limb 3'}[n[-1]], 14, 2.2, add=30, least=.6, most=1.6); part('Second branch', 'branch 2' if fam != 'dead' else 'limb 2', 12, 1.8, least=.7, most=2.0, add=30); part('Thin limb ends in a point', 'limb 3' if n[-1] in 'ab' else 'limb 4', 8, 1.5, most=1.8) if fam == 'dead' and n[-1] != 'd' else None
        put('Bark cracks', S['tubes']['trunk']['P'].mean(0) if fam != 'dead' else (0, 0, .7), (215 if n == 'dead_tree_d' else 70) if fam != 'log' else 172 if n == 'log_b' else -8, 12, .8 if fam != 'dead' else 1.0); part('One root', r'root 2', 20, 2.2); part('Wood chip on the ground', 'wood chip', 34, 1.0, 10, least=.6)
        put('From above', (c[0], c[1], H*.8), -25, 64, float(max(s.size[:2])*1.12)); put('The back', (c[0], c[1], H*.5), 200, 12, max(float(s.size[0])*1.1, H*1.5)); far('Far-away version'); put('Seen from low down', (c[0], c[1], H*.5), -40, 2, max(float(s.size[0])*1.0, H*1.4)); put('The right end' if fam == 'log' else 'The right side', (c[0]+s.size[0]*.25, c[1], H*.4), 50, 16, max(float(s.size[0])*.6, H*.8)); put('The left end' if fam == 'log' else 'The left side', (c[0]-s.size[0]*.25, c[1], H*.4), -65, 16, max(float(s.size[0])*.6, H*.8)); put('Foot, from the back', (foot[0], foot[1], .15), 165, 22, max(foot_r*2.6, .9)) if fam != 'log' else put('Straight along the wood', (c[0], c[1], .3), 78, 14, 1.4)
    return out[:12]
# ---------------------------------------------------------------- sizes and build order
def rows(s):
    S, I, n, se, fam = s.S, s.S['info'], s.name, s.season, family(s.name); T_ = S['tubes']; R = []; box = {}
    for k, nm in enumerate(s.names):
        f = s.ix[(s.P == k) & (s.C != CARD) & (s.C != PAINT)]
        if len(f): p = s.V[[v for i in f for v in s.F[i]]]; box[nm] = p.max(0)-p.min(0)
    m = lambda rx: [box[k] for k in box if re.fullmatch(rx, k)]; wide = lambda L: (min(max(b[:2]) for b in L), max(max(b[:2]) for b in L)); tr = T_['trunk']; near, far_ = tris(S), tris(s.R); T3 = ('Triangles', f'about {near:,} near, {far_:,} far away'); rng = lambda a, b, u='m': f'{a:.1f} {u}' if abs(a-b) < .05 else f'{a:.1f} to {b:.1f} {u}'
    if se == 'summer':
        L = np.linalg.norm(np.diff(tr['P'], axis=0), axis=1).sum(); R.append(('Trunk', f"{tr['G'].shape[1]} sides, {2*tr['R'][min(2, len(tr['R'])-1)]:.1f} m thick, {L:.1f} m long"))
        if m(r'root \d+'): a = [np.linalg.norm((T_[k]['P'][-1]-T_[k]['P'][0])[:2]) for k in T_ if k.startswith('root')]; R.append(('Roots', f'{len(a)}, {rng(min(a), max(a))} long'))
        a = [np.linalg.norm(np.diff(T_[k]['P'], axis=0), axis=1).sum() for k in T_ if re.match('limb|branch', k)]
        if a: R.append(('Branches' if fam != 'dead' else 'Limbs', f'{len(a)}, {rng(min(a), max(a))} long'))
        for t, rx in (('Big balls', r'(top |side |big )?ball( \d+)?'), ('Small balls', r'small.*ball.*|leaf mass \d'), ('Flames', r'(side )?flame \d|body'), ('Boughs', r'bough .*'), ('Clouds', r'(top )?cloud \d'), ('Palm leaves', r'(small tree )?leaf \d+'), ('Dry leaves', r'.*dry leaf \d+'), ('Coconuts', 'coconut'), ('Mushrooms', r'(shelf )?mushroom \d')):
            b = m(rx)
            if b and t == 'Coconuts': R.append((t, f"{len(s.faces('coconut'))//80}, about 0.25 m wide"))
            elif b: a = wide(b); R.append((t, f'{len(b)}, {rng(*a)} wide' if t != 'Mushrooms' else f'{len(b)}, {a[0]*100:.0f} to {a[1]*100:.0f} cm wide'))
        if S['pairs']: R.append(('Bunches', f"{len(S['pairs'])} bunches of 2 cards, a card is about {S['pairs'][0][4]:.1f} m wide"))
        if 'moss' in s.names: R.append(('Moss', 'painted flat on the wood, no extra shape'))
        if 'bark mark' in s.names: R.append(('Bark marks', 'dark, painted flat on the bark'))
        R.append(('Soft wind', 'same soft wind as round tree A') if fam in ('round', 'tall', 'pine', 'palm') else ('Wind', 'none, it stands still')); R.append(T3)
    elif se == 'spring':
        R = [('Leaves', 'same bunches as summer, lighter green')]+([('Blossoms', f"{I['blossoms']} bunches in {I['groups']} groups"), ('One bunch', '3 cards: leaves, and 2 cards with blossoms'), ('Petals', f"{I.get('petal', 0)} on the ground, they lie still")] if 'blossoms' in I else [('Tassels', f"{I['catkins']}, about {(.50 if n == 'round_tree_d' else .38):.1f} m long"), ('One tassel', '2 crossed cards with 3 strings of small flowers')])+[('Wood', 'same as summer, nothing changes'), ('Wind', 'same soft wind, the new parts move with the leaves'), T3]
    elif se == 'autumn':
        N = len(S['pairs']); g = I.get('groups', {}); R = [('Leaves', 'same bunches as summer, only the colors change'), ('Main color', f"{N-I['first']-I['second']} bunches, darker below, lighter on top"), (GROUPS[n][0], f"{I['first']} bunches in {len(g.get(C2, []))} groups, mostly high up")]+([(GROUPS[n][1], f"{I['second']} bunches in {len(g.get(C1, []))} groups, mostly low")] if I['second'] else [])+[('Fallen leaves', f"{I['fallen leaf']}, more of them on the right (wind)"), ('Leaf heaps', f"{I['heaps']}, between the roots, about 0.5 m wide"), ('Wood, wind', 'same as summer. Leaves on the ground stay still'), T3]
    else:
        a = m('winter branch.*'); w = sum(1 for k in T_ if k.startswith('twig ')); cp = [k for k in s.names if re.match('snow on (bough|cloud|top cloud|tip)', k)]
        if se == 'winter': R = [('Leaves', 'none'), ('New branches', f"{len(S['stems'])}, they go on where the leaves were"), ('Thin twigs', f'{w}, they end in a point')]
        elif S['pairs']: R = [('Green parts', 'same as without snow')]
        else: R = [('Wood', 'the same shape, nothing changes')]
        if cp: R.append(('Snow caps', f'{len(cp)}, about 0.1 m thick, on the flat upper side'))
        if 'clumps' in I: R.append(('Snow clumps', f"{I['clumps']}, stuck on the steep sides"))
        if se == 'winter': R.append(('Snow on branches', '')); R[-1] = ('Branch snow', 'on the upper side, up to 0.1 m thick')
        if 'mound' in I: R.append(('Foot', f"flat heap of snow, {I['mound']:.1f} m wide"))
        if n in ('stump_d', 'log_c'): R.append(('Moss', 'hidden under the snow' if n == 'log_c' else 'gone, and so is the new little tree'))
        R += [('Wind', 'softer than in summer, the snow moves with the wood' if fam in ('round', 'tall', 'pine') else 'none, it stands still'), T3]
    return R
def order(n, se, T, s):
    fam = family(n)
    if se == 'spring': t = 'tassel' in T['look']; return ['Copy the summer tree', 'Lighter green in the shader', 'Tassel image' if t else 'Blossom bunches in groups', 'Hang up the tassels' if t else 'Color in the blossom shader', 'Color in the shader' if t else 'Fallen petals', 'UVs for the new parts', 'Far-away tree', 'Wind and final check']
    if se == 'autumn': return ['Copy the summer tree', 'Fallen leaves', 'Leaf heaps', 'UVs for the new parts', 'Main color in the leaf shader', 'Color groups', 'Far-away tree', 'Wind and final check']
    if se == 'winter': return ['Copy the summer wood', 'New branches where leaves were', 'Thin twigs', 'Snow on the branches', 'Snow on the broken branch', 'Snow around the foot', 'Remove hidden faces', 'UVs, bark and snow colors', 'Far-away tree', 'Wind and final check']
    if se == 'snow': return ['Copy the finished model', 'Snow on the flat upper sides', 'Snow on branches and roots' if fam != 'log' else 'Snow on the branches', 'Snow around the foot' if fam != 'log' else 'Even out the edges', 'Remove hidden faces', 'UVs for the snow', 'Snow color', 'Far-away version, final check']
    if fam in ('round', 'tall', 'pine'): return ['Trunk with a wide foot', 'Roots', 'Branches', 'Broken branch, knot hole', {'round': 'Leaf balls', 'tall': 'Leaf shapes', 'pine': 'Boughs' if n != 'pine_tree_c' else 'Needle clouds'}[fam], 'Remove hidden faces', 'UVs', 'Bunches and leaf shader', 'Bark as round tree A' if n != 'tall_tree_d' else 'Pale bark with marks', 'Far-away tree, wind, check']
    if fam == 'palm': return ['Trunk with rings', 'Small roots', 'Palm leaves: bent strips', 'Young and dry leaves', 'Coconuts' if n != 'palm_tree_d' else 'Check the short crown', 'UVs', 'Palm leaf image and shader', 'Trunk colors', 'Far-away tree', 'Wind and final check']
    if fam == 'dead': return ['Trunk with a wide foot', 'Roots', 'Limbs', 'Broken ends, knot holes' if n != 'dead_tree_d' else 'Hollow inside, opening', 'Mushrooms' if n[-1] in 'bd' else 'Thin limb ends', 'Remove hidden faces', 'UVs', 'Grey bark', 'Far-away version', 'Final check']
    if fam == 'stump': return ['Body', 'Roots', 'Cut with year rings' if n != 'stump_b' else 'Splinters', 'Knot hole and small parts', 'Remove hidden faces', 'UVs', 'Bark as round tree A', 'Far-away version, check']
    return ['Body', 'Both ends', 'Branches', 'Knot hole and small parts', 'Remove hidden faces', 'UVs', 'Bark as round tree A', 'Far-away version, check']
def notes(s):
    fam, se = family(s.name), s.season; a = 'Thick lines are the outlines of parts. Thin grey lines are '+('leaves and bark cracks' if s.leafy and fam != 'pine' else 'needles and bark cracks' if s.leafy else 'flat faces, bark cracks and year rings')+': '+('they are painted, not modeled.' if s.leafy else 'cracks and rings are painted, not modeled.')+' Hatching marks shade.'
    b = {'summer': 'Grey is bark'+(', white is leaves.' if s.leafy and fam not in ('pine', 'palm') else ', white is needles.' if fam == 'pine' else ', white is living leaves, brown is a dry leaf.' if fam == 'palm' else ', light yellow is fresh wood.'), 'spring': 'Grey is wood, white is leaves, the color marks what is new.', 'autumn': 'Grey is wood. The colors here are paler than on the model.', 'winter': 'Grey is wood, light blue is snow.', 'snow': 'Grey is wood, light blue is snow.'}[se]
    return a, b
