"""Saves the approved shape of one tree for the Blender build. python export_shape.py round_tree_a winter OUT.json"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.expanduser('~/.claude/skills/game-ready-model/scripts')]; import tree_recipes as R, tree_sheets as TS, sheet_text as TX
name, season, out = sys.argv[1:4]; li = lambda x: np.asarray(x, float).round(6).tolist(); d = {}
for k, far in (('near', False), ('far', True)):
    S = R.shape(name, season, far); d[k] = dict(V=li(S['V']), F=[list(map(int, f)) for f in S['F']], part=[int(x) for x in S['part']], tone=[int(x) for x in S['tone']], card=[int(x) for x in S['card']], N=li(S['N']), uv=li(S['uv']), names=list(S['names']), pairs=[[int(p[0]), int(p[1]), li(p[2]), li(p[3])] for p in S['pairs']], pic=S['pic'],
        tubes={t: dict(P=li(x['P']), R=li(x['R'])) for t, x in S['tubes'].items()}, blobs=[dict(name=b['name'], c=li(b['c']), tall=b['tall'], lo=float(b['V'][:, 2].min()), hi=float(b['V'][:, 2].max())) for b in S['blobs']])
# the approved colors, from the same list as the swatches in the drawing
P = TX.palette(name, season, R.T[name]); w = {k: h for h, k in P['swatch']}; q = [h for h, k in P['swatch']][:3]; a = P.get('autumn'); d['season'] = season; fam = name.split('_')[0]
d['colors'] = dict(leaf=q, first=a and a[1], second=a and a[2], fallen=a and [w['Old fallen leaf'], a[3], q[2]], dry=w.get('Dry leaf'), bloom=[h for h, k in P['swatch']][3:6] if season == 'spring' else None, tassel='tassel' in R.T[name].get('look', '')); d['kind'] = 'birch' if name == 'tall_tree_d' else fam if fam in ('dead', 'palm', 'log') else 'brown'; d['family'] = fam
j = TS.Sheet(name, season).J['front']; d['across'], d['center'] = float(j[3]), li(j[4]); json.dump(d, open(out, 'w')); print(name, season, 'near', len(d['near']['F']), 'far', len(d['far']['F']), 'view', d['across'], d['center'])
