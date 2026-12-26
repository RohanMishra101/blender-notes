import sys,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
O,L=sys.argv[1:3];d=np.load(O+'/looks/d.npz');poly=d['poly'];on=poly>=0;P=d['pos'][on].astype(np.float32);F=poly[on];part=d['part'];pt=part[F];names=list(d['names']);nr=np.array(d['nrm'],np.float32);ao=np.clip(d['ao'][on],0,1);fresh=d['fresh'][F]>0;rg=d['rng']
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
G=np.random.default_rng(5).random((64,64,64)).astype(np.float32)
def nz(p):
    i=np.floor(p).astype(np.int32);f=(p-i).astype(np.float32);f=f*f*(3-2*f);r=0
    for c in range(8):
        o=[c&1,c>>1&1,c>>2&1];r=r+G[(i[:,0]+o[0])%64,(i[:,1]+o[1])%64,(i[:,2]+o[2])%64]*np.prod([f[:,k] if o[k] else 1-f[:,k] for k in range(3)],0)
    return r
rnd=np.random.default_rng(12);per=rnd.uniform(-1,1,len(part)).astype(np.float32);C=np.zeros((len(P),3),np.float32)
wood,leaf={'A':('flat','flat'),'B':('grain','flat'),'C':('plates','dabs'),'D':('brush','soft'),'E':('grain','dabs'),'F':('flat2','patch')}[L]
BASE={'flat':'8A5638','grain':'A8683A','plates':'8C5A3C','brush':'94593A','flat2':'B07A48'}[wood];RANGE={'big_ball':(.3,1),'left_ball':(.08,.74),'right_ball':(.12,.8),'front_ball':(.05,.68),'back_ball':(.05,.68),'twig_leaves':(.15,.5)}
STOPS=np.array([hx('3F7F3A'),hx('6FA63F'),hx('A9CF55')])
ramp=lambda t:np.stack([np.interp(t,(0,.5,1),STOPS[:,k]) for k in range(3)],1)
T=np.zeros(len(P),np.float32);isleaf=np.zeros(len(P),bool)
for i,n in enumerate(names):
    h=np.where(pt==i)[0]
    if not len(h):continue
    p=P[h];f=F[h];z0,z1=rg[i]
    if 'ball' in n or 'leaf' in n or 'leaves' in n:
        isleaf[h]=1;lo,hi=RANGE.get(n,(.5,.98) if z0>3.2 else (.12,.66));t=lo+(hi-lo)*(p[:,2]-z0)/(z1-z0)
        if n.startswith('leaf_') and 'mass' not in n:t=np.full(len(h),.95 if z0>3.2 else .72)-.15*(nr[f][:,2]<0)
        T[h]=t;continue
    q=d['V'][d['vp']==i];ce=q.mean(0);ax=np.array([0,0,1.]) if n in('trunk','knot_hole') or n.startswith('loose') else np.linalg.svd(q-ce)[2][0]
    if n.startswith('root'):ax=np.array([ce[0],ce[1],-.12]);ax/=np.linalg.norm(ax);ce=ce-[0,0,.08]
    if ax[2]<0 and not n.startswith('root'):ax=-ax
    if n in('knot_hole',) or n.startswith('loose'):ce=np.array([0,0,1.])
    if n=='trunk':ce=np.array([0,0,1.])
    e=np.cross(ax,[0,1,.01]);e/=np.linalg.norm(e);g=np.cross(ax,e);r=p-ce;al=(r@ax).astype(np.float32);an=np.arctan2(r@g,r@e).astype(np.float32)/(2*np.pi)+.5;rad=np.hypot(r@g,r@e);R=float(np.median(rad));seed=i*7.3
    b=hx(BASE);k=1+.07*per[f] if not n.startswith(('loose','knot','broken')) else 1.10
    if n.startswith('loose'):k=1.14+.05*per[f[0]]
    c=np.tile(b,(len(h),1))*np.reshape(k,(-1,1))
    if wood in('flat','flat2'):c*=(1.06-.10*sm(.3,2.2,p[:,2]))[:,None]
    if wood=='grain':
        m=max(5,round(2*np.pi*R/.050));w=an*m+.55*(nz(np.c_[p*[3,3,1.6]]+seed)-.5)*2;ci=np.floor(w).astype(int);x=np.abs(w-ci-.5)*2*np.pi*R/m;cj=(ci%m)*13.7+seed
        c*=(1+.10*(np.floor(nz(np.c_[cj*3.1,al*.9,cj])*3.99)/3-.5))[:,None];life=nz(np.c_[cj,al*2.6+cj*1.7,np.full(len(h),.5)]);wd=.0085*np.clip(life*2.6-1.05,0,1);ln=(1-sm(wd*.75,wd+.0022,x))*(wd>.0012);c*=(1-.42*ln[:,None]*np.array([.85,1,1.1]))
    if wood=='plates':
        m=max(3,round(2*np.pi*R/.135));w=an*m+.22*(nz(p*[5,5,3]+seed)-.5)*2;ci=np.floor(w).astype(int);cj=(ci%m);fx=(w-ci-.5);y=al/.34+cj*.618+(nz(p*[6,6,6]+seed)-.5)*.12;cy=np.floor(y).astype(int);fy=y-cy-.5;ww=2*np.pi*R/m
        s=np.minimum((.5-np.abs(fx))*ww,(.5-np.abs(fy)-np.abs(fx)*.32)*.34);tone=G[(cj*7+i*3)%64,(cy*11)%64,5];c*=(.90+.24*np.floor(tone*3.99)/3)[:,None];gap=1-sm(.006,.010,s);c=c*(1-gap[:,None])+hx('5A3524')*gap[:,None]
    if wood=='brush':
        s=nz(np.c_[an*2*np.pi*R*16+0*al,al*1.6,np.full(len(h),seed)]);s2=nz(np.c_[an*2*np.pi*R*38,al*3.5,np.full(len(h),seed+9)]);c*=(1+.26*(np.floor((s*.7+s2*.3)*5.99)/5-.5))[:,None];c=c*(1-.22*sm(.0,.5,.5-p[:,2]))[:,None]
    fr=fresh[h];c[fr]=hx('E3B06C')*(1+.06*per[f[fr]])[:,None]
    if n=='knot_hole':
        nn=nr[part==i];o2=p-q.mean(0);na=np.array([-.42,-.9,0.]);na=(q[:6].mean(0)-q[18:].mean(0));na=-na/np.linalg.norm(na) if np.linalg.norm(na)>1e-6 else na;hgt=np.abs(o2@na);rr=np.linalg.norm(o2-np.outer(o2@na,na),axis=1);c=c*(1-sm(.0,1,1-sm(.040,.050,rr)))[:,None]+hx('2A1710')*(1-sm(.040,.050,rr))[:,None]
    c[(nr[f][:,2]<-.9)&(p[:,2]<.06)]=hx('5A3524');C[h]=c
li=np.where(isleaf)[0];p=P[li];f=F[li];t=T[li]
if leaf=='flat':c=ramp(np.clip(t+.09*per[f],0,1))
if leaf=='soft':c=ramp(np.clip(t+.03*per[f]+.10*(nz(p*3.)-.5),0,1))
if leaf=='patch':a=nz(p*3.4)*.7+nz(p*8.)*.3;c=ramp(np.clip(t+.03*per[f]+.34*(np.floor(np.clip((a-.25)*2,0,.999)*3)/2-.5),0,1))
if leaf=='dabs':
    c=ramp(np.clip(t-.10+.05*per[f],0,1));pick=p[rnd.choice(len(p),60000)];keep=[];tr=None;cell={}
    for q in pick:
        k=tuple(np.floor(q/.15).astype(int));near=[x for a in(-1,0,1) for b in(-1,0,1) for g in(-1,0,1) for x in cell.get((k[0]+a,k[1]+b,k[2]+g),[])]
        if all(((q-x)**2).sum()>.15**2 for x in near):cell.setdefault(k,[]).append(q);keep.append(q)
    S=np.array(keep,np.float32);fi=f[cKDTree(p[::7]).query(S)[1]*7];ns=nr[fi];dn=np.array([0,0,-1.])-ns*(-ns[:,2:3]);bad=np.linalg.norm(dn,axis=1)<.25;dn[bad]=np.cross(ns[bad],[1,0,0]);dn/=np.linalg.norm(dn,axis=1,keepdims=True);sd=np.cross(ns,dn);an=rnd.uniform(-.6,.6,len(S))[:,None];U=dn*np.cos(an)+sd*np.sin(an);W=np.cross(ns,U);Lk=rnd.uniform(.075,.105,len(S));tn=rnd.choice([.14,.20,.27],len(S));dist,ix=cKDTree(S).query(p,k=3,distance_upper_bound=.12,workers=4)
    for j in(2,1,0):
        ok=np.where(dist[:,j]<1)[0];s=ix[ok,j];v=p[ok]-S[s];u=(v*U[s]).sum(1)/Lk[s];w=np.abs((v*W[s]).sum(1))/Lk[s];half=.52*np.clip(1-np.abs(u)**1.7,0,1)*(1-.28*u);hit=(half>0)&(w<half);o=ok[hit];c[o]=ramp(np.clip(t[o]-.10+tn[s[hit]],0,1))
C[li]=c
C*=(.74+.26*ao**.8)[:,None];I=np.zeros((*poly.shape,3),np.float32);I[on]=np.clip(C,0,1);ix=distance_transform_edt(~on,return_distances=False,return_indices=True);I=I[ix[0],ix[1]];Image.fromarray((I[::-1]*255+.5).astype(np.uint8)).save(f'{O}/looks/{L}.png',compress_level=1);print('LOOK',L)
