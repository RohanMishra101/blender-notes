# Low Poly Notes

Learning notes, a cheat sheet and a model gallery. Plain HTML, CSS and JavaScript.

## Use it
Double-click `open-notes.cmd`. Refresh the page after editing. It needs Node.js only on the PC where you write.

## Add things
| What | Where |
|---|---|
| Note | Copy `content/notes/_template.md` to a new name, such as `crate-bevels.md` |
| Picture for a note | `content/images/`, then `![What it shows](../images/name.png)` |
| Model | A folder in `content/models/`, such as `crate/`, with `model.md`, `cover.png` and `crate.glb` |
| Cheat sheet entry | A table row in `content/cheatsheet/` |

Files starting with `_` are ignored. In `model.md`, copy the fields from `content/models/_template.md`.

Export models as `.glb` without Draco compression, so the 3D view also works offline. Leave out collision meshes (`-col`, `-colonly`), or they will be drawn over the model.

## Publish
Run `open-notes.cmd` once so `data.js` is up to date, then commit and push everything in this folder.

## Libraries
[model-viewer](https://modelviewer.dev) (Apache-2.0) in `vendor/`, [marked](https://marked.js.org) (MIT) in `tools/`.
