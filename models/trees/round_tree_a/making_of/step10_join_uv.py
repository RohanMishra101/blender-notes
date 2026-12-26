"""Round tree A, step 10: clean the parts, join a copy, delete the faces nobody can see, lay out the UVs.
blender -b --factory-startup IN.blend --python step10_join_uv.py -- SKILL_SCRIPTS_FOLDER OUT.blend
The parts stay editable in the hidden collection round_tree_a_parts. The joined tree is the object round_tree_a."""
import bpy, bmesh, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; SK, OUT = sys.argv[sys.argv.index('--')+1:]; sys.path.append(SK); import uv_tools as uv
D = bpy.data; S = bpy.context.scene; old = D.objects['trunk'].users_collection[0]; old.name = 'round_tree_a_parts'; parts = sorted(old.objects, key=lambda o: o.name)

# --- 1. Root undersides: in the middle they lay on top of each other. Lift the inner ends into the trunk.
for o in parts:
    if o.name.startswith('root_'):
        for v in o.data.vertices:
            r = Vector((v.co.x, v.co.y)).length
            if v.co.z < .02 and r < .45: v.co.z = .05 if r < .25 else .004
# --- 2. Knot hole: a real hole. Its bottom goes deeper, and the trunk side gets an opening under the rim.
k = D.objects['knot_hole']; T = D.objects['trunk']; me = k.data; cap = next(p for p in me.polygons if len(p.vertices) == 6); n = cap.normal.copy(); c = cap.center.copy(); inner = set(cap.vertices)
me.calc_loop_triangles(); q = D.objects['broken_branch'].data; q.calc_loop_triangles(); br = BVHTree.FromPolygons([v.co for v in q.vertices], [t.vertices for t in q.loop_triangles]); pts = [c]+[c.lerp(me.vertices[i].co, t) for i in inner for t in (.5, 1, 1.15)]
free = min((h[3] for p in pts for h in [br.ray_cast(p+n*.1, -n)] if h[0]), default=1)-.1; deep = max(0, min(.04, free-.008)); print('KNOT the branch is %.3f m behind the hole, it goes %.3f m deeper' % (free, deep))
for i in inner: me.vertices[i].co -= n*deep
far = sorted((v for v in me.vertices if v.index not in inner), key=lambda v: (v.co-c-n*(v.co-c).dot(n)).length); ring2, ring1 = far[:6], far[6:12]
bm = bmesh.new(); bm.from_mesh(T.data); face = min((f for f in bm.faces if len(f.verts) == 4 and f.normal.dot(n) > .97), key=lambda f: (f.calc_center_median()-c).length); fn = face.normal.copy(); fo = face.verts[0].co.copy()
u = (ring1[0].co-c).normalized(); w = n.cross(u); ang = lambda v: math.atan2((v.co-c).dot(w), (v.co-c).dot(u)) % math.tau
mid = [(a.co+b.co)/2 for a, b in zip(sorted(ring1, key=ang), sorted(ring2, key=ang))]; hole = [bm.verts.new(p-fn*(p-fo).dot(fn)) for p in mid]; E = list(face.edges)+[bm.edges.new((hole[i], hole[(i+1) % 6])) for i in range(6)]
bmesh.ops.delete(bm, geom=[face], context='FACES_ONLY'); new = bmesh.ops.triangle_fill(bm, edges=E, use_beauty=True, normal=fn)['geom']
for f in [f for f in new if isinstance(f, bmesh.types.BMFace)]:
    if f.normal.dot(fn) < 0: f.normal_flip()
    if (f.calc_center_median()-c-n*(f.calc_center_median()-c).dot(n)).length < .02 and all(v in hole for v in f.verts): bm.faces.remove(f)
for f in [f for f in bm.faces if all(v in hole for v in f.verts)]: bm.faces.remove(f)
bm.to_mesh(T.data); bm.free(); T.data.shade_flat(); print('KNOT trunk faces now', len(T.data.polygons))

# --- 3. Join a copy. Every face remembers its part.
col = D.collections.new('round_tree_a'); S.collection.children.link(col); cop = []
for i, o in enumerate(parts):
    q = o.copy(); q.data = o.data.copy(); col.objects.link(q); a = q.data.attributes.new('part', 'INT', 'FACE'); m = q.data.attributes.new('fresh', 'INT', 'FACE'); names = [x.name for x in o.data.materials]
    for p in q.data.polygons: a.data[p.index].value = i; m.data[p.index].value = int(names[p.material_index] == 'fresh_wood')
    cop.append(q)
for x in bpy.context.view_layer.objects: x.select_set(False)
for q in cop: q.select_set(True)
bpy.context.view_layer.objects.active = o = cop[[p.name for p in parts].index('trunk')]; bpy.ops.object.join(); o.name = o.data.name = 'round_tree_a'; me = o.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()

# --- 4. Hidden faces. The careful test keeps every face with even a small visible corner.
total = sum(len(p.vertices)-2 for p in me.polygons); gone = uv.hidden_faces(me); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
print('HIDDEN deleted', len(gone), '| triangles', total, '->', sum(len(p.vertices)-2 for p in me.polygons))

# --- 5. Seams: neighbours that look in about the same direction stay together. The trunk is cut into its seven sides, like boards.
part = [parts[x.value].name for x in me.attributes['part'].data]
def limit(n): return 24 if n == 'trunk' else 26 if n in ('left_branch', 'right_branch') else 62 if n in ('twig', 'broken_branch') else 34 if n.startswith('root') else 48 if n.startswith(('knot', 'loose')) else 50 if n.startswith('leaf_') and 'mass' not in n else 40
flat = lambda p: Vector((p.normal.x, p.normal.y, 0)).normalized() if part[p.index] == 'trunk' and abs(p.normal.z) < .95 else p.normal   # the foot leans out: compare only the side it is on
uv.seams_by_direction(me, lambda i: limit(part[i]), flat)
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
P = uv.pieces(me)
for f in P:
    b = me.polygons[max(f, key=lambda i: me.polygons[i].area)]; nm = part[b.index]; c = b.center; tries = [Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))]
    if nm.startswith('root') or (nm.startswith('leaf_') and 'mass' not in nm): tries.insert(0, Vector((c.x, c.y, 0)))
    if 'branch' in nm or nm == 'twig': q = D.objects[nm].data.vertices; zs = sorted(q, key=lambda v: Vector((v.co.x, v.co.y)).length); tries.insert(0, sum((v.co for v in zs[-5:]), Vector())/5-sum((v.co for v in zs[:5]), Vector())/5)
    for t in tries:
        t = t.normalized()
        if abs(t.dot(b.normal)) < .93: uv.lay_along(me, f, t); break
uv.even_detail(me); uv.pack(o, .0045, True); print('UV pieces', len(P))
me.materials.clear(); me.materials.append(D.materials['leaves'])
for p in me.polygons: p.material_index = 0
S['part_names'] = [p.name for p in parts]; me.shade_flat(); o.select_set(True); bpy.context.view_layer.objects.active = o
old.hide_render = True; bpy.context.view_layer.layer_collection.children[old.name].hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
