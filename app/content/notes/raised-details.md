---
title: Giving details real thickness
date: 2026-12-25
tags: moss, high poly, low poly, normal map, bake, decimate
summary: When paint is enough, when a normal map helps, and when you need real shape.
---

## The idea
Moss painted on a flat plank stays flat. It has no edge, casts no shadow and does not change the outline of the model. That is often fine for a simple, painted style. When it is not, a thin layer with a rounded edge fixes it.

![Painted moss, and moss with real shape](../images/moss-flat-and-raised.webp)

## Three ways to show depth
| Way | Good for | Cost |
|---|---|---|
| Color only | Stains, thin rust, grain | Free |
| Normal map | Small bumps seen from the front | One image. The outline stays flat |
| Real geometry | Anything with a visible edge, or seen from the side | Triangles |

The [mossy barrel](#/models/barrel-mossy) uses painted moss: it fits the simple style and adds no triangles. The raised moss below was a test. It makes the barrel three times heavier, 4,842 triangles instead of 1,588.

## How the raised moss was made
1. **Map.** A black and white image marks where moss grows.
2. **High poly.** The marked places are raised about half a centimeter, with a round edge. This copy has about 125,000 faces.
3. **Low poly.** The Decimate modifier makes a light copy. Faces hidden against the wood are deleted. It ends with 3,254 triangles.
4. **Bake.** The bumps and colors of the detailed copy are saved into images for the light one. In Blender this is called Selected to Active.
5. **Shadow.** The wood is baked again with the moss on it, so there is a soft shadow around every patch. This makes the moss sit on the wood.

## Do it by hand
1. Select the faces where moss should grow. Press `Shift+D`, then `P` and choose Selection.
2. Add a Solidify modifier, then Remesh, so the piece becomes one thick lump.
3. In Sculpt Mode, use Inflate and Smooth to make it round and uneven.
4. Copy it. Use Decimate on the copy, and bake the detailed one onto it.

## What went wrong
- **Black spots.** A few small places had nothing to copy from, so their texture was black. They were filled with the nearest green.
- **One light green.** The first raised moss had no dark parts, so it looked like plastic. Now it has three clear greens and dark edges.
- **Too big.** Clumps 2 cm thick looked like slime. Half a centimeter is enough to catch the light.
- **Losing the style.** A version with realistic dark tufts did not fit the flat, painted wood. The last test keeps the painted pattern and only adds thickness.
- **Lizard skin.** The first bumps were too small and too strong. Bigger, softer ones look like moss.
