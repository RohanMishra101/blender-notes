# LowPoly

Learning notes, a cheat sheet, an interactive Blender keyboard and a model gallery. Plain HTML, CSS and JavaScript.

## Use it
Double-click `open-notes.cmd`. Refresh the page after editing. It needs Node.js only on the PC where you write.

## Site shortcuts
`/` or `Ctrl+K` search, `H` home, `N` notes, `C` cheat sheet, `M` models, `K` keyboard, `P` practice, `1` `2` `3` finished, clay or topology, `T` light or dark, `?` help.
On the Keyboard page your keys go to the keyboard. Press `Esc` first, then `H`, `N`, `C` or `M`.

## Add a model
1. Save the file in a folder of its own: `models/crate/crate.blend`. The file name becomes the name on the site.
2. Put reference pictures beside it in `references/`, or in the project's `references/crate/`. They appear on the model's page. Only add pictures you may publish.
3. Drop the `.blend` on `add-model.cmd`. It reads the size, topology, bevels, modifiers, materials, textures and UVs, and makes the 3D file and the cover. It never changes the `.blend`.
4. Write what the file cannot tell in `content/models/crate/model.md`: `about`, `minutes`, `tools`, `shortcuts`, and the steps under "How I made it".

Run step 3 again after changing the `.blend`. Your words in `model.md` stay. Objects hidden from render and collision meshes (`-col`, `-colonly`) are left out.

| Field in `model.md` | Example |
|---|---|
| `shortcuts` | `I, Ctrl+R, Ctrl+B`, written as in the cheat sheet, so each one links to the keyboard |
| `notes` | `real-world-scale`, the file names of the notes you used. The note links back to the model |
| `bevels` | `Yes, 6 mm on 22 boards`, for bevels that were applied and no longer show as modifiers |
| `turn` | `-30`, the starting angle in degrees |
| `base` | `barrel`, for a new version of another model. Its reference drawings are shown |
| `group` | `Round trees`, the heading it stands under. Models without one stand under Props |

The Models page lists them, newest `date` first in each group. Home is empty for now.

## A model's page
The model stays in place while the text from `model.md` scrolls past, and changes form for each step. One scroll, swipe or arrow key goes to the next step. The details follow as cards.

- Every step that has a picture gets its own screen. The pictures show when 3D cannot run, or when the model has no `stages/stages.json`. Several pictures under one step play in a loop.
- `stages/stages.json` says what the model does. `beats` has one entry per step, in the same order.
- `stages/parts.glb` holds the separate parts. For the crate it comes from `models/crate/making_of/export_parts.py`, and the pictures from `render_stages.py`.

| In a beat | Meaning |
|---|---|
| `turn`, `up`, `zoom`, `at`, `spin` | Camera: angles in degrees, distance (1 is normal), the point to look at, degrees per second |
| `states` | The forms it goes through, once each time you reach the step. It stays in the last one. `every` is the seconds between them, and `hold` in a state sets its own |
| `layer` | `parts`, `drawing`, `uv` or `final` |
| `focus` | Names of parts, or of groups from `sets`. Everything else dims. `nails@up` means only those on top |
| `out` | How far parts slide out of the model, by name or group. The first match counts, and `.*` is all the rest |
| `mark`, `rims`, `unfold` | Color the parts in focus, light up the edges of the `rims` parts, lay the surface flat as UVs. A step with `unfold` gets a button to switch between flat and on the model |

At the top of the file, `skip` names parts that are never shown, `rims` the parts whose edges can light up, and `sideways` those that never move up or down. The camera moves back by itself when something would not fit on the screen. A `## Reference` section in `model.md` shows above the reference drawings.

## Trees
Trees have leaves, seasons and wind, so they have their own tools in `models/trees/making_of/`:

1. `app_pages.py list` gives the names. `export_app.py`, run by Blender, writes the 3D files, the cover and the numbers of one tree.
2. `app_pages.py write` writes the words, the steps and the drawings. The words of all trees are in that file, not in `model.md`.

- `<name>.glb` is the summer tree, `seasons/` holds the others. A step with `"seasons": true` in `stages.json` gets the season buttons. `"bare": true` shows the wood without leaves.
- The leaf pictures in `content/leaves/` are grey and shared by all trees. The colors are stored in the models. `viewer.js` joins the two and adds the wind.

## Add other things
| What | Where |
|---|---|
| Note | Copy `content/notes/_template.md` to a new name, such as `crate-bevels.md` |
| Picture for a note | `content/images/`, then `![What it shows](../images/name.png)` |
| Cheat sheet entry | A table row in `content/cheatsheet/` |
| Blender shortcut | A row in `content/cheatsheet/1-shortcuts.md`. It appears on the keyboard and in practice too |

Files starting with `_` are ignored.

## Publish
Commit and push. GitHub rebuilds and publishes the site by itself.

## Libraries
[Three.js](https://threejs.org) (MIT) in `vendor/`, [marked](https://marked.js.org) (MIT) in `tools/`. Font: [Rubik](https://fonts.google.com/specimen/Rubik) (OFL) in `vendor/`.
