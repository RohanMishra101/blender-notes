# Using AI in a 3D Modeling Workflow

**Principle:** AI does the slow, boring or exploratory parts. You make the decisions and you deliver the final game-ready asset. Learn each skill by hand first (at least 3 assets) before handing it to AI.

## 1. What AI is good and bad at (end of 2026)

| Good at | Bad at |
|---|---|
| Fast concept images and variations | Clean, low, game-ready topology |
| Rough 3D shapes from an image (blockouts) | Consistent style across a whole set |
| Organic forms (rocks, food, creatures) as a starting point | Correct real-world or game-metric scale |
| Generic textures | Good UVs, palette/atlas mapping |
| Writing Blender Python scripts | Modular pieces that snap on a grid |
| Explaining tools and errors (a tutor) | Deforming cleanly when rigged |
| Batch work: renaming, exporting, checking | Hard-surface precision (straight edges, exact bevels) |
| Quick auto-rigging of humanoids | Taste, readability at your game camera |

Tools change fast. As of 2026 the main ones are: **Meshy, Tripo, Hyper3D Rodin** (online image/text-to-3D), **Hunyuan3D** and **TRELLIS** (open models you can run locally), **Mixamo** (auto-rigging), and any image model for concepts. Check each tool's current quality, price and **commercial license** before using it on a real project.

## 2. Where AI fits in the pipeline

| Step | Without AI | With AI |
|---|---|---|
| 1. Idea and references | Pinterest/ArtStation boards | Also generate 10–20 concept variations from your style guide |
| 2. Design sheet | Draw or collect front/side views | Generate an orthographic **turnaround** of the chosen concept |
| 3. Blockout | Primitives in Blender | Image-to-3D mesh as a **3D reference** for proportions |
| 4. Final modeling | Box/poly modeling | **Retopologize** the AI mesh, or model by hand over it |
| 5. UVs and texture | Unwrap, place on palette | Still mostly by hand for palette style; AI textures only for hand-painted/PBR styles, then correct them |
| 6. Rigging | Rigify / manual | Mixamo or AI auto-rig, then fix weights |
| 7. Checking and export | By hand | **Scripts written by AI** check and export everything |
| 8. Learning | Tutorials | Ask AI *why* a tool works, paste errors, ask for critiques of screenshots |

## 3. The AI-assisted prop workflow (step by step)

1. **Write the brief** from your style guide: subject, dominant shape, proportions, palette, tri budget, camera.
2. **Generate concepts** with an image model. Prompt for:
   - "single object, centered, plain light-grey background, soft even lighting, no shadows"
   - "stylized low poly, simple shapes, chunky proportions, flat colors"
   - your palette and style words
   - "orthographic front view" / "side view" / "three-quarter view" for the turnaround
3. **Pick and paint over** the best one (even rough edits in Krita count). This is where *your* taste enters.
4. **Image-to-3D** from the cleanest view (or multi-view if the tool supports it).
5. **Judge it** in Blender (Statistics overlay on, wireframe on):
   - Is the silhouette right? Proportions? Scale?
   - Tri count? (Often 10k–500k: far too high.)
   - Is it usable as geometry, or only as a reference?
6. **Choose a path:**
   - **A. Reference only (most common for hard-surface):** put it in a reference collection, set it to wireframe, and model a clean version over it with snapping.
   - **B. Retopologize (organic: food, rocks, creatures):** Shrinkwrap + Snap to Face, or Quad Remesh / QuadriFlow, then clean by hand.
   - **C. Decimate (background filler only):** Decimate modifier + manual cleanup. Fast but messy.
7. **Clean up** with the checklist below.
8. **UV to your palette** and set shading (Smooth by Angle, Weighted Normal).
9. **Line it up next to your hand-made set.** If it doesn't match, fix it until it does.
10. **Check and export** with your scripts, then test in Godot.
11. **Save before/after screenshots** for your portfolio.

## 4. AI-mesh cleanup checklist
- [ ] Scale correct (1 unit = 1 m), transforms applied.
- [ ] Origin at bottom-center (or grid corner/hinge).
- [ ] Merge by Distance done; no loose vertices or floating junk.
- [ ] No non-manifold edges or interior faces.
- [ ] Normals facing outward (Overlays → Face Orientation: all blue).
- [ ] Tri count within budget; polygons spent on silhouette.
- [ ] No baked-in lighting or shadows in its texture.
- [ ] Shapes, bevels and detail density match the style guide.
- [ ] New UVs placed on the shared palette; no extra materials.
- [ ] Named correctly; collision mesh added if needed.
- [ ] License allows commercial use; noted where it came from.

## 5. Blender + Claude (scripting and automation)

You already use Claude Code. Two ways to use it with Blender:

**A. Scripts (start here).** Ask Claude to write `bpy` scripts and run them in Blender's Scripting tab, or headless from a terminal:

```
blender -b myfile.blend --python D:\Blender\Learning_Blender\scripts\check_assets.py
```

Useful scripts to build (save them in `..\scripts\`):
- **Asset checker:** reports scale not applied, origin not at base, tri count over budget, bad names, more than one material, non-manifold edges.
- **Batch exporter:** each object in a collection → its own `.glb` in the game's `models` folder.
- **Palette applier:** assigns the shared palette material to every selected object.
- **Variation generator:** random rotation/scale/color swaps for rocks, plants, food.
- **Turntable renderer:** renders a beauty, clay and wireframe image of each asset for the portfolio.

**B. Blender MCP.** Open-source MCP servers (e.g. "blender-mcp") let Claude control a running Blender: create objects, change materials, run code, read the scene. Good for automating repetitive setup; check what it does before letting it modify your files, and keep backups.

Always **read the script before running it**, and run it on a copy first.

## 6. AI as a tutor
- Paste a screenshot of your model and ask for a critique against your style guide: silhouette, proportions, topology.
- Ask "why" questions: *Why does this n-gon shade badly? When should I use a support loop?*
- Paste error messages from Blender or Godot imports.
- Ask it to quiz you on [03-terminology.md](03-terminology.md).

## 7. Keep your skills sharp
- Model by hand for any **new type** of asset 3 times before using AI on it.
- Do a weekly **no-AI speed model**.
- When AI does a step, make sure you could explain or redo it.
- Your value is: **style, judgment, cleanup speed, and game-ready delivery.** Keep building those.

## 8. Legal and ethics
- Read each tool's **license**: free tiers often don't allow commercial use or require attribution.
- Several stores and platforms (e.g. Steam, Fab, itch.io pages) ask you to **disclose AI-generated content**. Check each store's current policy before selling or shipping.
- Don't prompt for other games' characters, logos or exact designs. Use AI for **your** designs.
- Keep a simple log per asset: which tool, which prompt, what you changed by hand.
