"""Crate: unfold every nail without stretch, at the same detail as the boards. The boards do not move, so their part of the images stays the same."""
import bpy,sys,math
import numpy as np
from mathutils import Vector
from collections import defaultdict
o=bpy.data.objects['crate'];me=o.data;uv=me.uv_layers[0].data;out=sys.argv[-1]
nb=defaultdict(set)
for e in me.edges:nb[e.vertices[0]].add(e.vertices[1]);nb[e.vertices[1]].add(e.vertices[0])
comp={}
for v in range(len(me.vertices)):
    if v in comp:continue
    st=[v];comp[v]=v
    while st:
        for y in nb[st.pop()]:
            if y not in comp:comp[y]=v;st.append(y)
C=defaultdict(list)
for p in me.polygons:C[comp[p.vertices[0]]].append(p)
nails=[g for g in C.values() if sum(p.area for p in g)<.0012]

KD=8.46/20.48                                                  # uv per meter x100, same as the boards: 8.46 px per cm on 2048
k=KD
if 'painted' not in me.uv_layers:
    q=me.uv_layers.new(name='painted')
    for i,x in enumerate(me.uv_layers[0].data):q.data[i].uv=x.uv
    me.uv_layers.active=me.uv_layers[0];me.uv_layers[0].active_render=True
uv=me.uv_layers[0].data
def flat(p):L=p.loop_indices;return abs(sum(uv[L[i]].uv.cross(uv[L[(i+1)%len(L)]].uv) for i in range(len(L))))/2
simple=other=0
for g in nails:
    if len(g)==7 and sorted(len(p.vertices) for p in g)==[4]*6+[6]:
        simple+=1;c=[p for p in g if len(p.vertices)==6][0];pts=[uv[l].uv for p in g for l in p.loop_indices];mid=Vector(((min(p.x for p in pts)+max(p.x for p in pts))/2,(min(p.y for p in pts)+max(p.y for p in pts))/2))
        V=me.vertices;e1=(V[c.vertices[1]].co-V[c.vertices[0]].co).normalized();e2=c.normal.cross(e1);f={v:Vector(((V[v].co-c.center).dot(e1),(V[v].co-c.center).dot(e2))) for v in c.vertices}
        for l in c.loop_indices:uv[l].uv=mid+f[me.loops[l].vertex_index]*k
        for p in g:
            if p==c:continue
            i,j=next(e for e in p.edge_keys if e[0] in f and e[1] in f);D=(V[j].co-V[i].co).normalized();d=(f[j]-f[i]).normalized();up=Vector((-d.y,d.x));In=p.normal.cross(D)
            if (V[i].co-p.center).dot(In)*up.dot(-(f[i]+f[j]))<0 and 0:pass
            for l in p.loop_indices:
                w=V[me.loops[l].vertex_index].co-V[i].co;uv[l].uv=mid+(f[i]+d*w.dot(D)+up*w.dot(In))*k
    else:
        other+=1;done=set()
        # pieces of the bent nail: only the size changes
        by=defaultdict(list)
        for p in g:
            for l in p.loop_indices:by[(round(uv[l].uv.x,5),round(uv[l].uv.y,5))].append(p.index)
        P={p.index:p for p in g}
        for p in g:
            if p.index in done:continue
            st=[p.index];done.add(p.index);I=[]
            while st:
                x=st.pop();I.append(x)
                for l in P[x].loop_indices:
                    for y in by[(round(uv[l].uv.x,5),round(uv[l].uv.y,5))]:
                        if y not in done:done.add(y);st.append(y)
            L=[l for x in I for l in P[x].loop_indices];m=sum((uv[l].uv for l in L),Vector((0,0)))/len(L);s=math.sqrt(sum(P[x].area for x in I)*k*k/sum(flat(P[x]) for x in I))
            new=[m+(uv[l].uv-m)*s for l in L]
            for l,z in zip(L,new):uv[l].uv=z
print('CHK nails',simple,other)
bpy.data.objects['crate']['nail_faces']=[p.index for g in nails for p in g]
bpy.ops.wm.save_as_mainfile(filepath=out)
