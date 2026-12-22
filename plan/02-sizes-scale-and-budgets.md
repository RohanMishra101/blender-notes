# Sizes, Scale and Budgets

Wrong scale is the most common beginner mistake. Learn these numbers.

## 1. Scale rules

- **1 Blender unit = 1 meter.** Godot, Unity and Unreal all expect meters (Unreal shows centimeters but imports meters correctly).
- **Exception: Order Up! uses 1 unit ≈ 13.5 cm.** A 16 cm bun is about 1.2 units wide and a kitchen module is 10 units. Match its placeholder scenes, not real meters. ChickLand uses real meters.
- Scene Properties → Units: Metric, Unit Scale 1.0.
- **Apply transforms** before export (Ctrl+A → All Transforms). The object should have scale 1,1,1 and rotation 0,0,0.
- Keep a **scale reference** in every file: a 1.8 m human dummy (a simple capsule is fine).
- Use the measure tool and the N panel (Item → Dimensions) to check sizes.

## 2. Real-world sizes (approximate)

### People
| Thing | Size |
|---|---|
| Adult height | 1.7–1.8 m |
| Eye height | ~1.6 m |
| Shoulder width | ~0.45 m |
| Hand length | ~0.19 m |
| Head height | ~0.23 m |

### Architecture
| Thing | Size |
|---|---|
| Interior door | 0.8–0.9 m wide × 2.0–2.1 m tall |
| Ceiling height | 2.4–3.0 m (restaurants often 3–4 m) |
| Wall thickness | 0.1–0.3 m |
| Window sill height | ~0.9 m |
| Stair step | ~0.18 m riser, ~0.28 m tread |
| Floor tile | 0.3 × 0.3 m or 0.6 × 0.6 m |

### Furniture
| Thing | Size |
|---|---|
| Dining table height | ~0.75 m |
| Chair seat height | ~0.45 m |
| Bar counter | ~1.05–1.1 m |
| Bar stool seat | ~0.75 m |
| Bed | 2.0 × 1.4–1.6 m, ~0.5 m high |

### Kitchen (real sizes)
For Order Up!, divide the size in meters by 0.135 to get units, then check it against the placeholder.

| Thing | Size |
|---|---|
| Kitchen counter / worktop height | ~0.9 m |
| Counter depth | ~0.6–0.7 m |
| Stove / range | ~0.9 m high, 0.6–0.9 m wide |
| Deep fryer | ~0.4 m wide, ~0.9 m high |
| Frying pan | 0.24–0.30 m diameter |
| Stock pot | 0.25–0.35 m diameter |
| Dinner plate | 0.26–0.28 m diameter |
| Chef's knife blade | ~0.2 m |
| Gastronorm pan 1/6 (ingredient rail) | ~0.18 × 0.16 m |
| Cutting board | ~0.45 × 0.3 m |

### Nature and outdoors
| Thing | Size |
|---|---|
| Chicken | ~0.4–0.5 m tall |
| Bush | 0.5–1.5 m |
| Small tree | 3–6 m |
| Car | ~4.5 × 1.8 × 1.5 m |

## 3. Game metrics (when real size is wrong)

Games often **exaggerate** real sizes so they feel right on screen:
- **Doors and corridors:** 1.2–1.5× wider for third-person cameras.
- **Interactables** (pickups, tools, food): 1.2–2× bigger so they read on a phone.
- **Characters vs props:** stylized characters often have bigger heads and hands, so props they hold get bigger too.
- **Top-down cameras** (Sizzle Shift): tops of objects matter more. Make counter tops, pan rims and food tops readable. Thin vertical detail disappears.

**Rule:** decide game metrics in a greybox in the engine first, then model to those sizes. Write them in your style guide.

## 4. Grids and modular sizes

- Pick a **base grid**: 1 m, 2 m or 4 m for environment pieces. Sub-snap at 0.25 m or 0.5 m.
- Wall pieces: e.g. 2 m wide × 3 m tall. Floor tiles: 2 × 2 m or 4 × 4 m.
- Order Up! kitchen modules are **10 units wide** (`MODULE_W` in `line_builder.gd`). This is already decided, and the tap areas depend on it.
- **Pivot at a grid corner or bottom-center** so pieces snap. Same rule for every piece in the kit.
- Test that pieces tile with no gaps and no **Z-fighting** (two faces in the same place flickering).

## 5. Poly budgets (triangles)

Budgets are counted in **triangles (tris)**, because the GPU renders triangles. Turn on Overlays → Statistics in Blender to see them.

| Asset | Mobile stylized | PC/console stylized |
|---|---|---|
| Tiny prop (coin, utensil, ingredient) | 20–200 | 100–500 |
| Small prop (pan, bottle, crate) | 100–500 | 300–1,500 |
| Medium prop (chair, stove, barrel set) | 300–1,500 | 1,000–5,000 |
| Hero prop (signature machine, main weapon) | 1,000–3,000 | 3,000–15,000 |
| Modular wall/floor piece | 50–500 | 200–2,000 |
| Tree | 300–2,000 | 1,000–8,000 |
| Character | 1,500–5,000 | 5,000–30,000 |
| Whole visible scene | ~50k–200k | ~500k–several million |

For your games, the project's own numbers win: the ChickLand hen is 400 triangles (600 at most) because 50 or more are on screen, and Order Up! props are 300–2,000 with small food lower.

These are guidelines, not laws. Your real limit is the whole screen at once and the target phone. **Spend polygons on the silhouette, not on flat areas.**

Also watch:
- **Draw calls / materials:** each extra material on a mesh costs a draw call. Palette style (one material for everything) is great for mobile.
- **Overdraw:** stacked transparent things (leaves, smoke) are expensive on mobile.

## 6. Texture budgets

| Texture | Typical size |
|---|---|
| Palette / gradient atlas | 32×32 to 256×256 px |
| Small prop texture (hand-painted) | 256–512 px |
| Hero prop / character | 1024–2048 px |
| Trim sheet / tileable | 512–2048 px |

**Texel density** = texture pixels per meter of surface. Keep it the same across a set so nothing looks blurrier than its neighbor.
- Mobile stylized: ~256–512 px/m.
- PC stylized: ~512–1024 px/m.
- Palette style mostly ignores texel density (each face is one color), but **keep it consistent** if you add any detail textures.

Textures should be **power of two** (64, 128, 256, 512, 1024, 2048) for compression and mipmaps.

## 7. Quick checklist per asset
- [ ] Right size next to the 1.8 m dummy (or matches game metrics).
- [ ] Scale 1,1,1 and rotation applied.
- [ ] Origin at bottom-center (props) or grid corner (modular), or at the hinge/handle if it rotates.
- [ ] Tri count within the budget.
- [ ] One material (or as few as possible).
- [ ] Texture power of two, texel density matches the set.
