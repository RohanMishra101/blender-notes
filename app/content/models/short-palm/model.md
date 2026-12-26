---
title: Short palm
date: 2026-12-26
group: Palm trees
about: A low, wide palm with a thick trunk. Its leaves almost reach the ground.
tools: Shader nodes, Geometry nodes, Join, UV Unwrap, Bake
shortcuts: Ctrl+J, U, Shift+N
bevels: No, every face is flat
notes: modeling-from-drawings, separate-parts, triangle-budget, uv-unwrapping
turn: 28
tags: tree, palm, nature, wood, leaves, wind, stylized, low-poly
---

## Parts

1. **Drawing.** Every side of the tree, drawn first. The drawings were made with AI.
   ![Front](references/front.webp "drawing") ![Right](references/right.webp "drawing") ![Back](references/back.webp "drawing") ![Left](references/left.webp "drawing") ![Top](references/top.webp "drawing")
2. **Trunk and roots.** A short, thick trunk with rough rings on six roots.
   ![The parts](stages/parts.webp)
3. **Dry leaves.** Three dry leaves hang down at the trunk.
   ![The parts](stages/parts.webp)
4. **Leaves.** Eleven long leaves and three young ones make a wide fountain.
   ![The parts](stages/parts.webp)
5. **All 24 parts.** Each one is its own shape. In the finished model, the wood is one object and the leaves are another.
   ![The parts](stages/parts.webp)
6. **UVs.** The trunk is laid flat in pieces. The squares have the same size everywhere, so the bark is never stretched.
   ![The UV layout](uv.svg)
7. **Bark.** One picture colors the trunk. Each ring is light at its top edge and dark where the next one begins.
   ![The wood picture](textures/short-palm-wood.webp)
8. **Leaves in the wind.** Each leaf is a bent strip with a picture that cuts out the fringes. The picture is grey: a small program adds the color, dark below and bright on top. It also moves the whole tree in a soft wind.
   ![The finished tree](cover.webp)

## Reference

These reference drawings were made with AI. The design is our own.

The style was inspired by:

- [Low-poly forest collection on Pinterest](https://www.pinterest.com/pin/748371663080121317/)
