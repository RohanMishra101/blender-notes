---
title: Ball branch tree
date: 2026-12-26
group: Round trees
about: An open tree with a separate ball of leaves on every branch, so the sky shows through.
tools: Shader nodes, Geometry nodes, Join, UV Unwrap, Bake
shortcuts: Ctrl+J, U, Shift+N
bevels: No, every face is flat
notes: modeling-from-drawings, separate-parts, triangle-budget, uv-unwrapping
turn: 28
tags: tree, round, nature, wood, leaves, wind, spring, autumn, winter, stylized, low-poly
---

## Parts

1. **Drawing.** Every side of the tree, drawn first. The drawings were made with AI.
   ![Front](references/front.webp "drawing") ![Right](references/right.webp "drawing") ![Back](references/back.webp "drawing") ![Left](references/left.webp "drawing") ![Top](references/top.webp "drawing")
2. **Trunk and roots.** A tall, slightly bent trunk on four roots.
   ![The parts](stages/parts.webp)
3. **Branches.** Six branches grow to all sides at different heights. Each one ends inside its own ball.
   ![The parts](stages/parts.webp)
4. **Small details.** A broken branch and a knot hole make the lower trunk less plain.
   ![The parts](stages/parts.webp)
5. **Leaf shapes.** Seven big balls, and a small one pressed into each of them. The small ones break the round outline.
   ![The parts](stages/parts.webp)
6. **All 27 parts.** Each one is its own shape. In the finished model, the wood is one object and the leaves are another.
   ![The parts](stages/parts.webp)
7. **UVs.** The wood is laid flat in strips that follow every bend. The squares have the same size everywhere, so the bark is never stretched.
   ![The UV layout](uv.svg)
8. **Bark.** One picture with thin, uneven cracks that follow the wood. Broken wood is light.
   ![The wood picture](textures/ball-branch-tree-wood.webp)
9. **Leaves in the wind.** Small cards with a picture of a leaf bunch cover the balls. The picture is grey: a small program adds the color, dark below and bright on top. It also moves the whole tree in a soft wind.
   ![The finished tree](cover.webp)
10. **Four seasons.** White blossoms in spring, deep red and orange in autumn, snow on every branch in winter. Pick a season.
   ![Spring](stages/spring.webp) ![Autumn](stages/autumn.webp) ![Winter](stages/winter.webp)

## Reference

These reference drawings were made with AI. The sheets for the other seasons are here too. The design is our own.

The style was inspired by:

- [Low-poly forest collection on Pinterest](https://www.pinterest.com/pin/748371663080121317/)
- [Stylized trees in many shapes on Pinterest](https://www.pinterest.com/pin/1115274295222050780/)
