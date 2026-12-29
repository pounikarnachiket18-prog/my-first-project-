"""word times for the corrected reel's voiceover (forced alignment).  python align45.py VOICE.wav OUT.json"""
import sys,json,numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import resample_poly
from pocketsphinx import Decoder,get_model_path
T="""एफ़िल|AE F IH L टावर|T AA V AH R से|S EY भी|B IY / 35|P EY N T IY S मीटर|M IY T AH R ऊंचा...|UW N CH AA / *359|T IY N S AO UH N S AH T मीटर*|M IY T AH R ऊंचा|UW N CH AA पुल!|P UH L
/ ये|Y EY है|HH EH *चिनाब|CH IH N AA B ब्रिज,*|B R IH JH / दुनिया|D UH N IY Y AA का|K AA सबसे|S AH B S EY ऊंचा|UW N CH AA / रेलवे|R EY L W EY पुल।|P UH L / लेकिन|L EY K IH N इतनी|IH T N IY / गहरी|G EH HH R IY खाई|K AA IY में|M EY N / पुल|P UH L बनाया|B AH N AA Y AA कैसे|K EH S EY गया?|G AH Y AA
/ पहले|P EH HH L EY दोनों|D OW N OW / पहाड़ियों|P AH HH AA R IY Y OW पर|P AH R खड़े|K AH R EY / किए|K IY EY गए|G AH EY ऊंचे|UW N CH EY खंभे,|K AH M B EY / एक|EY K तो|T OW *127|EY K S AO S AH T AA IY S मीटर*|M IY T AH R ऊंचा!|UW N CH AA / और|AO R बीच|B IY CH में|M EY N बांधी|B AA N D IY गई|G AH IY / एक|EY K विशाल|V IH SH AA L केबल|K EY B AH L क्रेन।|K R EY N
/ फिर|F IH R आर्च|AA R CH के|K EY दोनों|D OW N OW हिस्से|HH IH S EY / दोनों|D OW N OW तरफ़|T AH R AH F से|S EY / बढ़ते|B AH R T EY गए,|G AH EY / पहाड़|P AH HH AA R से|S EY बांधकर|B AA N D K AH R / खींचे|K IY N CH EY हुए।|HH UW EY / और|AO R आख़िरी|AA K IH R IY टुकड़ा?|T UH K R AA / सिर्फ़|S IH R F *5.6|P AA N CH D AH SH AH M L AH V CH EH मीटर*|M IY T AH R का!|K AA
/ आर्च|AA R CH का|K AA कमाल|K AH M AA L ये|Y EY है,|HH EH / ट्रेन|T R EY N का|K AA सारा|S AA R AA वज़न|V AH Z AH N / आर्च|AA R CH से|S EY होते|HH OW T EY हुए|HH UW EY / सीधा|S IY D AA पहाड़ों|P AH HH AA R OW में|M EY N / चला|CH AH L AA जाता|JH AA T AA है।|HH EH
/ ये|Y EY पुल|P UH L / *266|D OW S AO CH IY Y AA S AH T किलोमीटर*|K IH L OW M IY T AH R / प्रति|P R AH T IY घंटे|G AH N T EY की|K IY हवा|HH AH V AA / झेलने|JH EY L N EY के|K EY लिए|L IY EY / बनाया|B AH N AA Y AA गया|G AH Y AA है।|HH EH
/ जम्मू-कश्मीर|JH AH M UW K AH SH M IY R में|M EY N / बना|B AH N AA ये|Y EY पुल,|P UH L / कश्मीर|K AH SH M IY R को|K OW पूरे|P UW R EY / इंडिया|IH N D IY AH से|S EY जोड़ता|JH OW R T AA है।|HH EH / ये|Y EY उस|UH S दोस्त|D OW S T को|K OW भेजो|B EY JH OW / जो|JH OW कश्मीर|K AH SH M IY R / जाना|JH AA N AA चाहता|CH AA HH T AA है!|HH EH"""
sr,x=wavfile.read(sys.argv[1]); x=x.astype(np.float64); x=x.mean(1) if x.ndim==2 else x; x/=np.abs(x).max(); g=gcd(sr,16000); y=resample_poly(x,16000//g,sr//g)
PH={p for l in open(get_model_path()+'/en-us/cmudict-en-us.dict') for p in l.split()[1:]}; card=[[]]; W=[]; q=T.split(); i=0
while i<len(q):
    if q[i]=='/': card.append([]); i+=1; continue
    w,p=q[i].split('|'); ph=[p]; i+=1
    while i<len(q) and q[i] in PH: ph.append(q[i]); i+=1
    card[-1].append(len(W)); W.append((w,' '.join(ph)))
d=Decoder(samprate=16000,bestpath=False,loglevel='FATAL',beam=1e-100,wbeam=1e-80,pbeam=1e-100); [d.add_word(f'w{n}x',p,n==len(W)-1) for n,(_,p) in enumerate(W)]; d.set_align_text(' '.join(f'w{n}x' for n in range(len(W))))
d.start_utt(); d.process_raw((np.clip(y*.9,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); d.end_utt(); R={}; 
for s in d.seg():
    if s.word[0]=='w': R[int(s.word.split('(')[0][1:-1])]=(s.start_frame/100,(s.end_frame+1)/100)
assert len(R)==len(W),(len(R),len(W)); C=[[(W[n][0],*R[n]) for n in c] for c in card]; json.dump(C,open(sys.argv[2],'w'),ensure_ascii=False)
for c in C: print(' '.join(f'{w}@{s:.2f}' for w,s,e in c),f'-> {c[-1][2]:.2f}')
h=len(x)//int(len(x)/sr/.02); L=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); m=20*np.log10(L+1e-9)<-40; s=None; o=[]
for i,v in enumerate(list(m)+[False]):
    if v and s is None: s=i
    if not v and s is not None:
        if i-s>=8: o.append((round(s*.02,2),round(i*.02,2)))
        s=None
print('pauses',o)
