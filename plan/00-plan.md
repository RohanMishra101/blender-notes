# Stylized Low-Poly 3D for Games: Learning Plan

Updated 2026-12-24: you now direct, and Claude builds. The first previous version is in [archive/2026-12-22-v1/](archive/2026-12-22-v1/).

**Goal:** learn the main ideas of 3D modeling by **directing Claude**, who builds stylized low-poly models in Blender on this PC and explains each step. No online AI generators are used.

## Where you are now

Based on your old `.blend` files and your two games:

| Strength | Evidence |
|---|---|
| You can build a readable form cheaply | The car body is 888 triangles and still reads as a car |
| You know the common modifiers | Mirror, Array, Bevel, Lattice, Curve and Solidify all appear in your files |
| You can direct and critique | Your notes on the ChickLand sal tree name exact faults: leaf size, contrast, half a trunk |

| Gap | Evidence | Fixed in |
|---|---|---|
| Real-world scale | A sword 8 m long, a table lamp over 2 m, a car 6.1 m long | Phase 1 |
| Clean handover | Unapplied scale on 46 of 58 well parts and 25 of 27 ramen parts; many objects still called `Cube.035` | Phase 1 |
| Polygon control | The ramen scene is about 610,000 triangles; one egg is 213,000 | Phase 1–2 |
| Finishing in an engine | Most practice stops in Blender. The models in ChickLand today are built by scripts | Phase 2 onward |
| Rigging and animation | None in the files checked | Phase 5 |

So you can already make and judge shapes. The gap is **finishing** them, and that is what this plan trains.

## Three rules

1. **You direct, Claude builds.** You choose the look, and nothing moves on until you like it. See [04](04-working-with-claude.md).
2. **Every model teaches something.** You should be able to explain its main idea in your own words.
3. **Nothing is finished until it has been seen in Godot**, from the game's own camera.

## The six phases

Keep the order. There are no fixed weeks any more: move on when you pass the phase's "Move on when" test.

| Phase | You learn | You decide | Claude builds | You finish with |
|---|---|---|---|---|
| **1. Fundamentals and the island** | Forms, edges, shading, scale, UVs | Shapes, sizes, style | The models | 19 models on one floating island |
| **2. Color and palette set** | Palette, consistency, toon look | Colors and the style rules | Food props on one palette | 12 food props in *Order Up!* |
| **3. Modular kit** | Grids, pivots, reuse, collision | Size rules and layouts | The kit pieces | A kitchen station kit |
| **4. Sculpt and texture** | Sculpting, retopology, baking, painting | Which shapes look natural | Sculpts, light meshes, textures | 3 organic props, one painted |
| **5. Characters** | Topology that bends, rigging, animation | How the hen moves and feels | Mesh, bones, key poses | An animated hen in ChickLand |
| **6. Portfolio and shipping** | Presentation, finishing | What to show | Renders and exports | 3–5 pieces, one pack, one playable build |

### What working with AI changed

| Phase | Effect |
|---|---|
| 1 | Bigger and faster: 10 props became 19 models that form one environment. UVs, baking and texture maps were already learned on the crate |
| 2 | Easier. Unwrapping is done, so only the palette method is new |
| 3 | A good fit: exact sizes and snapping are what scripts do best |
| 4 | **Changes most.** Sculpting and painting are hand skills, and scripts are weaker at soft shapes. Learn to judge them, and expect more rounds |
| 5 | The rig is a good fit. Movement needs your eye, because scripted animation can look stiff |
| 6 | Everything must be labeled as made with AI |

---

### Phase 1: Fundamentals and the island

Do the props in this order. Each one exists to teach a concept, so don't swap the concept if you swap the prop.

| # | Prop | Concept it teaches | You've got it when |
|---|---|---|---|
| 1 | Crate | Real scale, inset, bevel width, why bevels catch light | Finished: it measures 0.66 m and its scale is 1,1,1 |
| 2 | Barrel | How many sides a cylinder needs; loop cuts and taper | You compared 8, 12 and 24 sides at game distance |
| 3 | Floating island | Big shapes first; flat facets; grass on top, rock below | It reads as a floating island from every side, with flat space for the other models |
| 4 | River | A path that follows a curve; cutting a channel; see-through water | It sits inside the island and runs off the edge with no gaps |
| 5 | Sword | Mirror; sharp edges; silhouette; real scale | It reads as a solid black shape and is about 1 m long, not 8 m |
| 6 | Mushroom | Organic form, proportional editing, exaggeration | It looks appealing, not just correct |
| 7 | Rock | Planes and facets; big, medium and small shapes | It has 3 clear planes from any side |
| 8 | Tree | Taper, repeated parts, deliberate asymmetry | It doesn't look mirrored |
| 9 | Lantern | Booleans and cleaning up after them; multi-part objects | No non-manifold edges by accident |
| 10 | Stool | Array and radial copies; linked duplicates | Editing one leg updates every leg |
| 11 | Small house | Walls, roof, door and windows; the main landmark | It reads as a house from every side, and a door is about 2 m tall |
| 12 | Wooden bridge | Repeating planks along a curve | It crosses the river and the planks follow the arch evenly |
| 13 | Stone path | Scattering a few stones without a visible pattern | No two neighboring stones look like copies |
| 14 | Grass | Very cheap shapes, copied many times | A full patch stays under 1,000 triangles |
| 15 | Bushes | Soft round clumps from simple balls | It reads as a bush without single leaves |
| 16 | Flowers | Tiny shapes and small color accents | They are visible from the home page camera |
| 17 | Campfire | Stones, logs and glowing flames | It looks lit even without a lamp next to it |
| 18 | Waterfall | Falling water and foam where the river leaves the island | It joins the river with no gap |
| 19 | Clouds | Joining round shapes into one soft form | No creases show where the balls meet |

**Where they go: the floating island.** The island becomes the app's home page. Its purpose is to show that we can make a proper environment, not only single props, so everything on it must look like it belongs to one place: same style, same colors, matching sizes and one light. Each finished model is placed on it. Hovering a model highlights it, and clicking it opens its page.

- Keep every model a separate object with its own name, so the page knows which one was clicked.
- Make small models (mushroom, lantern, sword) bigger than real life on the island, so they are easy to see and tap. The original file keeps its real size.
- Phones have no hover, so a tap must work too.
- Reuse one mesh for repeated things such as trees, rocks and grass, so the page stays fast.

Numbers 11–19 turn the island into a full environment. More ideas, not yet in the list: windmill, fence, signpost, dock and boat, small stones, hanging vines, well, treasure chest, crystals, small floating rocks, campfire smoke.

**Also learn:** Smooth by Angle, sharp edges, Weighted Normal, and art basics from [01](01-art-fundamentals-and-styles.md) sections 1–3.

**Move on when:**
- You can describe what is wrong with a model by naming the part and what you want instead.
- You can say why a model has the number of triangles it has.
- Every model passes the checker script: scale, origin, name, triangle budget.
- The island is on the app's home page, and each model opens its own page.

### Phase 2: Color and palette set

**Target:** the food for *Order Up!* (Sizzle Shift). Its roadmap (Phase 7) asks for stylized low poly, one shared palette texture and cel shading with an outline. The sizes already exist as placeholder scenes, so you know exactly what to match.

**Learn, in this order**
1. Unwrapping: seams, islands, stretching. **Already done on the crate.**
2. Palette UVs: shrink faces onto a color swatch.
3. Value, limited palettes, warm and cool ([01](01-art-fundamentals-and-styles.md) section 4).
4. **Export one prop to Godot first**, before the other eleven are made.
5. Toon shading and outlines. A pushed-out outline can split open at hard edges, so test this early.

**Build 12 props:** bun top, bun bottom, patty, cheese slice, tomato slice, lettuce leaf, onion rings, sausage, hot dog bun, fries, plate, ramen bowl.

**You decide:** the colors, how thick and exaggerated each food is, and which toon look to use.

**Move on when:** all 12 share one palette, look like one game in a line-up, and work in the game's kitchen at phone size.

### Phase 3: Modular kit

**Learn:** grid and pivot rules, collision meshes, instancing, trim sheets and tileable textures, when LODs are worth it.

**Build six pieces:** station base, rail well, ingredient pan with lid, griddle, fryer with basket, trash chute. The module is already fixed at **10 units wide**; measure the placeholders in `Order Up!/placeholders/kit/` and match them.

**You decide:** the size and pivot rules, and which layouts to try. Claude measures the placeholders, builds the pieces and checks that they snap.

**Move on when:** you can build a new station layout in Godot in under an hour without editing a mesh.

### Phase 4: Sculpt and texture

**Learn, in this order**
1. Sculpting: big forms first, then planes, then a little surface detail. Your CGBoost sculpting helps you judge it.
2. Retopology: a clean light mesh over the sculpt, using Shrinkwrap and Snap to Face.
3. Baking: moving detail from the sculpt to the light mesh with a normal map. **Started on the crate**, but not yet from a sculpt.
4. Texture painting: base color, large gradients, edge highlights, then accents. Use Blender or Krita.

**Build 3 organic props:** a rock, a bread loaf and a pumpkin. Keep the first two in palette style. Give the pumpkin a painted look.

**You decide:** whether each shape looks natural. This is the hardest phase to do with scripts, so plan extra rounds. If a soft shape still looks stiff, sculpting that one part yourself is an option, not a rule.

**Move on when:** you can explain the steps from sculpt to game-ready prop, and the palette props fit your Phase 2 set.

### Phase 5: Characters

**Start with the hen, not the chef.** ChickLand already has a brief for it (M-001: about 400 triangles, 10–14 bones). It teaches loops at joints, weights and a walk cycle without fingers or a face, and the game needs it. A person can follow as a stretch goal.

**Learn:** proportion and gesture, loops around joints, armatures, weight painting, idle and walk cycles, exporting animation.

**You decide:** how the hen looks and moves. Claude builds the mesh, bones, weights and key poses, and shows you short clips. You say what feels wrong: timing, weight or pose.

**Move on when:** the hen idles and walks in Godot with no pinching at the neck or legs.

### Phase 6: Portfolio and shipping

- 3–5 pieces with full breakdowns ([05](05-game-pipeline-and-career.md)). Include one full process: sketch, sculpt, clean mesh, texture, in the game.
- A small free asset pack on itch.io. You can release it any time after Phase 3.
- Your models in a playable *Order Up!* build.

**Be open about AI.** Say the pieces were directed by you and built with AI, and check the AI rules of any store, client or game jam first ([04](04-working-with-claude.md) section 7). This portfolio shows your direction, taste and game knowledge. A studio job as a modeler will usually also ask for work made by hand.

---

## Weekly rhythm

| Block | What |
|---|---|
| Models | One or two, from first idea to the app |
| Style study | Look at one good low-poly scene and name 3 rules it follows |
| Explain it | Say the week's new idea in your own words, without reading the note |
| Critique | Ask one person what looks wrong, and fix that first |

If a week goes badly, do only one small model. Keeping the habit matters more than the hours.

## Scoring a prop

Score each finished prop 0–2 on each line. **Under 8 out of 10, fix it before starting the next.**

| | 0 | 1 | 2 |
|---|---|---|---|
| **Silhouette** | Unclear | Reads up close | Reads at game size |
| **Shape appeal** | Stiff or literal | Some exaggeration | Clear, deliberate style |
| **Geometry** | Errors or waste | Clean but heavy | Every edge has a job |
| **Shading and color** | Artifacts | Clean | Clean, with clear light and dark |
| **Game-ready** | Blender only | Imports with fixes | Drops straight into Godot |

## If you get stuck

| Problem | Do this |
|---|---|
| A model takes too many rounds | Go back to the plain shape, fix that, then texture again |
| It looks "off" | Check in this order: silhouette, proportions, shading, color, detail |
| You can't say what is wrong | Ask Claude for 3 versions, and pick the best one |
| You keep adding detail | View it at game size. Remove what you can't see |
| You want to skip ahead | Try the phase's "Move on when" test. If you pass, go |

## Learning resources
- **Grant Abbitt:** beginner and game-asset modeling (Phases 1–2).
- **Imphenzia:** fast low poly and the palette workflow (Phases 1–2).
- **CG Cookie / CGBoost:** structured courses (Phases 3–5).
- **SouthernShotty:** stylized characters (Phase 5).
- **Kenney.nl:** free packs to open and study for structure (Phase 3).
- **Blender manual:** https://docs.blender.org/manual/

Watch these to see how others think and to pick up the words, so your directions get sharper.
