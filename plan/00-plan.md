# Stylized Low-Poly 3D for Games: Learning Plan

Updated 2026-12-22. The previous version is in [archive/2026-12-22-v1/](archive/2026-12-22-v1/).

**Goal:** learn the fundamentals and main concepts of 3D modeling through stylized low poly, making the models yourself on this PC. Claude is the guide and helper: references, texture and animation help, checks and critique. No AI generators are used.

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

So you are not a beginner at making shapes. You are a beginner at **finishing** them. That is what this plan trains.

## Three rules

1. **You make it.** Every model, texture, rig and animation that ships is your work.
2. **Claude helps; it doesn't replace the practice.** Its models are references only, and the help shrinks each phase. See [04](04-working-with-claude.md).
3. **Nothing is finished until it has been seen in Godot**, from the game's own camera.

## The six phases

Allow about 10 hours a week for 26 weeks. If you have 5, double the weeks and keep the order.

| Phase | Weeks | You learn | Claude helps with | You finish with |
|---|---|---|---|---|
| **1. Fundamentals** | 1–3 | Forms, edges, shading, scale | Low-poly references, step plans, critique, a checker script | 10 props, each teaching one concept |
| **2. Color and palette set** | 4–7 | UVs, palette, consistency, toon look | Palette layout, light and dark checks | 12 food props in *Order Up!* |
| **3. Modular kit** | 8–11 | Grids, pivots, reuse, collision | Measurements, snap checks, export script | A kitchen station kit |
| **4. Sculpt and texture** | 12–15 | Sculpting, retopology, baking, painting textures | Explanations, texture bases, topology review | 3 organic props, one hand-painted |
| **5. Characters** | 16–20 | Deforming topology, rigging, animation | Bone plan, pose and timing charts, frame review | An animated hen in ChickLand |
| **6. Portfolio and shipping** | 21–26 | Presentation, finishing | Final checks, render setup | 3–5 pieces, one pack, one playable build |

How to work with Claude, with prompts to copy, is in [04-working-with-claude.md](04-working-with-claude.md).

---

### Phase 1: Fundamentals (weeks 1–3)

Do the props in this order. Each one exists to teach a concept, so don't swap the concept if you swap the prop.

| # | Prop | Concept it teaches | You've got it when |
|---|---|---|---|
| 1 | Crate | Real scale, inset, bevel width, why bevels catch light | It measures 0.5–0.8 m and its scale is 1,1,1 |
| 2 | Barrel | How many sides a cylinder needs; loop cuts and taper | You compared 8, 12 and 24 sides at game distance |
| 3 | Bottle | Profile + Spin/Screw; smooth vs sharp shading | There are no dark smears on the shoulder |
| 4 | Frying pan | Thickness (Solidify); joining a handle to a round body | The join has no stray n-gons on curved areas |
| 5 | Knife | Modeling from a reference image; Mirror; silhouette | It reads as a solid black shape |
| 6 | Mushroom | Organic form, proportional editing, exaggeration | It looks appealing, not just correct |
| 7 | Rock | Planes and facets; big, medium and small shapes | It has 3 clear planes from any side |
| 8 | Tree | Taper, repeated parts, deliberate asymmetry | It doesn't look mirrored |
| 9 | Lantern | Booleans and cleaning up after them; multi-part objects | No non-manifold edges by accident |
| 10 | Stool | Array and radial copies; linked duplicates | Editing one leg updates every leg |

**Also learn:** Smooth by Angle, sharp edges, Weighted Normal, and art basics from [01](01-art-fundamentals-and-styles.md) sections 1–3.

**Claude helps with:** a low-poly reference and a 4–6 step plan for each prop, one fix at a time in critique, and a script that measures your finished prop. Try props 9 and 10 without a step plan.

**Move on when:**
- A new simple prop takes under 60 minutes.
- You can say why every edge loop is there.
- It passes the checker script: scale, origin, name, triangle budget.

### Phase 2: Color and palette set (weeks 4–7)

**Target:** the food for *Order Up!* (Sizzle Shift). Its roadmap (Phase 7) asks for stylized low poly, one shared palette texture and cel shading with an outline. The sizes already exist as placeholder scenes, so you know exactly what to match.

**Learn, in this order**
1. Unwrapping: seams, islands, stretching. Do one normal unwrap before the palette shortcut.
2. Palette UVs: shrink faces onto a color swatch.
3. Value, limited palettes, warm and cool ([01](01-art-fundamentals-and-styles.md) section 4).
4. **Export one prop to Godot in week 4**, before you make the other eleven.
5. Toon shading and outlines. A pushed-out outline can split open at hard edges, so test this early.

**Build 12 props:** bun top, bun bottom, patty, cheese slice, tomato slice, lettuce leaf, onion rings, sausage, hot dog bun, fries, plate, ramen bowl.

**Claude helps with:** references for the first 3 props, laying out the palette image from the game's colors, and a grayscale check. After prop 3, work from photos and the placeholders.

**Move on when:** all 12 share one palette, look like one game in a line-up, and work in the game's kitchen at phone size.

### Phase 3: Modular kit (weeks 8–11)

**Learn:** grid and pivot rules, collision meshes, instancing, trim sheets and tileable textures, when LODs are worth it.

**Build six pieces:** station base, rail well, ingredient pan with lid, griddle, fryer with basket, trash chute. The module is already fixed at **10 units wide**; measure the placeholders in `Order Up!/placeholders/kit/` and match them.

**Claude helps with:** measuring the placeholders, checking that pieces snap, and an export script. You model all six pieces.

**Move on when:** you can build a new station layout in Godot in under an hour without editing a mesh.

### Phase 4: Sculpt and texture (weeks 12–15)

**Learn, in this order**
1. Sculpting: big forms first, then planes, then a little surface detail. This builds on your CGBoost sculpting.
2. Retopology: a clean light mesh over the sculpt, using Shrinkwrap and Snap to Face.
3. Baking: moving detail from the sculpt to the light mesh with a normal map.
4. Texture painting: base color, large gradients, edge highlights, then accents. Use Blender or Krita.

**Build 3 organic props:** a rock, a bread loaf and a pumpkin. Keep the first two in palette style. Hand-paint the pumpkin.

**Claude helps with:** explaining each step, reviewing your retopology wireframe, and making simple texture bases to paint over.

**Move on when:** you can take a sculpt to a clean, textured, game-ready prop without a tutorial, and the palette props fit your Phase 2 set.

### Phase 5: Characters (weeks 16–20)

**Start with the hen, not the chef.** ChickLand already has a brief for it (M-001: about 400 triangles, 10–14 bones). It teaches loops at joints, weights and a walk cycle without fingers or a face, and the game needs it. A person can follow as a stretch goal.

**Learn:** proportion and gesture, loops around joints, armatures, weight painting, idle and walk cycles, exporting animation.

**Claude helps with:** a bone plan, key poses with frame numbers, a rough stick-figure walk to study, and frame-by-frame review. You rig, weight and pose the hen yourself.

**Move on when:** the hen idles and walks in Godot with no pinching at the neck or legs.

### Phase 6: Portfolio and shipping (weeks 21–26)

- 3–5 pieces with full breakdowns ([05](05-game-pipeline-and-career.md)). Include one full process: sketch, sculpt, clean mesh, texture, in the game.
- A small free asset pack on itch.io. You can release it any time after Phase 3.
- Your models in a playable *Order Up!* build.

**Claude helps with:** a repeatable render setup, final checks and a readme draft.

---

## Weekly rhythm (about 10 hours)

| Block | Time |
|---|---|
| Phase work | 7 h |
| One timed speed model, **without Claude** | 1 h |
| One style study: use a reference's rules on your own subject | 1 h |
| Critique and review: one person's opinion, one Claude critique, one line on what to fix next | 1 h |

If a week goes badly, do only the speed model. Keeping the habit matters more than the hours.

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
| A prop is way over time | Stop at twice the target, write down why, and restart it from scratch. The second try is where you learn |
| It looks "off" | Check in this order: silhouette, proportions, shading, color, detail |
| You're stuck for 15 minutes | Ask Claude for a hint, not the answer |
| You keep adding detail | View it at game size. Remove what you can't see |
| You want to skip ahead | Try the phase's "Move on when" test. If you pass, go |

## Learning resources
- **Grant Abbitt:** beginner and game-asset modeling (Phases 1–2).
- **Imphenzia:** fast low poly and the palette workflow (Phases 1–2).
- **CG Cookie / CGBoost:** structured courses (Phases 3–5).
- **SouthernShotty:** stylized characters (Phase 5).
- **Kenney.nl:** free packs to open and study for structure (Phase 3).
- **Blender manual:** https://docs.blender.org/manual/

Watch one tutorial per concept, then close it and build your own subject.
