"""50 s cut of the finished film at natural speed: whole lines and their shots removed, nothing sped up. python cut50.py OUT TMPDIR [full]
full = only the last part (inauguration onwards) removed, about 71 s"""
import sys,os,subprocess,numpy as np
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); OUT,TMP=sys.argv[1:3]
# video frame in, frames, voice in (s)      kept lines
SEG=[(156,444,5.95),   # ये है चिनाब ब्रिज ... नींव डाली गई
     (763,63,31.53),   # और उनके बीच एक विशाल केबल क्रेन
     (938,224,39.16),  # दोनों किनारों से ... खींचकर रखे हुए थे
     (1206,67,50.23),  # आख़िरी टुकड़ा लगा, और दोनों हिस्से जुड़ गए
     (1451,340,60.45)] # ट्रेन का वज़न ... हवा झेलने के लिए बना है
FULL='full' in sys.argv; TOT=1200
if FULL: SEG=[(156,214,5.95),(370,91,15.07),(461,1329,19.208)]; TOT=1634+64   # two pauses tightened so voice and picture line up again
used=sum(s[1] for s in SEG); SEG.append((2538-(TOT-used),TOT-used,101.03)); Z=len(SEG)-1; STOP={Z:102.1}; DUR=TOT/24
rd=lambda n:(lambda r,x:(r,x.astype(np.float64)/32768 if x.dtype==np.int16 else x.astype(np.float64)))(*wavfile.read(f'out/{n}.wav')); st=lambda x:x if x.ndim==2 else np.stack([x,x],1)
r,V=rd('st_voice'); r2,FX=rd('sfx'); r3,M=rd('music'); assert r==r2==r3==48000,(r,r2,r3); V,FX,M=map(st,(V,FX,M)); N=int(DUR*r); v=np.zeros((N,2)); fx=v.copy(); mu=v.copy()
def put(D,X,t0,t,d,fi,fo):
    a=int(t0*r); n=min(int(d*r),len(X)-a,N-int(t*r)); y=X[a:a+n].copy(); i,o=int(fi*r),int(fo*r); y[:i]*=np.linspace(0,1,i)[:,None]; y[n-o:]*=np.linspace(1,0,o)[:,None]; D[int(t*r):int(t*r)+n]+=y
t=0; F=[]
for k,(f,n,a) in enumerate(SEG):
    d=n/24; put(v,V,a,t,min(d,STOP.get(k,1e9)-a),.012,.03); put(fx,FX,f/24,t,d+(.12 if k<Z else 0),.04,.12); F.append((t,f,n)); print(f'{t:6.2f}s  film {f/24:.2f}-{(f+n)/24:.2f}'); t+=d
e=F[Z][0]; j=e if FULL else F[3][0]; put(mu,M,6.5,0,j+.08,.05,.08); put(mu,M,SEG[Z][0]/24,e,DUR-e,.01,.05)
if not FULL: put(mu,M,53.25,j,e-j+.1,.01,.1)
for n,x in(('v',v),('s',fx),('m',mu)): wavfile.write(f'{TMP}/{n}50.wav',r,np.clip(x,-1,1).astype(np.float32))
g="[0]asplit=3[v][k1][k2];[1]volume=.85,equalizer=f=2500:t=q:w=1:g=-3[m];[2]volume=.68[s];[m][k1]sidechaincompress=threshold=.03:ratio=7:attack=25:release=420[md];[s][k2]sidechaincompress=threshold=.03:ratio=4:attack=10:release=260[sd];[v][md][sd]amix=3:normalize=0"
I=['ffmpeg','-hide_banner','-y']+sum((['-i',f'{TMP}/{n}50.wav'] for n in 'vms'),[])
L=subprocess.run(I+['-filter_complex',g+',ebur128[o]','-map','[o]','-f','null','-'],capture_output=True,text=True).stderr; lu=float([l for l in L.splitlines() if ' I: ' in l][-1].split()[1]); print('mix',lu)
subprocess.run(I+['-v','error','-filter_complex',g+f',volume={-14-lu}dB,alimiter=limit=0.8:level=0:attack=2:release=60[o]','-map','[o]','-ar','48000',f'{TMP}/mix50.wav'],check=True)
sel='+'.join(f'between(n,{f},{f+n-1})' for _,f,n in F)
subprocess.run(['ffmpeg','-v','error','-y','-i','out/chenab-bridge-final.mp4','-i',f'{TMP}/mix50.wav','-filter_complex',f"[0:v]select='{sel}',setpts=N/24/TB[v]",'-map','[v]','-map','1:a','-r','24','-t',str(DUR),'-c:v','libx264','-preset','fast','-b:v','14M','-maxrate','20M','-bufsize','28M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT],check=True)
