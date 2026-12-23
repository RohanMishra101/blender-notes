---
title: Triangle budget
phase: 1
date: 2026-12-23
tags: triangles, optimization, topology, crate
summary: Spend triangles on the outline and delete the faces nobody can see.
---

## The idea
A budget is a limit you choose before you start. The plan gives a small prop 300 to 1,500 triangles. The finished crate has 1,542, a little over, because its planks are real.

## Where the crate's triangles went
| Step | Triangles |
|---|---|
| All 55 parts, no bevels | 1,344 |
| After bevels | 1,682 |
| After deleting hidden faces | 1,402 |
| After changing the inner box to real planks | 1,542 |

## How to save triangles
1. **Remove loops that do nothing.** If a loop does not change the shape, select it, press `X` and choose Dissolve Edges. Removing 2 of the 5 loops on the first rail took it from 52 to 36 triangles with almost no visible change.
2. **Delete hidden faces last.** The backs of nails and the ends of posts are inside other wood. Nobody sees them.
3. **Keep small things simple.** A nail with 6 sides is enough at this size.
4. **Bevel only the edges people see.**

## How to check
Turn on Statistics in the Overlays menu. It shows the triangle count for what is selected.

## Do not delete too early
Once hidden faces are gone, moving a board leaves a hole. Finish the shape first, and keep an editable copy.
