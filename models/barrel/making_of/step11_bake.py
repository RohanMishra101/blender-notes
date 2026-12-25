"""Barrel step 11: bake one painted look into three 2048 px images.
blender -b barrel.blend --python step11_bake.py -- <work folder> F mossy"""
import bpy, sys
W, LOOK, NAME = sys.argv[-3:]; W += '/'
S = bpy.context.scene
o = bpy.data.objects.get('barrel') or bpy.data.objects['barrel_orange']
for x in S.objects: x.hide_render = x != o
if o.data.materials[0].name == 'wood': kinds = [m.name for m in o.data.materials]
else: sys.exit('the barrel already has its final material; bake from the step 9 file')

def material(metal, what, target):
    m = bpy.data.materials.new('bake'); N = m.node_tree.nodes; L = m.node_tree.links.new
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    def img(f, data):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(W + LOOK + f, check_existing=True)
        if data: t.image.colorspace_settings.name = 'Non-Color'
        if 'painted' in o.data.uv_layers:                     # after step 12 the painted images still belong to the first layout
            v = N.new('ShaderNodeUVMap'); v.uv_map = 'painted'; L(v.outputs[0], t.inputs[0])
        return t.outputs[0]
    if what == 'normal':
        n = N.new('ShaderNodeBump'); n.inputs['Distance'].default_value = .004
        L(img('_h.png', 1), n.inputs['Height']); L(n.outputs[0], b.inputs['Normal'])
    else:
        e = N.new('ShaderNodeEmission'); L(e.outputs[0], out.inputs[0])
        if what == 'basecolor':                               # color x soft shadow; no pale edges
            ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .07
            r = N.new('ShaderNodeMapRange'); L(ao.outputs['AO'], r.inputs['Value'])
            for k, v in (('From Min', .25), ('From Max', .85), ('To Min', .4)): r.inputs[k].default_value = v
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
            L(img('_c.png', 0), x.inputs[6]); L(r.outputs[0], x.inputs[7]); L(x.outputs[2], e.inputs[0])
        else:                                                 # green = roughness, blue = metallic
            c = N.new('ShaderNodeCombineColor'); c.inputs[0].default_value = 1; c.inputs[2].default_value = metal
            L(img('_r.png', 1), c.inputs[1]); L(c.outputs[0], e.inputs[0])
    t = N.new('ShaderNodeTexImage'); t.image = target; N.active = t; t.select = True
    return m

S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'CUDA'; p.get_devices()
for d in p.devices: d.use = d.type == 'CUDA'
S.cycles.device = 'GPU'; S.view_settings.view_transform = 'Standard'
o.hide_set(False); [x.select_set(False) for x in bpy.context.view_layer.objects]
o.select_set(True); bpy.context.view_layer.objects.active = o
S.render.bake.margin = 8; S.render.bake.margin_type = 'EXTEND'
for what, n in (('basecolor', 64), ('normal', 32), ('roughness_metallic', 4)):
    im = bpy.data.images.new(what, 2048, 2048, alpha=False); im.colorspace_settings.name = 'sRGB' if what == 'basecolor' else 'Non-Color'
    wood, metal = material(0, what, im), material(.35, what, im)
    for i, k in enumerate(kinds): o.data.materials[i] = metal if k.startswith('metal') else wood
    S.cycles.samples = n
    bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT')
    im.filepath_raw = W + f'barrel_{NAME}_{what}.png'; im.file_format = 'PNG'; im.save(); print('CHK baked', NAME, what)
