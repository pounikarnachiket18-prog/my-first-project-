"""Sardar Patel statue as a signed-distance sculpture -> mesh (npz). Units: body height = 100, facing -Y, z=0 at the soles.
python sculpt.py OUT.npz VOXEL"""
import sys, numpy as np
from skimage.measure import marching_cubes
f4=np.float32
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def seg(p,a,b,ra,rb,sq=(1,1,1)):
    a=np.array(a,f4); b=np.array(b,f4); q=[(p[i]-a[i])/sq[i] for i in range(3)]; d=(b-a)/np.array(sq,f4); t=np.clip(sum(q[i]*d[i] for i in range(3))/float(d@d),0,1); return (np.sqrt(sum((q[i]-d[i]*t)**2 for i in range(3)))-(ra+(rb-ra)*t))*min(sq)
def ell(p,c,r):
    q=[(p[i]-c[i]) for i in range(3)]; k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3))); k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-6; return k0*(k0-1)/k1
def tube(x,y,z,zs,cx,cy,a,b,pw=2.):
    """elliptic loft; returns approx. distance and angle"""
    I=lambda v: np.interp(z,zs,v).astype(f4); u=x-I(cx); v=y-I(cy); A=I(a); B=I(b); r=(np.abs(u/A)**pw+np.abs(v/B)**pw)**(1/pw)+1e-6; return (r-1)*np.minimum(A,B)*.97,np.arctan2(u/A,-v/B)
def field(X,Y,Z):
    p=(X,Y,Z); x,y,z=p; ax=np.abs(x); W=lambda f,a=0:np.sin(f+a)
    # ---- feet and sandals
    d=np.full(X.shape,1e3,f4)
    for s,fy in((-1,-3.2),(1,1.6)):
        fx=s*5.6; yaw=s*.16; u=(x-fx)*np.cos(yaw)-(y-fy)*np.sin(yaw)*-1; v=(y-fy)*np.cos(yaw)+(x-fx)*np.sin(yaw)*-1; q=(u,v,z)
        ft=seg(q,(0,3.6,2.2),(0,-5.4,1.5),2.1,1.6,(1.1,1,.8)); ft=smin(ft,seg(q,(0,2.4,2.4),(0,1.8,9),1.9,2.1),1.2)
        for i,(tx,ty,tr) in enumerate(((-1.55*s,-8.0,.82),(-.45*s,-8.2,.60),(.42*s,-7.9,.55),(1.15*s,-7.4,.52),(1.8*s,-6.7,.48))): ft=smin(ft,seg(q,(tx*.8,-5.2,1.5),(tx,ty,1.15),tr*1.1,tr),.45)
        so=np.maximum(np.maximum(seg(q,(0,4.2,.6),(0,-6.2,.6),2.7,3.05),z-.95),-z); st=np.maximum(np.abs(ft-.22)-.22,np.abs(v+3.6+u*.35*s)-.95); st=np.minimum(st,np.maximum(np.abs(ft-.22)-.22,np.abs(z-4.6-v*.2)-.5)); d=np.minimum(d,np.minimum(np.minimum(ft,so),st))
    # ---- dhoti: two draped legs with falling pleats
    for s,fy in((-1,-2.2),(1,1.6)):
        t,a=tube(x,y,z,[5,9,20,30,44,56],[s*6.0,s*5.9,s*5.6,s*5.2,s*4.6,s*4],[fy+.9,fy+.6,fy*.75,fy*.4,0,0],[5.7,5.7,6.1,7.0,7.9,8.4],[5.6,5.6,6.2,7.2,8.0,8.2]); g=np.interp(z,[5,30,52],[1,.75,.25]).astype(f4); fo=.50*np.abs(W(a*5.5,s*1.2+z*.035))**.7+.22*W(a*13,z*.05+s)+.30*W(a*3,z*.16); t=t-g*(fo-.25); t=np.maximum(t,6.2+.9*W(a*4,s)+.35*W(a*11)-z); t=np.maximum(t,z-54); d=smin(d,t,.35) if s<0 else smin(d,t,.9)
    pl=np.maximum(np.abs(y+7.0+.09*(30-z)*0+np.interp(z,[8,45],[-.2,-.6]))-1.5,ax-np.interp(z,[8,30,50],[2.8,3.2,2.2])); pl=pl-.55*np.abs(W(x*2.3,z*.03))**.6; pl=np.maximum(pl,9.5+.8*W(x*2)-z); pl=np.maximum(pl,z-50); d=smin(d,pl,1.2)
    # ---- kurta skirt
    t,a=tube(x,y,z,[33,42,52,60,66],[0,0,0,0,0],[-.4,-.2,0,.1,.1],[14.0,13.3,12.3,11.4,11.2],[10.4,9.8,9.1,8.4,8.2],2.2); g=np.interp(z,[33,58],[1,.12]).astype(f4); t=t-g*(.55*np.abs(W(a*5,.6+z*.02))+.35*W(a*8.5,1+z*.06)+.3*W(a*2,z*.10)-.35); hem=33.5+.7*W(a*3,1)+.4*W(a*9); t=np.maximum(t,hem-z); t=np.maximum(t,z-64); d=smin(d,t,.5)
    # ---- torso, sleeveless jacket
    t,a=tube(x,y,z,[50,56,64,72,78,82,85,87.4],[0]*8,[0,-.2,-.35,-.2,.2,.7,1.0,1.1],[11.9,11.8,12.1,13.0,13.4,12.0,8.4,4.6],[8.7,8.7,8.6,8.7,8.0,6.8,5.4,4.2],2.25); jk=t-.35; jk=jk-.16*W(z*.75+ax*.35,a*2)*np.interp(np.abs(a),[0,.25,.9],[0,.4,1])-.18*W(ax*.55-z*.4)*np.interp(z,[52,60,80],[1,.5,.2]); jk=np.maximum(jk,50.2+.35*ax*.3-z); jk=smax(jk,z-85.6,1.)
    front=(y<0); gr=np.where(front,np.maximum(0,.42-np.abs(np.abs(x-.4)-.0))*.9,0); jk=jk+gr*(z<83.5)
    for s in(-1,1):
        for zz,w,h in((71.5,2.3,.35),(60.5,3.0,.4)): jk=np.where(front,np.minimum(jk,np.maximum(jk-.28,np.maximum(np.abs(x-s*6.0)-w,np.abs(z-zz-s*0+(x*s-6)*.1)-h))),jk)
    for zz in(80.5,75.8,71.1,66.4,61.7,57): jk=np.minimum(jk,ell(p,(1.25,float(np.interp(zz,[56,64,72,78,82],[-9.2,-9.4,-9.35,-8.2,-6.6])),zz),(.55,.5,.55)))
    d=smin(d,jk,.45); col=np.maximum(np.abs(tube(x,y,z,[82,85.5,88.4],[0]*3,[.5,.6,.5],[6.6,5.3,4.85],[6.0,5.1,4.8])[0])-.38,np.maximum(82.5-z,z-87.6-.0*x+np.where(front,np.maximum(0,1.3-ax)*1.2,0))); d=smin(d,col,.35)
    # ---- arms, sleeves, hands
    for s in(-1,1):
        sh=(s*12.9,.7,78.6); el=(s*16.4,2.2,62.5); wr=(s*16.0,-1.6,47.5) if s>0 else (s*16.2,-.6,47.2)
        ar=smin(seg(p,sh,el,4.3,3.6),seg(p,el,wr,3.6,3.0),1.6); ar=ar-.28*W(z*1.05+y*.6,s)*np.interp(z,[50,58,66,80],[.9,1,1,.3])-.16*W(z*2.1-x*.9); ar=np.maximum(ar,-(z-wr[2]-.6)); ar=smin(ar,ell(p,(s*11.8,.8,79.2),(4.9,5.0,4.4)),2.); d=smin(d,ar,.8)
        hx,hy,hz=wr; h=seg(p,(hx,hy,hz+2.5),(hx,hy-.4,hz-1),1.75,1.7); h=smin(h,seg(p,(hx,hy-.5,hz-1.6),(hx-s*.2,hy-1.0,hz-5.2),1.9,1.75,(.62,1.18,1)),.9)
        for i,(dy,ln,r) in enumerate(((-1.9,4.6,.62),(-.7,5.2,.66),(.5,4.9,.62),(1.55,3.9,.54))): a0=(hx-s*.2,hy-1.0+dy,hz-5.6); a1=(hx-s*.7,hy-1.3+dy*.92,hz-5.6-ln*.52); a2=(hx-s*1.7,hy-1.5+dy*.85,hz-5.6-ln); h=smin(h,np.minimum(seg(p,a0,a1,r*1.05,r),seg(p,a1,a2,r,r*.82)),.35)
        th0=(hx-s*.6,hy-2.2,hz-2.2); th1=(hx-s*1.5,hy-3.9,hz-5.2); h=smin(h,np.minimum(seg(p,th0,th1,.95,.78),seg(p,th1,(hx-s*1.9,hy-4.1,hz-7.6),.78,.6)),.6); d=smin(d,h,.3)
    # ---- shawl: open in front, over both shoulders, long falling folds
    zs=[24,34,46,58,68,76,81,84.4,86.4]; t,a=tube(x,y,z,zs,[0]*9,[2.4,2.2,1.7,1.2,.9,.9,1.2,1.6,1.9],[20.2,20.1,20.3,20.7,20.5,19.6,17.2,13.0,8.0],[10.6,10.4,10.4,10.2,9.8,9.4,8.4,7.0,5.6],2.35); g=np.interp(z,[24,60,80,86],[1,.85,.45,.2]).astype(f4); b_=np.abs(a)
    fold=.95*np.abs(W(a*6.5,.4+z*.018))**.75+.42*W(a*14,z*.04+1)+.40*W(b_*4-z*.16)+.22*W(b_*9-z*.30,2); t=t-g*(fold-.5); sh=np.abs(t)-.52
    op=np.interp(z,[24,40,60,72,80,86],[1.02,.98,.90,.80,.62,.55]).astype(f4)+.012*W(z*.33)+.008*W(z*.8,1); sh=smax(sh,(op-b_)*9.5,.5); hem=np.interp(b_,[.8,1.3,2.2,3.14],[24.5,28,33,35])+.7*W(a*7)+.35*W(a*15); sh=smax(sh,hem-z,.4); sh=smax(sh,z-86.0,.5)
    ed=np.maximum(np.maximum(np.abs(t-.15)-.72,np.abs(b_-op-.055)*9.5-.55),hem-z); sh=np.minimum(sh,np.maximum(ed,z-84.5)); d=smin(d,sh,.45)
    # ---- neck and head
    n=smin(seg(p,(0,1.6,83),(0,.4,90),4.1,3.75,(1.02,1,1)),seg(p,(0,-2.4,89.5),(0,-1.8,85.5),1.2,1.1),1.5)
    H=lambda c,r:ell(p,c,r); hd=H((0,.9,95.6),(5.15,6.0,5.35)); hd=smin(hd,H((0,-1.1,91.8),(4.55,4.9,4.9)),1.8); hd=smin(hd,H((0,-3.2,88.9),(3.2,2.7,2.1)),1.9); hd=smin(hd,H((0,-4.95,88.35),(1.35,1.15,1.05)),.9)
    for s in(-1,1):
        q=(s*x,y,z); E_=lambda c,r:ell(q,c,r)
        hd=smin(hd,E_((2.85,-3.75,91.4),(1.35,1.25,1.25)),1.1); hd=smax(hd,-E_((1.85,-6.3,93.6),(1.35,1.15,.85)),.9); hd=smin(hd,E_((1.8,-4.55,93.45),(1.0,.85,.72)),.18); hd=smin(hd,np.minimum(seg(q,(.85,-5.75,94.75),(2.1,-5.45,95.0),.30,.32),seg(q,(2.1,-5.45,95.0),(3.35,-4.6,94.55),.32,.22)),.75); hd=np.minimum(hd,np.maximum(np.abs(E_((1.8,-4.55,93.45),(1.14,1.02,.84)))-.10,np.abs(z-93.95-.25*(1-((s*x-1.8)/1.1)**2))-.16))
        hd=smax(hd,-seg(q,(1.05,-6.2,91.1),(2.45,-5.1,89.3),.12,.10),.55); hd=smin(hd,seg(q,(3.0,-3.5,90.4),(3.1,-2.9,88.4),1.15,1.05),1.2)
        er=E_((5.35,.75,92.6),(.75,1.45,2.25)); er=smax(er,-E_((5.95,.35,92.8),(.55,.85,1.45)),.25); er=smin(er,E_((5.15,.2,90.7),(.55,.6,.75)),.3); hd=smin(hd,er,.35)
        hd=smin(hd,E_((.58,-6.2,91.1),(.55,.58,.44)),.28)
    hd=smin(hd,seg(p,(0,-5.4,94.3),(0,-6.85,91.6),.50,.72),.6); hd=smin(hd,H((0,-6.95,91.35),(.85,.75,.62)),.35)
    hd=smin(hd,H((0,-5.35,89.85),(1.75,.85,.62)),.5); hd=smin(hd,H((0,-5.85,89.92),(1.55,.48,.27)),.3); hd=smin(hd,H((0,-5.8,89.2),(1.35,.50,.34)),.3); hd=smax(hd,-np.maximum(np.abs(z-89.57+.02*(ax/1.5)**2)-.06,np.maximum(ax-1.6,y+5.2)),.10)
    for zz in(96.1,97.1): hd=hd+.10*np.exp(-((z-zz+.04*x*x*.5)/.16)**2)*(y<-2)*np.clip(1-ax/3.4,0,1)
    d=smin(d,smin(n,hd,1.0),.4); return d.astype(f4)
if __name__=='__main__':
    v=float(sys.argv[2]); lo=np.array((-25.,-14.5,-.6)); hi=np.array((25.,16.,102.)); gx,gy,gz=[np.arange(a,b,v,dtype=f4) for a,b in zip(lo,hi)]; F=np.empty((len(gx),len(gy),len(gz)),f4)
    from multiprocessing import Pool
    global job
    def job(k): X,Y,Z=np.meshgrid(gx,gy,gz[k],indexing='ij'); return field(X,Y,Z)
    K=np.array_split(np.arange(len(gz)),24)
    with Pool(4) as q:
        for k,r in zip(K,q.imap(job,K)): F[:,:,k]=r
    V,T,N,_=marching_cubes(F,0,spacing=(v,)*3); V+=lo; np.savez(sys.argv[1],v=V.astype(f4),f=T.astype(np.int32)); print(F.shape,len(V),len(T))
