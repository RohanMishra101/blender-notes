"""Moss, part 4: fill texture pixels the bake missed with the nearest good color, so no black spots show.
python step5_fill_gaps.py <folder>"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
for n in('basecolor','normal'):
    f=sys.argv[1]+f'/textures/barrel_mossy_moss_{n}.png';a=np.array(Image.open(f).convert('RGB'));bad=a.max(2)<8
    i=edt(bad,return_distances=False,return_indices=True);a=a[tuple(i)];Image.fromarray(a).save(f);print(n,'filled',round(bad.mean()*100,1),'%')
