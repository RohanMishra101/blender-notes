# LowPoly

Learning notes, a cheat sheet, an interactive Blender keyboard and a model gallery. Plain HTML, CSS and JavaScript.

## Use it
Double-click `open-notes.cmd`. Refresh the page after editing. It needs Node.js only on the PC where you write.

## Site shortcuts
`/` or `Ctrl+K` search, `H` home, `N` notes, `C` cheat sheet, `M` models, `K` keyboard, `P` practice, `1` `2` `3` finished, clay or topology, `T` light or dark, `?` help.
On the Keyboard page your keys go to the keyboard. Press `Esc` first, then `H`, `N`, `C` or `M`.

## Add a model
1. Save the file in its phase, in a folder of its own: `PHASES/phase-1-fundamentals/crate/crate.blend`. The file name becomes the name on the site.
2. Put reference pictures beside it in `references/`, or in the project's `references/crate/`. They appear on the model's page. Only add pictures you may publish.
3. Drop the `.blend` on `add-model.cmd`. It reads the size, topology, bevels, modifiers, materials, textures and UVs, and makes the 3D file and the cover. It never changes the `.blend`.
4. Write what the file cannot tell in `content/models/crate/model.md`: `about`, `minutes`, `tools`, `shortcuts`, and the steps under "How I made it".

Run step 3 again after changing the `.blend`. Your words in `model.md` stay. Objects hidden from render and collision meshes (`-col`, `-colonly`) are left out.

| Field in `model.md` | Example |
|---|---|
| `shortcuts` | `I, Ctrl+R, Ctrl+B`, written as in the cheat sheet, so each one links to the keyboard |
| `notes` | `real-world-scale`, the file names of the notes you used. The note links back to the model |
| `turn` | `-30`, the starting angle in degrees |

Home shows every model, newest `date` first, and starts again at the end.

## Add other things
| What | Where |
|---|---|
| Note | Copy `content/notes/_template.md` to a new name, such as `crate-bevels.md` |
| Picture for a note | `content/images/`, then `![What it shows](../images/name.png)` |
| Cheat sheet entry | A table row in `content/cheatsheet/` |
| Blender shortcut | A row in `content/cheatsheet/1-shortcuts.md`. It appears on the keyboard and in practice too |
| Phase or prop list | `content/phases.json` |

Files starting with `_` are ignored.

## Publish
Commit and push. GitHub rebuilds and publishes the site by itself.

## Libraries
[Three.js](https://threejs.org) (MIT) in `vendor/`, [marked](https://marked.js.org) (MIT) in `tools/`. Font: [Rubik](https://fonts.google.com/specimen/Rubik) (OFL) in `vendor/`.
