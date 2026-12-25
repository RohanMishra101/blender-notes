"""The plain barrel and every clump of moss as separate parts, for the site.
blender -b models/barrel_mossy/barrel_mossy.blend --python models/barrel_mossy/making_of/export_parts.py   The .blend is not saved."""
import bpy, os
out = os.path.normpath(os.path.join(os.path.dirname(bpy.data.filepath), '../../app/content/models/barrel-mossy/stages/parts.glb'))
bar, moss = bpy.data.objects['barrel_mossy'], bpy.data.objects['moss']
def plain(name, rgb):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = .85; return m
wood, metal, green = plain('wood_plain', (.28, .135, .055)), plain('metal_plain', (.11, .12, .11)), plain('moss_plain', (.13, .23, .028))
# Metal faces are the ones whose texture is metallic (blue channel).
im = next(n.image for n in bar.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'metallic' in n.image.name); w, h = im.size; px = im.pixels[:]; uv = bar.data.uv_layers[0].data
bar.data.materials.clear(); bar.data.materials.append(wood); bar.data.materials.append(metal)
for p in bar.data.polygons:
    u = sum(uv[i].uv[0] for i in p.loop_indices) / len(p.loop_indices); v = sum(uv[i].uv[1] for i in p.loop_indices) / len(p.loop_indices)
    p.material_index = int(px[(int(v * h) * w + int(u * w)) * im.channels + 2] > .1)
bar.name = 'barrel'; moss.data.materials.clear(); moss.data.materials.append(green)
for o in bpy.context.view_layer.objects: o.select_set(o == moss)
bpy.context.view_layer.objects.active = moss; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
clumps = [o for o in bpy.context.scene.objects if o != bar and o.type == 'MESH']
for i, o in enumerate(clumps): m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; o.name = f'clump_{i + 1:02}'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=False, export_yup=True, export_texcoords=False)
print('CHK clumps', len(clumps), os.path.getsize(out))
