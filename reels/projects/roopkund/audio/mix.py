"""Sound for The Lake of Skeletons. Everything except the voice is synthesised here, so it is free to use.
python mix.py OUT.wav"""
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.io import wavfile
SR=48000; D=40.; N=int(SR*D); t=np.arange(N)/SR; r=np.random.default_rng(7); A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','audio')
REVEAL=21.1; PHOTO=30.0
bp=lambda x,a,b,o=2:sosfilt(butter(o,(a,b),'band',fs=SR,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x); hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
env=lambda ks:np.interp(t,[k[0] for k in ks],[k[1] for k in ks]); db=lambda x:10**(x/20)
def norm(x): return x/np.abs(x).max()
def load(i): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{A}/vo{i}.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def ir(sec,dark,seed): q=np.random.default_rng(seed); n=int(sec*SR); e=np.exp(-np.arange(n)/SR*6.9/sec); L=np.stack([lp(q.normal(size=n)*e,dark) for _ in(0,1)]); return L/np.sqrt((L**2).sum(1,keepdims=True))
def verb(x,sec=2.6,dark=3500,seed=1): I=ir(sec,dark,seed); return np.stack([fftconvolve(x if x.ndim==1 else x[c],I[c])[:N] for c in(0,1)])
# ---- voice
START=[.55,6.75,13.85,18.6,22.95,30.75]; voice=np.zeros(N); vrad=np.zeros(N)
for i,s in enumerate(START):
    v=load(i); k=int(s*SR); v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.13
    if i==0:   # radio: narrow band, clipped, static bed, squelch clicks
        v=np.tanh(bp(v,420,2900,4)*7)*.13; st=bp(r.normal(size=len(v)+int(.55*SR)),700,3600)*.017; st[:len(v)]+=0; v=np.concatenate([np.zeros(int(.22*SR)),v,np.zeros(int(.33*SR))])[:len(st)]+st; c=bp(r.normal(size=int(.05*SR)),900,4000)*np.exp(-np.arange(int(.05*SR))/SR*70)*.35; v[:len(c)]+=c; v[-len(c):]+=c*1.2; k-=int(.22*SR); vrad[k:k+len(v)]+=v
    else: voice[k:k+len(v)]+=v
print('voice ends',[round(s+len(load(i))/SR,2) for i,s in enumerate(START)])
vo=hp(voice,70); vo=vo+.18*lp(vo,190); vo=np.stack([vo,vo])+verb(vo,1.1,3000,5)*.045
# ---- helicopter: blade slap, turbine whine, tail buzz, air
def heli():
    rate=env([(0,3.),(1.5,6.),(5.7,14.),(5.9,17.),(40,17.)]); ph=np.cumsum(rate)/SR; fr=ph%1; amp=1+.12*np.sin(2*np.pi*ph/3); slap=np.exp(-fr*9)*(1-np.exp(-fr*160))
    low=np.sin(2*np.pi*ph*2+.6)*np.exp(-fr*3.4); nz=r.normal(size=N); a=lp(nz,170,2)*7*slap+bp(nz,250,1300)*1.5*np.exp(-fr*17)*(1-np.exp(-fr*300))+low*.55; f=rate/17
    w=sum(np.sin(2*np.pi*np.cumsum(f*q*(1+.003*np.sin(2*np.pi*.7*t+q)))/SR)*g for q,g in((1180,.030),(2370,.016),(3560,.007))); tail=np.sin(2*np.pi*ph*3.1*2)*.10+np.sin(2*np.pi*ph*3.1*4)*.07; air=bp(r.normal(size=N),150,900)*.12
    return a*amp*.42+w+tail+air
h=heli(); h=np.tanh(h/np.sqrt((h[SR*8:SR*30]**2).mean())*.75); ins=lp(h,900)*1.0     # muffled inside the cockpit
x=lambda a,b,s:env([(0,a),(s-.02,a),(s+.02,b),(40,b)])
pas=env([(0,0),(5.88,0),(5.92,.95),(7.88,.75),(7.93,.30),(9.88,.62),(9.95,.8),(10.8,1.5),(11.48,.95),(12.87,.70),(12.93,0),(40,0)]); base=env([(0,.10),(2.,.22),(4.,.42),(5.88,.75),(5.93,0),(40,0)]); ckp=env([(0,0),(12.88,0),(12.93,.85),(16.17,.85),(16.23,0),(40,0)]); lake=env([(0,0),(16.17,0),(16.23,.80),(19.,.70),(20.9,.55),(REVEAL,.0),(40,0)])
pan=env([(0,0),(6,-.3),(9.9,-.35),(11.3,.5),(12.8,.15),(12.9,0),(40,0)]); m=h*(base+pas+lake)+ins*ckp; hel=np.stack([m*(1-np.clip(pan,0,1)*.6),m*(1+np.clip(pan,-1,0)*.6)])*.27; hel=hel+verb(m*(pas*.5+lake*.5),3.2,1600,3)*.05
# ---- wind
def wind(s): q=np.random.default_rng(s); n=q.normal(size=N); g=np.interp(t,np.arange(0,42,1.3),q.uniform(.45,1,33)[:len(np.arange(0,42,1.3))]); return (bp(n,180,520)*1.6+bp(n,560,900,3)*g**3*1.5+lp(n,160)*1.0)*g
wd=np.stack([wind(1),wind(2)]); wd=wd/np.abs(wd).max()*env([(0,.10),(6,.12),(12.9,.03),(16.2,.10),(20.6,.22),(REVEAL,.55),(29.8,.5),(30.2,.22),(38,.2),(40,0)])*.72
# ---- music: D minor drones, pulse, low hits, risers, sparse piano
def tone(f,a=(1,.5,.3,.18,.1,.06),det=.0035,s=0): q=np.random.default_rng(int(f*10)+s); return sum(g*np.sin(2*np.pi*f*(k+1)*(1+d)*t+q.uniform(0,6.28)) for k,g in enumerate(a) for d in(-det,0,det))/3
def pad(fs,ks,cut,s=0): y=sum(tone(f,s=s) for f in fs)/len(fs)**.6; return lp(y,cut)*env(ks)*(1+.15*np.sin(2*np.pi*.13*t+s))
dr=[pad((36.7,55.,73.4),[(0,.0),(1.5,.5),(6,.75),(16.2,.8),(20.9,1.),(21.12,.12),(25,.35),(29.9,.6),(30.05,.5),(37,.6),(40,0)],300,s) for s in(0,1)]
st=[pad((146.8,174.6,220.),[(0,0),(5.8,0),(7,.30),(12.8,.42),(13.,.16),(16.2,.24),(20.9,.52),(21.1,0),(40,0)],1500,s) for s in(2,3)]; cl=[pad((146.8,155.6,233.1),[(0,0),(16.2,0),(20.9,.38),(21.1,0),(23.6,0),(28.8,.20),(29.95,.30),(30.05,0),(40,0)],2200,s) for s in(4,5)]; en=[pad((146.8,174.6,220.,293.7),[(0,0),(29.95,0),(31.2,.32),(36,.40),(38.6,.25),(40,0)],1100,s) for s in(6,7)]
def put(y,x,at,g=1.): k=int(at*SR); n=min(len(x),N-k); y[k:k+n]+=x[:n]*g
def hit(sec=3.2,f0=88,f1=34): q=np.arange(int(sec*SR))/SR; f=f1+(f0-f1)*np.exp(-q*14); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*2.0)+lp(r.normal(size=len(q)),420)*np.exp(-q*11)*1.4
drum=np.zeros(N); H=hit(); K=hit(.5,72,44)*1.
for at,g in((.02,.35),(5.9,.95),(10.75,.7),(12.9,.8),(14.05,.65),(16.2,.8),(REVEAL,1.25),(24.9,1.0),(26.6,1.0),(30.,1.15),(33.35,.55),(36.7,.55)): put(drum,H,at,g)
for b in np.arange(6.4,12.8,.5): put(drum,K,b,.42 if (b*2)%2 else .26)
for b in np.arange(13.4,16.1,.8): put(drum,K,b,.30); put(drum,K,b+.17,.18)
for b in np.arange(16.8,20.9,.62): put(drum,K,b,.22+.05*(b-16.8))
for b in np.arange(26.9,29.8,1.05): put(drum,K,b,.30); put(drum,K,b+.21,.19)
def riser(sec): n=int(sec*SR); q=np.arange(n)/n; z=r.normal(size=n); o=np.zeros(n); B=2048
def ris(sec):
    n=int(sec*SR); q=np.arange(n)/n; f=140*2**(q*2.6); y=sum(np.sin(2*np.pi*np.cumsum(f*k)/SR)/k for k in(1,1.5,2.01)); return (lp(y,2400)*.25+hp(r.normal(size=n),1500)*.12)*q**2.6
rs=np.zeros(N); put(rs,ris(1.6),4.3,.7); put(rs,ris(1.1),12.95,.5); put(rs,ris(3.4),REVEAL-3.42,1.); put(rs,ris(1.8),28.2,.7)
def note(f,sec=5.): q=np.arange(int(sec*SR))/SR; return sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*q)*np.exp(-q*(.7+.55*k))/k**1.5 for k in range(1,9))*(1-np.exp(-q*400))
pn=np.zeros(N)
for at,f,g in((22.0,293.7,.5),(25.0,233.1,.42),(26.7,220.,.42),(28.3,277.2,.45),(30.5,293.7,.55),(31.7,349.2,.38),(33.35,220.,.5),(34.6,261.6,.36),(36.7,233.1,.5),(37.7,220.,.42),(38.6,146.8,.55)): put(pn,note(f),at,g)
MG=env([(0,.62),(5.9,.68),(16.2,.62),(19.5,.8),(21.,1.),(21.4,.75),(29.9,.85),(30.2,.9),(40,.9)]); mus=MG*(np.stack([dr[c]*.42+st[c]*.36+cl[c]*.42+en[c]*.46 for c in(0,1)])*.42+np.stack([drum]*2)*.30+verb(drum,3.4,1400,8)*.10+np.stack([rs]*2)*.16+verb(rs,2.5,4000,9)*.05+np.stack([pn]*2)*.07+verb(pn,4.2,3800,11)*.075)
# ---- radio beeps with the light, footsteps
fx=np.zeros(N); bl=lambda f,s:np.sin(2*np.pi*f*np.arange(int(s*SR))/SR)*np.hanning(int(s*SR))**.3
for b in np.arange(0.,.35,.5): put(fx,bl(1250,.09),b+.02,.05)
stp=lambda:(lp(r.normal(size=int(.13*SR)),900)*np.exp(-np.arange(int(.13*SR))/SR*34)+bp(r.normal(size=int(.13*SR)),1500,5000)*.35*np.exp(-np.arange(int(.13*SR))/SR*45))
for b,g in((3.40,.15),(3.76,.12),(4.11,.09),(4.46,.07),(4.81,.10),(5.16,.13),(5.51,.17),(5.80,.20)): put(fx,stp(),b,g)
put(fx,bp(r.normal(size=int(.09*SR)),900,3500)*np.hanning(int(.09*SR)),2.9,.16)
# ---- duck under the voice, sum, limit
a=np.abs(voice)+np.abs(vrad); e=np.maximum.accumulate(a) if False else sosfiltfilt(butter(2,3.,fs=SR,output='sos'),a); duck=1-np.clip(e/.05,0,1)*.52; dh=1-np.clip(e/.05,0,1)*.58
mix=vo*1.55+np.stack([vrad]*2)*3.0+verb(vrad,.35,2500,13)*.08+hel*dh+wd*(.4+.6*duck)+mus*duck+np.stack([fx]*2)
f=env([(0,1),(38.9,1),(40,0)]); mix*=f; mix=hp(mix,28); mix=np.tanh(mix*1.15)/1.0; mix=mix/np.abs(mix).max()*.89; wavfile.write(sys.argv[1],SR,(mix.T*32767).astype(np.int16))
for n,a,b in(('base',0,6),('flight',6,12.9),('cockpit',12.9,16.2),('lake',16.2,21),('reveal',21.2,30),('photos',30,39)):
    s=slice(int(a*SR),int(b*SR)); R=lambda x:round(20*np.log10(np.sqrt((x[...,s]**2).mean())+1e-9),1); print(n,'voice',R(vo*1.55+vrad*3.0),'heli',R(hel*dh),'wind',R(wd),'music',R(mus*duck))
