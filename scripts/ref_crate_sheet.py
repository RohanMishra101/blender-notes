"""Lays the crate renders out as single views and one reference sheet. Called by ref_crate.py."""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
P, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(P, "stats.json")))
BG, PANEL, LINE, INK, DIM, GOLD = "#23282e", "#2b3138", "#59626c", "#f1ece2", "#b4bac0", "#e0a75e"
F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("ARIALNB.TTF" if b else "segoeui.ttf"), s)
im = lambda n: Image.open(os.path.join(P, n + ".png")).convert("RGBA")
save = lambda i, n: i.convert("RGB").save(os.path.join(OUT, n + ".jpg"), quality=93, subsampling=0)

for v in ("front", "side_right", "back", "side_left", "top", "three_quarter_front", "three_quarter_back"):
    a = im(v); b = Image.new("RGBA", a.size, "#3a424b"); b.alpha_composite(a); save(b, "crate_" + v)

W, H = 2400, 2060
sh = Image.new("RGBA", (W, H), BG); d = ImageDraw.Draw(sh)
def panel(x, y, w, h, title):
    d.rectangle((x, y, x+w, y+h), fill=PANEL, outline=LINE, width=2)
    d.text((x+24, y+16), title, font=F(34), fill=GOLD)
def put(n, cx, cy, size):
    a = im(n).resize((size, size), Image.LANCZOS); sh.alpha_composite(a, (int(cx-size/2), int(cy-size/2)))
def label(cx, y, t, f=F(28), c=INK): d.text((cx, y), t, font=f, fill=c, anchor="ma")

d.text((40, 28), "STYLIZED WOODEN CRATE", font=F(68), fill=INK)
d.text((W-40, 58), "Modeling reference", font=F(34, False), fill=DIM, anchor="ra")
panel(40, 125, 2320, 590, "TURNAROUND")
c = [40 + 2320*(i+.5)/5 for i in range(5)]
for x, n, t in zip(c, ("front", "three_quarter_front", "side_right", "three_quarter_back", "back"),
                   ("FRONT", "3/4 FRONT", "SIDE", "3/4 BACK", "BACK")):
    put(n, x, 415, 640 if "quarter" not in n else 520); label(x, 660, t)
panel(40, 740, 1500, 480, "WIREFRAME")
for i, (n, t) in enumerate((("front", "FRONT"), ("side_right", "SIDE"), ("top", "TOP"), ("three_quarter_front", "3/4 FRONT"))):
    x = 40 + 1500*(i+.5)/4; put("wire_"+n, x, 975, 500 if i < 3 else 380); label(x, 1166, t)
panel(1565, 740, 795, 480, "TOP VIEW"); put("top", 1962, 985, 640)
panel(40, 1245, 1500, 440, "BUILD ORDER")
for i, t in enumerate(("1. BOX + PLANKS", "2. CORNER POSTS", "3. RAILS + LID FRAME", "4. BRACES + NAILS")):
    x = 40 + 1500*(i+.5)/4; put(f"stage_{i+1}", x, 1452, 345); label(x, 1632, t)
panel(1565, 1245, 795, 440, "SIZE")
gy, m = 1640, 185                                  # ground line, pixels per meter
px = lambda v: int(v*m)
hx = 2215; g = "#707880"                           # 1.8 m person
d.ellipse((hx-px(.09), gy-px(1.8), hx+px(.09), gy-px(1.56)), fill=g)
d.rounded_rectangle((hx-px(.23), gy-px(1.50), hx+px(.23), gy-px(.85)), px(.09), fill=g)
d.rounded_rectangle((hx-px(.19), gy-px(.95), hx-px(.02), gy), px(.04), fill=g)
d.rounded_rectangle((hx+px(.02), gy-px(.95), hx+px(.19), gy), px(.04), fill=g)
a = im("front").resize((m, m), Image.LANCZOS); cy = gy - px(S["center_z"])
sh.alpha_composite(a, (2080-m//2, cy-m//2)); label(hx, gy-px(1.8)-38, "1.80 m", F(26), DIM)
big = 400; ccx, ccy = 1800, 1455; put("front", ccx, ccy, big)
w, dp, h = S["dims"]; x0, x1 = ccx-w*big/2, ccx+w*big/2
yb = ccy + S["center_z"]*big; yt = yb - h*big
d.line((x0, yb+16, x1, yb+16), fill=INK, width=2); d.line((x0-18, yt, x0-18, yb), fill=INK, width=2)
for x in (x0, x1): d.line((x, yb+9, x, yb+23), fill=INK, width=2)
for y in (yt, yb): d.line((x0-25, y, x0-11, y), fill=INK, width=2)
label(ccx, yb+24, f"{w:.2f} m wide, {dp:.2f} m deep", F(26))
d.text((x0-32, (yt+yb)/2), f"{h:.2f} m", font=F(26), fill=INK, anchor="rm")
panel(40, 1710, 900, 310, "COLOR PALETTE")
names = (("frame", "Frame"), ("frame_dark", "Low rail"), ("brace", "Brace"), ("plank", "Planks"), ("edge", "Edges"), ("gap", "Gaps"), ("iron", "Nails"))
for i, (k, t) in enumerate(names):
    x = 66 + i*122; d.rectangle((x, 1790, x+104, 1894), fill="#"+S["palette"][k], outline=INK, width=2)
    label(x+52, 1906, t, F(26)); label(x+52, 1942, "#"+S["palette"][k], F(22), DIM)
panel(965, 1710, 1395, 310, "MODELING NOTES")
notes = ["Every board is one box: model it once, then copy and adjust it.",
         "Thickness steps out in layers: planks, posts, then rails.",
         "Bevel the front edges of boards about 0.8 to 1 cm, 1 segment.",
         "Pinch the middle slightly so the top and bottom flare out.",
         f"This version: {S['tris']:,} triangles. First pass (inner box + 22 plain frame boards): {S['core_box_tris']}."]
for i, t in enumerate(notes):
    y = 1776 + i*46; d.rectangle((992, y+12, 1002, y+22), fill=GOLD); d.text((1022, y-2), t, font=F(27, False), fill=INK)
save(sh, "crate_sheet")
