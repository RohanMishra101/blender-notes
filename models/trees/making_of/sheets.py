"""Puts the design renders together into one sheet per tree type, plus the detailed sheet of round tree A.
python sheets.py RENDER_FOLDER OUT_FOLDER [round,season,round-a-sheet]"""
import sys, json, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
I, O = sys.argv[1:3]; ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None; BG, INK, RED, SOFT = (244, 238, 226), (36, 40, 54), (178, 64, 44), (125, 120, 112)
F = lambda n, b=True: ImageFont.truetype('C:/Windows/Fonts/'+('ARIALNB.TTF' if b else 'segoeui.ttf'), n)
info = {}
for f in sorted(glob.glob(I+'/info_sheet_*.json'), key=os.path.getmtime): info.update(json.load(open(f)))
T = {'round': ('ROUND TREE', 6.3, ['Classic', 'Ball branches', 'Leaning', 'Old oak']), 'season': ('ROUND TREE A: SEASONS', 6.3, ['Spring', 'Summer', 'Autumn', 'Winter']), 'tall': ('TALL THIN TREE', 7.0, ['Stacked balls', 'Cypress', 'Poplar', 'Birch']),
     'palm': ('PALM TREE', 7.6, ['Curved', 'Straight', 'Twins', 'Short']),
     'dead': ('DEAD TREE', 4.9, ['Forked', 'Snapped', 'Twisted', 'Hollow']), 'stump': ('STUMP', 2.6, ['Clean cut', 'Broken', 'Big roots', 'Mossy']), 'log': ('FALLEN LOG', 3.7, ['Plain', 'Hollow', 'Mossy', 'Broken in two'])}
def load(p):
    # fade the ground shadow (black pixels) toward the picture edges, so it never ends in a hard line
    a = np.asarray(Image.open(p).convert('RGBA')).astype(float).copy(); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]
    e = np.clip(np.minimum.reduce([x, y, w-1-x, h-1-y])/(w*.16), 0, 1); a[..., 3] *= np.where(a[..., :3].max(2) < 14, e*e*(3-2*e), 1); return Image.fromarray(a.astype('uint8'), 'RGBA')
def paste(im, p, xy, s): q = load(p).resize((s, s), Image.LANCZOS); im.paste(q, xy, q)
def text(d, xy, t, n, col=INK, b=True, a='la'): d.text(xy, t, font=F(n, b), fill=col, anchor=a)
def person(d, x, y, h):
    c = (196, 188, 172); r = h*.075; d.ellipse([x-r, y-h, x+r, y-h+2*r], fill=c); d.rounded_rectangle([x-h*.115, y-h*.83, x+h*.115, y-h*.42], h*.05, fill=c)
    for k in (-1, 1): d.rounded_rectangle([x+k*h*.06-h*.045, y-h*.5, x+k*h*.06+h*.045, y], h*.03, fill=c)
C, L = 560, 220
for k, (title, S, names) in T.items():
    if ONLY and k not in ONLY: continue
    cut = {'stump': 40, 'log': 210}.get(k, 0); top = 110; H = top+C-cut+110; im = Image.new('RGB', (L+4*C, H), BG); d = ImageDraw.Draw(im)
    text(d, (40, 32), title, 52); d.line([40, 98, L+4*C-40, 98], fill=INK, width=2)
    base = top+C*.9-cut; person(d, 120, base, 1.7*C/S); text(d, (120, base+14), '1.7 m', 24, SOFT, a='ma')
    for i, n in enumerate(names):
        p = info[f'{k}-{"abcd"[i]}']; q = load(f'{I}/{k}-{"abcd"[i]}.png').crop((0, cut, C, C)); im.paste(q, (L+i*C, top), q)
        text(d, (L+i*C+C//2, H-96), f'{"" if k == "season" else "ABCD"[i]+". "}{n}', 34, a='ma')
        text(d, (L+i*C+C//2, H-52), f'{p["w"]:.1f} m long' if k == 'log' else f'{p["h"]:.1f} m tall, {p["w"]:.1f} m wide', 24, RED, a='ma')
    im.save(f'{O}/{k}.jpg', quality=90)
if ONLY and 'round-a-sheet' not in ONLY: sys.exit()
# ------------------------------------------------ detailed sheet, round tree A
W = 2400; im = Image.new('RGB', (W, 2270), BG); d = ImageDraw.Draw(im); t = json.load(open(glob.glob(I+'/info_turn_*.json')[0]))['round-a']
def head(x, y, s, x1): text(d, (x, y), s, 38); d.line([x, y+50, x1, y+50], fill=INK, width=2)
text(d, (50, 36), 'ROUND TREE A: CLASSIC', 70); text(d, (W-50, 62), 'Modeling reference', 32, SOFT, False, 'ra')
head(50, 135, 'STRAIGHT VIEWS (SAME SCALE)', W-50); s = 560; px = s/t['scale']; y0 = 235; cy = y0+s/2; mid = lambda z: cy-(z-t['h']/2)*px
for i, n in enumerate(['front', 'right', 'back', 'left']): paste(im, f'{I}/round-a_{n}.png', (110+i*575, y0), s); text(d, (110+i*575+s//2, y0+s+45), n.upper(), 32, a='ma')
def vbar(x, z0, z1, lab):
    d.line([x, mid(z0), x, mid(z1)], fill=RED, width=3)
    for z in (z0, z1): d.line([x-9, mid(z), x+9, mid(z)], fill=RED, width=3)
    text(d, (x-14, (mid(z0)+mid(z1))/2), lab, 27, RED, a='rm')
vbar(128, 0, t['h'], f'{t["h"]:.1f} m'); 
xb = 110+s/2; d.line([xb-t['w']*px/2, mid(0)+22, xb+t['w']*px/2, mid(0)+22], fill=RED, width=3); text(d, (xb, mid(0)+30), f'{t["w"]:.1f} m', 27, RED, a='ma')
xb = 685+s/2; d.line([xb-t['d']*px/2, mid(0)+22, xb+t['d']*px/2, mid(0)+22], fill=RED, width=3); text(d, (xb, mid(0)+30), f'{t["d"]:.1f} m', 27, RED, a='ma')
y = 915; head(50, y, 'TOP', 700); paste(im, f'{I}/round-a_top.png', (75, y+80), 600); head(750, y, 'ANGLED VIEWS', W-50)
paste(im, f'{I}/round-a_angle1.png', (760, y+70), 780); paste(im, f'{I}/round-a_angle2.png', (1590, y+70), 780)
text(d, (1150, y+850), 'FRONT + RIGHT', 32, a='ma'); text(d, (1980, y+850), 'BACK + LEFT', 32, a='ma')
y = 1830; head(50, y, 'PARTS', 1130); head(1190, y, 'BUILD ORDER', W-50)
for i, l in enumerate(['1 trunk: 7 sides, wide foot (about 0.8 m), 0.4 m thick in the middle', '2 branches: 6 sides, they end inside the leaf balls', '1 big leaf ball on top: 2.6 m wide', '4 smaller leaf balls around it: 1.6 to 1.8 m wide, all different', 'Leaves start about 1.9 m above the ground', 'Colors: dark green below, yellow-green on top, red-brown wood']): text(d, (60, y+72+i*46), l, 30, b=False)
for i, l in enumerate(['1. Trunk with a wide foot', '2. Two branches', '3. Big ball on top', '4. Four side balls', '5. Uneven points, flat bottoms', '6. Remove hidden faces', '7. Colors', '8. Final check']):
    x = 1190+(i % 2)*585; yy = y+75+(i//2)*72; d.rounded_rectangle([x, yy, x+565, yy+56], 9, outline=INK, width=3); text(d, (x+20, yy+28), l, 31, a='lm')
text(d, (50, 2205), 'Our own design, inspired by low-poly trees on Pinterest.', 27, SOFT, False)
im.save(f'{O}/round-a-sheet.jpg', quality=91)
