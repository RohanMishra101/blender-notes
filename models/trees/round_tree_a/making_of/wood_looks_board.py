"""Puts the wood looks on one board. python wood_looks_board.py DIR OUT.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1:3]; T = ['Long bark ridges', 'Bark plates', 'Soft paint, no lines', 'Few cracks', 'Old oak with moss', 'Twisting bands']; s = 640; g = 20; X = 3*s+4*g; H = 2*s+80; im = Image.new('RGB', (X, 2*H+g), (244, 238, 226)); d = ImageDraw.Draw(im); f = ImageFont.truetype('C:/Windows/Fonts/ARIALNB.TTF', 42)
for i, t in enumerate(T):
    x = g+i % 3*(s+g); y = i//3*H+14; d.text((x, y), f'{i+1}  {t}', font=f, fill=(34, 34, 48))
    for k in (0, 1): im.paste(Image.open(f'{O}/r{i+1}{k}.png').convert('RGB').resize((s, s), Image.LANCZOS), (x, y+54+k*(s+8)))
im.save(OUT, quality=92)
