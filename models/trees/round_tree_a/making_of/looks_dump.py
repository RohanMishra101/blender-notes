import bpy,sys,numpy as np
sys.dont_write_bytecode=True;K,H,O=sys.argv[-3:];sys.path+=[K,H];import uv_tools as uv;from tree_paint import bake_ao
N=4096;o=bpy.data.objects['round_tree_a'];me=o.data;names=list(bpy.context.scene['part_names']);pt=[x.value for x in me.attributes['part'].data]
leafy=lambda n:'ball' in n or 'leaf' in n or 'leaves' in n
U=me.uv_layers.active.data
for g in uv.pieces(me):   # wood is seen from close by: give it more pixels
    if not leafy(names[pt[g[0]]]):
        for i in g:
            for l in me.polygons[i].loop_indices:U[l].uv=U[l].uv*2.2
uv.pack(o,.0025,True);ao=bake_ao(o,2048).repeat(2,0).repeat(2,1)
me=o.data;U=me.uv_layers.active.data;me.calc_loop_triangles();V=np.array([v.co[:] for v in me.vertices]);W=np.array([l.uv[:] for l in U]);pos=np.zeros((N,N,3),np.float32);poly=np.full((N,N),-1,np.int32)
for t in me.loop_triangles:
    q=W[list(t.loops)]*N;c=V[list(t.vertices)];g=q.mean(0);a=np.maximum(np.floor(q.min(0)).astype(int)-3,0);b=np.minimum(np.ceil(q.max(0)).astype(int)+3,N);X,Y=np.meshgrid(np.arange(a[0],b[0])+.5,np.arange(a[1],b[1])+.5)
    d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1]);w1=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d;w2=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d
    s=(slice(a[1],b[1]),slice(a[0],b[0]));m=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6);pos[s][m]=(c[0]+w1[...,None]*(c[1]-c[0])+w2[...,None]*(c[2]-c[0]))[m];poly[s][m]=t.polygon_index
np.savez(O+'/looks/d.npz',pos=pos,poly=poly,ao=ao,part=np.array(pt),fresh=[x.value for x in me.attributes['fresh'].data],nrm=[p.normal[:] for p in me.polygons],names=names,area=[p.area for p in me.polygons],
 rng=[(min(v.co.z for v in bpy.data.objects[n].data.vertices),max(v.co.z for v in bpy.data.objects[n].data.vertices)) for n in names],V=np.concatenate([[v.co[:] for v in bpy.data.objects[n].data.vertices] for n in names]),vp=np.concatenate([[i]*len(bpy.data.objects[n].data.vertices) for i,n in enumerate(names)]))
print('DUMP used %.2f'%(poly>=0).mean());bpy.ops.wm.save_as_mainfile(filepath=O+'/looks/t.blend',relative_remap=False)
