---
title: Cutting a split end
phase: 1
date: 2026-12-23
tags: knife, connect, topology, crate
summary: A V-shaped cut makes a board look broken for about 12 triangles.
---

## The idea
A broken end changes the outline of the model, so people notice it even from far away. It is worth more than small detail on a flat surface.

## How to do it
Work in Edit Mode, in front view, with X-ray on (`Alt+Z`).

1. Add a point where the V should end: select the crossing edges, front and back, then right-click and choose Subdivide.
2. Add two points on the end of the board: select its front and back edges, then Subdivide with 2 cuts.
3. Move the points into a V. Box select, so you move the front and back together.
4. Join the inner point to each tip with `J`. Do the front, then the back.
5. Delete the two triangles and the small face between them: `X`, then Faces.
6. Close the inside: select the matching front and back edges, then press `F`.
7. Press `A`, then `Shift+N`, so all faces point outward.

## J or F?
| Key | What it does |
|---|---|
| `J` | Cuts an existing face in two |
| `F` | Makes a new face or edge |

## Where it is on the crate
The right end of the top front rail, the bottom of the back brace, and the back end of the right lid board.
