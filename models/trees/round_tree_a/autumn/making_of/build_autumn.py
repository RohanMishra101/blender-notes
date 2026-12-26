"""Round tree A in autumn, built from the finished summer tree: the same leaves and wood, new leaf colors, color groups, leaves on the ground.
blender -b ../../round_tree_a.blend --python build_autumn.py -- SKILL_SCRIPTS SHAPE.npz OUT.blend     (SHAPE.npz comes from autumn_design.py)"""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS, SHAPE, OUT = sys.argv[-3:]; sys.dont_write_bytecode = True; sys.path += [TOOLS, os.path.join(HERE, '..', '..', '..', 'making_of')]; import bpy, uv_tools; from build_kit import *
Z = np.load(SHAPE); n = lambda x: 'round_tree_a_autumn'+x
for o in list(D.collections['round_tree_a_parts'].all_objects): D.objects.remove(o)
D.collections.remove(D.collections['round_tree_a_parts'])
for c in ('round_tree_a', 'round_tree_a_light'): D.collections[c].name = c.replace('round_tree_a', n(''))
for x in ('_wood', '_leaves', '_light_wood', '_light_leaves'): o = D.objects['round_tree_a'+x]; o.name = o.data.name = n(x)
for x in ('_wood', '_light_wood', '_leaves'): D.materials['round_tree_a'+x].name = n(x)
for i in D.images:   # the same images as summer, one folder up
    if i.name.startswith(('leaf_clump', 'round_tree_a_wood', 'round_tree_a_light_wood')): i.filepath = '//../textures/'+i.name.split('.png')[0]+'.png'
near, light = D.collections[n('')], D.collections[n('_light')]; vl = bpy.context.view_layer.layer_collection.children; vl[light.name].hide_viewport = False
ball_uvs(D.objects[n('_leaves')], 1., uv_tools); ball_uvs(D.objects[n('_light_leaves')], 0., uv_tools)
# --- the color groups: every bunch in the drawing finds its two cards in the model
me = D.objects[n('_leaves')].data; C = {p.index: np.array(p.center) for p in me.polygons if iscard(me, p)}; ids = list(C); P = np.array(list(C.values())); G = np.zeros(len(me.polygons)); far_ = 0
for q, k in zip(Z['cards'].reshape(-1, 3), np.repeat(Z['kind'], 2)): d = np.linalg.norm(P-q, axis=1); i = int(d.argmin()); far_ = max(far_, d[i]); G[ids[i]] = {0: 0, 4: 1, 3: 2}[int(k)]
print('GROUPS gold', int((G == 1).sum()), 'red', int((G == 2).sum()), 'cards', len(ids), 'largest distance %.4f' % far_); assert far_ < .05 and len(ids) == len(Z['kind'])*2
attrs(me, group=('FLOAT', 'FACE', G)); me = D.objects[n('_light_leaves')].data; mid = Z['cards'].mean(1); g2 = []
for p in me.polygons: d = np.linalg.norm(mid-np.array(p.center), axis=1); s = np.argsort(d)[:7]; k = [{0: 0, 4: 1, 3: 2}[int(Z['kind'][i])] for i in s]; b = max((1, 2), key=k.count); g2.append(b if k.count(b) >= 4 else 0)
attrs(me, group=('FLOAT', 'FACE', g2)); print('far-away tree, colored faces', sum(x > 0 for x in g2))
# --- colors
m = D.materials[n('_leaves')]; u = next(x for x in m.node_tree.nodes if x.type == 'GROUP'); g = u.node_tree; flat_balls(g); color_groups(g, 'F5CF52', 'C2452C'); m.diffuse_color = lin('DE8234')
for k, h in (('Bottom color', 'A8502C'), ('Middle color', 'DE8234'), ('Top color', 'F6B64A'), ('First group', 'F5CF52'), ('Second group', 'C2452C')): u.inputs[k].default_value = lin(h)
gm = leaf_material(n('_ground'), g, '9A5B35', 'D9742F', 'F0A443', 'D9742F', Difference=.12); ground(n('_ground'), Z['fall_v'], Z['fall_f'], Z['heap_v'], Z['heap_f'], near, gm)
vl[light.name].hide_viewport = True; references('round_tree_a_autumn', Z['center'])
for x in bpy.context.view_layer.objects: x.select_set(False)
bpy.context.view_layer.objects.active = D.objects[n('_wood')]; D.orphans_purge(do_recursive=True)
print('NEAR', count(near)); print('LIGHT', count(light)); print('materials', [m.name for m in D.materials], [(i.name, i.filepath) for i in D.images]); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
