"""Builds the reference crate and renders every view (reference only, never ships).
Run: blender -b --factory-startup -P scripts/ref_crate.py -- [quick]"""
import bpy, math, random, os, sys, json, tempfile
from mathutils import Vector as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "references", "crate")
PARTS = os.path.join(tempfile.gettempdir(), "ref_crate_parts")   # raw renders, laid out by ref_crate_sheet.py
os.makedirs(PARTS, exist_ok=True)
QUICK = "quick" in sys.argv
VIEW_M, CZ = 1.0, 0.31          # each image is 1.0 m across, centred at this height
rnd = random.Random(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
PAL = {"frame": "B8783C", "frame_dark": "A3652F", "plank": "8F5529", "brace": "C68A48",
       "edge": "DDA763", "gap": "3A2114", "iron": "5E6B84"}

def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c]

def material(name, wood=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = .85 if wood else .45
    at = N.new("ShaderNodeVertexColor"); at.layer_name = "Col"
    col = at.outputs["Color"]
    if wood:   # broad painted strokes that follow each board's length
        uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5, 42, 1)
        no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 1.5
        rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
        e[0].position, e[0].color = .40, (.70, .66, .62, 1)
        e[1].position, e[1].color = .45, (1, 1, 1, 1)
        for p, c in ((.58, (1, 1, 1, 1)), (.63, (1.0, 1.0, 1.0, 1))):
            q = e.new(p); q.color = c
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = .8
        L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], no.inputs["Vector"])
        L.new(no.outputs[0], rp.inputs[0]); L.new(col, mx.inputs[6]); L.new(rp.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .035
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.3
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = .75
    L.new(ao.outputs["AO"], pw.inputs[0]); L.new(col, m2.inputs[6]); L.new(pw.outputs[0], m2.inputs[7])
    L.new(m2.outputs[2], b.inputs["Base Color"])
    return m
WOOD, IRON = material("wood"), material("iron", False)

def waist(p):       # gentle flare at the top and bottom: the stylized push
    t = (p.z - .31) / .31
    k = 1 + .045 * (t * t - 1) + .012 * t
    return V((p.x * k, p.y * k, max(0, p.z)))

def make(name, verts, faces, cols, uvs, mat, group):
    me = bpy.data.meshes.new(name)
    me.from_pydata([waist(v) for v in verts], [], faces)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); u = me.uv_layers.new(name="UVMap")
    for p, c in zip(me.polygons, cols):
        for li in p.loop_indices:
            a.data[li].color = (*c, 1); u.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(mat); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o["stage"] = group
    return o

def board(name, o, u, v, bot, top, d0, d1, tone, group, c=.008, wob=.0035):
    """A board = strip of quads (bot/top points), pushed out from depth d0 to d1 with a chamfered front."""
    n = u.cross(v); k = len(bot); w = lambda s: rnd.uniform(-s, s)
    ring = [V((a, b)) for a, b in bot] + [V((a, b)) for a, b in reversed(top)]
    ring = [V((p.x + w(wob), p.y + w(wob))) for p in ring]
    m = len(ring); ins = []
    for i in range(m):
        e1, e2 = (ring[i] - ring[i-1]).normalized(), (ring[(i+1) % m] - ring[i]).normalized()
        n1, n2 = V((-e1.y, e1.x)), V((-e2.y, e2.x))
        ins.append(ring[i] + (n1 + n2) * (c / max(.35, 1 + n1.dot(n2))))
    at = lambda p, d: o + u * p.x + v * p.y + n * d
    vs = [at(p, d0) for p in ring] + [at(p, d1 - c) for p in ring] + [at(p, d1 + w(.0025)) for p in ins]
    s = V((rnd.uniform(0, 50), rnd.uniform(0, 50)))
    uv = [((p + s).x, (p + s).y) for p in ring + ring + ins]
    g = rnd.uniform(.86, 1.12); base = [x * g * rnd.uniform(.98, 1.02) for x in lin(PAL[tone])]; edge = lin(PAL["edge"])
    fs, cs = [], []
    for i in range(m):
        j = (i + 1) % m
        f = .55 if tone != "plank" else .3
        if tone != "plank":                      # plank sides are hidden, so leave them out
            fs.append((i, j, m+j, m+i)); cs.append([x * .82 for x in base])
        fs.append((m+i, m+j, 2*m+j, 2*m+i)); cs.append([a*(1-f) + b*f for a, b in zip(base, edge)])
    if tone != "plank":                          # close the back: overhanging ends show it
        fs.append(tuple(reversed(range(m)))); cs.append([x * .82 for x in base])
    for i in range(k - 1):
        fs.append((2*m+i, 2*m+i+1, 2*m+m-2-i, 2*m+m-1-i)); g = rnd.uniform(.93, 1.07)
        cs.append([x * g for x in base])
    return make(name, vs, fs, cs, uv, WOOD, group)

def rect(a0, a1, b0, b1, cuts=(.5,), chip=None):
    """Straight board outline; chip=(end, amount) angles one end so it looks sawn or broken."""
    xs = [a0] + [a0 + (a1 - a0) * t for t in cuts] + [a1]
    bot, top = [[x, b0] for x in xs], [[x, b1] for x in xs]
    if chip:
        (top if chip[1] > 0 else bot)[chip[0]][0] += abs(chip[1]) * (1 if chip[0] == 0 else -1)
    return bot, top

def nail(name, p, u, v, r=.0105):
    n = u.cross(v); a = rnd.uniform(0, 1); vs, fs = [], []
    for rr, d in ((r, -.004), (r * .62, .0075)):
        vs += [p + u*rr*math.cos(a+i*math.tau/5) + v*rr*math.sin(a+i*math.tau/5) + n*d for i in range(5)]
    fs = [(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)] + [tuple(range(5, 10))]
    make(name, vs, fs, [lin(PAL["iron"])]*5 + [[min(1, x*1.7) for x in lin(PAL["iron"])]], [(0, 0)]*10, IRON, 4)

# ---- the crate -------------------------------------------------------------
H = .25
b = [V((x, y, z)) for z in (.02, .56) for x, y in ((-H, -H), (H, -H), (H, H), (-H, H))]
make("core", b, [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)],
     [lin(PAL["gap"])]*6, [(0, 0)]*8, WOOD, 1)
sides = {"front": (-Y, X), "right": (X, Y), "back": (Y, -X), "left": (-X, -Y)}
for s, (n, u) in sides.items():
    o, long = n * H, s in ("front", "back")
    z = .085
    for i, h in enumerate((.145, .132, .148)):                   # three wall planks
        board(f"{s}_plank_{i+1}", o, u, Z, *rect(-.215, .215, z+.003, z+h-.003, (rnd.uniform(.35, .65),)),
              0, .010 + rnd.uniform(0, .004), "plank", 1, .007)
        z += h
    x1 = .288 if long else .251                                  # posts
    for sg, nm in ((-1, "l"), (1, "r")):
        a0, a1 = sorted((sg * (x1 - .085), sg * x1))
        # board runs up Z: local u = Z, local v = -u keeps the normal pointing outward
        board(f"{s}_post_{nm}", o, Z, -u, *rect(.080, .520, -a1, -a0), 0, .037, "frame", 2)
    r1 = .305 if long else .250
    board(f"{s}_rail_bottom", o, u, Z, *rect(-r1, r1, 0, .090, (.33, .68), (0, .012) if long else None),
          0, .054, "frame_dark", 3, .010)
    r2 = .322 if long else .250
    board(f"{s}_rail_top", o, u, Z, *rect(-r2, r2, .508, .590, (.3, .7), (-1, -.024) if long else None),
          0, .056, "frame", 3, .010)
    if long:                                                     # diagonal brace fills the opening
        a, z0, z1, w = .198, .094, .504, .085
        bo, to = [[-a, z0], [-a+w, z0], [a, z1-w]], [[-a, z0+w], [a-w, z1], [a, z1]]
        f = 1 if s == "front" else -1            # the back brace leans the other way
        if f < 0:
            bo, to = [[-x, y] for x, y in reversed(bo)], [[-x, y] for x, y in reversed(to)]
        board(f"{s}_brace", o, u, Z, bo, to, .004, .031, "brace", 4)
        for px, pz in ((-.150*f, .148), (.150*f, .450)):
            nail(f"{s}_nail_brace", o + u*px + Z*pz + n*.031, u, Z)
    for sg in (-1, 1):
        px = sg * (x1 - .043)
        for pz, d in ((.045, .054), (.549, .056)):
            nail(f"{s}_nail_rail", o + u*px + Z*pz + n*d, u, Z)
        if not long:
            for pz in (.125, .468):
                nail(f"{s}_nail_post", o + u*px + Z*pz + n*.037, u, Z)
o = Z * .56
for i in range(4):                                               # lid planks, run left-right
    y0 = -.235 + i * .1175
    board(f"lid_plank_{i+1}", o, X, Y, *rect(-.235, .235, y0+.003, y0+.1145, (rnd.uniform(.35, .65),)),
          0, .014 + rnd.uniform(0, .004), "plank", 1, .007)
for sg, nm in ((-1, "l"), (1, "r")):                             # lid frame
    a0, a1 = sorted((sg * .205, sg * .300))
    board(f"lid_side_{nm}", o, Y, -X, *rect(-.302, .302, -a1, -a0, (.32, .7), (0, .014)), .012, .062, "brace", 3, .010)
    a0, a1 = sorted((sg * .212, sg * .296))
    board(f"lid_cross_{nm}", o, X, Y, *rect(-.203, .203, a0, a1), .012, .052, "frame", 3, .009)
    for sy in (-1, 1):
        nail("lid_nail", o + X*sg*.252 + Y*sy*.250 + Z*.062, X, Y)

crate = [x for x in sc.objects if x.type == "MESH"]
co = [v.co for x in crate for v in x.data.vertices]
dims = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
tris = lambda f: sum(len(p.vertices) - 2 for x in crate if f(x) for p in x.data.polygons)
stats = {"dims": dims, "zmin": min(c.z for c in co), "tris": tris(lambda x: 1), "nail_tris": tris(lambda x: "nail" in x.name),
         "boards": sum("nail" not in x.name and x.name != "core" for x in crate),
         "nails": sum("nail" in x.name for x in crate), "core_box_tris": 12 * 23, "palette": PAL, "view_m": VIEW_M, "center_z": CZ}
json.dump(stats, open(os.path.join(PARTS, "stats.json"), "w"), indent=1); print("STATS", stats)

# ---- lights, camera, render -----------------------------------------------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value = (.75, .82, 1, 1); bg.inputs[1].default_value = .55
rig = bpy.data.objects.new("light_rig", None); sc.collection.objects.link(rig)
for nm, rot, e, c in (("key", (48, 0, -38), 3.4, (1, .93, .82)), ("fill", (62, 0, 55), .9, (.75, .85, 1))):
    l = bpy.data.lights.new(nm, "SUN"); l.energy, l.color, l.angle = e, c, .25
    q = bpy.data.objects.new(nm, l); q.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(q); q.parent = rig
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = 24 if QUICK else 128; sc.cycles.use_denoising = True
sc.cycles.device = "CPU"; r.film_transparent = True; r.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"

def shot(path, az, el, res, ortho=VIEW_M, persp=False, size=(1, 1)):
    a, e = math.radians(az), math.radians(el); d = 2.6 if persp else 4
    dr = V((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); t = V((0, 0, CZ))
    cam.location = t + dr * d; cam.rotation_euler = (math.pi/2 - e, 0, a)
    cam.data.type = "PERSP" if persp else "ORTHO"; cam.data.ortho_scale = ortho; cam.data.lens = 85
    rig.rotation_euler = (0, 0, a)               # light follows the camera so all views match
    r.resolution_x, r.resolution_y = int(res*size[0]), int(res*size[1])
    r.filepath = path; bpy.ops.render.render(write_still=True)

VIEWS = {"front": (0, 0), "side_right": (90, 0), "back": (180, 0), "side_left": (-90, 0), "top": (0, 90),
         "three_quarter_front": (32, 28), "three_quarter_back": (212, 28)}
R = 500 if QUICK else 1600
for k, (a, e) in VIEWS.items():
    shot(os.path.join(PARTS, k + ".png"), a, e, R, persp="quarter" in k)
for s in (1, 2, 3, 4):                           # build order
    for x in crate: x.hide_render = x["stage"] > s
    shot(os.path.join(PARTS, f"stage_{s}.png"), 32, 28, R // 2, persp=True)
for x in crate: x.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ref_crate.blend"), compress=True)

# wireframe: grey clay plus thin tubes along the real edges
def flat(name, c, emit):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = .9
    if emit: p.inputs["Specular IOR Level"].default_value = 0
    return m
clay, ink = flat("clay", (.55, .55, .56), 0), flat("ink", (.01, .01, .012), 1)
for x in crate:
    x.data.materials[0] = clay
    q = x.copy(); q.data = x.data.copy(); q.data.materials[0] = ink; sc.collection.objects.link(q)
    m = q.modifiers.new("wire", "WIREFRAME"); m.thickness = .0042; m.offset = 0; m.use_even_offset = False
for k in ("front", "side_right", "back", "top", "three_quarter_front"):
    a, e = VIEWS[k]; shot(os.path.join(PARTS, f"wire_{k}.png"), a, e, R // 2 if QUICK else 1000, persp="quarter" in k)

# ---- start file: only the images, at real scale, for modeling over ---------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = "METRIC"
IMAGES = os.path.join(ROOT, "models", "crate", "references")
import subprocess
subprocess.run(["python", os.path.join(ROOT, "scripts", "ref_crate_sheet.py"), PARTS, IMAGES], check=True)
col = bpy.data.collections.new("reference_images"); sc.collection.children.link(col)
q = math.pi / 2
for nm, loc, rot in (("front", (0, .8, CZ), (q, 0, 0)), ("back", (0, -.8, CZ), (q, 0, 2*q)),
                     ("side_right", (-.8, 0, CZ), (q, 0, q)), ("side_left", (.8, 0, CZ), (q, 0, -q)),
                     ("top", (0, 0, -.3), (0, 0, 0))):
    e = bpy.data.objects.new("ref_" + nm, None); col.objects.link(e)
    e.empty_display_type = "IMAGE"; e.data = bpy.data.images.load(os.path.join(IMAGES, f"crate_{nm}.jpg")); e.data.pack()
    e.empty_display_size = VIEW_M; e.empty_image_offset = (-.5, -.5); e.location = loc; e.rotation_euler = rot
    e.empty_image_side = "FRONT"; e.show_empty_image_perspective = False; e.show_empty_image_only_axis_aligned = True
    e.hide_select = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "models", "crate", "crate_start.blend"), compress=True)
