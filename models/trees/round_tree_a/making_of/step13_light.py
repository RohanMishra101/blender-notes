"""Round tree A, step 13: the light version for the forest far away, at most 400 triangles. Same balls and trunk, no small details, its own small texture.
blender -b --factory-startup IN.blend --python step13_light.py -- SKILL_SCRIPTS_FOLDER MAKING_OF_FOLDER OUT.blend"""
import bpy, bmesh, sys, os, math
from collections import defaultdict
from mathutils import Vector
sys.dont_write_bytecode = True; SK, HERE, OUT = sys.argv[sys.argv.index('--')+1:]; sys.path += [SK, HERE]; import uv_tools as uv; from tree_paint import paint
D = bpy.data; S = bpy.context.scene; names = list(S['part_names']); col = D.collections.new('round_tree_a_light'); S.collection.children.link(col); tris = lambda me: sum(len(p.vertices)-2 for p in me.polygons)
def make(ratio):
    bm = bmesh.new(); lay = bm.faces.layers.int.new('part'); bm.faces.layers.int.new('fresh')
    def put(vs, fs, n):
        v = [bm.verts.new(x) for x in vs]
        for f in fs: bm.faces.new([v[i] for i in f])[lay] = names.index(n)
    for n in ('big_ball', 'left_ball', 'right_ball', 'front_ball', 'back_ball', 'leaf_mass_5', 'leaf_mass_6', 'leaf_mass_7'):
        o = D.objects.new('t', D.objects[n].data.copy()); S.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio if 'ball' in n else .3; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); put([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons], n); ev.to_mesh_clear(); D.objects.remove(o)
    for n in ('left_branch', 'right_branch'): me = D.objects[n].data; put([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons], n)
    from design import build; import numpy as np; V, F, part, *_ = build(); fs = [f for f, k in zip(F, part) if k == 0 and len(f) == 4]; ids = sorted({i for f in fs for i in f}); at = {j: i for i, j in enumerate(ids)}; put([Vector(V[j])+Vector((0, 0, .18 if V[j][2] > 2.1 else 0)) for j in ids], [[at[j] for j in f] for f in fs]+[[at[j] for j in sorted((j for j in ids if V[j][2] < .01), key=lambda j: -math.atan2(V[j][1], V[j][0]))]], 'trunk')
    for i in range(1, 6):   # a root is one long wedge
        n = f'root_{i}'; d = max((v.co for v in D.objects[n].data.vertices), key=lambda c: Vector((c.x, c.y)).length); a = Vector((d.x, d.y, 0)).normalized(); e = Vector((-a.y, a.x, 0)); h = .24; put([a*.14-e*.13+Vector((0, 0, .012)), a*.14+e*.13+Vector((0, 0, .012)), a*.14+Vector((0, 0, h+.10)), Vector((d.x, d.y, 0)), a*.50+Vector((0, 0, h*.52))], [[0, 3, 4], [0, 4, 2], [3, 1, 4], [4, 1, 2], [0, 1, 3]], n)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); me = D.meshes.new('round_tree_a_light'); bm.to_mesh(me); bm.free(); hid = uv.hidden_faces(me); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in hid], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); return me
for ratio in (.9, .8, .75, .7, .65, .6, .55, .5):
    me = make(ratio); print('LIGHT ratio', ratio, 'triangles', tris(me))
    if tris(me) <= 400: break
    D.meshes.remove(me)
me.shade_flat(); o = D.objects.new('round_tree_a_light', me); col.objects.link(o); [x.select_set(False) for x in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT'); part = [x.value for x in me.attributes['part'].data]; side = lambda p: Vector((p.normal.x, p.normal.y, 0)).normalized() if part[p.index] == names.index('trunk') and abs(p.normal.z) < .95 else p.normal
uv.seams_by_direction(me, lambda i: 24 if names[part[i]] == 'trunk' or 'branch' in names[part[i]] else 40, side); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.object.mode_set(mode='OBJECT'); uv.even_detail(me); uv.pack(o, .019, True)
paint(o, names, 512, os.path.join(os.path.dirname(OUT), 'textures'), 'round_tree_a_light', lines=0, full=False)
full = D.objects['round_tree_a']; [x.select_set(False) for x in bpy.context.view_layer.objects]; full.select_set(True); bpy.context.view_layer.objects.active = full; col.hide_render = True; bpy.context.view_layer.layer_collection.children[col.name].hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
