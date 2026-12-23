---
title: Wooden crate
phase: 1
date: 2026-12-23
about: A stylized crate built board by board, with real planks, a split rail and one bent nail.
tools: Loop Cut, Bevel modifier, Join, UV Unwrap, Bake
shortcuts: Ctrl+R, Shift+D, Alt+D, Ctrl+J, U
bevels: Yes, 6 mm on 22 boards, applied before joining
notes: separate-parts, bevels, overlapping-boards, split-ends, modeling-from-drawings, triangle-budget, finishing-a-prop, uv-unwrapping, baking, texture-maps
turn: 32
tags: hard surface, wood, stylized, bevel, UV, texture
---

## How I made it

1. **Drawings.** I worked from drawings of every side.
   ![Front](references/crate-front.webp "drawing") ![Right](references/crate-right.webp "drawing") ![Back](references/crate-back.webp "drawing") ![Left](references/crate-left.webp "drawing") ![Top](references/crate-top.webp "drawing") ![All the sides together](references/crate-angle-front-right.webp "drawing")
2. **Front frame.** Each board is its own box, with a few loop cuts moved to make it uneven. The top rail has a split end.
   ![Bottom rail](stages/frame-1.webp) ![Two posts](stages/frame-2.webp) ![Top rail with its split end](stages/frame-3.webp)
3. **Other frames, braces, lid and nails.** Built the same way with Claude's help. The board ends are buried inside other boards, so nothing flickers.
   ![The front frame](stages/frame-3.webp) ![Right frame](stages/build-1.webp) ![Back and left frames](stages/build-2.webp) ![The plain inner box](stages/build-3.webp) ![Braces](stages/build-4.webp) ![Lid](stages/build-5.webp) ![31 nails and a splinter](stages/build-6.webp)
4. **Bevels.** 22 boards got a 6 mm bevel, only on the edges people see.
   ![Without bevels](stages/bevel-1.webp) ![With bevels](stages/bevel-2.webp)
5. **Planks.** The inner box started as one plain box and looked static. It became 20 real planks with different depths, small tilts, uneven gaps and a few broken edges.
   ![One plain box](stages/build-6.webp) ![First planks](stages/planks-1.webp) ![Second row](stages/planks-2.webp) ![Real planks all around](stages/planks-3.webp)
6. **One object.** The parts were joined and the faces hidden inside the wood deleted.
   ![75 separate parts](stages/join-1.webp) ![Moving together](stages/join-2.webp) ![Almost closed](stages/join-3.webp) ![One object](stages/join-4.webp)
7. **UVs.** Each board is laid flat as one long strip, so the wood grain runs along it.
   ![The checker test: squares stay square](stages/checker.webp) ![The UV layout: every board cut and laid flat](stages/uv-layout.webp)
8. **Textures.** A script written by Claude drew the grain and knots. Blender baked them into three images: color, normal, and roughness with metallic.
   ![Plain colors](stages/planks-3.webp) ![With the three images](stages/painted.webp)

## What went wrong

- **Drawn-on plank gaps looked flat.** They could not catch light, so the planks became real geometry.
  ![The early version, with gaps only drawn on](stages/gaps-drawn.webp)
- **White lines around the edges.** A baked "worn edge" effect also marked the gaps and corners. Removing it fixed the look.
  ![First bake: pale lines at the edges](stages/bake-1.webp) ![New bake: clean](stages/bake-2.webp)

## What I would change

- Sculpt and paint the wood by hand instead of using a script.

## Reference

Stylized Wooden Box, Propsybrush: [Pinterest](https://www.pinterest.com/pin/905012487643697098/), [ArtStation](https://www.artstation.com/artwork/Zln1P0).
