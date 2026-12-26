"""Draws the blossom images for spring. Grey values only, like the leaves: the shader adds the pink.
python blossom_images.py OUT_FOLDER"""
import sys, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1]; N = 2048; g = lambda t: (max(0, min(255, int(t))),)*3+(255,)
def flower(d, x, y, R, a0, tone, r):   # five petals with a small notch, a darker middle and five dots
    for k in range(5):
        a = a0+k*math.tau/5+r.uniform(-.07, .07); L = R*r.uniform(.93, 1.05); c, s = math.cos(a), math.sin(a); P = lambda u, v: (x+(u*c-v*s)*L, y+(u*s+v*c)*L); t = tone+(k % 2)*13-6+(7 if k == 4 else 0); half = lambda u: .43*math.sin(math.pi*min(1, u*.93)**1.25)**.7
        up = [(i/40, half(i/40)) for i in range(41)]; tip = [(1.0, half(1)*.75), (.90, 0), (1.0, -half(1)*.75)]; d.polygon([P(*q) for q in up+tip+[(u, -v) for u, v in up[::-1]]], fill=g(t)); d.polygon([P(0, 0), P(.52, .13), P(.62, 0), P(.52, -.13)], fill=g(t*.86))
    d.ellipse([x-R*.17, y-R*.17, x+R*.17, y+R*.17], fill=g(tone*.62))
    for k in range(5): a = a0+(k+.5)*math.tau/5; q = R*.31; e = R*.05; d.ellipse([x+math.cos(a)*q-e, y+math.sin(a)*q-e, x+math.cos(a)*q+e, y+math.sin(a)*q+e], fill=g(tone*.62))
def clump(name, seed):
    r = random.Random(seed); im = Image.new('RGBA', (N, N), (200, 200, 200, 0)); d = ImageDraw.Draw(im); sp = []
    ring = [(math.cos(k*math.tau/7+.2)*.285*r.uniform(.9, 1.08), math.sin(k*math.tau/7+.2)*.285*r.uniform(.9, 1.08), r.uniform(.155, .185)) for k in range(7)]; mid = [(math.cos(k*math.tau/3+.9)*.125, math.sin(k*math.tau/3+.9)*.125, .175) for k in range(3)]
    for k in range(5): a = k*math.tau/5+.65; q = .425; e = .036; x, y = N/2+math.cos(a)*q*N, N/2+math.sin(a)*q*N; d.line([N/2, N/2, x, y], fill=g(130), width=int(N*.012)); d.ellipse([x-e*N, y-e*N, x+e*N, y+e*N], fill=g(188))   # buds on short stems
    for i, (x, y, R) in enumerate(ring+mid): flower(d, N/2+x*N, N/2+y*N, R*N, r.random()*math.tau, 206+(i > 6)*30+r.uniform(-9, 9), r)
    im.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/{name}.png')
clump('blossom_clump', 4)
im = Image.new('RGBA', (N, N), (200, 200, 200, 0)); flower(ImageDraw.Draw(im), N/2, N*.52, N*.46, -math.pi/2, 232, random.Random(2)); im.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/blossom_single.png')
