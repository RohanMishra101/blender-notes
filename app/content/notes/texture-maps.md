---
title: Texture maps
phase: 4
date: 2026-12-23
tags: PBR, base color, normal map, roughness, metallic, texture, crate
summary: Each image tells the light something different about the surface.
---

## The idea
One color is not enough to make wood look like wood and a nail look like metal. A game material uses several images, called maps. Each one answers one question about the surface. This is called PBR, physically based rendering.

![The crate's four maps](../images/crate-maps.webp)

## The maps
| Map | Question it answers | On the crate |
|---|---|---|
| Base color | What color is it? | Honey frame, brown planks, grain and knots |
| Normal | Which way does the surface point? | The carved grain lines |
| Roughness | Is it dull or shiny? | White is dull. Wood is brighter than the nails |
| Metallic | Is it metal? | Black is not metal. Only the nails are bright |

## Three things to know
- **A normal map is fake depth.** It changes how light falls, but the outline stays the same. Drawn-on plank gaps looked flat, so the crate got real planks.
- **Maps can share one image.** An image has red, green and blue channels. The crate keeps roughness in green and metallic in blue, so two maps need only one file.
- **Only color is a color.** Set the others to Non-Color, or the light will be wrong.

## How to connect them in Blender
| Image | Goes into Principled BSDF |
|---|---|
| Base color | Base Color |
| Normal | A Normal Map node, then Normal |
| Roughness and metallic | A Separate Color node: Green to Roughness, Blue to Metallic |

## Real geometry or a map?
| Use real geometry | Use a map |
|---|---|
| Big shapes and anything on the outline | Grain, scratches and small dents |
| Planks, bevels, broken ends | Knots, stains and soft shadows |

## Watch out for
- If the model turns pink, Blender cannot find the image. Keep the `textures` folder next to the `.blend`.
- Bigger is not always better. 2048 is plenty for a crate, and the site uses 1024.
