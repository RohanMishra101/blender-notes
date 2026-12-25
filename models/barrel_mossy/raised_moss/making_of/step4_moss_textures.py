"""Moss, part 3: lay the light moss flat and bake color + bumps from the detailed moss."""
import bpy,sys,json,math
W=sys.argv[-2]+'/';PAL=sys.argv[-1].split(',');S=bpy.context.scene;S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA';p.get_devices();[setattr(d,'use',d.type=='CUDA') for d in p.devices];S.cycles.device='GPU';S.view_settings.view_transform='Standard'
hi,lo,bar=[bpy.data.objects[n] for n in('moss_high','moss','barrel_mossy')];bar.location=(0,0,0)
for x in S.objects:x.hide_render=x not in(hi,lo,bar)
def sel(*o):
    for x in bpy.context.view_layer.objects:x.select_set(False)
    for x in o:x.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
sel(lo);lo.data.uv_layers.new(name='UVMap');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(72),island_margin=.006,area_weight=.3);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
def nodes(name):
    m=bpy.data.materials.new(name);N=m.node_tree.nodes;return m,N,m.node_tree.links.new,next(n for n in N if n.type=='BSDF_PRINCIPLED'),next(n for n in N if n.type=='OUTPUT_MATERIAL')
def hx(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return(*[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c],1)
def paint(kind):
    m,N,L,b,out=nodes('hi');tc=N.new('ShaderNodeTexCoord')
    def noise(sc,d):n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;L(tc.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    v=N.new('ShaderNodeTexVoronoi');v.feature='SMOOTH_F1';v.inputs['Scale'].default_value=60;L(tc.outputs['Object'],v.inputs['Vector'])   # small tufts
    if kind=='NORMAL':
        bp=N.new('ShaderNodeBump');bp.invert=True;bp.inputs['Distance'].default_value=.0025;bp.inputs['Strength'].default_value=.12;L(v.outputs['Distance'],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);return m
    ge=N.new('ShaderNodeNewGeometry')
    def mth(op,a,b_):
        x=N.new('ShaderNodeMath');x.operation=op
        for s,q in zip(x.inputs,(a,b_)):
            if isinstance(q,(int,float)):s.default_value=q
            else:L(q,s)
        return x.outputs[0]
    at=N.new('ShaderNodeAttribute');at.attribute_name='tone'      # the same three flat greens as the painted moss
    r=N.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';e=r.color_ramp.elements;e[0].position=0;e[0].color=hx(PAL[0]);e[1].position=.3333;e[1].color=hx(PAL[1]);q=e.new(.6667);q.color=hx(PAL[2]);L(at.outputs['Fac'],r.inputs[0])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=.03;g=N.new('ShaderNodeMapRange');L(ao.outputs['AO'],g.inputs[0])   # darker at the edge, beside the wood
    for k,z in(('From Min',.3),('From Max',.9),('To Min',.5)):g.inputs[k].default_value=z
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(r.outputs[0],x.inputs[6]);L(g.outputs[0],x.inputs[7])
    em=N.new('ShaderNodeEmission');L(x.outputs[2],em.inputs[0]);L(em.outputs[0],out.inputs[0]);return m
S.render.bake.margin=8;S.render.bake.margin_type='EXTEND'
def image(n,sz,col):
    im=bpy.data.images.new(n,sz,sz,alpha=False);im.colorspace_settings.name='sRGB' if col else 'Non-Color';return im
def save(im,f):im.filepath_raw=W+'textures/'+f;im.file_format='PNG';im.save();print('CHK baked',f)
lo.hide_render=True                                            # only the detailed moss may cast shadow while baking
for kind,what,n in(('EMIT','basecolor',48),('NORMAL','normal',24)):
    hi.data.materials.clear();hi.data.materials.append(paint(kind));im=image(what,1024,kind=='EMIT')
    m,N,L,b,o=nodes('lo');t=N.new('ShaderNodeTexImage');t.image=im;N.active=t;lo.data.materials.clear();lo.data.materials.append(m)
    lo.hide_render=False;lo.visible_shadow=False;lo.visible_diffuse=False;sel(hi,lo);S.cycles.samples=n
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=.007,max_ray_distance=.03);save(im,f'barrel_mossy_moss_{what}.png')
# The wood again, now with real shadow under the moss
lo.hide_render=True;D=json.load(open(W+'dump.json'))['m'];me=bar.data;keepm=bar.material_slots[0].material
def img(N,f,data):
    t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(W+f,check_existing=True)
    if data:t.image.colorspace_settings.name='Non-Color'
    return t.outputs[0]
bar.material_slots[0].link='DATA'
for what,n in(('basecolor',64),('normal',16),('roughness_metallic',4)):
    im=image('w_'+what,2048,what=='basecolor');ms=[]
    for metal in(0,.35):
        m,N,L,b,out=nodes('w')
        if what=='normal':
            bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.004;L(img(N,'F_h.png',1),bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
        else:
            e=N.new('ShaderNodeEmission');L(e.outputs[0],out.inputs[0])
            if what=='basecolor':
                ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=12;ao.inputs['Distance'].default_value=.07;r=N.new('ShaderNodeMapRange');L(ao.outputs['AO'],r.inputs[0])
                for k,z in(('From Min',.25),('From Max',.85),('To Min',.4)):r.inputs[k].default_value=z
                x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(img(N,'F_c.png',0),x.inputs[6]);L(r.outputs[0],x.inputs[7]);L(x.outputs[2],e.inputs[0])
            else:
                c=N.new('ShaderNodeCombineColor');c.inputs[0].default_value=1;c.inputs[2].default_value=metal;L(img(N,'F_r.png',1),c.inputs[1]);L(c.outputs[0],e.inputs[0])
        t=N.new('ShaderNodeTexImage');t.image=im;N.active=t;ms.append(m)
    me.materials.clear();[me.materials.append(m) for m in ms]
    for p_,k in zip(me.polygons,D):p_.material_index=int(k in(1,2))
    sel(bar);S.cycles.samples=n;bpy.ops.object.bake(type='NORMAL' if what=='normal' else 'EMIT');save(im,f'barrel_mossy_{what}.png')
# finished materials
for p_ in me.polygons:p_.material_index=0
me.materials.clear();me.materials.append(keepm)
for n in keepm.node_tree.nodes:
    if n.type=='TEX_IMAGE':n.image.filepath=W+'textures/'+n.image.name;n.image.reload()
m,N,L,b,o=nodes('moss');b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.2;b.location=(300,0);o.location=(600,0)
for what,y in(('basecolor',200),('normal',-200)):
    t=N.new('ShaderNodeTexImage');t.location=(-400,y);t.image=bpy.data.images.load(W+f'textures/barrel_mossy_moss_{what}.png');t.image.name=f'barrel_mossy_moss_{what}.png';t.image.filepath=f'//textures/barrel_mossy_moss_{what}.png'
    if what=='normal':
        t.image.colorspace_settings.name='Non-Color';k=N.new('ShaderNodeNormalMap');k.location=(0,y);k.uv_map='UVMap';L(t.outputs[0],k.inputs['Color']);L(k.outputs[0],b.inputs['Normal'])
    else:L(t.outputs[0],b.inputs['Base Color'])
lo.data.materials.clear();lo.data.materials.append(m);lo.visible_shadow=lo.visible_diffuse=True;lo.hide_render=False
lo.parent=bar;bpy.ops.wm.save_as_mainfile(filepath=W+'done.blend')
