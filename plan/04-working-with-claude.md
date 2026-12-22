# Working with Claude

**You make the models. Claude guides, prepares and checks.**

## 1. The rules
1. **You model, texture, rig and animate** everything that goes into a game or your portfolio.
2. **No AI generators.** No image-to-3D, AI images, AI textures or auto-riggers.
3. **Local files and programs.** Work happens on this PC in Blender, Krita and Godot. Claude helps by running scripts in those programs.
4. **Claude's files are references.** They go in `references/`, their names start with `ref_`, and they never ship.
5. **Hints before answers.** Try first, then ask for the next step, not the finished result.

Claude itself needs an internet connection. Your models, textures and scripts stay on this PC, except for what you or Claude open in a chat, such as a screenshot.

## 2. Who does what

| Stage | You | Claude |
|---|---|---|
| **Idea** | Choose the subject and style | Asks questions, suggests shapes to exaggerate |
| **Reference** | Collect photos, sketch, decide the design | Builds a simple low-poly reference in Blender, with sizes and views |
| **Modeling** | All of it | Splits it into steps, explains tools, helps when you're stuck |
| **UVs** | Mark seams, unwrap, pack | Makes checker textures, points out stretching |
| **Texture** | Choose colors, paint | Lays out palette swatches, makes simple tileable bases, checks light and dark |
| **Rigging** | Place bones, paint weights | Plans the bone list, explains problems, scripts renaming |
| **Animation** | Pose and time every key | Makes a pose and timing chart, builds a rough stick-figure example, reviews your frames |
| **Checking** | Fix what is found | Measures scale, origin, names, triangles and mesh errors |
| **Export** | Judge it in Godot | Writes the export script, explains import errors |

## 3. A session with Claude (one prop)
1. **Brief.** Say what you're making, for which game, and how long you have.
2. **Reference.** Look at real photos first. Then ask for a low-poly reference if you need one.
3. **Plan.** Ask for 4–6 steps, and say which concept you're practicing.
4. **Model.** Close the reference file and work from its rendered views, so you build it instead of tracing vertices.
5. **Check in halfway,** at the blockout. Proportions are cheap to fix here.
6. **Critique.** Show front, three-quarter and wireframe views. Get one fix, make it, repeat.
7. **Finish.** Run the checker, view it in Godot and score it.
8. **Write one note** in `app/content/notes/`: the idea, the steps and your mistake, in your own words. Five minutes is enough. Claude can tidy it, take the cover image and add the model to the gallery.

## 4. Things to ask

**A low-poly reference**
> Build a low-poly reference of a [prop] in Blender for [game], about [N] triangles, real size [W × D × H]. Save it in `references/` as `ref_[prop].blend` and render front, side, top and three-quarter views. Tell me the 3 shapes that make it readable.

**The next step**
> I'm modeling a [prop] and I've finished [step]. Here is a screenshot. What should I do next, and why? Don't do it for me.

**When stuck**
> This shades badly / this edge pinches. Here is the wireframe. Give me a hint first. If I'm still stuck, explain the fix.

**A critique**
> Score silhouette, shape appeal, geometry, shading and color, and game-readiness from 0 to 2. Name the one most important fix and why.

**Texture help**
> Make a 128 × 128 palette from these colors, with spare cells, and show it in grayscale.

**Animation help**
> I'm animating a [walk]. Give me the key poses with frame numbers at 24 fps, and what each pose must show. I'll pose it.

## 5. How the help shrinks

| Phase | Claude gives you | You do without |
|---|---|---|
| **1** | References and step-by-step plans | — |
| **2** | References for the first 3 props, then critique only | Step-by-step plans |
| **3** | Measurements and an export script | References for simple pieces |
| **4** | Explanations of sculpting, retopology and baking; texture bases | Help with modeling basics |
| **5** | Bone plan, pose chart, frame-by-frame review | Help with textures |
| **6** | Checks and critique | Everything else |

If you still need step-by-step plans in Phase 3, go back and redo two Phase 1 props without help. That's normal.

## 6. What Claude can get wrong
- It can misread a screenshot. Confirm anything about geometry in Blender.
- Its references are simple and can look stiff. Real photos are better for shape and character.
- It can't feel whether an animation has weight. Watch it in motion yourself.
- Read a script before you run it, and keep a copy of your file.

## 7. Publishing
Keep a short note of what Claude made for each asset, such as a palette or a texture base. itch.io requires asset packs that contain AI-generated material to be tagged ([guidelines](https://itch.io/docs/creators/quality-guidelines)). If only your own work ships, there may be nothing to tag, but check the rule before publishing.
