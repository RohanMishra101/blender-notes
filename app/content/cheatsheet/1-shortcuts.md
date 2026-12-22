---
type: keys
---
Default Blender 5.2 keymap, checked against the keymap file that ships with it.
The keyboard page is built from these tables. Short = the label printed on the key.
Types: View, Transform, Select, Create, Shape, Clean up, Manage.

## Everywhere
| Key | Short | Action | Type |
|---|---|---|---|
| F3 | Search | Search for any command | Manage |
| F2 | Name | Rename the active object | Manage |
| F9 | Adjust | Adjust the last action | Manage |
| F12 | Render | Render an image | Manage |
| Q | Faves | Quick Favorites menu | Manage |
| Shift+R | Repeat | Repeat the last action | Manage |
| Ctrl+Z | Undo | Undo | Manage |
| Ctrl+Shift+Z | Redo | Redo | Manage |
| Ctrl+S | Save | Save the file | Manage |
| Ctrl+Space | Max area | Maximize the area under the mouse | View |

## 3D View
| Key | Short | Action | Type |
|---|---|---|---|
| Tab | Edit | Switch between Object and Edit Mode | Manage |
| Ctrl+Tab | Modes | Choose a mode from a pie menu | Manage |
| N | Side bar | Show or hide the sidebar | View |
| T | Tool bar | Show or hide the toolbar | View |
| Z | Shade | Shading pie menu: wireframe, solid, material, rendered | View |
| Shift+Z | Wire | Wireframe on or off | View |
| Alt+Z | X-ray | X-ray: see and select through the mesh | View |
| Shift+Alt+Z | Over lays | Overlays on or off | View |
| / | Isolate | Show only the selection; press again to return | View |
| Backtick | Views | View pie menu | View |
| Home | View all | Zoom to show everything | View |
| Shift+C | Reset | Center the 3D cursor and show everything | View |
| Numpad 1 | Front | Front view | View |
| Numpad 3 | Right | Right view | View |
| Numpad 7 | Top | Top view | View |
| Ctrl+Numpad 1 | Back | Back view | View |
| Ctrl+Numpad 3 | Left | Left view | View |
| Ctrl+Numpad 7 | Bottom | Bottom view | View |
| Numpad 0 | Camera | Look through the camera | View |
| Ctrl+Alt+Numpad 0 | Cam here | Move the camera to the current view | View |
| Numpad 5 | Persp | Switch between perspective and orthographic | View |
| Numpad 9 | Flip | Look from the opposite side | View |
| Numpad . | Focus | Zoom to the selection | View |
| Middle drag | Orbit | Orbit the view | View |
| Shift+Middle drag | Pan | Pan the view | View |
| Ctrl+Middle drag | Zoom | Zoom the view | View |
| B | Box | Box select | Select |
| C | Circle | Circle select | Select |
| W | Tools | Select tool; press again for the next one | Select |
| . | Pivot | Choose the pivot point | Transform |
| , | Axes | Choose the transform orientation | Transform |
| Shift+S | Snap | Snap menu for the cursor and selection | Transform |
| Shift+Tab | Snap on | Snapping on or off | Transform |
| Shift+Right-click | Cursor | Place the 3D cursor | Transform |
| Right-click | Menu | Context menu for the selection | Manage |

## Object Mode
| Key | Short | Action | Type |
|---|---|---|---|
| G | Move | Move | Transform |
| R | Rotate | Rotate | Transform |
| S | Scale | Scale | Transform |
| Alt+G | Clear G | Reset location | Transform |
| Alt+R | Clear R | Reset rotation | Transform |
| Alt+S | Clear S | Reset scale | Transform |
| Ctrl+A | Apply | Apply location, rotation or scale | Transform |
| O | Falloff | Proportional editing on or off | Transform |
| A | All | Select everything | Select |
| Alt+A | None | Deselect everything | Select |
| Ctrl+I | Invert | Invert the selection | Select |
| Shift+L | Linked | Select objects that share a mesh or material | Select |
| Shift+G | Group | Select grouped: children, parent, collection | Select |
| H | Hide | Hide the selection | View |
| Alt+H | Show | Show everything hidden | View |
| Shift+H | Solo | Hide everything except the selection | View |
| Shift+A | Add | Add an object | Create |
| Shift+D | Copy | Duplicate | Create |
| Alt+D | Linked copy | Duplicate with a shared mesh: edit one, all change | Create |
| X | Delete | Delete the selection | Clean up |
| Ctrl+J | Join | Join the selected objects into one | Manage |
| Ctrl+P | Parent | Set parent | Manage |
| Alt+P | Un parent | Clear parent | Manage |
| M | To coll. | Move to a collection | Manage |
| Ctrl+L | Link | Link or copy data, materials and modifiers | Manage |
| Ctrl+2 | Subdiv 2 | Add a Subdivision modifier at level 2 | Shape |
| I | Key frame | Insert a keyframe | Manage |

## Edit Mode
| Key | Short | Action | Type |
|---|---|---|---|
| 1 | Verts | Vertex select mode | Select |
| 2 | Edges | Edge select mode | Select |
| 3 | Faces | Face select mode | Select |
| A | All | Select everything | Select |
| Alt+A | None | Deselect everything | Select |
| Ctrl+I | Invert | Invert the selection | Select |
| L | Linked | Select the connected part under the mouse | Select |
| Ctrl+L | Linked | Select everything connected to the selection | Select |
| Shift+G | Similar | Select similar: same normal, area, material | Select |
| Ctrl+Numpad + | Grow | Grow the selection | Select |
| Ctrl+Numpad - | Shrink | Shrink the selection | Select |
| Alt+Click | Loop | Select an edge loop | Select |
| Ctrl+Alt+Click | Ring | Select an edge ring | Select |
| Ctrl+Click | Path | Select the shortest path | Select |
| G | Move | Move; press G twice to slide along edges | Transform |
| R | Rotate | Rotate | Transform |
| S | Scale | Scale | Transform |
| Alt+S | Fatten | Shrink or fatten along normals | Transform |
| Shift+V | V slide | Slide vertices along their edges | Transform |
| O | Falloff | Proportional editing on or off | Transform |
| E | Extrude | Extrude | Shape |
| Alt+E | Along | Extrude menu, including along normals | Shape |
| I | Inset | Inset faces | Shape |
| Ctrl+B | Bevel | Bevel edges | Shape |
| Ctrl+Shift+B | Bevel V | Bevel vertices | Shape |
| Ctrl+R | Loop cut | Add a loop cut | Shape |
| K | Knife | Cut with the knife | Shape |
| J | Link | Connect vertices with an edge across faces | Shape |
| Shift+E | Crease | Set edge crease for subdivision | Shape |
| Shift+W | Bend | Bend the selection around the cursor | Shape |
| F | Fill | Make an edge or face from the selection | Create |
| Alt+F | Fill tris | Fill a closed edge loop with triangles | Create |
| Shift+A | Add | Add a mesh shape | Create |
| Shift+D | Copy | Duplicate | Create |
| M | Merge | Merge menu, including By Distance | Clean up |
| X | Delete | Delete and dissolve menu | Clean up |
| Ctrl+X | Dis solve | Dissolve without leaving a hole | Clean up |
| V | Rip | Rip vertices apart | Clean up |
| Y | Split | Split faces off from the mesh | Clean up |
| P | Detach | Separate into a new object | Clean up |
| Shift+N | Outside | Recalculate normals to point outward | Clean up |
| Alt+N | Normal menu | Normals menu | Clean up |
| Ctrl+T | To tris | Turn faces into triangles | Clean up |
| Alt+J | To quads | Turn triangles into quads | Clean up |
| Ctrl+V | Vertex | Vertex menu | Manage |
| Ctrl+E | Edge… | Edge menu: seams, sharp edges, bridge | Manage |
| Ctrl+F | Face… | Face menu | Manage |
| U | Unwrap | UV unwrap menu | Manage |
| H | Hide | Hide the selection | View |
| Alt+H | Show | Show everything hidden | View |
| Shift+H | Solo | Hide everything except the selection | View |

## UV Editor
| Key | Short | Action | Type |
|---|---|---|---|
| 1 | Verts | Vertex select mode | Select |
| 2 | Edges | Edge select mode | Select |
| 3 | Faces | Face select mode | Select |
| A | All | Select everything | Select |
| Alt+A | None | Deselect everything | Select |
| B | Box | Box select | Select |
| C | Circle | Circle select | Select |
| L | Island | Select the island under the mouse | Select |
| Ctrl+L | Islands | Select every island touching the selection | Select |
| G | Move | Move | Transform |
| R | Rotate | Rotate | Transform |
| S | Scale | Scale | Transform |
| O | Falloff | Proportional editing on or off | Transform |
| Shift+S | Snap | Snap menu | Transform |
| Shift+W | Align | Align menu: straighten or line up | Shape |
| Ctrl+E | Seam | Mark a seam | Shape |
| Alt+V | Stitch | Stitch islands together | Shape |
| V | Rip | Rip an island apart | Shape |
| U | Unwrap | Unwrap menu | Create |
| P | Pin | Pin vertices so unwrapping keeps them in place | Manage |
| Alt+P | Unpin | Unpin | Manage |
| M | Merge | Merge menu | Clean up |
| Alt+M | Split | Split menu | Clean up |
| H | Hide | Hide the selection | View |
| Alt+H | Show | Show everything hidden | View |

## Sculpt Mode
| Key | Short | Action | Type |
|---|---|---|---|
| F | Size | Change the brush size | Manage |
| Shift+F | Power | Change the brush strength | Manage |
| [ | Smaller | Smaller brush | Manage |
| ] | Bigger | Bigger brush | Manage |
| V | Draw | Draw brush | Shape |
| C | Clay strips | Clay Strips brush | Shape |
| G | Grab | Grab brush | Shape |
| K | Snake hook | Snake Hook brush | Shape |
| S | Smooth | Smooth brush | Shape |
| P | Pinch | Pinch brush | Shape |
| I | Inflate | Inflate brush | Shape |
| Shift+C | Crease | Crease brush | Shape |
| Shift+T | Scrape | Scrape brush | Shape |
| Ctrl+Drag | Invert | Sculpt the opposite way: carve instead of build | Shape |
| Shift+Drag | Smooth | Smooth while using any brush | Shape |
| R | Voxel | Set the voxel size | Create |
| Ctrl+R | Re mesh | Voxel remesh | Create |
| M | Mask | Mask brush | Select |
| Ctrl+I | Invert | Invert the mask | Select |
| Alt+M | Clear | Clear the mask | Select |
| A | Mask… | Mask pie menu | Select |

## Animation
| Key | Short | Action | Type |
|---|---|---|---|
| Space | Play | Play or stop | View |
| Left | Back 1 | Previous frame | View |
| Right | Next 1 | Next frame | View |
| Up | Prev key | Jump to the previous keyframe | View |
| Down | Next key | Jump to the next keyframe | View |
| Shift+Left | Start | Jump to the first frame | View |
| Shift+Right | End | Jump to the last frame | View |
| I | Key frame | Insert a keyframe | Create |
| Alt+I | Del key | Delete the keyframe on this frame | Clean up |
| K | Key set | Choose what to keyframe | Create |
| G | Move | Move the bone | Transform |
| R | Rotate | Rotate the bone | Transform |
| S | Scale | Scale the bone | Transform |
| Alt+G | Clear G | Reset location | Transform |
| Alt+R | Clear R | Reset rotation | Transform |
| Alt+S | Clear S | Reset scale | Transform |
| Ctrl+C | Copy pose | Copy the pose | Shape |
| Ctrl+V | Paste pose | Paste the pose | Shape |
| Ctrl+Shift+V | Mirror pose | Paste the pose mirrored | Shape |
| Shift+E | Mid pose | Make a breakdown between two poses | Shape |
| A | All | Select every bone | Select |
| Alt+A | None | Deselect every bone | Select |
| Shift+I | Add IK | Add an IK constraint | Manage |
