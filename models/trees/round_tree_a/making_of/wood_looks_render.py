"""Round tree A: renders the wood looks on the real tree. blender -b round_tree_a.blend --python wood_looks_render.py -- DIR 123"""
import bpy, sys
from mathutils import Vector
O, L = sys.argv[-2:]; S = bpy.context.scene; D = bpy.data; D.collections['round_tree_a'].hide_render = False; D.collections['round_tree_a_light'].hide_render = True
for o in D.objects:
    if o.name.startswith('ref'): o.hide_render = True
S.render.engine = 'CYCLES'; S.cycles.samples = 40; S.cycles.transparent_max_bounces = 64; S.cycles.use_denoising = False; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for x in p.devices: x.use = True
S.cycles.device = 'GPU'; S.view_settings.view_transform = 'Standard'; S.render.resolution_x = S.render.resolution_y = 720
w = S.world = D.worlds.new('w'); g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (.62, .68, .76, 1); g.inputs[1].default_value = .8
l = D.lights.new('s', 'SUN'); l.energy = 2.7; l.angle = .1; q = D.objects.new('s', l); S.collection.objects.link(q); q.rotation_euler = Vector((-.38, -.62, .72)).to_track_quat('Z', 'Y').to_euler()
c = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(c); S.camera = c; S.frame_set(1)
t = [n for s in D.objects['round_tree_a_wood'].material_slots for n in s.material.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
for n in L:
    t.image = D.images.load(f'{O}/{n}.png')
    for i, (a, f, ln) in enumerate((((0, 0, 2.2), (3.2, -9.2, 3.0), 68), ((.05, 0, .98), (-.75, -4.0, 1.75), 60))):
        c.location = f; c.data.lens = ln; c.rotation_euler = (Vector(a)-Vector(f)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{O}/r{n}{i}.png'; bpy.ops.render.render(write_still=True)
