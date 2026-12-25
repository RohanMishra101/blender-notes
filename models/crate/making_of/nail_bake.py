"""Crate: move the nails' part of the three images to the new layout. Everything else in the images stays the same."""
import bpy,sys,bmesh
W=sys.argv[-1];S=bpy.context.scene;S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices();[setattr(d,'use',d.type=='CUDA') for d in p.devices];S.cycles.device='GPU';S.view_settings.view_transform='Standard'
o=bpy.data.objects['crate'];n=o.copy();n.data=o.data.copy();S.collection.objects.link(n);keep=set(o['nail_faces']);b=bmesh.new();b.from_mesh(n.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f in b.faces if f.index not in keep],context='FACES');b.to_mesh(n.data);b.free()
for x in S.objects:x.hide_render=x!=n
for x in bpy.context.view_layer.objects:x.select_set(False)
n.select_set(True);bpy.context.view_layer.objects.active=n;S.render.bake.margin=5;S.render.bake.margin_type='EXTEND';S.render.bake.use_clear=False;S.cycles.samples=8
src={('basecolor' if 'base' in i.image.name else 'normal' if 'normal' in i.image.name else 'roughness_metallic'):i.image for i in o.data.materials[0].node_tree.nodes if i.type=='TEX_IMAGE'};print('CHK src',{k:v.filepath for k,v in src.items()})
for k,im in src.items():
    m=bpy.data.materials.new('b');N=m.node_tree.nodes;L=m.node_tree.links.new;bs=next(x for x in N if x.type=='BSDF_PRINCIPLED');out=next(x for x in N if x.type=='OUTPUT_MATERIAL')
    u=N.new('ShaderNodeUVMap');u.uv_map='painted';t=N.new('ShaderNodeTexImage');t.image=im;L(u.outputs[0],t.inputs[0])
    if k=='normal':q=N.new('ShaderNodeNormalMap');q.uv_map='painted';L(t.outputs[0],q.inputs['Color']);L(q.outputs[0],bs.inputs['Normal'])
    else:q=N.new('ShaderNodeEmission');L(t.outputs[0],q.inputs[0]);L(q.outputs[0],out.inputs[0])
    d=im.copy();d.name=k;d.pixels[0];d.filepath_raw=W+f'/crate_{k}.png';d.file_format='PNG';d.save();d2=bpy.data.images.load(W+f'/crate_{k}.png');d2.colorspace_settings.name=im.colorspace_settings.name
    a=N.new('ShaderNodeTexImage');a.image=d2;N.active=a;n.data.materials.clear();n.data.materials.append(m);bpy.ops.object.bake(type='NORMAL' if k=='normal' else 'EMIT');d2.save();print('CHK baked',k)
