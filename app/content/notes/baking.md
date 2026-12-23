---
title: Baking
phase: 4
date: 2026-12-23
tags: bake, Cycles, texture, ambient occlusion, normal map, crate
summary: Save something slow or complicated into a simple image.
---

## The idea
Blender can work out shadows, node patterns and tiny details, but a game needs that to be fast. Baking works it out once and saves the answer into an image. The game only shows the image.

## What you can bake
| Bake | What it saves |
|---|---|
| Color | Node patterns and paint as one flat image |
| Ambient occlusion (AO) | Soft shadows where parts meet |
| Normal | Bumps, or the detail of a high-poly model |
| Roughness | Which parts are dull and which are shiny |

## Two ways to bake
1. **From the same model.** Its own materials are saved into an image. The crate was done this way.
2. **From high poly to low poly.** A detailed, sculpted copy gives its detail to the simple game model. In Blender this is called Selected to Active.

## How to do it
1. Unwrap the model. Pieces must not overlap.
2. In Render Properties, set the engine to Cycles. Baking needs it.
3. In the Shading workspace, add an Image Texture node with a new image, such as 2048 x 2048. Do this in every material on the model.
4. Click that node so it is selected. Blender bakes into the selected image. Leave it unconnected.
5. For a normal or roughness image, set Color Space to Non-Color.
6. In Render Properties, open Bake, choose the Bake Type and press Bake.
7. In the image editor, use Image > Save As. `Ctrl+S` does not save the image.

## What went wrong on the crate
![The first bake with pale edges, and the clean one](../images/crate-bake.webp)

- **Pale lines.** A "worn edge" effect was baked into the color. It also marked gaps and inside corners, where wood would not wear.
- **White dashes.** Fake rounded edges in the normal map broke up at the sharp edges.

Both effects were taken out and the images baked again. The model did not change.

## Watch out for
- **Dark lines at the seams:** the Margin is too small. It spreads color a little past each piece.
- **A black image:** the wrong image node was selected.
- **Shadows baked twice:** strong AO in the color plus real shadows in the game can look dirty.
