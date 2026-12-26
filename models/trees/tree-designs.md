# Tree designs for the planet

Seven kinds of trees. First every tree got its drawings, in every season. Then all models were built from them. All of them are our own designs, based on the [references](references/links.md).

**Now:** all 28 trees are built in all their seasons (66 models, 2026-12-26). They wait for your review. See [all finished models](#all-finished-models) and [all drawings](#all-drawings).

## What they all share

- **Our own design.** References give the style only: flat faces, simple shapes, colors. No tree may closely match one in a reference. Compare them before showing a design.
- **Flat faces.** You can see every face. Nothing is smoothed.
- **Few, big shapes.** Leaves are balls, cones or layers, never single small leaves. Only the palms have leaf shapes.
- **Lighter toward the top.** Dark green below, yellow-green on top.
- **Red-brown wood.** Dead trees are grey, birch is white.
- **Every tree has a wide foot**, so it looks rooted in the ground.
- **Real size in meters**, next to a person of 1.7 m in every picture.
- **One set of images per tree**, shared by all its copies. Cracks and leaf strokes are painted lines, so the colors cannot sit on the mesh alone.

The triangle numbers are limits for the final models. The planet has room for about 100 trees at 500 triangles each.

## Round tree

**Where:** Forest and meadow. This is the tree we will use most.

![Round tree designs](designs/round.jpg)

| | Design | Shape | Triangles, at most |
|---|---|---|---|
| **A** | Classic | Short trunk, two branches, one big ball with four around it | 1,050 (far away: 400) |
| **B** | Ball branches | Open tree with a separate ball on every branch | 600 |
| **C** | Leaning | Bent trunk with two balls. Good at the lake shore | 300 |
| **D** | Old oak | Thick trunk with roots and a wide, flat crown. The big lone tree in the meadow | 900 |

## Round tree A: Classic

We build this one first. It is the most common tree, and it sets the look for all the others.

![Round tree A reference sheet](round_tree_a/references/round_tree_a_sheet.jpg)

The single views are in [round_tree_a/references](round_tree_a/references/). For the colors, see the early [colored preview](designs/round-a-sheet.jpg). It does not show the new details.

| | |
|---|---|
| Size | 4.6 m tall, 4.1 m wide, 3.7 m deep, with the leaves |
| Triangles | 2,611 with the shader leaves (wood 323, leaves 2,288). The first plan was 1,050. The crate has 1,542 |
| Far away | A light version with 412 triangles, for the forest in the distance |
| Wood | Trunk, 5 roots, 2 branches, 1 broken branch, 1 twig, a knot hole |
| Leaves | 5 balls, 7 leaf masses in the gaps, leaves on the twig. Real leaves come from the [leaf shader](leaf_shader/leaf-shader.md) |
| Teaches | Taper, building a natural shape from simple balls, and adding character without losing the simple shape |

### Seasons

Approved 2026-12-25. Every leafy tree gets four looks. The summer tree is built first, and the others come from it.

![Round tree A in four seasons](designs/season.jpg)

| Season | What changes | Work |
|---|---|---|
| Spring | Light, fresh green with pink blossoms | Same tree, new colors, blossoms added |
| Summer | The normal tree | Built first |
| Autumn | Orange and red-brown, fallen leaves on the ground | Same tree, new colors, leaves added |
| Winter | No leaves. More branches, with snow on them and around the foot | Same trunk, new branches and snow |

![Finished summer tree](round_tree_a/making_of/finished.jpg)

**Steps.** After the drawing is approved, the whole model is built in one go.

- [x] Design chosen
- [x] Reference drawing approved (2026-12-25)
- [x] 1. Trunk with a wide foot
- [x] 2. Five roots
- [x] 3. Two branches
- [x] 4. Broken branch and twig
- [x] 5. Big ball on top
- [x] 6. Four smaller balls
- [x] 7. Leaf masses in the gaps
- [x] 8. Leaf fans and twig leaves. The fans were removed again on 2026-12-25: the user did not like them
- [x] 9. Knot hole. The loose bark plates were removed on 2026-12-25: the user did not like them
- [x] 10. Remove hidden faces, also where the root undersides overlap below the trunk
- [x] 11. Colors. The first texture was rejected (blurry cracks, muddy wood), and so was the barrel wood. The leaves now use the [leaf shader](leaf_shader/leaf-shader.md), design 1, Soft bunches. From six new [wood looks](round_tree_a/making_of/wood_looks.jpg) the choice is the bark of look 5 in the color of look 4, plain, without moss (look 8 in `wood_looks_paint.py`)
- [x] 12. Final check: the wood passes, the leaves were checked by eye from all sides
- [x] 13. Light version for far away
- [x] Your OK on the finished summer tree and its soft wind (2026-12-25)
- [x] Reference drawing updated from the finished model: no leaf fans, soft bunches
- [x] 14. Spring: [reference drawing](round_tree_a/spring/references/round_tree_a_spring_sheet.jpg) approved on 2026-12-25. [Body](round_tree_a/spring/making_of/body.jpg) and [UV maps](round_tree_a/spring/making_of/uv_maps.jpg) are done in `round_tree_a/spring/round_tree_a_spring.blend`: 2,658 triangles near, 400 far away. The look is taken from the summer tree: leaf shader in spring green, a blossom shader made the same way, and the same bark ([finished tree](round_tree_a/spring/making_of/finished.jpg)). Approved on 2026-12-25
- [x] Bark painted again (2026-12-25): the lines across the trunk were too thick and looked stretched. [Before and after](round_tree_a/making_of/bark_even_lines.jpg)
- [x] 15. Autumn: [drawing](round_tree_a/autumn/references/round_tree_a_autumn_sheet.jpg) approved and built on 2026-12-26 in `round_tree_a/autumn/round_tree_a_autumn.blend`: 2,568 triangles near, 340 far away. Same leaves and bark as summer, with orange, gold and red in the leaf shader, 40 fallen leaves and 5 leaf heaps ([finished tree](round_tree_a/autumn/making_of/finished.jpg))
- [x] 16. Winter: [drawing](round_tree_a/winter/references/round_tree_a_winter_sheet.jpg) approved and built on 2026-12-26 in `round_tree_a/winter/round_tree_a_winter.blend`: 1,215 triangles near, 556 far away. New branches with the same bark, and snow with its own small shader ([finished tree](round_tree_a/winter/making_of/finished.jpg)). The snow lumps in the forks were left out: they looked like blocks stuck on the trunk
- [x] Your OK on the finished autumn and winter trees (2026-12-26)

**It is good when:** it looks different from every side, it reads as a tree in solid black, and no ball looks like a perfect ball.

## All finished models

![All finished trees](designs/all_trees_built.jpg)

Every file holds the near tree and a far-away version. A picture from all sides is in `making_of/finished.jpg` next to each file. The seasons share the summer wood and its image when the wood is the same.

**Round trees**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Classic | [summer](round_tree_a/round_tree_a.blend) 2,611 / 412, [spring](round_tree_a/spring/round_tree_a_spring.blend) 2,658 / 400, [autumn](round_tree_a/autumn/round_tree_a_autumn.blend) 2,568 / 340, [winter](round_tree_a/winter/round_tree_a_winter.blend) 1,215 / 556 |
| B Ball branches | [summer](round_tree_b/round_tree_b.blend) 2,520 / 555, [spring](round_tree_b/spring/round_tree_b_spring.blend) 2,688 / 660, [autumn](round_tree_b/autumn/round_tree_b_autumn.blend) 2,616 / 555, [winter](round_tree_b/winter/round_tree_b_winter.blend) 2,067 / 1,230 |
| C Leaning | [summer](round_tree_c/round_tree_c.blend) 1,247 / 343, [spring](round_tree_c/spring/round_tree_c_spring.blend) 1,419 / 418, [autumn](round_tree_c/autumn/round_tree_c_autumn.blend) 1,335 / 343, [winter](round_tree_c/winter/round_tree_c_winter.blend) 1,240 / 686 |
| D Old oak | [summer](round_tree_d/round_tree_d.blend) 2,387 / 961, [spring](round_tree_d/spring/round_tree_d_spring.blend) 2,627 / 961, [autumn](round_tree_d/autumn/round_tree_d_autumn.blend) 2,531 / 961, [winter](round_tree_d/winter/round_tree_d_winter.blend) 2,650 / 1,329 |

**Tall thin trees**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Stacked balls | [summer](tall_tree_a/tall_tree_a.blend) 2,705 / 406, [spring](tall_tree_a/spring/tall_tree_a_spring.blend) 2,853 / 481, [autumn](tall_tree_a/autumn/tall_tree_a_autumn.blend) 2,789 / 406, [winter](tall_tree_a/winter/tall_tree_a_winter.blend) 1,755 / 1,167 |
| B Cypress | [summer](tall_tree_b/tall_tree_b.blend) 1,310 / 344, [snow](tall_tree_b/snow/tall_tree_b_snow.blend) 2,011 / 556 |
| C Poplar | [summer](tall_tree_c/tall_tree_c.blend) 1,472 / 485, [spring](tall_tree_c/spring/tall_tree_c_spring.blend) 1,664 / 485, [autumn](tall_tree_c/autumn/tall_tree_c_autumn.blend) 1,564 / 485, [winter](tall_tree_c/winter/tall_tree_c_winter.blend) 1,107 / 586 |
| D Birch | [summer](tall_tree_d/tall_tree_d.blend) 1,703 / 370, [spring](tall_tree_d/spring/tall_tree_d_spring.blend) 1,871 / 370, [autumn](tall_tree_d/autumn/tall_tree_d_autumn.blend) 1,783 / 370, [winter](tall_tree_d/winter/tall_tree_d_winter.blend) 1,200 / 744 |

**Pine trees**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Soft layers | [summer](pine_tree_a/pine_tree_a.blend) 2,825 / 619, [snow](pine_tree_a/snow/pine_tree_a_snow.blend) 3,251 / 1,323 |
| B Windswept | [summer](pine_tree_b/pine_tree_b.blend) 1,554 / 470, [snow](pine_tree_b/snow/pine_tree_b_snow.blend) 2,185 / 974 |
| C Cloud pine | [summer](pine_tree_c/pine_tree_c.blend) 2,491 / 548, [snow](pine_tree_c/snow/pine_tree_c_snow.blend) 3,077 / 1,101 |
| D Young pine | [summer](pine_tree_d/pine_tree_d.blend) 1,403 / 368, [snow](pine_tree_d/snow/pine_tree_d_snow.blend) 1,744 / 784 |

**Palm trees**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Curved | [summer](palm_tree_a/palm_tree_a.blend) 1,601 / 342 |
| B Straight | [summer](palm_tree_b/palm_tree_b.blend) 1,933 / 400 |
| C Twins | [summer](palm_tree_c/palm_tree_c.blend) 2,713 / 528 |
| D Short | [summer](palm_tree_d/palm_tree_d.blend) 1,454 / 395 |

**Dead trees**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Forked | [summer](dead_tree_a/dead_tree_a.blend) 534 / 344, [snow](dead_tree_a/snow/dead_tree_a_snow.blend) 1,111 / 670 |
| B Snapped | [summer](dead_tree_b/dead_tree_b.blend) 675 / 324, [snow](dead_tree_b/snow/dead_tree_b_snow.blend) 1,121 / 576 |
| C Twisted | [summer](dead_tree_c/dead_tree_c.blend) 501 / 362, [snow](dead_tree_c/snow/dead_tree_c_snow.blend) 1,165 / 723 |
| D Hollow | [summer](dead_tree_d/dead_tree_d.blend) 620 / 316, [snow](dead_tree_d/snow/dead_tree_d_snow.blend) 1,097 / 614 |

**Stumps**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Clean cut | [summer](stump_a/stump_a.blend) 415 / 216, [snow](stump_a/snow/stump_a_snow.blend) 734 / 449 |
| B Broken | [summer](stump_b/stump_b.blend) 321 / 208, [snow](stump_b/snow/stump_b_snow.blend) 575 / 412 |
| C Big roots | [summer](stump_c/stump_c.blend) 591 / 303, [snow](stump_c/snow/stump_c_snow.blend) 1,134 / 560 |
| D Mossy | [summer](stump_d/stump_d.blend) 382 / 190, [snow](stump_d/snow/stump_d_snow.blend) 632 / 406 |

**Fallen logs**

| Tree | Model files, with triangles near / far away |
|---|---|
| A Plain | [summer](log_a/log_a.blend) 291 / 155, [snow](log_a/snow/log_a_snow.blend) 384 / 204 |
| B Hollow | [summer](log_b/log_b.blend) 385 / 135, [snow](log_b/snow/log_b_snow.blend) 451 / 161 |
| C Mossy | [summer](log_c/log_c.blend) 438 / 143, [snow](log_c/snow/log_c_snow.blend) 535 / 192 |
| D Broken in two | [summer](log_d/log_d.blend) 386 / 199, [snow](log_d/snow/log_d_snow.blend) 508 / 251 |

**Your review**

- [ ] Round trees B, C, D
- [ ] Tall thin trees
- [ ] Pine trees
- [ ] Palm trees
- [ ] Dead trees
- [ ] Stumps
- [ ] Fallen logs

## All drawings

![All trees](designs/all_trees.jpg)

Every link opens a full sheet. The single views are in the same folder. Leafy trees have four seasons. Pines, the cypress, dead trees, stumps and logs have summer and snow. Palms have summer only, because they grow on the warm beach.

**Round trees**

| Tree | Drawings |
|---|---|
| A Classic | [summer](round_tree_a/references/round_tree_a_sheet.jpg), [spring](round_tree_a/spring/references/round_tree_a_spring_sheet.jpg), [autumn](round_tree_a/autumn/references/round_tree_a_autumn_sheet.jpg), [winter](round_tree_a/winter/references/round_tree_a_winter_sheet.jpg) |
| B Ball branches | [summer](round_tree_b/references/round_tree_b_sheet.jpg), [spring](round_tree_b/spring/references/round_tree_b_spring_sheet.jpg), [autumn](round_tree_b/autumn/references/round_tree_b_autumn_sheet.jpg), [winter](round_tree_b/winter/references/round_tree_b_winter_sheet.jpg) |
| C Leaning | [summer](round_tree_c/references/round_tree_c_sheet.jpg), [spring](round_tree_c/spring/references/round_tree_c_spring_sheet.jpg), [autumn](round_tree_c/autumn/references/round_tree_c_autumn_sheet.jpg), [winter](round_tree_c/winter/references/round_tree_c_winter_sheet.jpg) |
| D Old oak | [summer](round_tree_d/references/round_tree_d_sheet.jpg), [spring](round_tree_d/spring/references/round_tree_d_spring_sheet.jpg), [autumn](round_tree_d/autumn/references/round_tree_d_autumn_sheet.jpg), [winter](round_tree_d/winter/references/round_tree_d_winter_sheet.jpg) |

**Tall thin trees**

| Tree | Drawings |
|---|---|
| A Stacked balls | [summer](tall_tree_a/references/tall_tree_a_sheet.jpg), [spring](tall_tree_a/spring/references/tall_tree_a_spring_sheet.jpg), [autumn](tall_tree_a/autumn/references/tall_tree_a_autumn_sheet.jpg), [winter](tall_tree_a/winter/references/tall_tree_a_winter_sheet.jpg) |
| B Cypress | [summer](tall_tree_b/references/tall_tree_b_sheet.jpg), [snow](tall_tree_b/snow/references/tall_tree_b_snow_sheet.jpg) |
| C Poplar | [summer](tall_tree_c/references/tall_tree_c_sheet.jpg), [spring](tall_tree_c/spring/references/tall_tree_c_spring_sheet.jpg), [autumn](tall_tree_c/autumn/references/tall_tree_c_autumn_sheet.jpg), [winter](tall_tree_c/winter/references/tall_tree_c_winter_sheet.jpg) |
| D Birch | [summer](tall_tree_d/references/tall_tree_d_sheet.jpg), [spring](tall_tree_d/spring/references/tall_tree_d_spring_sheet.jpg), [autumn](tall_tree_d/autumn/references/tall_tree_d_autumn_sheet.jpg), [winter](tall_tree_d/winter/references/tall_tree_d_winter_sheet.jpg) |

**Pine trees**

| Tree | Drawings |
|---|---|
| A Soft layers | [summer](pine_tree_a/references/pine_tree_a_sheet.jpg), [snow](pine_tree_a/snow/references/pine_tree_a_snow_sheet.jpg) |
| B Windswept | [summer](pine_tree_b/references/pine_tree_b_sheet.jpg), [snow](pine_tree_b/snow/references/pine_tree_b_snow_sheet.jpg) |
| C Cloud pine | [summer](pine_tree_c/references/pine_tree_c_sheet.jpg), [snow](pine_tree_c/snow/references/pine_tree_c_snow_sheet.jpg) |
| D Young pine | [summer](pine_tree_d/references/pine_tree_d_sheet.jpg), [snow](pine_tree_d/snow/references/pine_tree_d_snow_sheet.jpg) |

**Palm trees**

| Tree | Drawings |
|---|---|
| A Curved | [summer](palm_tree_a/references/palm_tree_a_sheet.jpg) |
| B Straight | [summer](palm_tree_b/references/palm_tree_b_sheet.jpg) |
| C Twins | [summer](palm_tree_c/references/palm_tree_c_sheet.jpg) |
| D Short | [summer](palm_tree_d/references/palm_tree_d_sheet.jpg) |

**Dead trees**

| Tree | Drawings |
|---|---|
| A Forked | [summer](dead_tree_a/references/dead_tree_a_sheet.jpg), [snow](dead_tree_a/snow/references/dead_tree_a_snow_sheet.jpg) |
| B Snapped | [summer](dead_tree_b/references/dead_tree_b_sheet.jpg), [snow](dead_tree_b/snow/references/dead_tree_b_snow_sheet.jpg) |
| C Twisted | [summer](dead_tree_c/references/dead_tree_c_sheet.jpg), [snow](dead_tree_c/snow/references/dead_tree_c_snow_sheet.jpg) |
| D Hollow | [summer](dead_tree_d/references/dead_tree_d_sheet.jpg), [snow](dead_tree_d/snow/references/dead_tree_d_snow_sheet.jpg) |

**Stumps**

| Tree | Drawings |
|---|---|
| A Clean cut | [summer](stump_a/references/stump_a_sheet.jpg), [snow](stump_a/snow/references/stump_a_snow_sheet.jpg) |
| B Broken | [summer](stump_b/references/stump_b_sheet.jpg), [snow](stump_b/snow/references/stump_b_snow_sheet.jpg) |
| C Big roots | [summer](stump_c/references/stump_c_sheet.jpg), [snow](stump_c/snow/references/stump_c_snow_sheet.jpg) |
| D Mossy | [summer](stump_d/references/stump_d_sheet.jpg), [snow](stump_d/snow/references/stump_d_snow_sheet.jpg) |

**Fallen logs**

| Tree | Drawings |
|---|---|
| A Plain | [summer](log_a/references/log_a_sheet.jpg), [snow](log_a/snow/references/log_a_snow_sheet.jpg) |
| B Hollow | [summer](log_b/references/log_b_sheet.jpg), [snow](log_b/snow/references/log_b_snow_sheet.jpg) |
| C Mossy | [summer](log_c/references/log_c_sheet.jpg), [snow](log_c/snow/references/log_c_snow_sheet.jpg) |
| D Broken in two | [summer](log_d/references/log_d_sheet.jpg), [snow](log_d/snow/references/log_d_snow_sheet.jpg) |

The drawings are made by [tree_sheets.py](making_of/tree_sheets.py) from the shapes in [tree_recipes.py](making_of/tree_recipes.py), so the models are built from the same shapes.

**How they are built:** [export_shape.py](making_of/export_shape.py) saves an approved shape and [build_tree.py](making_of/build_tree.py) builds leaves, wood, snow, wind and the far-away version from it. [paint_wood.py](making_of/paint_wood.py) paints the bark. [check_tree.py](making_of/check_tree.py) and [check_backs.py](making_of/check_backs.py) check the result. Each one takes its look from the summer round tree A: leaf shader, soft bunches, plain bark and soft wind.
