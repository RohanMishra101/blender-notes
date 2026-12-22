# Art Fundamentals and Stylized Art Styles

Modeling tools make shapes. This file is about deciding what your game should look like and keeping 200 assets consistent.

## 1. Shape language

Basic shapes carry feeling. Players read them before any detail.

| Shape | Feels | Use for |
|---|---|---|
| **Circle / sphere** | Friendly, soft, safe, cute | Heroes in cozy games, food, pets, mascots |
| **Square / box** | Stable, strong, reliable, heavy | Buildings, tanks, strong characters, furniture |
| **Triangle / cone** | Dangerous, fast, aggressive, sharp | Villains, weapons, spikes, hazards |

Mix them with one **dominant** shape plus a secondary one. A friendly cook is mostly round with square shoulders. A dangerous oven might be boxy with triangular flame grills.

## 2. Design principles

- **Silhouette first.** Fill the model with black (Viewport Shading → Flat, color Single, black). If you can't tell what it is, the shape is wrong, not the detail.
- **Big, medium, small.** One big main form, a few medium forms, a little small detail. Don't spread detail evenly: leave **rest areas**.
- **Straights vs curves.** Pair a straight side with a curved side for life (a bottle with a straight back and curved front).
- **Exaggeration.** Stylized means pushing on purpose: chunkier handles, thicker rims, bigger heads, oversized key features.
- **Thickness.** Make thin things thicker than real life (plates, blades, leaves, rims). Real thickness looks like paper at game distance.
- **Tapering.** Things get narrower towards the end (legs, tree trunks, horns). Pure cylinders look stiff.
- **Wobble / handmade feel.** In many stylized styles nothing is perfectly straight or symmetrical: slightly tilted planks, uneven stones.
- **Readability at the game camera.** Judge the model from the real game camera (Sizzle Shift: steep ~70° top-down, small on a phone). Top surfaces matter most there; underneath barely matters.
- **Consistent bevels.** Pick one bevel size per scale (e.g. 1–2 cm on props) and use it everywhere. Bevels catch light and make low poly look finished.
- **Detail density.** Every asset in the set should have about the same amount of detail per square meter.

## 3. Proportion

Character height is measured in **heads**.

| Style | Height in heads | Feel |
|---|---|---|
| Realistic | 7–8 | Real person |
| Heroic | 8–9 | Comic hero |
| Stylized / cartoon | 4–6 | Most stylized games |
| Chibi / super-deformed | 2–3 | Cute, mobile, cozy |

Props can use the same trick: a stylized frying pan might have a 1.5× handle and a 2× thick rim.

## 4. Color

- **Value first.** Turn the render grayscale. If the main shapes still separate, the colors work. Most color problems are value problems.
- **Limited palette.** 16–32 colors for a whole game is plenty in palette style. Fewer colors = more unity.
- **60-30-10.** 60% main color, 30% secondary, 10% accent.
- **Warm vs cool.** Warm comes forward and draws attention (food, interactables). Cool goes back (walls, floors).
- **Saturation for meaning.** Reserve the strongest saturation for things the player should notice.
- **Gradients.** A slight dark-to-light gradient (bottom to top) on large surfaces adds depth cheaply.
- **Lighting is part of the style.** Stylized games often use soft, colored ambient light and simple shadows. Always judge colors under the game's lighting, not Blender's default.

## 5. Stylized art styles to know

| Style | What it looks like | How it's made | Cost / difficulty |
|---|---|---|---|
| **Faceted low poly** | Visible flat triangles, flat shading | Flat shading, few polys, flat colors per face | Cheapest, easiest |
| **Smooth low poly** | Simple shapes, soft shading, clean bevels | Low poly + Smooth by Angle + weighted normals, palette colors | Easy; most common in indie/mobile |
| **Palette / gradient atlas** | Clean flat colors, sometimes slight gradients | UVs placed on a small palette image; one material for everything | Easy; very efficient (one material, few draw calls) |
| **Vertex color** | Like palette style but no texture | Colors painted on vertices | Easy; no UVs needed, less flexible |
| **Toon / cel shaded** | Hard light/shadow bands, often outlines | Toon shader in the engine, inverted-hull or post-process outlines | Medium; shader work |
| **Hand-painted** | Painted light, shadow and texture detail in the color map | Low poly + painted diffuse textures | Medium–hard; needs painting skill |
| **Stylized PBR** | Exaggerated shapes with real material response (roughness, metal) | Trim sheets, tileables, baked normals, PBR textures | Hard; most "AA" look |
| **Retro / PS1** | Very low poly, tiny blurry or pixel textures, wobbly | 64–128 px textures, nearest filtering, vertex jitter shader | Easy models, special shaders |
| **Voxel** | Built from cubes | Voxel editor (MagicaVoxel) or cube modeling | Easy; distinct niche |
| **Chunky / clay / toy** | Soft rounded blobby forms, toy-like | Heavy bevels, subdivision, soft materials | Medium |
| **Diorama / miniature** | Small world on a base, tilt-shift feel | Any of the above + composition and lighting | Medium |
| **Painterly / NPR** | Looks like a painting in motion | Custom shaders, brush-stroke textures | Hard; technical art |

**The styles your two games use:**

| Game | Style | Color | Lighting |
|---|---|---|---|
| **Order Up!** (Sizzle Shift) | Stylized low poly, never realistic | One shared palette texture (planned) | Cel-shaded, with an outline |
| **ChickLand** | Faceted low poly, flat shading, no bevels on the hen | Shared `palette.png` (128×128) | The game's own sun and sky |

The older Brasserie style guide for Order Up! describes realistic PBR materials and no outlines. The game's roadmap and `CLAUDE.md` replaced that with the cel-shaded look, so use the guide for its colors and mood only.

The two games treat edges differently: don't carry bevel habits from one into the other.

## 6. Make your own style guide (before every set)

One page, decided before modeling:
- **Shape language:** dominant shape and how much to exaggerate.
- **Proportions:** head count for characters; how much to thicken props.
- **Bevel size** and where bevels go.
- **Detail level:** what is modeled vs painted vs skipped.
- **Palette:** the exact color swatches (and the palette texture).
- **Budgets:** tris per asset type, texture sizes (see [02](02-sizes-scale-and-budgets.md)).
- **Normals:** flat, smooth or mixed; Smooth by Angle value.
- **Lighting and camera** you judge it under.
- **3–5 reference images** and what you take from each.

Show this page to Claude too, so its references and critiques match your game (see [04](04-working-with-claude.md)).

## 7. How to study styles (without copying)
- Collect 20–30 references per style (ArtStation, Pinterest, Sketchfab).
- For each, write down: dominant shapes, bevel size, poly density, palette, what's modeled vs textured.
- Then make **your own subject** in that style. Copy the *rules*, never the asset.
