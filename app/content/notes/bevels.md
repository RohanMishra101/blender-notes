---
title: Bevels
phase: 1
date: 2026-12-23
tags: bevel, modifiers, shading, crate
summary: Small slanted edges catch the light and make a model look solid.
---

## The idea
Real edges are never perfectly sharp. A bevel replaces a sharp edge with a thin slanted face. That face points a different way from its neighbors, so it catches light and draws a bright line along the edge.

![The crate without bevels and with bevels](../images/crate-bevels.webp)

## How to do it
1. Apply the scale first: `Ctrl+A`, then Scale. A bevel follows the object's scale.
2. Add a Bevel modifier. You can change it or turn it off at any time.
3. Set Segments to 1 for low poly. One flat face is enough to catch light.
4. Set the Amount. The crate uses 0.006 m, which is 6 mm.

To bevel only a few edges by hand, select them in Edit Mode and press `Ctrl+B`.

## Bevel only the edges that matter
Every bevel costs triangles. On the crate, only the edges people see are beveled.

1. In Edit Mode, select the edges.
2. Press `N`, open the Item tab, and set Mean Bevel Weight to 1.
3. In the Bevel modifier, set Limit Method to Weight.

| Beveled | Left sharp |
|---|---|
| Top edges of the lid boards | Edges buried in other wood |
| Outer edges of the rails and posts | The inner box |
| Front edges of the two braces | The nails and the splinter |

## Watch out for
- A bevel that stops halfway along a board looks like a mistake. Run it along the whole edge.
- If the bevel is uneven, the scale was not applied.
- If the bevel stops growing early, look for doubled vertices, or edges that are very close together.
