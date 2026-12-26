---
title: Birch
date: 2026-12-26
group: Tall trees
about: A light, airy tree with a white trunk and dark marks in the bark.
tools: Shader nodes, Geometry nodes, Join, UV Unwrap, Bake
shortcuts: Ctrl+J, U, Shift+N
bevels: No, every face is flat
notes: modeling-from-drawings, separate-parts, triangle-budget, uv-unwrapping
turn: 28
tags: tree, tall, nature, wood, leaves, wind, spring, autumn, winter, stylized, low-poly
---

## Parts

1. **Drawing.** Every side of the tree, drawn first. The drawings were made with AI.
   ![Front](references/front.webp "drawing") ![Right](references/right.webp "drawing") ![Back](references/back.webp "drawing") ![Left](references/left.webp "drawing") ![Top](references/top.webp "drawing")
2. **Trunk and roots.** A thin white trunk, slightly bent, on four small roots.
   ![The parts](stages/parts.webp)
3. **Branches.** Five thin branches, short enough to stay inside the leaves.
   ![The parts](stages/parts.webp)
4. **Small details.** A knot hole. The dark marks around the trunk are painted, not modeled.
   ![The parts](stages/parts.webp)
5. **Leaf shapes.** Five balls and two on top, with a lot of the white trunk left free.
   ![The parts](stages/parts.webp)
6. **All 18 parts.** Each one is its own shape. In the finished model, the wood is one object and the leaves are another.
   ![The parts](stages/parts.webp)
7. **UVs.** The wood is laid flat in strips that follow every bend. The squares have the same size everywhere, so the bark is never stretched.
   ![The UV layout](uv.svg)
8. **Bark.** White bark with thin dark marks, all in one picture. The lines are equally thin on every part.
   ![The wood picture](textures/birch-wood.webp)
9. **Leaves in the wind.** Small cards with a picture of a leaf bunch cover the balls. The picture is grey: a small program adds the color, dark below and bright on top. It also moves the whole tree in a soft wind.
   ![The finished tree](cover.webp)
10. **Four seasons.** Yellow tassels in spring, golden leaves in autumn, a white tree in the snow in winter. Pick a season.
   ![Spring](stages/spring.webp) ![Autumn](stages/autumn.webp) ![Winter](stages/winter.webp)

## Reference

These reference drawings were made with AI. The sheets for the other seasons are here too. The design is our own.

The style was inspired by:

- [Low-poly forest collection on Pinterest](https://www.pinterest.com/pin/748371663080121317/)
- [Stylized trees in many shapes on Pinterest](https://www.pinterest.com/pin/1115274295222050780/)
