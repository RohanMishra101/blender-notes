"""Draws the leaf images for the leaf shader. Grey values only: the shader adds the color, so one image works for every season.
python leaf_images.py OUT_FOLDER"""
import sys, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1]; N = 2048
def leaf(d, x, y, a, L, w, tone, kind):   # one leaf from its stem point (x, y) in direction a
    c, s = math.cos(a), math.sin(a); P = lambda u, v: (x+(u*c-v*s)*L, y+(u*s+v*c)*L); g = lambda t: (max(0, min(255, int(t))),)*3+(255,); n = 90
    if kind == 'round': half = lambda u: w*math.sin(math.pi*u**.80)**.62
    elif kind == 'long': half = lambda u: w*math.sin(math.pi*u**.72)*(1-.25*u)
    else: half = lambda u: w*min(u/.38, (1-u)/.62)**.92
    us = [i/n for i in range(n+1)] if kind != 'cut' else [0, .38, .72, 1]; up = [P(u, half(u)) for u in us]; lo = [P(u, -half(u)) for u in us]; mid = [P(u, 0) for u in us]
    d.polygon(up+lo[::-1], fill=g(tone)); d.polygon(lo+mid[::-1], fill=g(tone*.86)); d.line([P(.04, 0), P(.86, 0)], fill=g(tone*.70), width=max(3, int(L*.022)))
def clump(name, kind, count, L, w, seed):   # leaves lie in all directions, but mostly outward, so it reads as a bunch and not as a flower
    r = random.Random(seed); im = Image.new('RGBA', (N, N), (150, 150, 150, 0)); d = ImageDraw.Draw(im); spots = []
    while len(spots) < count:
        a, q = r.random()*math.tau, .33*math.sqrt(r.random()); x, y = math.cos(a)*q, math.sin(a)*q
        if all(math.hypot(x-u, y-v) > .60/math.sqrt(count)*.72 for u, v, *_ in spots): spots.append((x, y, a, q))
    for x, y, a, q in sorted(spots, key=lambda s: -s[3]+r.uniform(-.06, .06)):
        l = L*r.uniform(.82, 1.12); a += r.uniform(-.95, .95); x -= math.cos(a)*l*.4; y -= math.sin(a)*l*.4; k = min(1, .46/max(abs(x+math.cos(a)*l), abs(y+math.sin(a)*l), .01)); leaf(d, N/2+x*N, N/2+y*N, a, l*k*N, w*r.uniform(.9, 1.12), 232-190*q+r.uniform(-16, 16), kind)
    im.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/{name}.png')
clump('leaf_clump_round', 'round', 40, .235, .30, 3)
clump('leaf_clump_long', 'long', 46, .30, .19, 5)
clump('leaf_clump_cut', 'cut', 24, .33, .30, 8)
im = Image.new('RGBA', (N, N), (150, 150, 150, 0)); leaf(ImageDraw.Draw(im), N/2, N*.03, math.pi/2, N*.94, .36, 215, 'round'); im.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/leaf_single.png')
