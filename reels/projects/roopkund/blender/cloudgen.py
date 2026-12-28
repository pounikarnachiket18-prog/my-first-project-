"""Cumulus / stratus sprites: 3-D billow noise ray-marched with self-shadowing, silver lining and soft edges (premultiplied-safe RGBA).
usage: cloudgen.py OUTDIR FIRST LAST"""
import numpy as np, sys, cv2, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import map_coordinates, gaussian_filter, zoom
def vol(seed,n=128,octs=((4,1),(8,.6),(16,.36),(32,.2))):
    r=np.random.default_rng(seed); out=np.zeros((n,)*3,np.float32)
    for c,a in octs:
        g=r.standard_normal((c,)*3).astype(np.float32); z=zoom(g,n/c,order=3 if c<30 else 1,mode='grid-wrap',grid_mode=True); z/=z.std(); out+=a*(1-np.minimum(np.abs(z),1.7))
    return (out-out.mean())/out.std()
def cloud(k,out):
    r=np.random.default_rng(100+k); NX,NY,NZ=384,150,232; N=vol(k); N2=vol(k+50,octs=((8,1),(16,.7),(32,.5)))
    X,Y,Z=np.meshgrid(np.arange(NX,dtype=np.float32),np.arange(NY,dtype=np.float32),np.arange(NZ,dtype=np.float32),indexing='ij',sparse=True); S=np.full((NX,NY,NZ),-1.,np.float32)
    flat=k%4==3; M=70 if not flat else 60
    # cauliflower: big lobes then smaller lobes on their surface
    L=[]
    for i in range(17):
        x=NX*(.17+.66*(i+r.uniform(-.4,.4))/15) if i<12 or flat else NX/2+r.normal(0,1)*NX*.13; pk=NX*(.5+.13*np.sin(k*2.1)); h=np.exp(-((x-pk)/(NX*.23))**2); R=r.uniform(32,46)*(.62+.50*h)*(1 if not flat else .86); L.append((x,NY/2+r.normal(0,1)*10,34+R*.45+(0 if flat else (r.uniform(8,34) if i<12 else r.uniform(45,92))*h),R))
    for i in range(M):
        a=L[r.integers(0,17)]; d=r.standard_normal(3); d/=np.linalg.norm(d); d[2]=abs(d[2])*.9; q=a[3]*.85; L.append((a[0]+d[0]*q,a[1]+d[1]*q,a[2]+d[2]*q,a[3]*r.uniform(.3,.62)))
    for x,y,z,R in L:
        b=[(max(0,int(c-R*1.4)),min(n,int(c+R*1.4)+2)) for c,n in zip((x,y,z),(NX,NY,NZ))]
        if any(u<=l for l,u in b): continue
        sl=tuple(slice(l,u) for l,u in b); S[sl]=np.maximum(S[sl],1-np.sqrt((X[b[0][0]:b[0][1]]-x)**2+(Y[:,b[1][0]:b[1][1]]-y)**2+((Z[:,:,b[2][0]:b[2][1]]-z)*1.05)**2)/R)
    S=gaussian_filter(S,2.2); g=np.stack(np.broadcast_arrays(X,Y,Z),0)
    n1=map_coordinates(N,g*.55,order=1,mode='grid-wrap'); n2=map_coordinates(N2,g*1.35,order=1,mode='grid-wrap')
    D=np.clip((S+.02+.15*n1+.075*n2)*2.6,0,1)*np.clip((Z-22-6*n1)/16,0,1); D=(D**1.15).astype(np.float32)
    # key light from upper right-back; ambient from sky, bounce from below
    sh=np.cumsum(D[:,:,::-1],2)[:,:,::-1]; sx=np.cumsum(D[::-1],0)[::-1]; sb=np.cumsum(D[:,::-1],1)[:,::-1]
    key=np.exp(-.050*sh-.042*sx)*.95+.32*np.exp(-.012*sh-.012*sx); amb=.24+.24*np.exp(-.03*sh); lit=.86*key+amb
    e=D*.115; tr=np.exp(-np.concatenate([np.zeros((NX,1,NZ),np.float32),np.cumsum(e,1)[:,:-1]],1)); w=tr*(1-np.exp(-e)); A=w.sum(1); C=(w*lit).sum(1)/np.maximum(A,1e-3); rim=np.exp(-((A-.35)/.25)**2)*.10*np.clip(sx[:,NY//2]*0+1,0,1)
    f=lambda q:cv2.resize(np.ascontiguousarray(np.swapaxes(q,0,1)[::-1]).astype(np.float32),(NX*3,NZ*3),interpolation=cv2.INTER_CUBIC); a=np.clip(f(A)*1.04,0,1); c=np.clip(f(C+rim),0,1.6)/1.25
    x=np.linspace(0,1,NX*3); z=np.linspace(0,1,NZ*3)[:,None]; zb=1-z; ed=cv2.resize(np.random.default_rng(k).random((3,9)).astype(np.float32),(NX*3,NZ*3),interpolation=cv2.INTER_CUBIC); q=np.clip((zb-.09-.10*ed)/.20,0,1); a*=np.clip(np.minimum(x,1-x)*7,0,1)*np.clip(np.minimum(z,1-z)*12,0,1)*(q*q*(3-2*q))
    cool=np.stack([c*.93+.03*c**2,c*.965,c*.99+.02],-1); cv2.imwrite(f'{out}/cu{k}.png',(np.dstack([np.clip(cool,0,1)**(1/2.2),a])[...,[2,1,0,3]]*255).astype(np.uint8))
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for k in range(int(sys.argv[2]),int(sys.argv[3])): cloud(k,sys.argv[1])
    from core import fbm   # soft fog banks (no hard silhouettes)
    if sys.argv[2]=='0':
        for s in range(4):
            y,x=np.mgrid[0:384,0:1024]; n=fbm(x/260.,y/70.,40+s,7); u=np.abs(x-512)/512; v=(y/384-.62); a=np.clip(1-u**2.2,0,1)*np.exp(-(v/(.20 if True else 1))**2)*np.clip(.55+1.1*n,0,1); a=np.clip(a*1.15,0,1)*np.clip((384-y)/60,0,1)*np.clip(y/50,0,1); l=np.clip(.78+.5*(n-fbm(x/260.,(y+14)/70.,40+s,7))*2,.4,1); cv2.imwrite(f'{sys.argv[1]}/fog{s}.png',(np.dstack([l,l,l,a])*255).astype(np.uint8))
