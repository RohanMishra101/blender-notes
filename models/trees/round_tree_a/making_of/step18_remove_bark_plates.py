"""Round tree A, step 18: removes the five loose bark plates and bakes the soft shadow of the trunk again.
blender -b round_tree_a.blend --python step18_remove_bark_plates.py -- WOOD.npz OUT.npz OUT.blend     (WOOD.npz from step15). The bark pattern stays the same."""
import bpy, bmesh, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tree_paint import bake_ao
SRC, OUT, BLEND = sys.argv[-3:]; D = bpy.data; d = dict(np.load(SRC)); names = [str(n) for n in d['names']]; o = D.objects['round_tree_a_wood']; me = o.data; gone = {i for i, n in enumerate(names) if n.startswith('loose_bark')}
bm = bmesh.new(); bm.from_mesh(me); lay = bm.faces.layers.int['part']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] in gone], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
for n in [x.name for x in D.objects if x.name.startswith('loose_bark')]: m = D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(m)
S = bpy.context.scene; eng = S.render.engine; world = S.world; mat = me.materials[0]; md = o.modifiers[0]; md.show_render = md.show_viewport = False; col = D.collections['round_tree_a']; hr = col.hide_render; col.hide_render = False
ao = bake_ao(o, d['poly'].shape[0]); old = d['ao']; keep = (d['poly'] >= 0) & ~np.isin(d['part'][d['poly']], list(gone)); d['ao'] = np.where(keep, ao, old); print('AO mean before %.3f after %.3f, pixels at zero %d' % (old[keep].mean(), ao[keep].mean(), (ao[keep] < .001).sum()))
o.data.materials.append(mat); md.show_render = md.show_viewport = True; col.hide_render = hr; S.render.engine = eng
if world is None and S.world: w = S.world; S.world = None; D.worlds.remove(w)
np.savez(OUT, **d); print('WOOD triangles', sum(len(p.vertices)-2 for p in o.data.polygons), 'objects left', [x.name for x in D.objects if 'bark' in x.name]); bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=False)
