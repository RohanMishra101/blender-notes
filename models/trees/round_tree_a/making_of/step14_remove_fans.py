"""Round tree A: removes the five leaf fans (15 leaves) from the joined tree and from the editable parts. The user did not like them.
blender -b --factory-startup IN.blend --python step14_remove_fans.py -- OUT.blend"""
import bpy, bmesh, re, sys
S = bpy.context.scene; names = list(S['part_names']); fan = {i for i, n in enumerate(names) if re.fullmatch(r'leaf_\d+', n)}; me = bpy.data.objects['round_tree_a'].data; bm = bmesh.new(); bm.from_mesh(me); lay = bm.faces.layers.int['part']
old = [f for f in bm.faces if f[lay] in fan]; a = len(old); bmesh.ops.delete(bm, geom=old, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
for i in fan: o = bpy.data.objects.get(names[i]); m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
print('FANS faces removed', a, '| parts removed', len(fan), '| triangles now', sum(len(p.vertices)-2 for p in me.polygons)); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], relative_remap=False)
