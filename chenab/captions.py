"""yellow/white word-by-word Hindi captions for the short cut.  python captions.py VOICE50.wav IN.mp4 OUT.mp4 SPEED
word times come from forced alignment (pocketsphinx, hand-written pronunciations)"""
import sys,os,subprocess,tempfile,numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import resample_poly
from pocketsphinx import Decoder,get_model_path
VO,IN,OUT,SP=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
# (from s, to s, text) ; word=caption|phones ; / starts a new caption card
T=[(0,18.5,"""ये|Y EY है|HH EH चिनाब|CH IH N AA B ब्रिज,|B R IH JH / दुनिया|D UH N IY Y AA का|K AA सबसे|S AH B S EY ऊंचा|UW N CH AA / रेलवे|R EY L W EY आर्च|AA R CH ब्रिज।|B R IH JH
/ एफ़िल|AE F IH L टावर|T AA V AH R को|K OW / इसके|IH S K EY बगल|B AH G AH L में|M EY N खड़ा|K AH R AA कर|K AH R दो,|D OW / तब|T AH B भी|B IY ये|Y EY पुल|P UH L / 35|P EY N T IY S मीटर|M IY T AH R ऊंचा|UW N CH AA रहेगा।|R AH HH EY G AA
/ लेकिन|L EY K IH N हिमालय|HH IH M AA L AH Y की|K IY / इतनी|IH T N IY गहरी|G EH HH R IY खाई|K AA IY में|M EY N / इसे|IH S EY बनाया|B AH N AA Y AA कैसे|K EH S EY गया?|G AH Y AA
/ नदी|N AH D IY के|K EY बीच|B IY CH से|S EY / सहारा|S AH HH AA R AA देना|D EY N AA / मुमकिन|M UH M K IH N नहीं|N AH HH IY था।|T AA / इसलिए|IH S L IY Y EY पहले|P EH HH L EY / दोनों|D OW N OW पहाड़ों|P AH HH AA R OW पर|P AH R / नींव|N IY V डाली|D AA L IY गई|G AH IY"""),
(18.5,21.125,"""और|AO R उनके|UH N K EY बीच|B IY CH / एक|EY K विशाल|V IH SH AA L / केबल|K EY B AH L क्रेन|K R EY N"""),
(21.125,30.458,"""दोनों|D OW N OW किनारों|K IH N AA R OW से|S EY / आधा-आधा|AA D AA AA D AA आर्च|AA R CH / आगे|AA G EY बढ़ता|B AH R T AA गया।|G AH Y AA / ये|Y EY गिरा|G IH R AA क्यों|K Y OW नहीं?|N AH HH IY / क्योंकि|K Y OW K IY मज़बूत|M AH Z B UW T केबल|K EY B AH L / इसे|IH S EY पीछे|P IY CH EY / पहाड़|P AH HH AA R की|K IY तरफ़|T AH R AH F / खींचकर|K IY N CH K AH R रखे|R AH K EY हुए|HH UW EY थे।|T EY"""),
(30.458,33.25,"""आख़िरी|AA K IH R IY टुकड़ा|T UH K R AA लगा,|L AH G AA / और|AO R दोनों|D OW N OW हिस्से|HH IH S EY / जुड़|JH UH R गए।|G AH EY"""),
(33.25,47.417,"""ट्रेन|T R EY N का|K AA वज़न|V AH Z AH N / खंभों|K AH M B OW से|S EY / आर्च|AA R CH में|M EY N जाता|JH AA T AA है,|HH EH / और|AO R आर्च|AA R CH उसे|UH S EY सीधे|S IY D EY / दोनों|D OW N OW पहाड़ों|P AH HH AA R OW में|M EY N / उतार|UH T AA R देता|D EY T AA है।|HH EH / और|AO R इसका|IH S K AA / खुला|K UH L AA ढांचा|D AA N CH AA / हवा|HH AH V AA को|K OW आर-पार|AA R P AA R / निकलने|N IH K AH L N EY देता|D EY T AA है।|HH EH / इसलिए|IH S L IY Y EY ये|Y EY / 266|D OW S AO CH IY Y AA S AH T किलोमीटर|K IH L OW M IY T AH R / प्रति|P R AH T IY घंटे|G AH N T EY की|K IY हवा|HH AH V AA / झेलने|JH EY L N EY के|K EY लिए|L IY EY / बना|B AH N AA है।|HH EH""")]
sr,x=wavfile.read(VO); x=x.astype(np.float64); x=x.mean(1) if x.ndim==2 else x; x/=np.abs(x).max(); g=gcd(sr,16000); y=resample_poly(x,16000//g,sr//g)
PH={p.split()[0] for p in open(get_model_path()+'/en-us/cmudict-en-us.dict') for p in p.split()[1:]}; C=[]
for a,b,tx in T:
    card=[[]]; k=0; i=0; q=tx.split(); W=[]
    while i<len(q):
        if q[i]=='/': card.append([]); i+=1; continue
        w,p=q[i].split('|'); ph=[p]; i+=1
        while i<len(q) and q[i] in PH and q[i]!='/': ph.append(q[i]); i+=1
        W.append((w,' '.join(ph))); card[-1].append(len(W)-1)
    d=Decoder(samprate=16000,bestpath=False,loglevel='FATAL',beam=1e-80,wbeam=1e-60,pbeam=1e-80); [d.add_word(f'w{n}x',p,n==len(W)-1) for n,(_,p) in enumerate(W)]
    d.set_align_text(' '.join(f'w{n}x' for n in range(len(W)))); pcm=(np.clip(y[int(a*16000):int(b*16000)]*.8,-1,1)*32767).astype(np.int16).tobytes(); d.start_utt(); d.process_raw(pcm,full_utt=True); d.end_utt()
    R={int(s.word.split('(')[0][1:-1]):(a+s.start_frame/100,a+(s.end_frame+1)/100) for s in d.seg() if s.word[0]=='w'}; assert len(R)==len(W),(len(R),len(W))
    for c in card: C.append([(W[n][0],*R[n]) for n in c])
ts=lambda s:(lambda s:f'{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}')(max(0,s/SP)); E=[]; YL,WH='&H00E6FF&','&HFFFFFF&'
for i,c in enumerate(C):
    end=c[-1][2]+.18; nx=C[i+1][0][1] if i+1<len(C) else 1e9; end=nx if nx-end<.35 else end; seg=max(b for a,b,_ in T if a<=c[0][1]+.02); end=min(end,seg)
    for j,w in enumerate(c):
        s,e=w[1],(c[j+1][1] if j+1<len(c) else end); s=round(s*100)/100; pop=r'\fscx86\fscy86\t(0,90,\fscx100\fscy100)' if j==0 else ''
        E.append(f'Dialogue: 0,{ts(s)},{ts(e)},C,,0,0,0,,{{\\pos(540,1330){pop}}}'+' '.join('{\\c%s}%s'%(YL if m==j else WH,v[0]) for m,v in enumerate(c)))
H='''[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Noto Sans Devanagari Black,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0,0,1,7,3,5,70,70,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
f=tempfile.mktemp('.ass'); open(f,'w').write(H+'\n'.join(E)); 
for c in C: print(' | '.join(f'{w} {s/SP:.2f}' for w,s,e in c),f'-> {c[-1][2]/SP:.2f}')
if OUT!='-': subprocess.run(['ffmpeg','-v','error','-y','-i',IN,'-vf',f'ass={f}','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',OUT],check=True)
