"""Makes the web pages of all trees: the words, the steps and the drawings. export_app.py makes the 3D files.
python app_pages.py list                    one line per tree for export_app.py
python app_pages.py write OUT [SLUG ...]    writes model.md, stages.json and references/ into OUT/SLUG (after the export)"""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); TREES = os.path.dirname(HERE)
PIN = {'forest': ('Low-poly forest collection', 748371663080121317), 'oak': ('Stylized trees in many shapes', 1115274295222050780), 'pine': ('Small pine group', 751890100276001330)}
G = {'round': 'Round trees', 'tall': 'Tall trees', 'pine': 'Pine trees', 'palm': 'Palm trees', 'dead': 'Dead trees', 'stump': 'Stumps', 'log': 'Fallen logs'}
# title, about, trunk, branches, small details, leaves (or None), the last season line
P = {
 'round_tree_a': ('Classic tree', 'The most common tree of the forest: a short trunk, two strong branches and one big round crown.', 'A short trunk with a wide foot. Five uneven roots hold it in the ground.', 'Two thick branches carry the crown, and a thin twig reaches out to the right.', 'A broken branch shows its light wood. Below it sits a dark knot hole.', 'Five big balls make the crown. Seven smaller ones fill the gaps, so no ball looks perfectly round.', 'Pink blossoms in spring, orange and gold leaves in autumn, bare branches with snow in winter.'),
 'round_tree_b': ('Ball branch tree', 'An open tree with a separate ball of leaves on every branch, so the sky shows through.', 'A tall, slightly bent trunk on four roots.', 'Six branches grow to all sides at different heights. Each one ends inside its own ball.', 'A broken branch and a knot hole make the lower trunk less plain.', 'Seven big balls, and a small one pressed into each of them. The small ones break the round outline.', 'White blossoms in spring, deep red and orange in autumn, snow on every branch in winter.'),
 'round_tree_c': ('Leaning tree', 'A bent trunk that leans far to one side, made to stand at the shore of a lake.', 'The trunk leans and bends twice. Four roots hold it against the lean.', 'Two branches split near the top and carry one ball each.', 'A broken branch and a knot hole sit on the bend.', 'A big ball, a side ball and three small masses that join them.', 'Deep pink blossoms in spring, gold and orange in autumn, a bare bent shape in winter.'),
 'round_tree_d': ('Old oak', 'The big lone tree of the meadow: a very thick trunk under a wide, flat crown.', 'A thick, short trunk. Six strong roots spread out from it.', 'Six heavy limbs rise from the trunk like the fingers of a hand.', 'A large knot hole, a small knot and one broken branch.', 'Five balls around the side and three on top make a crown that is wider than it is tall.', 'Yellow tassels in spring, brown and rust red in autumn, the heavy limbs under snow in winter.'),
 'tall_tree_a': ('Stacked ball tree', 'A slim tree with many small balls of leaves, stacked from wide to narrow.', 'One straight trunk on four roots runs up through the whole tree.', None, 'A broken branch and a knot hole, just below the leaves.', 'Thirteen balls, bigger below and smaller on top. Each one sits a little off the middle.', 'Lilac blossoms in spring, a mix of crimson, orange and gold in autumn, a thin bare tree in winter.'),
 'tall_tree_b': ('Cypress', 'A dark, narrow evergreen that stands like a flame.', 'A short trunk on four roots. Most of it is hidden in the leaves.', None, 'One small broken branch below the leaves.', 'One long body and three side flames that lean against it.', 'The cypress stays green all year. In winter, snow lies on its small ledges.'),
 'tall_tree_c': ('Poplar', 'A tall tree of five pointed flames that grow close together.', 'A short, strong trunk on five roots.', None, 'A broken branch and a knot hole near the ground.', 'Five flames of different heights make one tall, pointed crown.', 'Red tassels in spring, bright yellow in autumn, long upright branches in winter.'),
 'tall_tree_d': ('Birch', 'A light, airy tree with a white trunk and dark marks in the bark.', 'A thin white trunk, slightly bent, on four small roots.', 'Five thin branches, short enough to stay inside the leaves.', 'A knot hole. The dark marks around the trunk are painted, not modeled.', 'Five balls and two on top, with a lot of the white trunk left free.', 'Yellow tassels in spring, golden leaves in autumn, a white tree in the snow in winter.'),
 'pine_tree_a': ('Layered pine', 'A tall pine with soft layers of needles, like a Christmas tree.', 'A straight trunk on five roots. The needles hide almost all of it.', None, 'A dead branch and a knot hole near the ground.', 'Thirty-one flat boughs in five layers, and a tip on top. Every bough hangs down a little.', 'The pine stays green. In winter, snow lies thick on every layer.'),
 'pine_tree_b': ('Windswept pine', 'A leaning pine that grew up in strong wind. All its boughs point to one side.', 'The trunk leans with the wind. Five roots hold it.', None, 'Dead branches stick out on the windy side, above a knot hole.', 'Sixteen boughs, all pushed to one side, and a bent tip.', 'The pine stays green. In winter, snow lies on the boughs and around the foot.'),
 'pine_tree_c': ('Cloud pine', 'A pine with flat clouds of needles on long branches, like a bonsai tree.', 'A slightly bent trunk on five roots. Much of it stays visible.', 'Six long branches, one for each cloud.', 'A dead branch, a knot hole and a small knot.', 'Six flat clouds on the branches and two on top.', 'The pine stays green. In winter, every cloud carries its own cap of snow.'),
 'pine_tree_d': ('Young pine', 'A small, round pine with fresh green needles, for the edge of the forest.', 'A short trunk on four small roots.', None, 'One old twig below the lowest needles.', 'Sixteen short boughs and a tip. It is wider and softer than the grown pines.', 'The pine stays green. In winter, snow almost covers the small tree.'),
 'palm_tree_a': ('Curved palm', 'A palm for the beach. Its trunk swings out over the sand.', 'One long curve on five roots. The trunk is built from rings, each a little wider at its top.', None, 'Coconuts hang under the crown, next to two dry leaves.', 'Nine big leaves and three young ones that still point up.', None),
 'palm_tree_b': ('Straight palm', 'A tall, straight palm that can be seen from far away.', 'A straight trunk of many rings on six roots.', None, 'Coconuts and three dry leaves hang under the crown.', 'Ten big leaves and three young ones on top.', None),
 'palm_tree_c': ('Twin palms', 'Two palms from one root, a tall one and a short one. They lean away from each other.', 'Two trunks share five roots and form a V.', None, 'Coconuts under both crowns, and three dry leaves.', 'Each crown has its own big leaves and three young ones.', None),
 'palm_tree_d': ('Short palm', 'A low, wide palm with a thick trunk. Its leaves almost reach the ground.', 'A short, thick trunk with rough rings on six roots.', None, 'Three dry leaves hang down at the trunk.', 'Eleven long leaves and three young ones make a wide fountain.', None),
 'dead_tree_a': ('Forked dead tree', 'A bare grey tree that splits in two like a fork.', 'A grey trunk on five roots.', 'Eight limbs. The two big ones make the fork, the thin ones end in points.', 'A knot hole and a small knot.', None, 'In winter, snow lies on the upper side of the limbs and on the roots.'),
 'dead_tree_b': ('Snapped dead tree', 'A thick trunk that broke off in a storm. Only sharp splinters are left on top.', 'A thick grey trunk with light, splintered wood at the top, on six roots.', 'Three short limbs are left.', 'An owl hole, a knot hole and five shelf mushrooms that climb up the side.', None, 'In winter, snow covers the roots and the limbs. The splinters stay free.'),
 'dead_tree_c': ('Twisted dead tree', 'A bare tree that turns like a screw and reaches far to one side.', 'The trunk twists as it rises. Six roots hold it.', 'Seven limbs. One of them grows far out to the right.', 'A dark knot hole in the middle of the twist.', None, 'In winter, a line of snow follows the long limb.'),
 'dead_tree_d': ('Hollow dead tree', 'An old hollow trunk with an opening at the foot, big enough to hide in.', 'The trunk is an empty shell with real thickness, open below and at the top, on six roots.', 'Three limbs grow from the upper half.', 'A knot hole and three shelf mushrooms.', None, 'In winter, snow lies on the roots and the limbs, and the hollow stays dark.'),
 'stump_a': ('Cut stump', 'A cleanly cut stump with year rings, the right height to sit on.', 'A thick stump with a flat cut and light wood on top.', None, 'A knot hole, a short branch and two small mushrooms.', None, 'In winter, a thick cap of snow lies on the cut.'),
 'stump_b': ('Broken stump', 'What is left when a tree breaks in the wind: a ring of sharp splinters.', 'A short trunk. Tall and short splinters of light wood stand up from it.', None, 'A knot hole, and wood chips on the ground.', None, 'In winter, snow fills the middle and the splinters stick out.'),
 'stump_c': ('Big root stump', 'A low stump with long roots that crawl over the ground.', 'A very low stump with a flat cut and year rings.', None, 'A knot hole and small mushrooms between the roots.', None, 'In winter, snow covers every root.'),
 'stump_d': ('Mossy stump', 'An old stump with moss and a new little tree growing out of it.', 'A flat cut with year rings. The moss is painted on.', None, 'Two mushrooms at the side.', 'A green sprout with small leaves: the start of a new tree.', 'In winter, the sprout is gone and a cap of snow lies on the cut.'),
 'log_a': ('Plain log', 'A simple fallen log with a cut at both ends.', 'One thick log. It is a little thinner at one end.', 'Two short, cut branches.', 'A knot hole and a small knot.', None, 'In winter, a long cap of snow lies on top.'),
 'log_b': ('Hollow log', 'An empty log with a hole in its top. Small animals could live in it.', 'The log is a hollow shell with real thickness, open at one end and on top.', 'One broken branch.', 'A knot hole and two shelf mushrooms.', None, 'In winter, snow covers the top and the opening at the end stays free.'),
 'log_c': ('Mossy log', 'An old log with one broken end, moss on its back and mushrooms at its side.', 'One long log, splintered at one end and cut at the other. The moss is painted on.', 'Two branches, one of them broken.', 'Three shelf mushrooms on the log, two mushrooms on the ground and a knot hole.', None, 'In winter, snow covers the moss.'),
 'log_d': ('Broken log', 'A log that cracked in the middle when it fell.', 'Two halves, still held together by light splinters.', 'One broken branch.', 'A knot hole, two shelf mushrooms and wood chips on the ground.', None, 'In winter, snow lies on both halves, but not on the crack.')}
slug = lambda t: P[t][0].lower().replace(' ', '-'); fam = lambda t: t.split('_')[0]
SETS = dict(trunk=['trunk', 'small_trunk', 'small_half', 'splinters'], roots=['root_\\d+'], branches=['branch_\\d+', 'limb_\\d+', 'left_branch', 'right_branch', 'twig'], details=['broken_branch', 'dead_branch.*', 'old_twig', 'small_branch', 'knot_hole', 'small_knot', 'owl_hole', '.*mushroom.*', 'wood_chip', 'coconut', '.*dry_leaf.*'], leaves=['.*ball.*', 'leaf_mass_\\d+', 'bough.*', 'tip', '.*cloud.*', '.*flame.*', 'body', '(small_tree_)?(young_)?leaf_\\d+', 'sprout.*'])
def page(t, out):
    title, about, trunk, branches, details, leaves, last = P[t]; f = fam(t); s = slug(t); d = f'{out}/{s}'; info = json.load(open(d+'/_info.json')); parts = info['parts']; have = {k: [p for p in parts if any(re.fullmatch(r, p) for r in v)] for k, v in SETS.items()}; left = set(parts)-{p for v in have.values() for p in v}; assert not left, (t, left)
    assert bool(branches) == bool(have['branches']) and bool(details) == bool(have['details']) and bool(leaves) == bool(have['leaves']), (t, {k: len(v) for k, v in have.items()})
    low = f in ('stump', 'log'); up = 24 if low else 12; T = 28; St = [k for k in info['seasons'] if k != 'summer']; steps = []; beats = []; part = '![The parts](stages/parts.webp)'
    def step(name, text, pic, **b): steps.append((name, text, pic)); beats.append(b)
    say = lambda x: x if len(x) else ''
    step('Drawing', f'Every side of the {"tree" if not low else f}, drawn first. The drawings were made with AI.', ' '.join(f'![{n}](references/{n.lower()}.webp "drawing")' for n in ('Front', 'Right', 'Back', 'Left', 'Top')), turn=T, up=up, states=[dict(layer='drawing')])
    step({'stump': 'Stump', 'log': 'Log'}.get(f, 'Trunk and roots'), trunk, part, turn=T+6, up=up+6, states=[dict(focus='trunk' if f == 'stump' else 'trunk roots')])
    if f == 'stump': step('Roots', f'{ {5: "Five", 7: "Seven"}[len(have["roots"])]} roots of different lengths lie flat on the ground.', part, turn=T-10, up=30, states=[dict(focus='roots', out=dict(roots=.3))])
    if branches: step('Limbs' if f == 'dead' else 'Branches', branches, part, turn=T-10, up=up, states=[dict(focus='branches', mark=True)])
    if details: step({'palm': 'Coconuts and dry leaves' if 'coconut' in parts else 'Dry leaves'}.get(f, 'Small details'), details, part, turn=T-20 if f != 'palm' else T, up=up, states=[dict(focus='details', mark=f != 'palm')])
    if leaves: step({'pine': 'Needle layers', 'palm': 'Leaves', 'stump': 'Sprout'}.get(f, 'Leaf shapes'), leaves, part, turn=T, up=up+4, states=[dict(focus='leaves', **(dict(out=dict(leaves=.22)) if f not in ('stump', 'palm') else {}))])
    step(f'All {len(parts)} parts', 'Each one is its own shape. '+('In the finished model, the wood is one object and the '+('needles' if f == 'pine' else 'leaves')+' are another.' if leaves and f != 'stump' else 'In the finished model, they are one object.'), part, turn=T+12, up=up+8, states=[dict(out={'trunk': 0, 'small_trunk': .3, 'small_half': .4, 'splinters': .4, 'roots': .45, 'details': .75, 'branches': .6, 'leaves': .55})])
    step('UVs', {'palm': 'The trunk is laid flat in pieces. '}.get(f, 'The wood is laid flat in strips that follow every bend. ')+'The squares have the same size everywhere, so the bark is never stretched.', '![The UV layout](uv.svg)', layer='uv', every=1.5, states=[dict(turn=T), dict(unfold=1, turn=0, up=0)])
    step('Wood' if low else 'Bark', {'palm': 'One picture colors the trunk. Each ring is light at its top edge and dark where the next one begins.', 'dead': 'One picture in calm grey. Thin cracks follow the wood, and broken ends are light.'}.get(f, 'White bark with thin dark marks, all in one picture. The lines are equally thin on every part.' if t == 'tall_tree_d' else 'One picture with thin, uneven cracks that follow the wood. '+('The cut ends show light wood with year rings.' if low and t not in ('stump_b', 'log_b', 'log_d') else 'Broken wood is light.')), f'![The wood picture](textures/{s}-wood.webp)', up=up+4, every=1.5, states=[dict(layer='uv', turn=T+12), dict(layer='final', turn=T-4, **(dict(bare=True) if leaves and f != 'stump' else {}))])
    if leaves and f != 'stump':
        a = {'pine': 'Small cards with a picture of needles cover the layers.', 'palm': 'Each leaf is a bent strip with a picture that cuts out the fringes.'}.get(f, 'Small cards with a picture of a leaf bunch cover the balls.')
        step({'pine': 'Needles in the wind'}.get(f, 'Leaves in the wind'), a+' The picture is grey: a small program adds the color, dark below and bright on top. It also moves the whole tree in a soft wind.', '![The finished tree](cover.webp)', turn=T, up=up+2, every=1.1, states=[dict(focus='leaves'), dict(layer='final')])
    if St: step('Four seasons' if len(St) == 3 else 'Snow', last+(' Pick a season.' if len(St) == 3 else ''), ' '.join(f'![{x.capitalize()}](stages/{x}.webp)' for x in St), turn=T, up=up+2, seasons=True, states=[dict(layer='final')])
    os.makedirs(d+'/stages', exist_ok=True); used = {k: v for k, v in SETS.items() if have[k]}
    json.dump(dict(sets=used, sideways='root_\\d+|bough.*|.*flame.*', unfoldTurn=0, intro=dict(turn=T, up=up+2, states=[dict(layer='final')]), beats=beats), open(d+'/stages/stages.json', 'w'), indent=1)
    pins = [PIN['forest']]+([PIN['oak']] if f in ('round', 'tall') else [PIN['pine']] if f == 'pine' or t == 'round_tree_c' else [])
    sheets = 'The sheets for the other seasons are here too. ' if len(St) == 3 else 'The sheet with snow is here too. ' if St else ''
    nl = '\n'; md = f"""---
title: {title}
date: 2026-12-26
group: {G[f]}
about: {about}
tools: {'Shader nodes, Geometry nodes, ' if leaves and f != 'stump' else ''}Join, UV Unwrap, Bake
shortcuts: Ctrl+J, U, Shift+N
bevels: No, every face is flat
notes: modeling-from-drawings, separate-parts, triangle-budget, uv-unwrapping
turn: {T}
tags: tree, {f}, nature, wood, {'leaves, wind, ' if leaves and f != 'stump' else ''}{', '.join(St)+', ' if St else ''}stylized, low-poly
---

## Parts

{nl.join(f'{i+1}. **{n}.** {x}{nl}   {pic}' for i, (n, x, pic) in enumerate(steps))}

## Reference

These reference drawings were made with AI. {sheets}The design is our own.

The style was inspired by:

{nl.join(f'- [{n} on Pinterest](https://www.pinterest.com/pin/{i}/)' for n, i in pins)}
"""
    open(d+'/model.md', 'w', encoding='utf8', newline='\n').write(md)
    from PIL import Image; r = d+'/references'; os.makedirs(r, exist_ok=True)
    def draw(src, to, w): im = Image.open(src); im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS) if im.width > w else im; im.save(f'{r}/{to}.webp', quality=76, method=6)
    for v in ('sheet', 'front', 'right', 'back', 'left', 'top', 'angle_front_right', 'angle_back_right', 'angle_back_left', 'angle_front_left'): draw(f'{TREES}/{t}/references/{t}_{v}.jpg', v.replace('_', '-'), 1300 if v == 'sheet' else 760)
    for x in St: draw(f'{TREES}/{t}/{x}/references/{t}_{x}_sheet.jpg', f'{x}-sheet', 1300)
    os.remove(d+'/_info.json') if '--keep' not in sys.argv else None; return len(steps)
if __name__ == '__main__':
    if sys.argv[1] == 'list': print('\n'.join(f'{t} {slug(t)}' for t in P))
    else:
        want = [a for a in sys.argv[3:] if a[0] != '-']
        for t in P:
            if not want or slug(t) in want: print(slug(t), page(t, sys.argv[2]), 'steps')
