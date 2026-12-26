"""Draws the pictures for pines, palms and hanging tassels. Grey values only: the shader adds the color.
python pine_palm_images.py OUT_FOLDER"""
import sys, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1]; N = 2048; g = lambda t: (max(0, min(255, int(t))),)*3+(255,)
def blade(d, x, y, a, L, w, tone, soft=.8):   # one long leaf from its stem point, one half darker
    c, s = math.cos(a), math.sin(a); P = lambda u, v: (x+(u*c-v*s)*L, y+(u*s+v*c)*L); us = [i/40 for i in range(41)]; h = lambda u: w*math.sin(math.pi*min(1, u*.97+.03)**.62)**soft; up = [P(u, h(u)) for u in us]; lo = [P(u, -h(u)) for u in us]; mid = [P(u, 0) for u in us]; d.polygon(up+lo[::-1], fill=g(tone)); d.polygon(lo+mid[::-1], fill=g(tone*.84))
def new(): im = Image.new('RGBA', (N, N), (150, 150, 150, 0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/{n}.png')
# needles: a star of thick soft needles, three layers, the light ones on top
r = random.Random(5); im, d = new()
for count, L, t in ((24, .47, 150), (21, .40, 190), (15, .30, 232)):
    for k in range(count): a = math.tau*k/count+r.uniform(-.10, .10); blade(d, N/2-math.cos(a)*.02*N, N/2-math.sin(a)*.02*N, a, N*L*r.uniform(.84, 1.03), .105 if L > .35 else .13, t+r.uniform(-14, 14))
save(im, 'needle_clump')
# one palm leaf from left (trunk) to right (tip). The tips follow one round outline
r = random.Random(8); im, d = new(); K = 13; env = lambda x: .47*max(0, math.sin(math.pi*min(1, (x*.93+.07))**.85))**.75
for k in [*range(K)][::-1]:
    u = .04+.84*k/(K-1)
    for sg in (-1, 1): x = u+.10+(1-u)*.17+r.uniform(-.008, .008); y = sg*env(min(x, .985))*r.uniform(.93, 1.0); L = math.hypot(x-u, y); blade(d, N*u, N/2, math.atan2(y, x-u), N*L, .0205/L+.018, 205+(k % 2)*26-(sg > 0)*12, .7)
blade(d, N*.86, N/2, 0, N*.135, .16, 236); d.rectangle([0, N*.490, N*.93, N*.510], fill=g(150)); save(im, 'palm_leaf')
# tassels: three hanging strings of small beads
r = random.Random(3); im, d = new()
for x, L in ((.30, .78), (.52, .92), (.72, .70)):
    n = int(L*20)
    for k in range(n): u = k/n; w = .066*math.sin(math.pi*(.12+.84*u))**.6; y = .04+u*L; cx = x+.02*math.sin(u*5+x*9); [d.ellipse([N*(cx+o-w*.62), N*(y-w*.5), N*(cx+o+w*.62), N*(y+w*.62)], fill=g(200+o*380+(k % 2)*22)) for o in (-w*.55, w*.55)]
save(im, 'tassel')
