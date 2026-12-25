"""The barrel's 32 separate parts as one 3D file, so the site can show it step by step.
blender -b models/barrel/barrel.blend --python models/barrel/making_of/export_parts.py   The .blend is not saved."""
import bpy, os
out = os.path.normpath(os.path.join(os.path.dirname(bpy.data.filepath), '../../app/content/models/barrel/stages/parts.glb'))
col = bpy.data.collections['my_barrel']; col.hide_viewport = col.hide_render = False
parts = list(col.all_objects); work = bpy.data.scenes.new('parts')
for o in parts: work.collection.objects.link(o); o.hide_viewport = False
bpy.context.window.scene = work; dg = bpy.context.evaluated_depsgraph_get(); new = []
for o in parts:
    n = bpy.data.objects.new('tmp', bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); n.matrix_world = o.matrix_world.copy(); new.append((o.name, n))
for o in parts: work.collection.objects.unlink(o); o.name = 'old_' + o.name
for name, n in new: n.name = name; work.collection.objects.link(n)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_active_scene=True, export_animations=False, export_yup=True, export_texcoords=False)
print('CHK parts', len(new), sorted(n for n, _ in new), os.path.getsize(out))
