## Before you call a prop finished
| Name | Check |
|---|---|
| Silhouette | Readable as a solid black shape at game size |
| Size | Right next to the 1.8 m dummy, or matches the game's placeholder |
| Scale | 1, 1, 1 with rotation applied |
| Origin | Bottom center for props, grid corner for modular pieces, hinge for doors and lids |
| Normals | Overlays, Face Orientation: everything blue |
| Mesh | Merge by Distance done, no accidental holes or loose parts |
| Hidden faces | Deleted from the final copy, once nothing will move |
| Joints | Board ends are inside the other board, with nothing sticking out |
| Triangles | Within budget, spent on the silhouette |
| Name | A real name in snake_case, never Cube.035 |
| Godot | Viewed from the game camera |

## Fix it fast
| Name | Try |
|---|---|
| Dark smears on a smooth surface | Smooth by Angle, sharp edges or a Weighted Normal modifier |
| Face is black or see-through in Godot | Flipped normals: Shift+N in Edit Mode |
| Bevel looks uneven | Apply the scale with Ctrl+A |
| Bevel stops too early | Look for doubled vertices and merge them by distance |
| Board end pokes through another board | Move its inner face 2 to 3 mm inside the other board |
| A change made to the file does not show in Blender | File, Revert. Do not save first |
| Two surfaces flicker | Two faces share the same place: move or delete one |
| Object turns around an odd point | Right-click, Set Origin |
| Palette colors bleed into each other | Use Closest in Blender and Nearest in Godot |
