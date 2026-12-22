# Low Poly Notes

Learning notes, a cheat sheet, an interactive Blender keyboard and a model gallery. Plain HTML, CSS and JavaScript.

## Use it
Double-click `open-notes.cmd`. Refresh the page after editing. It needs Node.js only on the PC where you write.

## Home
Home shows every folder in `content/models/`, newest `date` first, and starts again at the end. A model with a `.glb` stands on a coloured background and turns as you scroll. A model with only a picture fills the screen, so use a wide render.

## Site shortcuts
`/` or `Ctrl+K` search, `H` home, `N` notes, `C` cheat sheet, `K` keyboard, `P` practice, `M` models, `T` light or dark, `?` help.
On the Keyboard page your keys go to the keyboard until you press `Esc`.

## Add things
| What | Where |
|---|---|
| Note | Copy `content/notes/_template.md` to a new name, such as `crate-bevels.md` |
| Picture for a note | `content/images/`, then `![What it shows](../images/name.png)` |
| Model | A folder in `content/models/`, such as `crate/`, with `model.md`, `cover.png` and `crate.glb` |
| Cheat sheet entry | A table row in `content/cheatsheet/` |
| Blender shortcut | A row in `content/cheatsheet/1-shortcuts.md`. It appears on the keyboard and in practice too |
| Phase or prop list | `content/phases.json`. A prop counts as finished when `content/models/` has a folder with the same name, such as `crate` |

Files starting with `_` are ignored. In `model.md`, copy the fields from `content/models/_template.md`. `turn` is the starting angle in degrees; leave it out if the front already looks right. A `cover.png` with a transparent background looks best with a `.glb`.

Export models as `.glb` without Draco compression, so the 3D view also works offline. Leave out collision meshes (`-col`, `-colonly`), or they will be drawn over the model.

## Publish
Commit and push. GitHub rebuilds and publishes the site by itself.

## Libraries
[model-viewer](https://modelviewer.dev) (Apache-2.0) in `vendor/`, [marked](https://marked.js.org) (MIT) in `tools/`. Font: [Rubik](https://fonts.google.com/specimen/Rubik) (OFL) in `vendor/`.
