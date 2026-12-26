"""Round tree A: adds parts of the approved drawing to the open file, one object per part. Nothing that is already there is changed, except the hidden top of the trunk in step 5.
blender -b --factory-startup IN.blend --python add_parts.py -- MAKING_OF_FOLDER OUT.blend "part name" ["part name" ...]
Step 2: "root"    Step 3: "left branch" "right branch"    Step 4: "broken branch" "twig"    Step 5: "big ball"
Step 6: "left ball" "right ball" "front ball" "back ball"    Step 7: "leaf mass"    Step 8: "leaf" "twig leaves"    Step 9: "knot hole" "loose bark" """
import bpy, bmesh, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
HERE, OUT, *WANT = sys.argv[sys.argv.index('--')+1:]; sys.path.insert(0, HERE); from design import build
V, F, part, tone, marks, names = build(); trunk = bpy.data.objects['trunk']; mine = trunk.users_collection[0]; made = []
def tree(o): m = o.data; m.calc_loop_triangles(); return BVHTree.FromPolygons([v.co for v in m.vertices], [t.vertices for t in m.loop_triangles])
def light_wood():   # fresh wood where something broke off
    m = bpy.data.materials.get('fresh_wood')
    if not m: m = bpy.data.materials.new('fresh_wood'); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); c = (.66, .42, .21, 1); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .85; m.diffuse_color = c
    return m
LEAVES = {'big ball', 'left ball', 'right ball', 'front ball', 'back ball', 'leaf mass', 'leaf', 'twig leaves'}
def green():   # one plain green for now, the real colors come in step 11
    m = bpy.data.materials.get('leaves')
    if not m: m = bpy.data.materials.new('leaves'); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); c = (.20, .42, .07, 1); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .85; m.diffuse_color = c
    return m
for want in WANT:
    host = bpy.data.objects['right_branch' if want == 'twig' else 'trunk']; bv = tree(host)
    ids = [p for p, n in names.items() if n == want]
    for i, p in enumerate(ids, 1):
        name = want.replace(' ', '_')+(f'_{i}' if len(ids) > 1 else '')
        if name in bpy.data.objects: raise SystemExit(f'Error: {name} is already in the file')
        fs = [f for f, k in zip(F, part) if k == p]; bm = bmesh.new(); vs = {j: bm.verts.new(V[j]) for f in fs for j in f}; light = [t == 0 and want not in LEAVES for t, k in zip(tone, part) if k == p]
        for f, l in zip(fs, light): bm.faces.new([vs[j] for j in f]).material_index = int(l)
        if want == 'root':   # close the underside and the inner end: on the curved planet the tips lift a little and a low camera would look inside
            j = min(vs); [bm.faces.new([vs[j+x] for x in q]) for q in ((0, 4, 7, 3), (4, 8, 11, 7), (8, 12, 15, 11), (0, 1, 2, 3))]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_flat(); me.materials.append(green() if want in LEAVES else bpy.data.materials['wood']); [me.materials.append(light_wood()) for _ in range(any(light))]; o = bpy.data.objects.new(name, me); mine.objects.link(o); made.append(o)
        if want == 'broken branch':   # its open base must be completely inside the trunk: slide it back along the branch
            back = -Vector((.62, -.62, .55)).normalized(); base = sorted(me.vertices, key=lambda v: v.co.dot(-back))[:6]
            out = lambda v: (lambda c, nn, _i, _d: (v.co-c).dot(nn) > -.01)(*bv.find_nearest(v.co))
            for _ in range(20):
                if not any(out(v) for v in base): break
                for v in base: v.co += back*.01
        if want == 'big ball':   # in the drawing the trunk only touches the ball: make it longer along its own edges, so it ends hidden inside the leaves
            top = [v for v in trunk.data.vertices if v.co.z > 2.1]; ball = tree(o); push = []
            for v in top:
                low = min(((set(e.vertices)-{v.index}).pop() for e in trunk.data.edges if v.index in e.vertices), key=lambda k: trunk.data.vertices[k].co.z); push.append((v.co-trunk.data.vertices[low].co).normalized())
            for v, d in zip(top, push): v.co += d*.18
            trunk.data.update(); bv = tree(trunk); print('TRUNK top', len(top), 'points, now deep in the ball cm', [round(100*(lambda c, nn, _i, _d: (c-v.co).dot(nn))(*ball.find_nearest(v.co))) for v in top])
        ins = []
        for v in me.vertices: c, nn, _, dist = bv.find_nearest(v.co); ins.append((v.co-c).dot(nn) < 0)
        r = [Vector((v.co.x, v.co.y)).length for v in me.vertices]; print('PART', name, 'triangles', sum(len(f.vertices)-2 for f in me.polygons), '| points inside', host.name, sum(ins), 'of', len(ins), '| reaches %.2f m, lowest %.3f m, highest %.2f m' % (max(r), min(v.co.z for v in me.vertices), max(v.co.z for v in me.vertices)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in mine.objects]; bpy.context.view_layer.objects.active = trunk; bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.blend', '_joined.blend'), copy=True)
