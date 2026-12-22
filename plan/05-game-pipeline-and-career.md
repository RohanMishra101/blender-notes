# Game Pipeline and Career

## 1. Blender → Godot pipeline

Your games (Sizzle Shift, the chicken game) use **Godot 4**, so that's the default here. Unity and Unreal work the same way with FBX.

1. **Model** at the game's scale: 1 unit = 1 m in ChickLand, 1 unit ≈ 13.5 cm in Order Up! (see [02](02-sizes-scale-and-budgets.md)).
2. **Apply transforms** (Ctrl+A → All Transforms).
3. **Set the origin**: bottom-center for props, grid corner for modular pieces, hinge for doors and lids.
4. **Name** the object and mesh (see below).
5. **Collision:** add a simple box or convex mesh with a Godot import suffix:
   - `-col`: mesh plus a matching collision shape.
   - `-colonly`: invisible collision only (use a simple box version).
   - `-convcolonly`: convex collision only.
6. **Export glTF 2.0 (.glb):** File → Export → glTF 2.0. Include: Selected Objects or a collection, Apply Modifiers, +Y Up (default).
   - Godot can also import `.blend` files directly if Blender's path is set in Godot's editor settings. ChickLand deliberately doesn't, because every machine would then need Blender. Use `.glb`.
7. **Import in Godot:** check scale, materials, normals, collision and the pivot. Look at it from the **real game camera**.
8. **Make a scene/prefab** of it in Godot and reuse that.

### Common import problems
| Problem | Usual cause |
|---|---|
| Too big / tiny | Scale not applied or unit scale not 1.0 |
| Rotated 90° | Rotation not applied |
| Black or see-through faces | Flipped normals, backface culling |
| Faceted where it should be smooth | Normals/sharp edges not exported as intended |
| Many materials | Extra slots on the mesh; merge to one palette material |
| Wrong colors | Palette texture filtering or color space; use nearest filtering for crisp palettes |
| Spins around a strange point | Origin not set |

## 2. Naming and file organization

**Your own games use plain `snake_case`**, such as `bun_top.glb` and `bush_fire_berry.glb`. Follow that in both games. Never leave names like `Cube.035`.

Many studios use prefixes instead, so learn to recognize them:
- `SM_` static mesh, `SK_` skeletal mesh, `M_` material, `T_` texture, `A_` animation.
- Examples: `SM_Pan_Frying_01`, `SM_Counter_Module_A`, `T_Palette_Brasserie`, `SK_Chef`, `A_Chef_Idle`.

Texture suffixes: `_BaseColor` (or `_D`), `_Normal` (`_N`), `_Roughness` (`_R`), `_AO`, `_ORM` (packed occlusion/roughness/metal).

Folders per project:
```
source/      .blend files (work files)
export/      .glb files for the engine
textures/    palette and other textures
refs/        reference images and Claude's `ref_` files
renders/     portfolio images
```

Save iterations (`pan_v01.blend`, `pan_v02.blend`) or use Git LFS. Blender also keeps `.blend1` backups.

## 3. Portfolio

For each piece show:
- **Beauty render** (final look) and an **in-engine screenshot**.
- **Clay render** (no textures) and **wireframe** render.
- **UV layout** and the **palette/texture** used.
- **Tri count** and texture size.
- **Process images**: reference, blockout, sculpt if there is one, final mesh and texture.
- For kits: several layouts built from the same pieces.

Where: **ArtStation** (studios look here), **Sketchfab** (interactive 3D), **itch.io** (asset packs and games), and a simple personal site.

Quality over quantity: **3–5 strong, consistent pieces** beat 30 random ones. Specialize the portfolio towards the job you want.

## 4. Career paths

| Path | What you do | Extra skills to add |
|---|---|---|
| **Prop artist** | Props for a game's world | Hard-surface, texturing, speed |
| **Environment artist** | Modular kits, set dressing, scenes | Modularity, lighting, composition, engine work |
| **Character artist** | Characters | Anatomy, sculpting, retopo, rigging basics |
| **Technical artist** | Shaders, tools, pipeline, scripts | Python, shaders, Geometry Nodes, engine tools |
| **Generalist (indie)** | All of it for small teams or your own games | Breadth, speed, game-ready delivery |
| **Asset-pack creator** | Sell packs on itch.io, Fab, Unity Asset Store | Consistency, documentation, marketing |
| **Freelancer** | Commissions for indie teams | Communication, deadlines, revisions |

Recommended for you: **stylized prop and environment artist** first (fastest to a portfolio, directly useful for Sizzle Shift), with a lean towards **technical art** (scripting and pipeline tools) as your edge.

## 5. Getting work and staying visible
- Join **game jams** as the 3D artist (Godot Wild Jam, Ludum Dare, GMTK). Finished games are proof you can deliver.
- Publish a **free asset pack** on itch.io first, paid ones later.
- Post progress weekly (r/lowpoly, r/blender, Polycount, X/Bluesky, Discord servers).
- Read job posts for roles you want and list the skills they ask for. Fill the gaps.
- Learn to **take feedback** and change things quickly. That matters more than any single tool.
