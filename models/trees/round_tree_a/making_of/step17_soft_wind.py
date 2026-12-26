"""Round tree A, step 17: soft wind for the whole tree, and a greener top. blender -b round_tree_a.blend --python step17_soft_wind.py -- OUT.blend
Sway: the whole tree leans, the foot stays still. Wave: rolls through the crown. Flutter: every leaf bunch at its own moment. All repeat after 240 frames."""
import bpy, sys, math
D = bpy.data; g = D.node_groups['Leaf wind']; g.nodes.clear(); g.interface.clear(); I = g.interface; N, W = g.nodes, g.links.new
I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
for n, v, t in (('Sway', .09, 'How far the top of the tree leans, in meters'), ('Wave', .06, 'The soft wave through the leaves, in meters'), ('Flutter', .018, 'Small movement of every leaf bunch, in meters'), ('Wind speed', 1., 'Whole numbers repeat without a jump')):
    s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat', description=t); s.default_value = v; s.min_value = 0
I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
def m(op, a, b=None, c=None, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: W(x, n.inputs[i])
    return n.outputs[0]
gi, go, sp, tm, po = (N.new(x) for x in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeSetPosition', 'GeometryNodeInputSceneTime', 'GeometryNodeInputPosition')); at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_VECTOR'; at.inputs[0].default_value = 'wind'
w, p = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeSeparateXYZ'); W(at.outputs['Attribute'], w.inputs[0]); W(po.outputs[0], p.inputs[0])
turn = m('MULTIPLY', m('MULTIPLY', tm.outputs['Seconds'], gi.outputs['Wind speed']), math.tau/10)   # one turn = 10 seconds = 240 frames
own = m('MULTIPLY', w.outputs[0], math.tau); leaf = at.outputs['Exists']
bend = m('POWER', m('DIVIDE', p.outputs[2], 4.3, clamp=True), 2.); lean = m('MULTIPLY', m('MULTIPLY', bend, gi.outputs['Sway']), m('MULTIPLY_ADD', m('SINE', m('MULTIPLY', turn, 2)), .8, .2))
ph = m('ADD', m('MULTIPLY_ADD', p.outputs[0], -1.5, m('MULTIPLY', turn, 3)), m('MULTIPLY', p.outputs[2], -.7)); high = m('MULTIPLY', m('SUBTRACT', p.outputs[2], 1.5), .5, clamp=True); amp = m('MULTIPLY', m('MULTIPLY', gi.outputs['Wave'], leaf), high)
fl = m('MULTIPLY', gi.outputs['Flutter'], w.outputs[1]); f1 = m('MULTIPLY', fl, m('SINE', m('MULTIPLY_ADD', turn, 5, own))); f2 = m('MULTIPLY', fl, m('SINE', m('MULTIPLY_ADD', turn, 6, m('MULTIPLY', own, 1.7))))
v = N.new('ShaderNodeCombineXYZ'); W(m('ADD', m('MULTIPLY_ADD', m('SINE', ph), amp, lean), f1), v.inputs[0]); W(f2, v.inputs[1]); W(m('MULTIPLY_ADD', m('COSINE', ph), m('MULTIPLY', amp, .6), f1), v.inputs[2])
W(gi.outputs[0], sp.inputs[0]); W(v.outputs[0], sp.inputs['Offset']); W(sp.outputs[0], go.inputs[0])
for i, n in enumerate(N): n.location = ((i % 7)*200-700, -(i//7)*190)
g.name = 'Soft wind'
for n in ('wood', 'leaves', 'light_wood', 'light_leaves'):
    o = D.objects['round_tree_a_'+n]
    for x in list(o.modifiers): o.modifiers.remove(x)
    o.modifiers.new('Soft wind', 'NODES').node_group = g
lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))+(1,)
u = next(n for n in D.materials['round_tree_a_leaves'].node_tree.nodes if n.type == 'GROUP'); u.inputs['Top color'].default_value = lin('7FC447')
for s in u.node_tree.interface.items_tree:
    if s.name == 'Top color': s.default_value = lin('7FC447')
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], relative_remap=False)
