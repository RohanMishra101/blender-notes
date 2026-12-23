---
title: UV unwrapping
phase: 2
date: 2026-12-23
tags: UV, seam, unwrap, island, texel density, crate
summary: Lay the surface flat so an image can fit on it.
---

## The idea
An image is flat and a model is not. Unwrapping cuts the model along chosen edges and lays it flat, like opening a cardboard box. The flat copy is the UV map. It tells each face which part of the image to show.

![The crate's UV layout and the checker test](../images/crate-uv.webp)

## Words to know
| Word | Meaning |
|---|---|
| Seam | An edge where the surface is cut |
| Island | One flat piece |
| Stretch | The image looks pulled, because a face has the wrong shape in the UV map |
| Texel density | How many image pixels cover a meter of the model |

## How to do it
1. Finish the shape and apply the scale: `Ctrl+A`, then Scale.
2. In Edit Mode, press `2` and select the edges to cut.
3. Right-click and choose Mark Seam.
4. Press `A`, then `U`, and choose Unwrap Minimum Stretch.
5. In the UV editor, press `A` and use UV > Average Islands Scale, so everything has the same sharpness.
6. Use UV > Pack Islands to fit the pieces in the square.

## Where to put seams
- Where people look least: backs, undersides and inside corners
- On sharp edges, where a small color change does not show
- Around the ends of a board, so its long sides stay in one strip

## What the crate does
- Every board lies left to right, so the wood grain runs one way. Rotate was turned off when packing.
- Nails get nearly twice the sharpness, because they are tiny.
- The dark core behind the planks gets very little space. Only slivers of it show.
- Pieces are 16 pixels apart on a 2048 image, so colors do not leak between them.

## Check it
Put a checker image on the model.

| You see | It means |
|---|---|
| Square squares | Good |
| Long or slanted squares | Stretching. Add a seam |
| Squares of different sizes | Uneven sharpness. Average the island scale |

## Watch out for
If you change the shape after unwrapping, you may need to unwrap and bake again. When the crate's inner box became planks, both had to be redone.
