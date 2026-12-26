import bpy,sys
from mathutils import Vector
O=sys.argv[-1];S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;o=bpy.data.objects['round_tree_a']
for x in bpy.data.objects:x.hide_render=x!=o
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=True
S.cycles.device='GPU';S.cycles.denoising_use_gpu=True;S.view_settings.view_transform='Standard';w=S.world=bpy.data.worlds.new('w');b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.62,.68,.76,1);b.inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN');l.energy=2.7;l.angle=.15;q=bpy.data.objects.new('s',l);S.collection.objects.link(q);q.rotation_euler=(.85,-.35,.1)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;S.render.resolution_x=S.render.resolution_y=640
m=bpy.data.materials.new('look');o.data.materials.clear();o.data.materials.append(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=.9;bs.inputs['Specular IOR Level'].default_value=.15;m.node_tree.links.new(t.outputs[0],bs.inputs[0])
for L in 'ABCDEF':
    t.image=bpy.data.images.load(f'{O}/looks/{L}.png')
    for i,(a,f) in enumerate((((0,0,2.1),(3.2,-9.2,3.0)),((.05,0,1.15),(-.55,-3.0,1.35)))):c.location=f;c.rotation_euler=(Vector(a)-Vector(f)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'{O}/looks/{L}{i}.png';bpy.ops.render.render(write_still=True)
    bpy.data.images.remove(t.image)
