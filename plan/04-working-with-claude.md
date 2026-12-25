# Working with Claude

**You direct. Claude builds in Blender on this PC, and explains.**

Updated 2026-12-24. Before this, the plan was to model everything by hand with Claude as a helper.

## 1. The rules
1. **You decide.** You choose what to make, how it should look, and when it is good enough.
2. **Claude builds** the model, UVs, textures, rig or animation with scripts in Blender.
3. **You learn the idea behind each step.** Claude explains it in simple words, and it becomes a note in the app.
4. **No online AI generators.** No image-to-3D, AI images or auto-riggers. Everything is made in Blender on this PC, and stays editable.
5. **One step at a time.** You see each step before the next one starts, because early changes are cheap.

## 2. Who does what

| Stage | You | Claude |
|---|---|---|
| **Idea** | Choose the subject and style | Suggests shapes, sizes and what the model teaches |
| **Rough shape** | Pick between versions | Builds 2–3 simple versions to compare |
| **Modeling** | Turn it around and say what looks wrong | Builds and fixes it, and checks the mesh |
| **UVs** | Know what seams and stretching are, look at the checker picture | Unwraps, packs, measures stretching |
| **Texture** | Choose colors and style from previews | Makes and bakes the textures |
| **Rigging and animation** | Watch it move and say what feels wrong | Builds bones, weights and key poses |
| **Checking** | Judge how it looks | Measures scale, origin, names, triangles and mesh errors |
| **Showing it** | Decide what is published | Adds it to the app with its notes |

## 3. A session (one model)
1. **Find references** you like and give them to Claude. Say what you like in each one.
2. **Get a reference drawing.** Claude draws the model from your references, with views and sizes. Change it until you like it.
3. **Build step by step** in plain colors, with your OK after each step. Fix the shape now, not after texturing.
4. **See the textures,** in Solid, Material Preview and Rendered view.
5. **Ask "why?"** about anything you don't understand.
6. **Add it to the app,** with a note for each new idea.

## 4. How to give good directions

| Instead of | Say |
|---|---|
| "It looks bad" | "The inner box feels static. Make it from real planks" |
| "Fix the edges" | "I don't like the white lines around the edges" |
| "More detail" | "Only 3 lines on this board" |

Name the **part**, say **what you see**, then **what you want**. A screenshot with the problem marked works best.

## 5. How your part grows
Claude's help does not shrink. What you can decide by yourself grows.

| Phase | You can |
|---|---|
| **1** | Say what is wrong with a shape, and choose a triangle budget |
| **2** | Choose a palette and keep a whole set in one style |
| **3** | Write the size rules for a kit before anything is built |
| **4** | Judge a sculpt and say if a baked texture is worth it |
| **5** | Say why a movement feels wrong: timing, weight or pose |
| **6** | Choose your best pieces and explain how each was made |

## 6. What Claude can get wrong
- **Soft, natural shapes and movement** are harder to make with scripts than boards and boxes. Expect more rounds in Phases 4 and 5.
- It can call something finished that looks wrong to you. Your eye decides.
- It can misread a screenshot. Name the part you mean.
- If Blender is open while Claude changes the file, it reloads by itself when you are in Object Mode. If it does not, use File → Revert before you save.

## 7. Publishing and honesty
- Say that the models were **directed by you and built with AI**. Don't present them as modeled by hand.
- itch.io asks for asset packs with AI-made material to be tagged ([guidelines](https://itch.io/docs/creators/quality-guidelines)). That now applies to every model here. Check the current rule before publishing.
- Game jams, clients and stores have their own AI rules. Check them first.
