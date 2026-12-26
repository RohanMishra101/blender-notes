---
title: Layered pine
date: 2026-12-26
group: Pine trees
about: A tall pine with soft layers of needles, like a Christmas tree.
tools: Shader nodes, Geometry nodes, Join, UV Unwrap, Bake
shortcuts: Ctrl+J, U, Shift+N
bevels: No, every face is flat
notes: modeling-from-drawings, separate-parts, triangle-budget, uv-unwrapping
turn: 28
tags: tree, pine, nature, wood, leaves, wind, snow, stylized, low-poly
---

## Parts

1. **Drawing.** Every side of the tree, drawn first. The drawings were made with AI.
   ![Front](references/front.webp "drawing") ![Right](references/right.webp "drawing") ![Back](references/back.webp "drawing") ![Left](references/left.webp "drawing") ![Top](references/top.webp "drawing")
2. **Trunk and roots.** A straight trunk on five roots. The needles hide almost all of it.
   ![The parts](stages/parts.webp)
3. **Small details.** A dead branch and a knot hole near the ground.
   ![The parts](stages/parts.webp)
4. **Needle layers.** Thirty-one flat boughs in five layers, and a tip on top. Every bough hangs down a little.
   ![The parts](stages/parts.webp)
5. **All 40 parts.** Each one is its own shape. In the finished model, the wood is one object and the needles are another.
   ![The parts](stages/parts.webp)
6. **UVs.** The wood is laid flat in strips that follow every bend. The squares have the same size everywhere, so the bark is never stretched.
   ![The UV layout](uv.svg)
7. **Bark.** One picture with thin, uneven cracks that follow the wood. Broken wood is light.
   ![The wood picture](textures/layered-pine-wood.webp)
8. **Needles in the wind.** Small cards with a picture of needles cover the layers. The picture is grey: a small program adds the color, dark below and bright on top. It also moves the whole tree in a soft wind.
   ![The finished tree](cover.webp)
9. **Snow.** The pine stays green. In winter, snow lies thick on every layer.
   ![Snow](stages/snow.webp)

## Reference

These reference drawings were made with AI. The sheet with snow is here too. The design is our own.

The style was inspired by:

- [Low-poly forest collection on Pinterest](https://www.pinterest.com/pin/748371663080121317/)
- [Small pine group on Pinterest](https://www.pinterest.com/pin/751890100276001330/)
