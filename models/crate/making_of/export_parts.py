"""The crate's 75 separate parts as one 3D file, so the site can build the crate step by step.
blender -b models/crate/crate.blend --python models/crate/making_of/export_parts.py
Boards with a bevel are saved twice: once as they are, and once without it as <name>--sharp. The .blend is not saved."""
import bpy, os

out = os.path.normpath(os.path.join(os.path.dirname(bpy.data.filepath), '../../app/content/models/crate/stages/parts.glb'))
parts = list(bpy.data.collections['my_crate'].all_objects)
bpy.data.collections['my_crate'].hide_render = bpy.data.collections['my_crate'].hide_viewport = False
work = bpy.data.scenes.new('parts')
for o in parts: work.collection.objects.link(o); o.hide_viewport = False
bpy.context.window.scene = work

def bake(name, o, scale=1):
    dg = bpy.context.evaluated_depsgraph_get()
    n = bpy.data.objects.new('tmp', bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); n['part'] = name
    n.matrix_world = o.matrix_world.copy(); n.scale = n.scale * scale
    return n

new = [bake(o.name, o) for o in parts]
new.append(bake('plain_box', bpy.data.objects['crate_box'], 1.035))   # the first plain box, before the planks
beveled = [o for o in parts if any(m.type == 'BEVEL' for m in o.modifiers)]
for o in beveled:
    for m in o.modifiers:
        if m.type == 'BEVEL': m.show_viewport = False
bpy.context.view_layer.update()
new += [bake(o.name + '--sharp', o) for o in beveled]
for o in parts: work.collection.objects.unlink(o); o.name = 'old_' + o.name
for n in new: n.name = n['part']; del n['part']; work.collection.objects.link(n)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_active_scene=True, export_animations=False, export_yup=True, export_texcoords=False)
print('@@done', len(new), len(beveled), os.path.getsize(out))
