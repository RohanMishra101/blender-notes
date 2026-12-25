"""Moss shape, part 1: turn the flat moss map into a 3D thickness field around the barrel."""
import numpy as np,sys,os
from PIL import Image
from scipy.spatial import cKDTree as KD
from scipy.ndimage import map_coordinates as mc,gaussian_filter
W=sys.argv[1]+'/';T=float(sys.argv[2]);VX=.003
d=np.load(W+'tri.npz');P,U,Nn=d['P'],d['U'],d['N'];rng=np.random.default_rng(4)
A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;n=900000
k=rng.choice(len(A),n,p=A/A.sum());a=np.sqrt(rng.random(n));b=rng.random(n);w=np.stack([1-a,a*(1-b),a*b],1)[...,None]
X=(P[k]*w).sum(1);uv=(U[k]*w).sum(1);No=Nn[k]
M=np.asarray(Image.open(W+'moss_map.png')).astype(np.float32)/255;q=mc(M,[(1-uv[:,1])*M.shape[0],uv[:,0]*M.shape[1]],order=1)
t=KD(X);lo=X.min(0)-.05;hi=X.max(0)+.05;sh=np.ceil((hi-lo)/VX).astype(int)
# soft moss density in 3D, so a patch can run over a rim or a gap between planks
G=[np.zeros(sh,np.float32) for _ in range(2)];I=tuple(((X-lo)/VX).astype(int).T)
np.add.at(G[0],I,q);np.add.at(G[1],I,1);s=.006/VX
den=gaussian_filter(G[0],s)/(gaussian_filter(G[1],s)+1e-3);near=gaussian_filter(G[1],2.5)>1e-3
g=np.argwhere(near&(den>.2));C=lo+(g+.5)*VX;print('vox',len(g))
D,j=t.query(C,k=6,workers=8);v=C[:,None]-X[j];dot=(v*No[j]).sum(2);sg=np.sign(dot.mean(1));sd=D[:,0]*sg
dn=den[tuple(g.T)]
# clumps: rounded bumps of two sizes
def worley(c,size,seed):
    r=np.random.default_rng(seed);m=int(1.6/size**1);pts=[]
    q0=X[(q>.3)];q0=q0[r.permutation(len(q0))];sel=[];tr=None
    cell={}
    for p in q0[:60000]:
        z=tuple((p/size).astype(int))
        if all(np.sum((p-o)**2)>(size*.75)**2 for dx in(-1,0,1) for dy in(-1,0,1) for dz in(-1,0,1) for o in cell.get((z[0]+dx,z[1]+dy,z[2]+dz),())): cell.setdefault(z,[]).append(p);sel.append(p)
    e,_=KD(np.array(sel)).query(c,workers=8);return np.sqrt(np.clip(1-(e/(size*.85))**2,0,1))
big,small=worley(C,.026,1),worley(C,.011,2)
def field(b,s_): 
    e=np.clip((dn-.42)/.42,0,1);prof=np.sqrt(1-(1-e)**2)
    th=T*prof*(.75+.25*b)+s_*(small-.6)*prof
    return np.minimum(np.minimum(th-sd,sd+.005),(dn-.42)*.03)
for nm,s_ in(('low',0.),('high',.0012)):
    F=np.full(sh,-.02,np.float32);F[tuple(g.T)]=field(big,s_);F[:,:,:int((0.001-lo[2])/VX)+1]=-.02
    np.save(W+nm+'.npy',gaussian_filter(F,.8))
np.save(W+'lo.npy',np.append(lo,VX))
