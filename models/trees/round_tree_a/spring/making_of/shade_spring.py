"""Round tree A in spring: the look, taken from the summer tree. Same leaf shader in spring green, a blossom shader made the same way, and the same bark.
blender -b round_tree_a_spring.blend --python shade_spring.py -- SUMMER.blend OUT.blend     (after build_spring.py. OUT must lie next to a textures folder with blossom_clump.png)"""
import bpy, sys, os
SUMMER, OUT = sys.argv[-2:]; D = bpy.data; n = lambda x: 'round_tree_a_spring'+x; lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))+(1,)
with D.libraries.load(SUMMER, link=False) as (a, b): b.materials = ['round_tree_a_leaves', 'round_tree_a_wood', 'round_tree_a_light_wood']
for x in ('_leaves', '_wood', '_light_wood'): D.materials['round_tree_a'+x].name = n(x)
for i in D.images:   # the same images as summer, one folder up
    if i.name.startswith(('leaf_clump', 'round_tree_a_wood', 'round_tree_a_light_wood')): i.filepath = '//../textures/'+i.name.split('.png')[0]+'.png'
u = next(x for x in D.materials[n('_leaves')].node_tree.nodes if x.type == 'GROUP')
for k, h in (('Bottom color', '4F8F3C'), ('Middle color', '83BF4C'), ('Top color', 'ABDD6A')): u.inputs[k].default_value = lin(h)
# the balls inside the crown have their own UVs now, so they take one solid color and not the leaf picture
g = u.node_tree; N, W = g.nodes, g.links.new; im = N['Leaf image']; at = next(x for x in N if x.type == 'ATTRIBUTE' and x.attribute_name == 'leaf'); grey = next(l.to_node for l in g.links if l.from_node == im and l.from_socket.name == 'Color')
f = N.new('ShaderNodeMath'); f.operation = 'LESS_THAN'; f.inputs[1].default_value = .5; W(at.outputs['Alpha'], f.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; W(f.outputs[0], mx.inputs[0]); W(im.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.74, .74, .74, 1); W(mx.outputs[2], grey.inputs[0]); f.location, mx.location = (-500, -1050), (-340, -900)
cut = next(l.to_node for l in g.links if l.from_node == im and l.from_socket.name == 'Alpha'); to = [l.to_socket for l in g.links if l.from_node == cut]; q = N.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; q.location = (560, -200); W(cut.outputs[0], q.inputs[0]); W(f.outputs[0], q.inputs[1]); [W(q.outputs[0], s) for s in to]
# --- blossom shader: same light as the leaves, but the picture chooses between shade, blossom, light and flower middle
g = D.node_groups.new('Blossom shader', 'ShaderNodeTree'); I = g.interface; N, W = g.nodes, g.links.new
for a, t, v in (('Shade color', 'NodeSocketColor', lin('D9809B')), ('Blossom color', 'NodeSocketColor', lin('F4A9BE')), ('Light color', 'NodeSocketColor', lin('FFDCE5')), ('Flower middle', 'NodeSocketColor', lin('C9566F')), ('Difference', 'NodeSocketFloat', .10), ('Sun direction', 'NodeSocketVector', (-.38, -.62, .72)), ('Sun strength', 'NodeSocketFloat', .34), ('Shade', 'NodeSocketFloat', .74), ('Corner shade', 'NodeSocketFloat', .22)): s = I.new_socket(a, in_out='INPUT', socket_type=t); s.default_value = v
I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
def m_(op, a, b=None, c=None, clamp=False):
    x = N.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
    for i, q in enumerate((a, b, c)):
        if q is None: continue
        if isinstance(q, (int, float)): x.inputs[i].default_value = q
        else: W(q, x.inputs[i])
    return x.outputs[0]
def mix(f, a, b): x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; W(f, x.inputs[0]); W(a, x.inputs[6]); W(b, x.inputs[7]); return x.outputs[2]
at = N.new('ShaderNodeAttribute'); at.attribute_name = 'leaf'; sp = N.new('ShaderNodeSeparateColor'); W(at.outputs['Color'], sp.inputs[0]); _, rand, sky = sp.outputs
im = N.new('ShaderNodeTexImage'); im.name = 'Blossom image'; im.image = D.images.load(os.path.join(os.path.dirname(OUT), 'textures', 'blossom_clump.png')); im.image.filepath = '//textures/blossom_clump.png'; im.image.colorspace_settings.name = 'Non-Color'; sg = N.new('ShaderNodeSeparateColor'); W(im.outputs[0], sg.inputs[0]); flat = m_('LESS_THAN', at.outputs['Alpha'], .5); grey = m_('ADD', m_('MULTIPLY', sg.outputs[0], m_('SUBTRACT', 1, flat)), m_('MULTIPLY', flat, .86))   # petals and pink points have no picture, only a color
t = m_('MULTIPLY_ADD', m_('SUBTRACT', rand, .5), m_('MULTIPLY', gi.outputs['Difference'], 2.), m_('MULTIPLY_ADD', grey, 3.1, -2.1)); c = mix(m_('MULTIPLY', t, 2, clamp=True), gi.outputs['Shade color'], gi.outputs['Blossom color']); c = mix(m_('MULTIPLY_ADD', t, 2, -1, True), c, gi.outputs['Light color']); c = mix(m_('LESS_THAN', grey, .60), c, gi.outputs['Flower middle'])
nm = N.new('ShaderNodeAttribute'); nm.attribute_name = 'light_normal'; vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; W(nm.outputs['Vector'], vt.inputs[0]); no = N.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'; W(gi.outputs['Sun direction'], no.inputs[0]); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; W(vt.outputs[0], dt.inputs[0]); W(no.outputs[0], dt.inputs[1])
sun = m_('MULTIPLY_ADD', m_('MULTIPLY_ADD', dt.outputs['Value'], .62, .38, True), gi.outputs['Sun strength'], gi.outputs['Shade']); corner = m_('SUBTRACT', 1, m_('MULTIPLY', gi.outputs['Corner shade'], m_('SUBTRACT', 1, sky))); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; W(c, sc.inputs[0]); W(m_('MULTIPLY', sun, corner), sc.inputs['Scale'])
e = N.new('ShaderNodeEmission'); W(sc.outputs[0], e.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); W(m_('MAXIMUM', flat, m_('GREATER_THAN', im.outputs[1], .5)), ms.inputs[0]); W(tr.outputs[0], ms.inputs[1]); W(e.outputs[0], ms.inputs[2]); W(ms.outputs[0], go.inputs[0])
for i, x in enumerate(N): x.location = ((i % 7)*210-800, -(i//7)*230)
bm_ = D.materials.new(n('_blossoms')); bm_.surface_render_method = 'DITHERED'; bm_.diffuse_color = (.90, .40, .52, 1); bm_.node_tree.nodes.clear(); q = bm_.node_tree.nodes.new('ShaderNodeGroup'); q.node_tree = g; q.width = 240; q.location = (-300, 0); x = bm_.node_tree.nodes.new('ShaderNodeOutputMaterial'); bm_.node_tree.links.new(q.outputs[0], x.inputs[0])
for x, m in (('_wood', '_wood'), ('_light_wood', '_light_wood'), ('_leaves', '_leaves'), ('_light_leaves', '_leaves'), ('_blossoms', '_blossoms'), ('_petals', '_blossoms'), ('_light_blossoms', '_blossoms')): me = D.objects[n(x)].data; me.materials.clear(); me.materials.append(D.materials[n(m)])
D.orphans_purge(do_recursive=True); print('SHADE materials', [m.name for m in D.materials], 'images', [(i.name, i.filepath, i.size[0]) for i in D.images if 'references' not in i.filepath], 'groups', [x.name for x in D.node_groups]); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
