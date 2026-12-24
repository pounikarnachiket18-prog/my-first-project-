"""Voice + original underwater sound bed for the 10 s reel -> out wav. All effects are synthesised here."""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from pathlib import Path
R=48000; D=10.0; N=int(R*D); H=Path(__file__).parent; rng=np.random.default_rng(4); T=np.arange(N)/R
bed=np.zeros((N,2)); fx=np.zeros((N,2)); vo=np.zeros(N)
def filt(x,f,kind): return sosfilt(butter(3,f,kind,fs=R,output="sos"),x)
def put(b,x,t,g=1,pan=0):
    i=int(t*R); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
def tt(d): return np.arange(int(R*d))/R
for i,t in enumerate([.12,2.16,4.62,6.8],1):
    x=wavfile.read(H/f"assets/vo{i}.wav")[1].astype(float)/32768; k=int(t*R); vo[k:k+len(x)]+=x
# music: slow minor pads and a pulse that sinks in pitch with the dive
for a,b,fs in [(0,2.4,(220,277.2,329.6,440)),(2.2,5,(174.6,220,261.6,349.2)),(4.8,7.3,(110,130.8,164.8,220)),(7.1,10,(146.8,185,220,293.7))]:
    t=tt(b-a); e=np.clip(t/.35,0,1)*np.clip((b-a-t)/.35,0,1)
    for j,f in enumerate(fs): put(bed,e*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.004*t)+.18*np.sin(4*np.pi*f*t)),a,.05,(-1)**j*.4)
    put(bed,e*np.sin(2*np.pi*fs[0]/2*t),a,.09)
    for n in range(int((b-a)/.3)):
        q=tt(.4); put(bed,np.sin(2*np.pi*fs[(n*2+n//3)%4]*2*q)*np.exp(-q*11),a+n*.3,.045,(-1)**n*.6)
nz=rng.standard_normal(N); put(bed,filt(nz,170,"low"),0,.30)
def whoosh(t,d,g):
    q=tt(d); n=rng.standard_normal(len(q)); w=np.sin(np.pi*q/d)**2
    put(fx,filt(n,[180,1400],"band")*w,t,g)
def boom(t,g,f=52):
    q=tt(1.5); put(fx,np.sin(2*np.pi*(f*q+26*(1-np.exp(-q*16))/16))*np.exp(-q*3.2),t,g)
def bub(t,g=.1):
    f=rng.uniform(350,900); q=tt(.09); put(fx,np.sin(2*np.pi*(f*q+f*4*q*q))*np.sin(np.pi*q/.09),t,g,rng.uniform(-.7,.7))
def ping(t,g):
    q=tt(1.6)
    for k in range(3): put(fx,np.sin(2*np.pi*1180*q)*np.exp(-q*5)*np.clip(q/.004,0,1),t+k*.33,g*.4**k,(-1)**k*.5)
q=tt(1.1); put(fx,filt(rng.standard_normal(len(q)),[400,6000],"band")*np.exp(-q*4.5)*np.clip(q/.02,0,1),.12,.34); boom(.12,.4)
for _ in range(26): bub(rng.uniform(.3,1.7))
for _ in range(34): bub(rng.uniform(1.7,8.6),.05)
whoosh(1.65,1.15,.42); whoosh(4.3,.95,.42); whoosh(6.55,1.05,.5)
q=tt(1.7); f=170+120*np.sin(np.pi*q/1.7)**2+7*np.sin(2*np.pi*5*q); ph=2*np.pi*np.cumsum(f)/R   # whale-like call
put(fx,(np.sin(ph)+.4*np.sin(2*ph)+.2*np.sin(3*ph))*np.sin(np.pi*q/1.7),2.7,.10,-.3)
ping(5.1,.12); boom(5.78,.75,44)
q=tt(.9); g=filt(rng.standard_normal(len(q)),[70,420],"band")*(1+.8*np.sin(2*np.pi*31*q))*np.exp(-q*3)*np.clip(q/.03,0,1); put(fx,g,5.74,.75)
boom(7.45,.55); ping(7.5,.14); whoosh(8.8,.6,.45); boom(9.17,.45,70)
for k,f in enumerate((587.3,740,880,1174.7)):
    q=tt(.8); put(fx,np.sin(2*np.pi*f*q)*np.exp(-q*5),9.17+k*.06,.10)
env=np.convolve(np.abs(vo),np.ones(7200)/7200,"same"); duck=1-.55*np.clip(env/.03,0,1)
m=(bed*.9+fx*.8)*duck[:,None]+(vo/np.abs(vo).max()*.85)[:,None]
m*=np.clip((D-T)/.12,0,1)[:,None]; m/=max(1,np.abs(m).max()/.95)
o=Path(sys.argv[1]); wavfile.write(str(o)+".raw.wav",R,(m*32767).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i",str(o)+".raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000",str(o)],check=True); Path(str(o)+".raw.wav").unlink()
