---
title: Finishing a prop for a game
phase: 1
date: 2026-12-23
tags: workflow, join, origin, export, crate
summary: Keep the editable parts, and make one clean joined copy for the game.
---

## The idea
You need two versions: parts you can still change, and one clean mesh for the game.

In `crate.blend`:

| Collection | What it holds |
|---|---|
| `my_crate` | The 55 separate parts with live Bevel modifiers. Hidden. |
| `crate_final` | One joined object named `crate`. This is the one to export. |

## How to do it
1. Select all the parts and copy them with `Shift+D`. Move the copies to a new collection.
2. Choose Object, Convert, Mesh. This applies the modifiers.
3. Join the copies with `Ctrl+J`.
4. Delete the faces that are hidden inside other parts.
5. Put the origin at the bottom center, so the prop stands on the floor in the game.
6. Check that the scale is 1, 1, 1 and give it a real name.

If you change a part later, make the joined copy again.

## Why the bottom center?
The game places a prop by its origin. With the origin at the bottom center, putting the crate at floor height makes it stand on the floor. It also turns around its own middle.

## What is left for the crate
UVs, colors and textures. The plank lines and thin cracks are painted later, not modeled.
