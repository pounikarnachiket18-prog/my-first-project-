"""corrected 45 s Chenab reel.  python assemble45.py OLD_FRAMES NEW_FRAMES OUT.mp4 [AUDIO.wav]      full video
                              python assemble45.py OLD_FRAMES NEW_FRAMES DIR --stills 0 3 12 ...   preview frames"""
import sys,os,json,subprocess,cv2,numpy as np; R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R); from grade import grade
from PIL import Image,ImageDraw,ImageFont; from concurrent.futures import ProcessPoolExecutor
OLD,NEW,OUT=sys.argv[1:4]; W,H,FPS=1080,1920,24; FD='/usr/share/fonts/truetype/noto/'; YL=(255,222,0); WH=(255,255,255)
fdv=lambda s:ImageFont.truetype(FD+'NotoSansDevanagari-Black.ttf',s,layout_engine=ImageFont.Layout.RAQM); fla=lambda s:ImageFont.truetype(FD+'NotoSans-Black.ttf',s)
#      shot, first frame, frames
CUT=[('S03',32,64),('S01',38,56),('S02',0,96),('S04',30,48),('C1',0,192),('S09',0,78),('A3',40,48),('S11',36,66),('L1',0,144),('W1',0,120),('S17',0,62),('S20',38,106)]
if os.path.exists(R+'/cut45.json'): CUT=[tuple(q) for q in json.load(open(R+'/cut45.json'))]
L=[]; T0={}
for k,a,n in CUT: T0[k]=len(L); L+=[(k,a+i) for i in range(n)]
N=len(L); CARD=N-24; TITLE=N-84; AN={k:json.load(open(f'{NEW}/{k}.json')) for k in('C1','L1')}
path=lambda k,f:f'{NEW if k in("C1","L1","W1") else OLD}/{k}_{f:04d}.png'
# captions: (start s, end s, words; *word* = yellow).  draft times, replaced by captions45.json once the voiceover is in
CAP=[(0,1.5,'एफ़िल टावर से भी'),(1.5,2.9,'35 मीटर ऊंचा...'),(2.9,4.9,'*359 मीटर* ऊंचा पुल!'),(5,6.4,'ये है *चिनाब ब्रिज,*'),(6.4,8.6,'दुनिया का सबसे ऊंचा रेलवे पुल।'),(8.7,9.9,'लेकिन इतनी गहरी खाई में'),(9.9,11,'पुल बनाया कैसे गया?'),(11.1,13.3,'पहले दोनों पहाड़ियों पर'),(13.3,15.4,'खड़े किए गए *127 मीटर*'),(15.4,16.3,'ऊंचे खंभे,'),(16.4,19,'और बीच में विशाल केबल क्रेन।'),(19.1,21.2,'फिर आर्च के दोनों हिस्से'),(21.2,22.8,'दोनों तरफ़ से बढ़ते गए,'),(22.8,24.5,'पहाड़ से बांधकर खींचे हुए।'),(24.6,25.8,'और आख़िरी टुकड़ा?'),(25.8,27,'सिर्फ़ *5.6 मीटर* का!'),(27.1,28.5,'आर्च का कमाल ये है,'),(28.5,30.5,'ट्रेन का सारा वज़न'),(30.5,31.6,'आर्च से होते हुए'),(31.6,33,'सीधा पहाड़ों में चला जाता है।'),(33.1,34,'ये पुल'),(34,36.1,'*266 किलोमीटर* प्रति घंटे की'),(36.1,37.9,'हवा झेलने के लिए बनाया गया है।'),(38,39.6,'जम्मू-कश्मीर में बना ये पुल'),(39.6,41.4,'कश्मीर को पूरे इंडिया से जोड़ता है।'),(41.4,42.6,'ये उस दोस्त को भेजो'),(42.6,44,'जो कश्मीर जाना चाहता है!')]
if os.path.exists(R+'/captions45.json'): CAP=json.load(open(R+'/captions45.json'))
def put(im,run,cx,cy,al=1.,stroke=9):
    """run=[(text,font,colour)] centred on (cx,cy) with outline and soft shadow"""
    d=ImageDraw.Draw(im); w=[d.textlength(t,font=f) for t,f,_ in run]; x=cx-sum(w)/2; la=Image.new('RGBA',im.size); dl=ImageDraw.Draw(la)
    for (t,f,c),q in zip(run,w): dl.text((x,cy),t,font=f,fill=(*c,255),stroke_width=stroke,stroke_fill=(14,14,14,255),anchor='ls'); x+=q
    if al<1: la.putalpha(la.getchannel('A').point(lambda v:int(v*al)))
    im.alpha_composite(la)
def label(im,t,f,xy,tip,al):
    """small dark pill with an arrow to its target"""
    if al<=0: return
    la=Image.new('RGBA',im.size); d=ImageDraw.Draw(la); LN=t.split('\n'); w=max(d.textlength(q,font=f) for q in LN); h=len(LN)*f.size*1.32; x,y=xy; bx=(x-w/2-26,y-h/2-14,x+w/2+26,y+h/2+16)
    p=np.array(tip,float); c=np.array([np.clip(p[0],bx[0]+30,bx[2]-30),bx[3] if p[1]>bx[3] else bx[1] if p[1]<bx[1] else y]); 
    if not bx[0]<=p[0]<=bx[2] and bx[1]<p[1]<bx[3]: c=np.array([bx[2] if p[0]>bx[2] else bx[0],y])
    v=p-c; n=np.linalg.norm(v)+1e-6; v/=n; s=np.array([-v[1],v[0]]); b=p-v*30
    d.line([tuple(c),tuple(b)],fill=(14,14,14,255),width=15); d.polygon([tuple(p+v*7),tuple(b+s*27-v*6),tuple(b-s*27-v*6)],fill=(14,14,14,255)); d.line([tuple(c),tuple(b)],fill=(*YL,255),width=7); d.polygon([tuple(p),tuple(b+s*19),tuple(b-s*19)],fill=(*YL,255))
    d.rounded_rectangle(bx,22,fill=(16,18,22,225),outline=(*YL,255),width=4)
    for i,q in enumerate(LN): d.text((x,bx[1]+14+(i+.5)*f.size*1.32),q,font=f,fill=WH,anchor='mm')
    if al<1: la.putalpha(la.getchannel('A').point(lambda v:int(v*al)))
    im.alpha_composite(la)
fade=lambda k,a,b,d=6:max(0.,min(1.,(k-a)/d,(b-k)/d))
def text(im,i):
    k,f=L[i]; t=i/FPS; loc=i-T0[k]; A=lambda n:(lambda q:(q[0]*W,(1-q[1])*H))(AN[k][f][n])
    if t<3.4:
        z=1 if i>0 else 1; al=min(1.,(3.4-t)*4); put(im,[('359 METRE',fla(150),YL)],W/2,370,al,13); put(im,[('UNCHA PUL!',fla(128),WH)],W/2,510,al,12)
    if k=='C1': a=fade(loc,14,150); p=A('pylonmid'); label(im,'127 metre uncha pylon —\nQutub Minar se bhi uncha!',ImageFont.truetype(FD+'NotoSans-Bold.ttf',42),(W/2-60,430),(min(p[0],W-40)-(10 if loc<50 else 0),A('pylon')[1]-14),a) if a>0 else None
    if k=='L1': F_=fdv(50); [label(im,q,F_,xy,A(n) if n!='rock' else (W*.95,1165),min(1.,max(0.,(loc-s)/7))) for q,n,xy,s in(('वज़न','train',(max(150,A('train')[0]-60),530),8),('आर्च','arch',(W*.80,560),28),('पहाड़','rock',(W*.74,1285),48))]
    for a,b,s in CAP:
        if a<=t<b and i<CARD:
            f_=fdv(78); run=[]; hi=False
            for q in s.split(' '):
                if q.startswith('*'): hi=True; q=q[1:]
                e=q.endswith('*') ; q=q.rstrip('*'); run.append((q+' ',f_,YL if hi else WH)); hi=False if e else hi
            run[-1]=(run[-1][0].rstrip(),*run[-1][1:]); w=sum(ImageDraw.Draw(im).textlength(q,font=f_) for q,_,_ in run)
            if w>W-120: g=fdv(int(78*(W-120)/w)); run=[(q,g,c) for q,_,c in run]
            put(im,run,W/2,1430,1,8)
    if i>=TITLE: q=min(1,(i-TITLE)/10); put(im,[('चिनाब ब्रिज',fdv(178),YL)],W/2,int(420-30*(1-q)**2),q,14); put(im,[('CHENAB BRIDGE',fla(66),WH)],W/2,int(530-30*(1-q)**2),q,8)
    if i>=CARD: q=min(1,(i-CARD+1)/5); c=Image.open(R+'/card45.png').convert('RGBA'); w=int(430*(1+.3*(1-q)**2)); c=c.resize((w,c.height*w//c.width),Image.LANCZOS); c.putalpha(c.getchannel('A').point(lambda v:int(v*q))); im.alpha_composite(c,(W//2-c.width//2,1420-c.height//2))
def frame(i): im=Image.fromarray(grade(cv2.imread(path(*L[i])),i)[...,::-1]).convert('RGBA'); text(im,i); return np.asarray(im.convert('RGB'))[...,::-1]
def raw(i): cv2.setNumThreads(1); return frame(i).tobytes()
if __name__=='__main__':
    if '--stills' in sys.argv:
        os.makedirs(OUT,exist_ok=True)
        for s in sys.argv[sys.argv.index('--stills')+1:]: i=min(N-1,int(round(float(s)*FPS))); print(s,L[i],flush=True); cv2.imwrite(f'{OUT}/frame_{float(s):04.1f}s.jpg',frame(i),[1,94])
        sys.exit()
    miss=[q for q in L if not os.path.exists(path(*q))]; assert not miss,(len(miss),miss[:4]); au=sys.argv[4]
    v=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',au,'-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex: [v.stdin.write(b) for b in ex.map(raw,range(N),chunksize=4)]
    v.stdin.close(); v.wait(); print('done',N/FPS)
