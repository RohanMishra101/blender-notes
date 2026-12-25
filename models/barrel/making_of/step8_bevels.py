"""Barrel step 8: small bevels on the edges people see, then one joined copy without the hidden faces."""
import bpy, bmesh, math, sys, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = sys.argv[-1]
WOOD, METAL = .006, .004
sc = bpy.context.scene; mine = bpy.data.collections['my_barrel']; parts = list(mine.objects)

def bevel(o, width, pick):
    me = o.data; b = bmesh.new(); b.from_mesh(me); lay = b.edges.layers.float.new('bevel_weight_edge'); b.edges.ensure_lookup_table(); n = 0
    for e in b.edges:
        if pick(e.verts[0].co, e.verts[1].co, e): e[lay] = 1; n += 1
    b.to_mesh(me); b.free()
    m = o.modifiers.new('Bevel', 'BEVEL'); m.width = width; m.segments = 1; m.limit_method = 'WEIGHT'; m.use_clamp_overlap = True
    return n
for o in parts:
    if o.name.startswith('plank_'):
        i = int(o.name[6:8]); a = math.radians(-90 + 30*(i - 1)); d = Vector((math.cos(a), math.sin(a), 0)); top = max(v.co.z for v in o.data.vertices); broken = i in (4, 8)
        def pick(p, q, e):
            out = all(f.normal.dot(d) > .8 for f in e.link_faces[:1]) or all(f.normal.dot(d) > .8 for f in e.link_faces[1:])
            along = abs(p.z - q.z) > .05
            if along: return out                               # the two long outer edges
            return not broken and min(p.z, q.z) > top - .001   # the rim; broken ends stay sharp
        bevel(o, WOOD, pick)
    elif o.name.startswith('band_'):
        r = {round(v.co.z, 4): 0 for v in o.data.vertices}
        for v in o.data.vertices: r[round(v.co.z, 4)] = max(r[round(v.co.z, 4)], v.co.xy.length)
        bevel(o, METAL, lambda p, q, e: abs(p.z - q.z) < 1e-4 and min(p.xy.length, q.xy.length) > r[round(p.z, 4)] - .001)
    elif o.name == 'inside':                                   # down to the floor, so the backs of the planks are never seen
        low = min(v.co.z for v in o.data.vertices)
        for v in o.data.vertices:
            if v.co.z < low + .001: v.co.z = .002
    elif o.name.startswith('lid_'):
        across = Vector((-math.sin(math.radians(28)), math.cos(math.radians(28)), 0)); zt = max(v.co.z for v in o.data.vertices)
        bevel(o, .004, lambda p, q, e: min(p.z, q.z) > zt - 1e-4 and abs((q - p).normalized().dot(across)) < .001 and (q - p).length > .1 and abs(p.dot(across)) < .2)

# One joined object for the game.
dg = bpy.context.evaluated_depsgraph_get(); mats = [bpy.data.materials[n] for n in ('wood', 'metal', 'metal_light', 'inside_dark')]
b = bmesh.new()
for o in parts:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); slot = mats.index(me.materials[0])
    for p in me.polygons: p.material_index = slot
    b.from_mesh(me); bpy.data.meshes.remove(me)
full = bpy.data.meshes.new('barrel_full'); b.to_mesh(full)
# Delete a face only when nobody can see any part of it, from any direction.
b.faces.ensure_lookup_table(); b.faces.index_update(); tree = BVHTree.FromBMesh(b); rnd = random.Random(1); N = 260; gold = math.pi*(3 - 5**.5)
dirs = [Vector((math.sqrt(1 - z*z)*math.cos(gold*i), math.sqrt(1 - z*z)*math.sin(gold*i), z)) for i in range(N) for z in [1 - 2*(i + .5)/N]]
def seen(f):
    vs = [v.co for v in f.verts]; mid = f.calc_center_median(); pts = [mid] + [mid.lerp(v, .97) for v in vs]
    for _ in range(26):
        k = rnd.randrange(len(vs)); s, t = sorted((rnd.random(), rnd.random())); pts.append(mid*s + vs[k]*(t - s) + vs[k-1]*(1 - t))
    use = [d for d in dirs if d.dot(f.normal) > .02]
    return any(tree.ray_cast(p + f.normal*2e-5, d, 5)[0] is None for p in pts for d in use)
# Second test for thin slits: look at the whole barrel from 90 sides and keep every face that is hit.
hit = set()
for i in range(90):
    z = 1 - 2*(i + .5)/90; d = Vector((math.sqrt(1 - z*z)*math.cos(gold*i + .4), math.sqrt(1 - z*z)*math.sin(gold*i + .4), z)); u = d.orthogonal().normalized(); w = d.cross(u)
    for x in range(-90, 91):
        for y in range(-90, 91): hit.add(tree.ray_cast(Vector((0, 0, .45)) + d*3 + u*(x*.0063 + .0002) + w*(y*.0063 + .0005), -d)[2])
hidden = [f for f in b.faces if f.index not in hit and not seen(f)]; print('CHK hidden faces', len(hidden), 'of', len(b.faces))
bmesh.ops.delete(b, geom=hidden, context='FACES')
me = bpy.data.meshes.new('barrel'); b.to_mesh(me); b.free()
for m in mats: me.materials.append(m)
final = bpy.data.collections.new('barrel_final'); final.color_tag = 'COLOR_04'; sc.collection.children.link(final); o = bpy.data.objects.new('barrel', me); final.objects.link(o)
vl = bpy.context.view_layer; vl.layer_collection.children['my_barrel'].exclude = True      # show one barrel at a time
vl.active_layer_collection = vl.layer_collection.children['barrel_final']; vl.objects.active = o; o.select_set(True)
if '--test' in sys.argv: full.use_fake_user = True
else: bpy.data.meshes.remove(full)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
