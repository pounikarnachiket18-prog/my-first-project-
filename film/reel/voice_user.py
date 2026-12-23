"""Place the recorded narration (audio/user_voice/narration.mp3) on the action cut: split at pauses, speed up, pin each phrase to its shot."""
import json,os,subprocess,numpy as np
from scipy.io import wavfile
R=os.path.dirname(os.path.abspath(__file__)); OUT=R+'/../remotion/public/reel/vo'; os.makedirs(OUT,exist_ok=True); TEMPO=1.1
E=json.load(open(R+'/edl.json')); T={s['id']:s['start'] for s in E['shots']}
# (name, start s, end s in the recording, earliest film frame)
P=[('01 opening',.15,5.36,3),('02 unknown objects',6.09,11.13,130),('03 radars wake',11.55,15.23,T['A4']+2),('04 really fighters?',15.63,17.73,T['B4']+4),
('05 no, decoys',18.15,27.10,T['C3']+4),('06 radars on, positions known',27.51,33.86,T['C6']+2),
('07 real aircraft',34.29,36.26,T['D4']+5),('08 IAF fighters',36.67,39.14,0),('09 Rafale and Sukhoi',39.32,41.21,T['D7']+8),('10 per government',41.58,42.91,T['E1']-6),('11 terror camps',43.10,44.89,T['E5']-4),
('12 drones and missiles',45.25,47.75,T['F1']+2),('13 S-400',48.09,49.85,T['G1']-4),('14 Akash',50.02,52.63,T['G4']-30),('15 attacks foiled',53.01,56.18,T['G5']+20),
('16 Lahore',56.58,60.88,0),('17 BrahMos',61.28,65.43,0),('18 Nur Khan',65.71,70.23,T['I1']+4),('19 last line',70.62,73.63,0)]
# last phrases are laid back from the end so the closing line lands before the fade
F=f"atempo={TEMPO},highpass=f=70,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=6,aresample=48000"
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/../audio/user_voice/narration.mp3','-af',F,'-ac','1',OUT+'/all.wav'],check=True); sr,x=wavfile.read(OUT+'/all.wav'); x=x.astype(np.float32)/32768
lines=[]; prev=0
for i,(n,a,b,at) in enumerate(P):
    y=x[max(0,int((a-.05)/TEMPO*sr)):int((b+.09)/TEMPO*sr)].copy(); y[:240]*=np.linspace(0,1,240); y[-1920:]*=np.linspace(1,0,1920); d=len(y)/sr
    f=max(at,int(np.ceil(prev*24))+3 if i else at); wavfile.write(f'{OUT}/{i+1:02d}.wav',sr,(y*32767).astype(np.int16)); lines.append({'n':i+1,'at':round(f/24,3),'dur':round(d,3)}); prev=f/24+d
    print(f"{n:32s} {f:5d} -> {prev*24:6.0f}  ",next(s['id'] for s in reversed(E['shots']) if s['start']<=f),'->',next(s['id'] for s in reversed(E['shots']) if s['start']<=prev*24),'late' if f>at+3 and at else '')
duck=[]   # music stays down across short gaps
for l in lines:
    a,b=l['at'],l['at']+l['dur']
    if duck and a-duck[-1][1]<.7: duck[-1][1]=round(b,3)
    else: duck.append([a,round(b,3)])
os.remove(OUT+'/all.wav'); json.dump({'edl':E,'lines':lines,'duck':duck},open(R+'/../remotion/src/reel.json','w')); print('end',prev,'of',E['total']/24,'duck',duck)
