---
title: Build from separate parts
phase: 1
date: 2026-12-23
tags: workflow, modeling, join, crate
summary: Model planks as planks. Join them only at the end.
---

## The idea
Build a model the way the real thing is built. A crate is a box with planks nailed to it, so each plank is its own mesh. The parts can overlap. They do not need to be connected.

![The crate pulled apart into its boards, box and nails](../images/crate-parts.webp)

## Separate part or extrude?
| Use a separate part when | Extrude when |
|---|---|
| The real object has separate pieces | The real object is one solid piece |
| You want to move or copy it alone | The surface must flow without a break |
| Crate boards, nails, a pan's handle | A bottle, a mushroom, a character |

## The order that worked
1. The bottom rail, to set the width and style
2. Posts and top rails
3. The inner box
4. Diagonal braces
5. Lid boards
6. Nails and the splinter
7. Bevels
8. One joined copy for the game

## Copy instead of starting again
- `Shift+D` makes a normal copy. Change it freely.
- `Alt+D` makes a linked copy. Edit one and they all change. The crate's 30 straight nails share one mesh this way.

## Is it fine for games?
Yes. Joined into one object with one material, the crate can be drawn in a single draw call, even though its parts are not connected.
