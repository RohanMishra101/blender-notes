# Stylized Low-Poly 3D Modeling for Games: Learning Plan

Written 2026-12-22. This replaces the earlier plans (the 6-month plan and `Low_Poly_Learning_Guide.md`).

## The idea behind this plan

AI tools can now turn a prompt or picture into a 3D model in under a minute. What they produce is usually **not ready for a game**: messy topology, bad UVs, wrong scale and pivot, no poly budget, and 20 generated assets never look like they belong to the same game.

So the plan builds the skills AI is weakest at, and the ones you need to judge and fix AI output:

1. **Taste and art direction:** shape language, proportion, color, style consistency.
2. **Clean, cheap geometry:** topology, poly budgets, normals.
3. **Game-ready delivery:** UVs, palette textures, scale, pivots, export, engine testing.
4. **AI as a power tool:** concepts, blockouts, retopology of AI meshes, Blender scripts.

**Rule:** model each new type of asset **by hand first (at least 3 times)**, then use AI to speed it up. If you can't make it, you can't fix it.

## Files in this plan

| File | What it covers |
|---|---|
| [00-plan.md](00-plan.md) | This file: the roadmap, the weekly routine and the benchmarks |
| [01-art-fundamentals-and-styles.md](01-art-fundamentals-and-styles.md) | Shape language, silhouette, proportion, color, and the main stylized art styles |
| [02-sizes-scale-and-budgets.md](02-sizes-scale-and-budgets.md) | Real-world sizes, game metrics, grids, poly and texture budgets |
| [03-terminology.md](03-terminology.md) | Glossary of every term a game 3D artist should know |
| [04-ai-workflow.md](04-ai-workflow.md) | How to use AI at each step, the cleanup checklist, Blender + Claude scripting |
| [05-game-pipeline-and-career.md](05-game-pipeline-and-career.md) | Blender → Godot pipeline, naming, portfolio, career paths |

## Where you are now

You've already done the donut, a sword, a car, a well, a table lamp, a ramen bowl, UV unwrapping practice, modifiers and some CGBoost sculpting. So you're past the absolute basics. The plan starts with a short **fundamentals reset** instead of starting from zero.

Your real projects are the best practice ground:
- **Sizzle Shift** (Brasserie style: marble, walnut, brass, top-down ~70° camera): the kitchen kit and food props.
- **Chicken game** (`D:\game-dev\chicken-dev`): characters and nature props.

## Time budget

**10–15 hours a week.** About 70% building, 30% tutorials. At 5 h/week, double each phase.

## The roadmap (about 6 months)

### Phase 1: Fundamentals reset (weeks 1–3)
**Learn**
- Edit-mode tools without thinking: extrude, inset, loop cut, bevel, knife, merge, bridge, spin, snapping.
- Modifiers: Mirror, Bevel, Solidify, Array, Boolean (for blockout), Subdivision (for blockout), Decimate, Weighted Normal.
- Shading: flat vs smooth, **Smooth by Angle**, sharp edges, custom normals.
- Art basics from [01](01-art-fundamentals-and-styles.md): shape language, silhouette, big-medium-small.

**Practice**
- 10 simple props, **one per session, timed** (crate, barrel, bottle, pan, knife, mushroom, rock, tree, lantern, stool).
- Each must pass the **silhouette test** (still readable as a solid black shape).

**Done when:** a simple prop takes you under 60 minutes, and you can explain every polygon in it.

### Phase 2: Low-poly look and palette texturing (weeks 4–7)
**Learn**
- UV unwrapping: seams, islands, packing, scaling a face's UVs onto one pixel of color.
- **Palette/gradient atlas** texturing (one small image, one material for the whole set).
- Vertex colors as an alternative.
- Poly budgets and texel density from [02](02-sizes-scale-and-budgets.md).
- Color: limited palettes, value contrast, warm/cool.

**Practice**
- A **cohesive 20-prop set** sharing one palette texture and one material. For Sizzle Shift: pans, pots, plates, cutting board, ingredients, sauce bottles, utensils.
- Write a **1-page style guide** for the set first (bevel size, detail level, palette, tri budget).

**Done when:** all 20 props look like they're from the same game when lined up together.

### Phase 3: Game pipeline and modular kits (weeks 8–11)
**Learn**
- Scale, origins/pivots, apply transforms, naming, collision meshes, LODs.
- Export to **glTF (.glb)** and import into **Godot**. Check it there every time.
- **Modular design** on a grid (walls, floors, counters that snap).
- Trim sheets and tileable textures (one step up from palettes).

**Practice**
- A **modular kitchen station kit** for Sizzle Shift (counter, stove, fryer, rail, Pass) that snaps on a grid. Assemble a whole kitchen in Godot from it.

**Done when:** you can build a new room layout in Godot from your kit in under an hour without editing any mesh.

### Phase 4: AI-assisted workflow (weeks 12–15)
Follow [04-ai-workflow.md](04-ai-workflow.md).

**Practice**
- Generate concept images and a turnaround for 5 new props.
- Generate 5 AI meshes. For each: judge it, then either **retopologize** it or use it only as a **blockout reference**, then UV it to your palette and make it match your Phase 2 set.
- Write (with Claude's help) 2 Blender Python scripts: a **batch exporter** and an **asset checker** (scale applied, origin at base, tri count, naming).
- Keep before/after screenshots. This is a portfolio piece.

**Done when:** an AI-assisted prop matches your hand-made set and takes less than half the time.

### Phase 5: Stylized characters (weeks 16–20)
**Learn**
- Stylized proportions (head counts, chibi vs heroic), from [01](01-art-fundamentals-and-styles.md).
- Box-modeling a low-poly character, edge loops around joints, face topology.
- Rigging: armature, Rigify or a simple manual rig, weight painting.
- Simple animation: idle, walk, a reaction. Export animations to Godot.
- Optional: sculpt a high-detail version, then retopologize it (connects to your sculpting practice).

**Practice**
- One character for Sizzle Shift (a chef) or the chicken game, rigged, with idle and walk, playing in Godot.

**Done when:** the character deforms cleanly at elbows, knees and shoulders and animates in the engine.

### Phase 6: Polish, portfolio and shipping (weeks 21–26)
- Polish 3–5 portfolio pieces with full breakdowns (see [05](05-game-pipeline-and-career.md)).
- Put your models into a playable build (Sizzle Shift prototype or a game jam).
- Publish a small free asset pack on itch.io.

## Weekly routine
- **One timed speed-model** (30–60 min). Log the time to see your speed improve.
- **One "style study":** recreate the *style* (not the asset) of a reference you like, using your own subject.
- **One AI experiment** (from Phase 4 on): generate, judge, fix.
- **Post one piece for critique** (r/lowpoly, r/blender, Polycount, Discord).
- **Weekly review:** what got faster, what was hard, next week's focus.

## Six-month self-check
- Simple palette prop: **30–60 min**.
- Modular kit piece: **1–2 hours**.
- AI mesh → clean game-ready asset in your style: **1–2 hours**.
- Rigged, animated low-poly character: **2–4 days**.
- **3–5 polished portfolio pieces** shown in the engine, with wireframes and tri counts.
- **Models running in a playable game.**

Six months at 10–15 h/week gets you to an efficient indie/freelance asset maker. Studio roles usually need 12–24 months of portfolio building, so treat this as phase 1.

## Free resources
- **Grant Abbitt:** beginner and game-asset tutorials.
- **Imphenzia:** fast low-poly modeling and the palette-texture workflow.
- **Blender Guru:** general Blender skills.
- **CG Cookie / CGBoost:** structured courses.
- **SouthernShotty:** stylized characters.
- **Polygon Runway:** low-poly dioramas.
- **Kenney.nl:** free asset packs. Open them to study how a game-ready kit is organized (naming, scale, pivots).
- **Blender manual:** https://docs.blender.org/manual/ for exact tool behavior.
