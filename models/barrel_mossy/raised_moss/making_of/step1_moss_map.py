"""Barrel step 10: paint wood grain, moss and metal onto the flat UV pieces.
python step10_paint.py <work folder> BF   (B = warm orange, F = mossy)"""
import os,json,sys,zlib,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,gaussian_filter
from concurrent.futures import ProcessPoolExecutor
LOOKS={ # wood, lid, broken wood, metal, tint strength between planks, extras
 'A':dict(wood='DDA35A',lid='A86C38',chip='E0AC66',metal='6F7378',var=.10,dark=.42),
 'B':dict(wood='C47A30',lid='CB8638',chip='DB9C54',metal='5B5E67',var=.09,dark=.45),
 'C':dict(wood='75482B',lid='8E5C36',chip='A8743F',metal='CFA04A',var=.13,dark=.45,brass=1),
 'D':dict(wood='A99B87',lid='968872',chip='C4B59C',metal='8C5A40',var=.10,dark=.5,rust=1),
 'E':dict(wood='B98048',lid='B98048',chip='CF9A5E',metal='565A63',var=.10,dark=.42,paint='3E8F8C'),
 'F':dict(wood='8F6640',lid='7F5835',chip='A67A4C',metal='5C625C',var=.12,dark=.48,moss='6F8F35')}
AMT=float(os.environ.get('AMT',.62))  # how little moss (.68 = the first painted version)
N=3072; OUT=sys.argv[1]  # folder with dump.json from step 9; the painted images go there too
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
MOSS=np.array([hx(h) for h in os.environ.get('PAL','57702A,66842F,768F39').split(',')])  # dark, middle and light green
sm=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
def paint(n):
    V=LOOKS[n]; d=json.load(open(OUT+'/dump.json')); isl=np.array(d['isl']); PM=691*N/2048
    lab=Image.new('I',(N,N),0); dr=ImageDraw.Draw(lab); box={}
    for k,q in enumerate(d['p']):
        P=[(x*N,(1-y)*N) for x,y in q]; dr.polygon(P,fill=int(isl[k])+1,outline=int(isl[k])+1,width=9); X=np.array(P); o=box.get(isl[k]); lo,hi=X.min(0),X.max(0); box[isl[k]]=(np.minimum(o[0],lo),np.maximum(o[1],hi)) if o else (lo,hi)
    lab=np.array(lab)-1; G=np.random.default_rng(7).random((256,256)).astype(np.float32)
    nz=lambda x,y:map_coordinates(G,[np.mod(y,256),np.mod(x,256)],order=1,mode='grid-wrap')
    sn=lambda x,y:map_coordinates(G,[np.mod(.8*y-.6*x,256),np.mod(.8*x+.6*y,256)],order=3,mode='grid-wrap')  # smooth and turned, so no square cells show
    C=np.zeros((N,N,3),np.float32);H=np.full((N,N),.5,np.float32);R=np.full((N,N),.8,np.float32);Q=np.zeros((N,N),np.float32);K=np.full((N,N),.5,np.float32)
    for g,(lo,hi) in box.items():
        k=int(np.where(isl==g)[0][0]); pt,kd=d['part'][k],d['kind'][k]; rng=np.random.default_rng(zlib.crc32((pt+kd).encode()))
        x0,y0=np.maximum(lo.astype(int)-24,0);x1,y1=np.minimum(hi.astype(int)+24,N); sl=np.s_[y0:y1,x0:x1]; m=lab[sl]==g
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); u=(xx-x0)/PM;v=(yy-y0)/PM;L=(hi[0]-lo[0])/PM;Wd=(y1-y0)/PM;s=rng.random(4)*200; ro=.82
        ty=pt.split('_')[0]
        if ty=='inside': C[sl][m]=hx('24140B');H[sl][m]=.5;R[sl][m]=1;continue
        if ty in('band','joint','bolt'):
            f=2 if ty=='bolt' else 1; b=hx(V['metal'])*(1.18 if ty=='bolt' else 1.06 if ty=='joint' else 1)
            a=np.floor(nz(u*9/f+s[0],v*14/f+s[1])*4)/4; c=b*(.9+.16*a+.1*nz(u*40+s[2],v*40))[...,None]; ro=.42 if V.get('brass') else .62
            if V.get('rust'):
                r=sm((nz(u*10+s[1],v*16+s[2])*.7+nz(u*34,v*34+s[0])*.3-.42)*7)[...,None]; c=hx('5E5A58')*(.9+.2*a)[...,None]*(1-r)+c*r*1.08; ro=.75
            if V.get('moss'): r=sm((sn(u*9+s[1],v*12+s[2])*.7+sn(u*30,v*30+s[0])*.3-.69)*8)[...,None]; c=c*(1-r)+hx('7A5636')*r
            C[sl][m]=np.clip(c,0,1)[m];H[sl][m]=(.5+.05*a)[m];R[sl][m]=ro;continue
        cap=kd in('end','chip','bottom'); base=hx(V['chip' if kd=='chip' else 'lid' if ty=='lid' else 'wood'])
        phi=v+.026*nz(u*2.2+s[0],v*4+s[1])+.006*nz(u*9+s[1],v*12+s[2])
        kr=np.full_like(u,9.)
        if kd in('front','top') and rng.random()<.42:
            ku,kv=L*rng.choice([.32,.62])+rng.uniform(-.03,.03),Wd*rng.uniform(.4,.6); du,dv=u-ku,v-kv; kr=np.hypot(du/1.7,dv)/.013; phi=phi-dv*.75*np.exp(-(du/.05)**2-(dv/.03)**2)
        F=46 if not cap else 80; t=phi*F+s[3]; ce=np.floor(t); fr=t-ce; ln=nz(u*5.5+ce*17.3,ce*7.7+.5); w=.0042*np.clip(ln*2.3-1.05,0,1)*(.5 if cap else 1); ds=(fr-.5)/F
        gr=sm(1-np.abs(ds)/np.maximum(w,1e-5))*sm((w-5e-4)/5e-4); band=np.floor(nz(ce*3.7+.5,u*1.2+ce)*3.99)/3-.5
        pi=int(pt.split('_')[1]); tn=[.6,-.8,1,-.3,.4,-1,.8,-.5,.2,-.7,.9,-.2][(pi-1)%12]*V['var']; wm=[.03,-.03,0,.04][pi%4]
        tone=(1+.11*band+.08*(nz(u*6+s[1],v*10+s[0])-.5))[...,None]*(1+tn)*np.array([1+wm,1,1-wm],np.float32)
        c=base*tone
        if V.get('paint') and ty=='plank' and kd in('front','end'):
            wr=nz(u*6+s[2],phi*40+s[3])*.6+nz(u*24,phi*85)*.4; lim=.70-.13*sm((.10-np.minimum(u-24/PM,L-(u-24/PM)))/.10); pw=sm((lim-wr)*16)[...,None]
            pc=hx(V['paint'])*(1+.09*band+.07*(nz(u*5+s[0],v*9)-.5))[...,None]*(1+tn*.7); c=pc*pw+c*(1-pw); gr=gr*(1-.45*pw[...,0]); ro=.7
        c=c*(1-V['dark']*gr[...,None]*np.array([.85,1,1.12],np.float32))
        kk=sm((1.15-kr)*6);ring=np.clip(sm(1-np.abs(kr-1.05)/.2)+.8*sm(1-np.abs(kr-.45)/.16),0,1); c=c*(1-.25*kk[...,None])*(1-.4*ring[...,None]); h=(.55+.05*band-.5*gr)*(1-kk)+.58*kk-.35*ring
        if V.get('moss'):
            mu,mv=u+.03*(sn(u*20+s[1],v*20+s[2])-.5),v+.03*(sn(u*20+s[3],v*20+s[0])-.5); a=sn(mu*13+s[0],mv*13+s[1])*.62+sn(mu*36+s[2],mv*36+s[3])*.38
            if kd=='front': e=(u-24/PM); near=np.maximum(sm((.30-e)/.30),.75*sm((e-L+.13)/.13)); side=np.minimum(v-24/PM,Wd-24/PM-v); near=np.maximum(near,.35*sm((.05-side)/.05))
            else: near=np.full_like(u,.45 if kd in('end','chip') else .25)
            q=sm((a+near*.47-AMT)*11)[...,None]; k=np.clip(sn(mu*42+s[1],mv*42),0,.999); Q[sl][m]=q[...,0][m]; K[sl][m]=k[m]
            mc=MOSS[np.floor(k*3).astype(int)]; c=c*(1-q)+mc*q; h=h*(1-q[...,0])+.8*q[...,0]
        C[sl][m]=np.clip(c,0,1)[m];H[sl][m]=h[m];R[sl][m]=ro
    H=gaussian_filter(H,1.5)
    if V.get('moss'): Image.fromarray((Q*255).astype('uint8')).save(OUT+'/moss_map.png'); np.save(OUT+'/moss_tone.npy',K[::2,::2])
    Image.fromarray((C*255).astype('uint8')).save(OUT+'/'+n+'_c.png');Image.fromarray((np.clip(H,0,1)*65535).astype(np.uint16)).save(OUT+'/'+n+'_h.png');Image.fromarray((R*255).astype('uint8')).save(OUT+'/'+n+'_r.png'); return n
if __name__=='__main__':
    with ProcessPoolExecutor(3) as e: print(list(e.map(paint,sys.argv[2] if len(sys.argv)>2 else 'BF')))
