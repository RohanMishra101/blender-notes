"""Round tree A, step 16: paints the wood (look B from looks.jpg: warm wood with thin sharp grain lines, like the barrel).
python step16_paint_wood.py NAME.npz OUT.png      (NAME.npz comes from step15_leaves.py)"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
SRC, OUT = sys.argv[1:3]; d = np.load(SRC); poly = d['poly']; on = poly >= 0; P = d['pos'][on].astype(np.float32); F = poly[on]; part = d['part']; pt = part[F]; names = list(d['names']); nr = np.array(d['nrm'], np.float32); ao = np.clip(d['ao'][on], 0, 1); fresh = d['fresh'][F] > 0
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); hx = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], np.float32); G = np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)
def nz(p):
    i = np.floor(p).astype(np.int32); f = (p-i).astype(np.float32); f = f*f*(3-2*f); r = 0
    for c in range(8): o = [c & 1, c >> 1 & 1, c >> 2 & 1]; r = r+G[(i[:, 0]+o[0]) % 64, (i[:, 1]+o[1]) % 64, (i[:, 2]+o[2]) % 64]*np.prod([f[:, k] if o[k] else 1-f[:, k] for k in range(3)], 0)
    return r
rnd = np.random.default_rng(12); per = rnd.uniform(-1, 1, len(part)).astype(np.float32); C = np.zeros((len(P), 3), np.float32); px = float(np.median(np.linalg.norm(np.diff(d['pos'][poly.shape[0]//2-200:poly.shape[0]//2+200], axis=1)[(poly[poly.shape[0]//2-200:poly.shape[0]//2+200, 1:] == poly[poly.shape[0]//2-200:poly.shape[0]//2+200, :-1]) & (poly[poly.shape[0]//2-200:poly.shape[0]//2+200, 1:] >= 0)], axis=1))); print('one pixel is %.1f mm' % (px*1000))
for i, n in enumerate(names):
    h = np.where(pt == i)[0]
    if not len(h): continue
    p = P[h]; f = F[h]; q = d['V'][d['vp'] == i]; ce = q.mean(0); up = n in ('trunk', 'knot_hole') or n.startswith('loose'); ax = np.array([0, 0, 1.]) if up else np.linalg.svd(q-ce)[2][0]
    if n.startswith('root'): ax = np.array([ce[0], ce[1], -.12]); ax /= np.linalg.norm(ax); ce = ce-[0, 0, .08]
    elif ax[2] < 0: ax = -ax
    if up: ce = np.array([0, 0, 1.])
    e = np.cross(ax, [0, 1, .01]); e /= np.linalg.norm(e); g = np.cross(ax, e); r = p-ce; al = (r@ax).astype(np.float32); an = np.arctan2(r@g, r@e).astype(np.float32)/(2*np.pi)+.5; R = float(np.median(np.hypot(r@g, r@e))); seed = i*7.3
    k = 1.14+.05*per[f[0]] if n.startswith('loose') else 1.10 if n.startswith(('knot', 'broken')) else 1+.07*per[f]; c = np.tile(hx('A8683A'), (len(h), 1))*np.reshape(k, (-1, 1))
    m = max(5, round(2*np.pi*R/.050)); w = an*m+1.1*(nz(p*[3, 3, 1.6]+seed)-.5); ci = np.floor(w).astype(int); x = np.abs(w-ci-.5)*2*np.pi*R/m; cj = (ci % m)*13.7+seed; c *= (1+.10*(np.floor(nz(np.c_[cj*3.1, al*.9, cj])*3.99)/3-.5))[:, None]
    life = nz(np.c_[cj, al*2.6+cj*1.7, np.full(len(h), .5)]); wd = .0085*np.clip(life*2.6-1.05, 0, 1); ln = (1-sm(wd*.8, wd+max(.0012, px), x))*(wd > .0012); c *= 1-.42*ln[:, None]*np.array([.85, 1, 1.1])
    fr = fresh[h]; c[fr] = hx('E3B06C')*(1+.06*per[f[fr]])[:, None]
    if n == 'knot_hole': na = q[:6].mean(0)-q[18:].mean(0); na /= np.linalg.norm(na); o2 = p-q.mean(0); o2 = o2-np.outer(o2@na, na); rr = np.hypot(np.hypot(o2[:, 0], o2[:, 1]), o2[:, 2]/1.25); deep = (p-q[18:].mean(0))@na; k = np.maximum(1-sm(.049, .055, rr), (rr < .062)*(1-sm(.078, .086, deep)))[:, None]; c = c*(1-k)+hx('2A1710')*k
    c[(nr[f][:, 2] < -.9) & (p[:, 2] < .06)] = hx('5A3524'); C[h] = c
C *= (.74+.26*ao**.8)[:, None]; I = np.zeros((*poly.shape, 3), np.float32); I[on] = np.clip(C, 0, 1); ix = distance_transform_edt(~on, return_distances=False, return_indices=True); Image.fromarray((I[ix[0], ix[1]][::-1]*255+.5).astype(np.uint8)).save(OUT)
