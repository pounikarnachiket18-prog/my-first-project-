"""join the jump film.  python assemble.py FRAMES_DIR DRONE.wav JUMP.wav OUT.mp4   (FRAMES_DIR holds fd fd2 fk ff)"""
import sys,os,subprocess,numpy as np,cv2
from scipy import signal
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
D,DW,JW,OUT=sys.argv[1:5]; R=os.path.dirname(os.path.abspath(__file__)); FPS=24; SR=48000; W,H=1080,1920
ff=lambda n:lambda i:f'{D}/ff/{n}_{i:04d}.png'; dr=lambda i:f'{D}/{"fd2" if i>=108 else "fd"}/D_{i:04d}.png'; jk=lambda i:f'{D}/fk/J_{i:04d}.png'
SEG=[('earth',ff('earth'),range(120)),('map',ff('map'),range(8,170)),('drone',dr,range(197)),('jump1',jk,range(88)),('air',ff('air'),range(54)),('land',jk,range(104,144)),('ring',ff('ring'),range(6,106)),('atom',ff('atom'),range(140)),('seesaw',ff('seesaw'),range(132)),('home',ff('home'),range(140)),('days',ff('days'),range(140)),('last',ff('last'),range(150))]
L=[]; T={}
for n,p,r in SEG: T[n]=len(L)/FPS; L+=[p(i) for i in r]
N=len(L); DUR=N/FPS; CARD=N-64; C=cv2.imread(R+'/../chenab/card.png',-1).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W]; VG=(1-.20*(((xx/W-.5)*1.5)**2+((yy/H-.5)*1.5)**2))[...,None].astype(np.float32)
def fr(k):
    im=cv2.resize(cv2.imread(L[k]),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); im=im+.55*(im-cv2.GaussianBlur(im,(0,0),1.6)); g=im.mean(2,keepdims=True); im=g+(im-g)*1.13; im=((im-122)*1.06+122)*VG
    if k>=CARD: q=min(1,(k-CARD+1)/9); z=1+.45*(1-q)**3; c=cv2.resize(C,None,fx=z,fy=z,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; y0,x0=1400-h//2,W//2-w//2; al=c[...,3:]/255*q; im[y0:y0+h,x0:x0+w]=im[y0:y0+h,x0:x0+w]*(1-al)+c[...,:3]*al
    return np.clip(im,0,255).astype(np.uint8).tobytes()
# ---------------------------------------------------------------- sound
n=int(SR*DUR); t=np.arange(n)/SR; X=np.zeros((n,2)); rg=np.random.default_rng(1)
bp=lambda x,a,b:signal.sosfilt(signal.butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f:signal.sosfilt(signal.butter(2,f,'low',fs=SR,output='sos'),x)
def add(at,y,g=1.,pan=0.):
    i=max(0,int(at*SR)); y=np.asarray(y); y=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))],1) if y.ndim==1 else y; m=min(len(y),n-i); 
    if m>0: X[i:i+m]+=y[:m]*g
def whoosh(d=.7,a=250,b=3200): m=int(d*SR); u=np.arange(m)/m; return bp(rg.normal(size=m),a,b)*np.sin(np.pi*u**1.6)**2*1.1
def boom(d=2.2,f=52): m=int(d*SR); s=np.arange(m)/SR; return np.sin(2*np.pi*(f*s+22*(1-np.exp(-s*9))/9*2))*np.exp(-s*2.3)+lp(rg.normal(size=m),160)*np.exp(-s*3)*2.2
def blip(f=880,d=.16): s=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*s)+.4*np.sin(4*np.pi*f*s))*np.exp(-s*26)*np.minimum(1,s*900)
def pad(fs,d,fade=.5): s=np.arange(int(d*SR))/SR; y=sum(np.sin(2*np.pi*f*(1+k*.0016)*s+k) for f in fs for k in(-1,0,1))/len(fs)/3; return y*np.minimum(1,s/fade)*np.minimum(1,(d-s)/fade)
def crowd(d,g): m=int(d*SR); s=np.arange(m)/SR; y=sum(bp(rg.normal(size=m),f*.88,f*1.14)*(.6+.4*np.sin(2*np.pi*rg.uniform(1.5,5)*s+rg.uniform(0,6))) for f in(280,470,700,1050,1500)); return y*g*np.minimum(1,s/.25)*np.minimum(1,(d-s)/.25)
def beat(a,b,bpm=112,g=.34):   # light drive: kick, muted bass, tick
    st=60/bpm/2; k=0; q=a
    while q<b-.1:
        if k%2==0: s=np.arange(int(.22*SR))/SR; add(q,np.sin(2*np.pi*(48*s+3.2*(1-np.exp(-s*38))))*np.exp(-s*15),g)
        f=(55,55,65.4,49)[(k//8)%4]; s=np.arange(int(.20*SR))/SR; add(q,lp(signal.sawtooth(2*np.pi*f*s),420)*np.exp(-s*13),g*.55); m=int(.04*SR); add(q,bp(rg.normal(size=m),6000,12000)*np.exp(-np.arange(m)/SR*120),g*(.5 if k%2 else .22),.25); q+=st; k+=1
P=lambda name,f0=0:T[name]+f0/FPS
add(0,whoosh(.9),.5); add(0,pad((55,82.4,110),5.2),.20); beat(0,T['drone']-.5); add(P('earth',84),boom(1.6),.42); add(P('earth',34),blip(660),.20)
add(P('map'),whoosh(),.45); d=(162/FPS); add(P('map'),pad((65.4,98,130.8),d),.14)
for _ in range(150): add(P('map')+rg.triangular(1.0,3.9,6.2),blip(rg.choice([523,659,784,988,1175]),.09),.045,rg.uniform(-.8,.8))
add(P('map',89),blip(784,.3),.25)
for nm,fn,a,b in(('drone',DW,0,197/FPS),('jump1',JW,0,88/FPS),('land',JW,104/FPS,6.)): w=wavfile.read(fn)[1]; w=w/32768. if w.dtype==np.int16 else w; w=np.stack([w,w],1) if w.ndim==1 else w; w=w[int(a*SR):int(b*SR)].copy(); e=int(.02*SR); w[:e]*=np.linspace(0,1,e)[:,None]; w[-e:]*=np.linspace(1,0,e)[:,None]; add(T[nm],w,.80 if nm=='drone' else 1.)
add(P('air')-.1,whoosh(1.0,120,900),.7); add(P('air'),pad((41,61.5),54/FPS+.05,.15),.32); [add(P('air')+q,np.sin(2*np.pi*46*np.arange(int(.3*SR))/SR)*np.exp(-np.arange(int(.3*SR))/SR*13),.5) for q in(.25,.5,1.15,1.4)]
m=int(100/FPS*SR); s=np.arange(m)/SR; add(P('ring'),lp(rg.normal(size=m),130)*np.exp(-s*.55)*np.minimum(1,s*40)*2.6,.62); add(P('ring'),boom(2.4,44),.55); add(P('ring',14),bp(rg.normal(size=m),200,1500)*np.sin(np.pi*np.clip(s/4,0,1))*.35,.5)
beat(T['atom'],T['last'],112,.28); add(P('atom'),whoosh(),.4); add(P('atom'),pad((110,164.8,220,277),140/FPS),.13); add(P('atom',16),whoosh(3.2,150,2400),.5); add(P('atom',108),blip(1175,.3),.22)
add(P('seesaw'),whoosh(),.4); s=np.arange(int(44/FPS*SR))/SR; add(P('seesaw'),np.sin(2*np.pi*(900*s-190*s*s))*np.minimum(1,s*4)*.10); add(P('seesaw',44),boom(1.8,60),.62); s=np.arange(int(1.1*SR))/SR; add(P('seesaw',49),np.sin(2*np.pi*(330*s+330*s*s))*np.exp(-s*1.9)*.16); add(P('seesaw',48),crowd(2.6,.30)*np.linspace(1,.25,int(2.6*SR)),.55)
add(P('home'),whoosh(),.4); add(P('home'),crowd(140/FPS,.30),.55)
def horn(d): s=np.arange(int(d*SR))/SR; return sum(signal.sawtooth(2*np.pi*f*s) for f in(311,370,466))/3*np.minimum(1,s/.05)*np.minimum(1,(d-s)/.12)
add(P('home',14),lp(horn(.55),2400),.20); add(P('home',30),lp(horn(1.1),2400),.20)
for k in range(30): add(P('home',46)+k*.135*(1-.008*k),lp(rg.normal(size=2400),700)*np.exp(-np.arange(2400)/420),.5)
add(P('days'),whoosh(),.4)
for k in range(70): add(P('days',6)+k/70*(118/FPS),blip(1400 if k%7 else 1870,.03),.10)
for k in range(5): add(P('days',12+k*28),whoosh(.6,150,2000),.5,(-1)**k*.5)
add(P('days',124),boom(1.3),.35)
m=int(150/FPS*SR); s=np.arange(m)/SR; add(P('last'),bp(rg.normal(size=m),250,900)*(.5+.3*np.sin(1.7*s)+.2*np.sin(2.9*s))*.32*np.minimum(1,s/.3),.5)
for q in(.5,.62,.74): add(P('last',30)+q*1.6,bp(rg.normal(size=int(.05*SR)),2800,5200)*np.hanning(int(.05*SR)),.35,-.5)
add(CARD/FPS,blip(784,.5),.28); add(CARD/FPS+.12,blip(1175,.6),.28); add(CARD/FPS-.1,whoosh(.6),.3)
X*=np.interp(t,[0,.03,DUR-.4,DUR],[0,1,1,0])[:,None]; X=np.tanh(X*1.05); wavfile.write(OUT+'.wav',SR,(np.clip(X,-1,1)*.93*32767).astype(np.int16))
if '--sound' not in sys.argv:
    v=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',OUT+'.wav','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-3:LRA=11,aresample=192000,alimiter=limit=.72:level=false:attack=2:release=60','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for a in range(0,N,16): [v.stdin.write(b) for b in ex.map(fr,range(a,min(N,a+16)))]
    v.stdin.close(); v.wait()
print('frames',N,'sec',round(DUR,2),{k:round(x,2) for k,x in T.items()},'card',round(CARD/FPS,2))
