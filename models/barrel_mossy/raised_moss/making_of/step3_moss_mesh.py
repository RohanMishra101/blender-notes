"""Moss shape, part 2: field -> mesh, drop tiny bits and faces buried in the wood, reduce to low poly."""
import bpy,bmesh,sys,math,numpy as np
import openvdb as vdb
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=sys.argv[-2]+'/';GOAL=int(sys.argv[-1]);*lo,VX=np.load(W+'lo.npy');lo=np.array(lo)
bar=bpy.data.objects['barrel_mossy'];dg=bpy.context.evaluated_depsgraph_get();bv=BVHTree.FromPolygons([v.co for v in bar.data.vertices],[list(p.vertices) for p in bar.data.polygons])
dirs=[];n=60
for i in range(n):
    z=1-2*(i+.5)/n;a=i*2.399963;r=math.sqrt(1-z*z);dirs.append(Vector((r*math.cos(a),r*math.sin(a),z)))
def cull(b,grow):                                              # drop faces that cannot see out past the barrel
    b.normal_update();bad=[]
    for f in b.faces:
        c=f.calc_center_median();ps=[c]+([c.lerp(v.co,.8) for v in f.verts] if grow==0 else [])
        if not any(d.dot(f.normal)>.05 and bv.ray_cast(p+f.normal*.0015,d)[0] is None for p in ps for d in dirs):bad.append(f)
    keep=set(b.faces)-set(bad)
    for _ in range(grow):keep|={x for f in keep for e in f.edges for x in e.link_faces}
    bmesh.ops.delete(b,geom=[f for f in b.faces if f not in keep],context='FACES')
def bits(b,small):                                              # drop tiny loose bits
    seen=set();kill=[];cnt=0
    for f in b.faces:
        if f in seen:continue
        st=[f];seen.add(f);z=[]
        while st:
            x=st.pop();z.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen:seen.add(y);st.append(y)
        if sum(x.calc_area() for x in z)<small:kill+=z
        else:cnt+=1
    bmesh.ops.delete(b,geom=kill,context='FACES');return cnt
def build(nm):
    g=vdb.FloatGrid(-.02);g.copyFromArray(np.load(W+nm+'.npy'));p,t,q=g.convertToPolygons(0.,0.)
    p=lo+(p+.5)*VX;me=bpy.data.meshes.new('moss_'+nm);me.from_pydata(p.tolist(),[],[list(map(int,x)) for x in t]+[list(map(int,x)) for x in q]);me.update()
    o=bpy.data.objects.new('moss_'+nm,me);bpy.context.scene.collection.objects.link(o)
    b=bmesh.new();b.from_mesh(me)
    if b.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(b,faces=b.faces)
    n=bits(b,.0030)
    if nm=='high':cull(b,2)
    b.to_mesh(me);b.free();print('CHK',nm,'faces',len(me.polygons),'clumps',n);return o
def alone(b):                                                 # drop light clumps with no detailed moss to copy from
    hv=BVHTree.FromPolygons([v.co for v in h.data.vertices],[list(p.vertices) for p in h.data.polygons]);seen=set();kill=[]
    for f in b.faces:
        if f in seen:continue
        st=[f];seen.add(f);z=[]
        while st:
            x=st.pop();z.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen:seen.add(y);st.append(y)
        far=sum(x.calc_area() for x in z if hv.find_nearest(x.calc_center_median())[3]>.005)
        if far>.3*sum(x.calc_area() for x in z):kill+=z
    print('CHK dropped faces',len(kill));bmesh.ops.delete(b,geom=kill,context='FACES')
h=build('high');l=build('low')
bpy.context.view_layer.objects.active=l
m=l.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
m=l.modifiers.new('s','SMOOTH');m.iterations=5;bpy.ops.object.modifier_apply(modifier='s')
m=l.modifiers.new('d','DECIMATE');m.ratio=GOAL/len(l.data.polygons);bpy.ops.object.modifier_apply(modifier='d')
b=bmesh.new();b.from_mesh(l.data);cull(b,0);bits(b,.0004);alone(b);b.to_mesh(l.data);b.free()
for o in(h,l):
    for p in o.data.polygons:p.use_smooth=True
# carry the painted light/dark pattern over to the detailed moss
from mathutils.geometry import barycentric_transform as bt
d=np.load(W+'tri.npz');P=[[Vector(map(float,v)) for v in t] for t in d['P']];U=[[Vector((float(a),float(c),0)) for a,c in t] for t in d['U']];K=np.load(W+'moss_tone.npy');n=K.shape[0]
tv=BVHTree.FromPolygons([v for t in P for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(P))]);at=h.data.attributes.new('tone','FLOAT','POINT')
for v,z in zip(h.data.vertices,at.data):
    q,_,i,_=tv.find_nearest(v.co);u=bt(q,*P[i],*U[i]);z.value=float(K[min(max(int((1-u.y)*n),0),n-1),min(max(int(u.x*n),0),n-1)])
l.name='moss';print('CHK low tris',len(l.data.polygons));bpy.ops.wm.save_as_mainfile(filepath=W+'moss.blend')
