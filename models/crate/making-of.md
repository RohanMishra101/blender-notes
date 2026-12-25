# How the crate was made

A stylized wooden crate for games, made in Blender 5.2.
Last updated: 23 December 2026, after rebuilding the inner box from planks.

![The textured crate, front and back](making_of/textured.jpg)

## Where it is now

| Step | What | Status |
|---|---|---|
| 1 | Low-poly model | Done |
| 2 | UV unwrap | Done |
| 3 | High-poly copy: sculpt grain, cracks and dents | Skipped for now |
| 4 | Bake the detail into maps | Done |
| 5 | Color and shadows | Done |
| 6 | Export the model to Godot | Next |

## The model in numbers

| | |
|---|---|
| Triangles | 1,542 (guideline: 300 to 1,500) |
| Size | 0.656 x 0.658 x 0.589 m |
| Origin | Bottom center, on the floor |
| Editable parts | 75 |
| Materials | 1 on `crate`, using 3 images |
| UV map | 1 map, 123 pieces, planned for a 2048 px image |

## The two crates in the file

| Collection | What it is | Use it for |
|---|---|---|
| `my_crate` | 75 separate parts with live bevels | Changing a board or nail |
| `crate_final` | One joined object, `crate` | Unwrapping, painting, the game |

Show one at a time. A change in `my_crate` does not reach `crate`: the joined crate has to be made again, and then unwrapped again.

## Step 1: Low-poly model

1. **References.** Drawings of every side, in `references/`. Two drawings did not agree about the top front rail, so the right view was corrected to match the front view.
2. **Front frame, by hand.** Each board is its own box, with a few loop cuts moved to make it look uneven. The top rail has a split end.
3. **The other three frames.** Made the same way. The ends of the boards are hidden inside other boards, so no gaps or flickering show.
4. **Inner box.** One plain box behind the frames. Later replaced by planks, see below.
5. **Braces, lid, nails and splinter.** One diagonal brace on the front and one on the back, four lid boards, 31 nails (one bent) and a splinter on the back right corner.
6. **Bevels.** 22 boards have a 6 mm bevel with 1 segment, only on edges people see. The inner box, nails and splinter stay sharp.
7. **Joining.** A copy of all the parts became one object, and the faces hidden inside the wood were deleted. That took it from 1,682 to 1,402 triangles.
8. **Planks instead of the box.** The flat box looked static, so it became 20 real planks: 4 on each side and 4 on top. Each sits at a slightly different depth and tilt, the gaps are uneven, and four planks have a broken edge. The old box is now a smaller dark core that closes the gaps from behind. This added 140 triangles.

### Plain colors

![The crate with plain colors](making_of/plain_colors.jpg)

These were the first colors. The separate parts in `my_crate` still use them; `crate` now has textures.

| Material | Hex | Where |
|---|---|---|
| `wood` | `#B9804A` | Frame, lid, braces, splinter |
| `wood_dark` | `#7A4B2A` | Inner box |
| `metal` | `#8A8D91` | Nails |
| `wood_light` | `#DDB27C` | Inside the split ends of the top front rail and the right lid board |

The braces started as `wood_dark` and were changed to `wood`, because they disappeared against the box. View Transform is set to Standard so the colors look close to their hex codes.

## Step 2: UV unwrap

Unwrapping lays the surface flat so an image can fit on it, like opening a cardboard box.

![The UV layout](making_of/uv_layout.png)

**How it was cut**

- **Boards:** each long strip of sides stays in one piece where possible. The ends are cut off as small pieces.
- **Boards that wrap all the way around:** one extra cut along the length, placed on the less visible side.
- **Split ends:** the pale broken faces are separate pieces.
- **Planks:** the front and its two long sides are one strip. Broken edges are separate pieces.
- **Dark core:** six small squares, because only slivers of it show.
- **Nails:** each is one small flower shape. The bent nail is cut at its sharp corners.

**How it was laid out**

- The wood grain runs left to right in the image for every board, so grain can be painted in one direction.
- Everything you can see has the same sharpness, also the nails. At first the nails had twice as much and were stretched. That was fixed on 25 December 2026 with `nail_uvs.py` and `nail_bake.py` in `making_of`; the boards did not move.
- Pieces are 16 px apart on a 2048 px image, so colors do not leak between them.

**Checks**

| Check | Result |
|---|---|
| Overlapping pieces | None |
| Flipped faces | None |
| Average stretch | 1.01 (1.00 is perfect) |
| Surface stretched by more than 20% | 1% |
| Image space used | 61% |

A checker image shows problems quickly. The squares should look square and be the same size on every board. The arrows show the grain direction.

![The checker test](making_of/uv_checker.jpg)

### Do it by hand on another prop

1. Select the object, press `Tab`, then `2` for edge select.
2. Select the edges to cut. Right-click and choose **Mark Seam**.
3. Press `A` to select everything, then `U` and choose **Unwrap Minimum Stretch**.
4. Open the **UV Editing** workspace to see the pieces.
5. In the UV editor, press `A`, then use **UV > Average Islands Scale** so all the pieces have the same sharpness.
6. Use **UV > Pack Islands** to fit them in the square. Turn **Rotate** off to keep the grain direction.
7. Put a checker image on the object and look for stretched squares.

## The look we are aiming for

![Bright honey with planks](making_of/style_chosen.jpg)

Chosen on 23 December 2026: **chunky and stylized, Bright honey**, with straight gaps that make the inner box look like planks. This was the preview we worked from.

| Part | Hex |
|---|---|
| Frame, lid, braces, splinter | `#DDA35A` |
| Inner box | `#9C6433` |
| Nails | `#6F7378` |
| Inside the split ends | `#F3D094` |

- The inner box has 3 gaps per side, which makes 4 horizontal planks. Each has its own grain and shade.
- In this preview the planks were only drawn on. They are now real geometry, with slightly uneven gaps.
- Other styles we compared: [chunky](making_of/style_chunky.jpg), [realistic](making_of/style_realistic.jpg) and [six chunky variations](making_of/style_chunky_variations.jpg).

## Steps 3 to 5: Textures

The wood grain and knots follow the UV pieces. They are baked, with soft shadows, into three images in `textures/`. Each is 2048 x 2048 px.

| Image | What it does |
|---|---|
| `crate_basecolor.png` | The color, with soft shadows painted in |
| `crate_normal.png` | Fake depth for the grain |
| `crate_roughness_metallic.png` | Green is roughness, blue is metallic |

- The first version had pale worn edges and fake rounded edges. They showed up as white lines and dashes in the gaps and corners, so both were removed.
- `crate` uses one material, `crate_textured`, so a game can draw it in one go.
- The color image can be painted over by hand in Blender or Krita.
- Checked with a glTF export from Blender: 1,542 triangles and all three images came through. Not opened in Godot yet.
- To add sculpted detail later, keep the same UVs and bake over these images.

## Lessons

- A drawn-on gap looks flat because it cannot catch light. Use real geometry for big shapes, and images for small detail like grain.
- Bury board ends inside other boards. Two surfaces in the same place flicker.
- Bevel only the edges people see. Every bevel costs triangles.
- Finish the shape before unwrapping. A shape change can mean unwrapping again.
- Put cuts where people look least: inside corners, backs and undersides.
- If the file changed on disk while Blender was open, use **File > Revert** before saving.
