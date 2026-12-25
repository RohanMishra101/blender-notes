"""The barrel in plain colors, for the site.
blender -b models/barrel_mossy/barrel_mossy.blend --python models/barrel_mossy/making_of/export_parts.py   The .blend is not saved."""
import bpy, os
out = os.path.normpath(os.path.join(os.path.dirname(bpy.data.filepath), '../../app/content/models/barrel-mossy/stages/parts.glb'))
bar = bpy.data.objects['barrel_mossy']
def plain(name, rgb):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = .85; return m
wood, metal = plain('wood_plain', (.28, .135, .055)), plain('metal_plain', (.11, .12, .11))
# Metal faces are the ones whose texture is metallic (blue channel).
im = next(n.image for n in bar.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'metallic' in n.image.name); w, h = im.size; px = im.pixels[:]; uv = bar.data.uv_layers[0].data
bar.data.materials.clear(); bar.data.materials.append(wood); bar.data.materials.append(metal)
for p in bar.data.polygons:
    u = sum(uv[i].uv[0] for i in p.loop_indices) / len(p.loop_indices); v = sum(uv[i].uv[1] for i in p.loop_indices) / len(p.loop_indices)
    p.material_index = int(px[(int(v * h) * w + int(u * w)) * im.channels + 2] > .1)
bar.name = 'barrel'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=False, export_yup=True, export_texcoords=False)
print('CHK', os.path.getsize(out))
