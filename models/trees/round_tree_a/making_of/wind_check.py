"""Measures the soft wind and renders one loop. blender -b round_tree_a.blend --python wind_check.py -- DIR first step"""
import bpy, sys
from mathutils import Vector
O, a, k = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); S = bpy.context.scene; D = bpy.data
def pts(o, f): S.frame_set(f); return [v.co.copy() for v in D.objects[o].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]
if a == 0:
    for o in ('round_tree_a_wood', 'round_tree_a_leaves'):
        F = {f: pts(o, f) for f in (1, 13, 25, 37, 49, 61, 121, 240, 241)}; mv = lambda x, y: max((p-q).length for p, q in zip(F[x], F[y])); base = [v.co for v in D.objects[o].data.vertices]
        print('WIND', o, 'largest move from rest %.3f m' % max((p-q).length for f in F for p, q in zip(F[f], base)), 'loop gap %.5f' % mv(1, 241), 'one frame %.4f' % mv(240, 241), 'foot %.4f' % max([(p-q).length for p, q in zip(F[13], base) if q.z < .1] or [0]))
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 16; S.render.resolution_x = S.render.resolution_y = 480; S.view_settings.view_transform = 'Standard'; D.collections['round_tree_a'].hide_render = False; D.collections['round_tree_a_light'].hide_render = True
for o in D.objects:
    if o.name.startswith('ref'): o.hide_render = True
w = S.world = D.worlds.new('w'); g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (.62, .68, .76, 1); g.inputs[1].default_value = .8; l = D.lights.new('s', 'SUN'); l.energy = 2.7; q = D.objects.new('s', l); S.collection.objects.link(q); q.rotation_euler = Vector((-.38, -.62, .72)).to_track_quat('Z', 'Y').to_euler()
c = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.location = (3.2, -9.2, 3.0); c.data.lens = 68; c.rotation_euler = (Vector((0, 0, 2.2))-c.location).to_track_quat('-Z', 'Y').to_euler()
for f in range(a, 120, k): S.frame_set(1+f*2); S.render.filepath = f'{O}/{f:03}.png'; bpy.ops.render.render(write_still=True)
