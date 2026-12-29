"""tighten long pauses, time the shots and captions to the voice, mix.  python edit45.py VOICE.wav ALIGN.json OUT_AUDIO.wav"""
import sys,os,json,subprocess,numpy as np
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); VO,AL,OUT=sys.argv[1:4]; sr,v=wavfile.read(VO); v=v.astype(np.float64)/32768; C=json.load(open(AL)); r=48000; assert sr==r
CUTS=[(2.36,2.84,.30),(4.76,5.16,.26),(8.66,9.26,.32),(11.92,12.42,.32),(17.44,17.8,.28),(20.3,20.74,.30),(25.22,25.62,.30),(28.52,28.88,.28),(34.34,34.78,.30),(38.82,39.28,.30),(42.86,43.26,.28)]   # pause, length kept
rm=[((a+b)/2-(b-a-k)/2,(a+b)/2+(b-a-k)/2) for a,b,k in CUTS]
def T(t): return t-sum(min(max(t-a,0),b-a) for a,b in rm)
P=[];p=0
for a,b in rm+[(45.76,None)]:
    y=v[int(p*r):int(a*r)].copy(); n=int(.008*r); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); P.append(y); p=b
v=np.concatenate(P); st=lambda w:next(T(q[1]) for c in C for q in c if q[0].strip('*')==w)
s=[T(c[0][1]) for c in C]; e=[T(c[-1][2]) for c in C]; first=lambda i:C[i][0][0]
CAP=[[max(0,s[i]-.04),(s[i+1]-.04 if i+1<len(C) and s[i+1]-e[i]<.45 else e[i]+.25),' '.join(q[0] for q in c)] for i,c in enumerate(C)]
N=int(round((e[-1]+1.05)*24)); F=lambda t:int(round(t*24)); ix=lambda w,k=0:[i for i,c in enumerate(C) if c[0][0].strip('*').rstrip(',')==w][k]
hook=ix('359'); b=[0,F(s[hook])-2,F(s[ix('ये')])-3,F(s[ix('लेकिन')])-3,F(s[ix('पहले')])-4,F(s[ix('फिर')])-3,F(s[ix('पहाड़')])-2,F(s[ix('और',1)])-3,F(s[ix('आर्च')])-4,F(s[ix('ये',1)])-3,F(s[ix('जम्मू-कश्मीर')])-3]; b.append(b[-1]+62); b.append(N); b[4]=max(b[4],b[5]-190); n=np.diff(b).tolist()
SH=[('S03',96),('S01',96),('S02',96),('S04',108),('C1',192),('S09',78),('A3',124),('S11',108),('L1',148),('W1',120),('S17',62),('S20',144)]; ST=dict(S03=32,S01=30,S02=0,S04=24,C1=0,S09=0,A3=40,S11=107-n[7],L1=0,W1=0,S17=0,S20=143-n[11]); CUT=[]
for (k,m),q in zip(SH,n): a=min(max(0,ST[k]),m-q-(k=='S11' or k=='S20')); print(k,a,q,'of',m); assert a>=0,(k,q,m); CUT.append((k,a,q))
json.dump(CUT,open('cut45.json','w')); json.dump(CAP,open('captions45.json','w'),ensure_ascii=False); print('frames',N,N/24,[round(q/24,2) for q in b])
# ---- sound: effects follow their shots from the first film; new shots borrow crane / load / storm effects
fl=lambda x:x if x.ndim==2 else np.stack([x,x],1)
def rd(f): q,x=wavfile.read(f); assert q==r; return fl(x.astype(np.float64)/(32768 if x.dtype==np.int16 else 1))
FX,M=rd('out/sfx.wav'),rd('out/music.wav'); film={};t=0
for k,m,o in json.load(open('timing.json')): film[k]=(t-o,m); t+=m
Z=int(N/24*r); fx=np.zeros((Z,2)); mu=fx.copy(); vo=fx.copy(); vo[:len(v)]+=fl(v)
def put(D,X,t0,t,d,fi,fo): a=int(t0*r); m=min(int(d*r),len(X)-a,Z-int(t*r)); y=X[a:a+m].copy(); i,o=int(fi*r),int(fo*r); y[:i]*=np.linspace(0,1,i)[:,None]; y[m-o:]*=np.linspace(1,0,o)[:,None]; D[int(t*r):int(t*r)+m]+=y
ALT=dict(C1=('S07',124),L1=('A4',168),W1=('S15',112),S20=('T1',204))
for k,a,q in CUT:
    kk,m=ALT.get(k,(k,999)); t0=b[[c[0] for c in CUT].index(k)]/24; a=a if k!='S20' else max(0,204-q); left=q; at=0
    while left>0: use=min(left,m-(a if at==0 else 0)); put(fx,FX,(film[kk][0]+(a if at==0 else 0))/24,t0+at/24,use/24+.1,.05,.1); at+=use; left-=use
z=b[10]/24; put(mu,M,6.5,0,z+.1,.04,.15); rest=N/24-z; put(mu,M,len(M)/r-rest-.02,z,rest,.05,.12)
D=os.path.dirname(OUT); [wavfile.write(f'{D}/{q}45.wav',r,np.clip(x,-1,1).astype(np.float32)) for q,x in(('v',vo),('s',fx),('m',mu))]
g="[0]volume=7dB,acompressor=threshold=.18:ratio=2.5:attack=8:release=120,asplit=3[v][k1][k2];[1]volume=.85,equalizer=f=2500:t=q:w=1:g=-3[m];[2]volume=.68[s];[m][k1]sidechaincompress=threshold=.03:ratio=7:attack=25:release=420[md];[s][k2]sidechaincompress=threshold=.03:ratio=4:attack=10:release=260[sd];[v][md][sd]amix=3:normalize=0"
I=['ffmpeg','-hide_banner','-y']+sum((['-i',f'{D}/{q}45.wav'] for q in 'vms'),[]); lg=subprocess.run(I+['-filter_complex',g+',ebur128[o]','-map','[o]','-f','null','-'],capture_output=True,text=True).stderr; lu=float([l for l in lg.splitlines() if ' I: ' in l][-1].split()[1])
subprocess.run(I+['-v','error','-filter_complex',g+f',volume={-13.7-lu}dB,aresample=192000,alimiter=limit=0.8:level=0:attack=2:release=60,aresample=48000[o]','-map','[o]',OUT],check=True); print('mix',lu)
