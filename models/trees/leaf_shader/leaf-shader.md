# Leaf shader

A shader is a small program on the graphics card. It decides the color and place of every leaf while you look, so leaves can move and change season without a new model.

**Status:** design 1, Soft bunches, was chosen on 2026-12-25. It is built on round tree A in Blender, with wind, and the user approved the tree and its wind on 2026-12-25. The first wood (look B) was rejected. From six new [wood looks](../round_tree_a/making_of/wood_looks.jpg) the user chose the bark of look 5 in the color of look 4, plain, without moss.

![Finished tree](../round_tree_a/making_of/finished.jpg)

[See the wind](../round_tree_a/making_of/leaf_wind.gif)

## What we built in Blender

- **Near tree: 2,611 triangles** (323 wood, 2,288 leaves). That is more than the 2,200 in the table below.
- **Light tree for far away: 412 triangles.** Clean leaf balls with the same colors, no leaf cards.
- **Two crossed cards per bunch.** In Blender the cards cannot turn to the camera. On the web they can, so one card per bunch may be enough there.
- **The sun direction is a setting in the shader.** Blender lights do not change the leaves.
- **Greener top** (2026-12-25): the top color was yellow-green, now it is a fresh green.
- **Soft wind** on the whole tree: it leans slowly, a wave rolls through the leaves, and every bunch flutters a little. It repeats after 240 frames (10 seconds). Settings are in the Soft wind modifier: Sway, Wave, Flutter, Wind speed.
- The wind modifier works in Blender only. The web needs the same movement in its own shader.
- Speed with many trees is not tested yet. To make it lighter: one card per bunch on the web, smaller images, and the light tree for the distance.

## The four designs

![Leaf shader designs](leaf_shader_designs.jpg)

| | Design | How it works | Triangles for the whole tree, about |
|---|---|---|---|
| **1** | Soft bunches | Flat cards with a leaf bunch image. They always turn to the camera | 2,200 |
| **2** | Roof leaves | Single leaves that lie over each other like roof tiles | 4,200 |
| **3** | Chunky bunches | Like 1, with fewer, bigger bunches and cut leaves. Light in clear steps | 1,700 |
| **4** | Clean faces | No leaf images. Only color, light and wind on the low-poly balls | 930 |

The leaf balls stay under the leaves in every design. They fill the gaps with dark green. The numbers can come down later. The old plan was 1,050 for a near tree, so 1, 2 and 3 need a new limit. Far away trees use the light version.

## What the shader does, in this order

1. **Color by height:** dark green below, yellow-green on top.
2. **Small differences:** every bunch is a little lighter or darker.
3. **Sun:** the sun side is brighter. The light comes from the round leaf ball and not from the flat card, so the cards do not look like paper.
4. **Shade between the balls:** darker where two balls meet.
5. **Leaf image:** its shape cuts the card, its grey values add the leaf shading.
6. **Wind:** bunches sway slowly, and each one at its own moment. The trunk stays still.

## Settings we can change

Bottom, middle and top color, amount of difference, sun strength, light steps, leaf size, wind strength and wind speed. Spring and autumn need only new colors. Winter hides the leaves.

## Leaf images

In [images/](images/), 1024 px with a transparent background, drawn by [leaf_images.py](making_of/leaf_images.py). They are grey on purpose: one image works for every season.

For spring there are two more: `blossom_clump.png` (a bunch of ten flowers) and `blossom_single.png` (one flower, used in the drawing), drawn by [blossom_images.py](making_of/blossom_images.py). The spring drawing is approved and the body is built with UVs. It uses the leaf shader with spring colors, and a Blossom shader made the same way: the grey values of the picture choose between shade, blossom, light and flower middle. Built by `round_tree_a/spring/making_of/shade_spring.py`.

Three more are for the other trees, drawn by [pine_palm_images.py](making_of/pine_palm_images.py): `needle_clump.png` (pines), `palm_leaf.png` (palms) and `tassel.png` (spring tassels on the oak, poplar and birch). The finished models use them with the same leaf shader.

**Autumn:** the shader has two more colors, First group and Second group. The face attribute `group` (0, 1 or 2) decides which bunches get them. Fallen leaves use the same shader with their own colors. **Snow** has a small shader of its own: three colors by how much a face looks at the sun, no picture.

## Order of work

- [x] Design chosen: 1, Soft bunches
- [x] Shader in Blender on round tree A, with wind
- [x] Your OK on the tree and the wind (2026-12-25)
- [x] Reference drawing of the tree updated: no leaf fans, new leaves
- [ ] Same shader for the web planet, tested with many trees for speed
