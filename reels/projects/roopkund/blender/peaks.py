"""Eroded Himalayan heightfields (droplet erosion), cached as npz. python peaks.py NAME"""
import os,sys,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit
TEX=os.environ.get('ROOP_TEX','/tmp/tex')
@njit(cache=True,fastmath=True)
def drops(z,n,seed,cell,life=70,inertia=.06,cap=5.,er=.28,dep=.12,ev=.018):
    np.random.seed(seed); H,W=z.shape
    for _ in range(n):
        x=np.random.random()*(W-3)+1; y=np.random.random()*(H-3)+1; dx=0.;dy=0.;v=1.;w=1.;s=0.
        for k in range(life):
            i=int(x);j=int(y);u=x-i;t=y-j; a=z[j,i];b=z[j,i+1];c=z[j+1,i];d=z[j+1,i+1]
            gx=(b-a)*(1-t)+(d-c)*t; gy=(c-a)*(1-u)+(d-b)*u; h=a*(1-u)*(1-t)+b*u*(1-t)+c*(1-u)*t+d*u*t
            dx=dx*inertia-gx*(1-inertia); dy=dy*inertia-gy*(1-inertia); l=math.sqrt(dx*dx+dy*dy)
            if l<1e-9: break
            dx/=l;dy/=l; x+=dx;y+=dy
            if x<1 or y<1 or x>=W-2 or y>=H-2: break
            i2=int(x);j2=int(y);u2=x-i2;t2=y-j2; h2=z[j2,i2]*(1-u2)*(1-t2)+z[j2,i2+1]*u2*(1-t2)+z[j2+1,i2]*(1-u2)*t2+z[j2+1,i2+1]*u2*t2; dh=h2-h
            C=max(-dh/cell,.02)*v*w*cap*cell*.1
            if s>C or dh>0:
                q=min(dh,s) if dh>0 else (s-C)*dep; s-=q; z[j,i]+=q*(1-u)*(1-t);z[j,i+1]+=q*u*(1-t);z[j+1,i]+=q*(1-u)*t;z[j+1,i+1]+=q*u*t
            else:
                q=min((C-s)*er,-dh); s+=q
                for jj in range(-1,3):
                    for ii in range(-1,3):
                        J=j+jj;I=i+ii
                        if 0<=J<H and 0<=I<W: r=1-math.sqrt((ii-u)**2+(jj-t)**2)/2.2; 
                        else: r=0.
                        if r>0: z[J,I]-=q*r/3.8
            v=math.sqrt(max(v*v-dh/cell*1.2,.05)); v=min(v,4.); w*=1-ev
    return z
@njit(cache=True)
def talus(z,cell,ang,it):
    H,W=z.shape; m=ang*cell
    for _ in range(it):
        for j in range(1,H-1):
            for i in range(1,W-1):
                for dj,di,l in((0,1,1.),(1,0,1.),(1,1,1.414),(1,-1,1.414)):
                    d=z[j,i]-z[j+dj,i+di]; k=m*l
                    if d>k: q=(d-k)*.25; z[j,i]-=q; z[j+dj,i+di]+=q
                    elif d<-k: q=(-d-k)*.25; z[j,i]+=q; z[j+dj,i+di]-=q
    return z
def make(name):
    from core import fbm
    p=f'{TEX}/pk_{name}.npz'
    if os.path.exists(p): d=np.load(p); return d['x'],d['y'],d['z'].astype(float)
    if name=='range':   # valley along X, floor ~0, walls either side
        x=np.linspace(-7200,7200,1150); y=np.linspace(-5200,5200,860); X,Y=np.meshgrid(x,y); wl=3300; wx=fbm(X/2600,Y/2600,77,4)*.5; wy=fbm(X/2600+9,Y/2600,78,4)*.5; r=fbm(X/wl+wx,Y/wl+wy,35,8,True,.47); r2=fbm(X/1250+wx,Y/1250-wy,38,6,True,.45); c=380*np.sin(X/2000.); w=np.clip((np.abs(Y-c)-180)/1700,0,1); w=w*w*(3-2*w); z=(2500*np.clip(r-.22,0,None)**1.1+520*r2*np.clip(r+.2,0,1))*(.13+.87*w)+w*650; tal=1.12; z*=.80
    elif name=='base':  # wall of peaks beyond the pad (camera looks to -X)
        x=np.linspace(-9500,-700,860); y=np.linspace(-4300,4300,840); X,Y=np.meshgrid(x,y); wl=3000; wx=fbm(X/2600,Y/2600,177,4)*.5; wy=fbm(X/2600+9,Y/2600,178,4)*.5; r=fbm(X/wl+wx,Y/wl+wy,121,8,True,.47); r2=fbm(X/1250+wx,Y/1250-wy,138,6,True,.45); D=np.clip((-X-900)/3600,0,1); z=(2700*np.clip(r-.22,0,None)**1.1+500*r2)*(.10+.90*D**1.25)+D*520-190; tal=1.12; z*=.86
    else: raise SystemExit(name)
    cell=x[1]-x[0]; z=talus(z.copy(),cell,tal,70); z=drops(z,1500000 if name=='range' else 1100000,3,cell); z=talus(z,cell,tal*1.25,6); os.makedirs(TEX,exist_ok=True); np.savez(p,x=x,y=y,z=z.astype(np.float32)); return x,y,z
if __name__=='__main__':
    import time; t=time.time(); x,y,z=make(sys.argv[1]); print(sys.argv[1],z.min(),z.max(),round(time.time()-t))
