"""Fit the recorded narration to the action cut: trim to whole sentences, speed up, time kinetic captions to the voiced audio."""
import json,os,subprocess,numpy as np
from scipy.io import wavfile
R=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(R+'/../audio/script.json')); OUT=R+'/../remotion/public/reel/vo'; os.makedirs(OUT,exist_ok=True)
# (line, start s, sentences kept (None = all), latest end)
PLAN=[(2,.45,None,4.15),(3,4.2,None,6.9),(4,6.95,2,10.05),(5,10.1,None,12.45),(6,14.25,None,20.),(8,20.3,None,23.6),(9,24.5,None,28.8),(10,29.75,None,33.5),(12,34.3,None,38.),(13,38.7,None,44.35),(14,44.4,None,47.4),(15,47.5,None,51.5),(11,51.55,None,55.1),(16,55.25,'नूर ख़ान एयर बेस।',57.9),(17,58.1,None,61.4)]
F="asetrate=44100*0.955,aresample=48000,atempo={},highpass=f=75,equalizer=f=130:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=3.5,acompressor=threshold=-22dB:ratio=4:attack=5:release=110:makeup=2,loudnorm=I=-13:TP=-1.5:LRA=6,aresample=48000"
def raw(n,tempo): p=f'{OUT}/{n:02d}.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i',f'{R}/../audio/narration/{n:02d}.mp3','-af',F.format(round(1.047*tempo,4)),'-ac','1',p],check=True); return wavfile.read(p)[1].astype(np.float32)/32768
def env(x): h=480; e=np.sqrt(np.convolve(x**2,np.ones(1440)/1440,'same'))[::h]; return e>.022
lines=[];caps=[]
for n,at,keep,end in PLAN:
    t=1.2; text=L[n-1][1]
    for _ in range(3):
        x=raw(n,t); v=env(x); i=np.flatnonzero(v); a,b=i[0],i[-1]
        gaps=[]; j=a
        while j<b:
            if not v[j]:
                k=j
                while not v[k]: k+=1
                gaps.append((k-j,j,k)); j=k
            j+=1
        if keep:
            s=text.split('।') if keep==2 else None; kept='।'.join(s[:2])+'।' if s else text[:text.index(keep)+len(keep)]; fr=len(kept)/len(text)
            g=max((g for g in gaps if abs((g[1]-a)/(b-a)-fr)<.16),key=lambda g:g[0]); b=g[1]
        else: kept=text
        d=(b-a)*.01+.08
        if at+d<=end+.02: break
        t*=d/(end-at)*1.01
    y=x[max(0,a*480-960):b*480+2400].copy(); y[:240]*=np.linspace(0,1,240); y[-1440:]*=np.linspace(1,0,1440); wavfile.write(f'{OUT}/{n:02d}.wav',48000,(y*32767).astype(np.int16)); d=len(y)/48000
    w=kept.replace('...','…').split(); ch=[];c=[]
    for q in w:
        c.append(q)
        if q[-1] in '।,…?' or len(c)==3 or len(' '.join(c))>=14: ch.append(' '.join(c)); c=[]
    if c: ch.append(' '.join(c))
    i=1
    while i<len(ch):  # no orphan words
        if len(ch[i].split())==1 and ch[i-1][-1] not in '।…?' and (ch[i][-1] in '।?,'): ch[i-1]+=' '+ch.pop(i)
        else: i+=1
    vv=env(y); cum=np.cumsum(vv)/vv.sum(); wt=np.cumsum([len(z.replace(' ','')) for z in ch]); wt=wt/wt[-1]; T=[0.]+[float(np.searchsorted(cum,z)*.01) for z in wt]
    for z,p,q in zip(ch,T,T[1:]): caps.append({'text':z.strip('।,… '),'from':round(at+p,3),'to':round(at+q,3)})
    lines.append({'n':n,'at':at,'dur':round(d,3)}); print(n,at,'->',round(at+d,2),'limit',end,'tempo',round(t,2),ch)
json.dump({'edl':json.load(open(R+'/edl.json')),'lines':lines,'captions':caps},open(R+'/../remotion/src/reel.json','w'),ensure_ascii=False)
