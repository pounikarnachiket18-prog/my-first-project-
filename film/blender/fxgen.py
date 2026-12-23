"""Volumetric explosion / smoke sprites: 3-D puff cluster + billow noise, ray-marched with self-shadowing."""
import cv2 as _c, numpy as _n
def soft_edge(w,h,seed=0):
    """Noise-broken side falloff so a card never shows a straight cut."""
    r=_n.random.default_rng(77+seed); q=_c.resize(r.random((16,1)).astype(_n.float32),(1,h),interpolation=_c.INTER_CUBIC); q2=_c.resize(r.random((16,1)).astype(_n.float32),(1,h),interpolation=_c.INTER_CUBIC); x=_n.linspace(0,1,w)[None]
    f=lambda d,k:(lambda t:t*t*(3-2*t))(_n.clip((d-.015-.06*k)/.13,0,1)); return f(x,q)*f(1-x,q2)
import numpy as np, sys, cv2, os
from scipy.ndimage import map_coordinates, gaussian_filter, zoom
K=1.5; NX,NY,NZ=132,84,168   # design units: x right, y depth (toward camera = 0), z up; sampled at K samples per unit
GX,GY,GZ=int(NX*K),int(NY*K),int(NZ*K)
def noise3(seed,n=96):
    r=np.random.default_rng(seed); out=np.zeros((n,)*3,np.float32); a=1;tot=0
    for o,c in enumerate((6,12,24,48)):
        g=r.standard_normal((c,)*3).astype(np.float32); z=zoom(g,n/c,order=3 if c<30 else 1,mode='grid-wrap',grid_mode=True); z/=z.std()
        out+=a*(1-np.minimum(np.abs(z)*1.1,1.6)); tot+=a; a*=.56
    out/=tot; return (out-out.mean())/out.std()
def bb(T):
    T=np.clip(T,0,1.5); return np.stack([np.clip(T*4.2,0,7),np.clip((T-.22)*2.9,0,5),np.clip((T-.62)*2.6,0,3)],-1)
def run(kind,seed,out,n):
    os.makedirs(out,exist_ok=True); r=np.random.default_rng(seed); N3=noise3(seed)
    X,Y,Z=[q.astype(np.float32)/K for q in np.meshgrid(np.arange(GX),np.arange(GY),np.arange(GZ),indexing='ij',sparse=True)]; N4=noise3(seed+77)
    cx,cy=NX/2,NY/2; base=8. if kind!='air' else NZ/2
    M={'blast':90,'air':190,'plume':150,'launch':110}[kind]
    d=r.standard_normal((M,3)); d/=np.linalg.norm(d,axis=1)[:,None]
    if kind=='blast': d[:,2]=np.abs(d[:,2])*1.25
    if kind=='launch': d[:,2]=np.abs(d[:,2])*.22
    sp=r.uniform(.25,1,M)**.6; sz=r.uniform(.7,1.35,M); born=np.zeros(M)
    if kind=='plume': born=np.linspace(-110,n+5,M)
    if kind=='launch': born=r.uniform(0,16,M)
    for f in range(n):
        S=np.full((GX,GY,GZ),-1.,np.float32); H=np.zeros_like(S)
        for i in range(M):
            a=f-born[i]
            if a<0: continue
            if kind=='blast':
                R=46*(1-np.exp(-(a+.8)/6.5)); rise=(.30*a+.0*a*a)*(.4+sp[i])+8*(1-np.exp(-a/12)); p=(cx+d[i,0]*R*sp[i]*.95,cy+d[i,1]*R*sp[i]*.55,base+d[i,2]*R*sp[i]+rise); rad=(5+12*(1-np.exp(-a/7))+.07*a)*sz[i]; heat=1.5*np.exp(-a/(13*(.55+.8*(1-sp[i])+.25*sz[i])))
            elif kind=='air':
                R=23*(1-np.exp(-(a+.8)/4.5)); p=(cx+d[i,0]*R*sp[i],cy+d[i,1]*R*sp[i]*.6,base+d[i,2]*R*sp[i]-.05*a); rad=(2.4+5.2*(1-np.exp(-a/5))+.07*a)*sz[i]; heat=1.5*np.exp(-a/(3.4*(.6+.6*(1-sp[i]))))
            elif kind=='plume':
                if a>150: continue
                h=150*(1-np.exp(-a/95)); p=(cx+d[i,0]*(2+.16*h)+.0019*h*h*.8,cy+d[i,1]*(2+.10*h),base+h); rad=(4.2+.125*h)*sz[i]; heat=1.15*np.exp(-a/11)
            else:
                R=60*(1-np.exp(-a/15)); p=(cx+d[i,0]*R*(.3+.8*sp[i]),cy+d[i,1]*R*.5*sp[i],base-1+max(0,d[i,2])*R*.9+.10*a); rad=(4+13*(1-np.exp(-a/16)))*sz[i]; heat=.75*np.exp(-a/5)
            R0=rad*1.45; b=[(max(0,int((c-R0)*K)),min(L,int((c+R0)*K)+2)) for c,L in zip(p,(GX,GY,GZ))]
            if any(u<=l for l,u in b): continue
            sl=tuple(slice(l,u) for l,u in b); q=1-np.sqrt((X[b[0][0]:b[0][1]]-p[0])**2+(Y[:,b[1][0]:b[1][1]]-p[1])**2+(Z[:,:,b[2][0]:b[2][1]]-p[2])**2)/rad
            H[sl]=np.maximum(H[sl],np.clip(q+.35,0,1)*heat); S[sl]=np.maximum(S[sl],q)
        sc=1+ (.012*f if kind in('blast','air') else 0); up=.45*f
        g=np.stack(np.broadcast_arrays((X-cx)/sc+cx,(Y-cy)/sc+cy+f*.10,(Z-base)/sc-up*.5),0).astype(np.float32)*.62
        nz=.86*map_coordinates(N3,g,order=1,mode='grid-wrap')+.50*map_coordinates(N4,g*2.6,order=1,mode='grid-wrap')
        fade={'blast':1-.45*np.clip((f-30)/60,0,1),'air':1-.92*np.clip((f-9)/45,0,1),'plume':1,'launch':1-.6*np.clip((f-25)/55,0,1)}[kind]
        dens=np.clip((S+.08+(.27 if kind!='air' else .42)*nz)*(3.4 if kind!='air' else 2.3),0,1)*(.17 if kind!='air' else .12)/K*fade
        if kind=='plume': dens*=np.clip(1.12-(Z-base)/(NZ-14.),0,1)
        T=np.clip(H*(1+.24*nz),0,1.5)*np.clip((S+.25+.2*nz)*3,0,1)
        # light: key from up-left (moon/sky) + soft ambient
        sh=np.cumsum(dens[:,:,::-1],axis=2)[:,:,::-1]; sl=np.cumsum(dens,axis=0); lit=.20+.95*np.exp(-.75*sh-.0*sl)*np.exp(-.25*sl)
        glow=gaussian_filter(np.clip(T-.12,0,1.5),7*K,truncate=2)*3.0
        trans=np.exp(-np.concatenate([np.zeros((GX,1,GZ),np.float32),np.cumsum(dens,axis=1)[:,:-1]],1)); w=trans*(1-np.exp(-dens))
        alb=np.array({'blast':[.21,.195,.18],'air':[.30,.29,.285],'plume':[.10,.097,.095],'launch':[.62,.60,.57]}[kind])
        rgb=np.zeros((GX,GZ,3),np.float32); e=bb(T)
        for c in range(3): rgb[:,:,c]=(w*(lit*alb[c]+glow*(1.,.36,.09)[c]*.55+e[...,c])).sum(1)
        A=w.sum(1); u=lambda q:cv2.resize(np.ascontiguousarray(np.swapaxes(q,0,1)[::-1]).astype(np.float32),(NX*5,NZ*5),interpolation=cv2.INTER_CUBIC)
        a=u(A); C=u(rgb)/np.maximum(a,.02)[...,None]
        x=np.linspace(0,1,NX*5); z=np.linspace(0,1,NZ*5)[:,None]; edge=np.clip(np.minimum(x,1-x)*14,0,1)*np.clip(z*10,0,1)*np.clip((1-z)*(40 if kind!='air' else 10),0,1)
        if kind!='air': edge=edge*soft_edge(NX*5,NZ*5,seed)
        cv2.imwrite(f'{out}/{f:03d}.png',(np.dstack([np.clip(C/6,0,1)**(1/2.2)][0:1]+[np.clip(a*edge,0,1)])[...,[2,1,0,3]]*255).astype(np.uint8))
if __name__=='__main__': run(sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
