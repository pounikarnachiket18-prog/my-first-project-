"""Cut the film: film_edit.py FRAMES RENDER_FPS VOICE_DIR OUT.mp4 [HEIGHT]. Output is 24 fps; missing frames hold the previous one."""
import sys,os,json,math,subprocess,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont
F,RF,VO,OUT=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]; H=int(sys.argv[5]) if len(sys.argv)>5 else 1280; W=H*9//16//2*2; R=os.path.dirname(os.path.abspath(__file__)); SR=48000
SH=json.load(open(R+'/shots.json')); S={}; t=0; cuts=[]
for s,d in SH: n=round((t+d)*24)-round(t*24); S[s]=t; cuts.append((s,round(t*24),n)); t+=d
TAIL=.5; T=t+TAIL; fi=lambda s,k:f'{F}/{s}_{k:04d}.png'
L=[('A1',.05,'Ye aadmi supermarket ke|fridge ke peeche gira...'),(None,2.90,'aur 10 saal tak|wahin daba raha'),('A3',.04,'Kisi ne use|dekha tak nahi'),('B1',.12,'Sachchi kahani hai|America ke Iowa ki'),(None,S['B1']+3.28,'28 November 2009|Bahar barfeela toofan tha'),('C1',.06,'25 saal ka Larry|theek nahi tha|Maa boli, use aawazein|sunai de rahi thi'),('D1',.06,'Us shaam wo ghabrakar|ghar se bhaga|Bina jooton ke|nange paon, barf mein'),('E1',.04,'Police ke mutabik|wo usi supermarket|pahuncha|jahan kaam karta tha|Us din uski shift|bhi nahi thi'),('F1',.06,'Peeche 12 foot|oonche cooler the|Workers un par|saamaan rakhte|wahin break lete'),('G1',.06,'Larry upar chadha|aur peeche ki daraar|mein ja gira|Sirf 18 inch chaudi'),('H1',.06,'Shor itna tha|ki cheekha bhi hoga|to kisi ne nahi suna'),('I1',.10,'Subah maa-baap aur dost|dhoondhne nikle|Kuch nahi mila'),('J1',.06,'Larry wahin tha|Bas ek deewar ke peeche'),('K1',.10,'Din, mahine,|saal beet gaye|Workers wahin|kaam karte rahe'),('M1',.10,'Par maa ko hamesha|shak tha, beta us dukaan|se nikla hi nahi'),('N1',.10,'2016 mein dukaan|band ho gayi'),('O1',.06,'24 January 2019|Mazdoor cooler|hataane aaye|Jaise hi cooler khiska...'),('P1',.06,'Kapde wahi the|DNA ne pakka kiya|wo Larry tha'),('Q1',.06,'Maa sahi thi|10 saal tak wo bas|ek deewar door tha'),('Z1',.50,'Aakhir mein sirf|uska kankaal|bacha tha')]
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
V=[]; CAP=[]
for i,(s,o,c) in enumerate(L):
    x=rd(f'{VO}/L{i}.wav'); at=(S[s] if s else 0)+o; d=len(x)/SR; nx=(S[L[i+1][0]] if i+1<len(L) and L[i+1][0] else None) if i+1<len(L) else T
    if V and at<V[-1][0]+len(V[-1][1])/SR-.02: print('OVERLAP line',i)
    V.append((at,x)); P=c.split('|'); w=[len(p)+3 for p in P]; z=at
    e=np.array([np.abs(x[k:k+960]).mean() for k in range(0,len(x),960)]); q=e<.12*np.percentile(e,90)
    b=[0]
    for a in np.cumsum(w)[:-1]/sum(w):
        k0=a*len(e); near=[k for k in range(len(e)) if q[k] and abs(k-k0)<24 and k>b[-1]+12]; b.append(min(near,key=lambda k:abs(k-k0)) if near else int(k0))
    b.append(len(e))
    for p,u,v in zip(P,b,b[1:]): CAP.append([at+u*.02,at+v*.02,p])
    CAP[-1][1]+=.12
n=int(T*SR); m=np.zeros(n); tt=np.arange(n)/SR; r=np.random.default_rng(1)
def put(x,at,g=1.): i=int(max(0,at)*SR); x=x[:max(0,n-i)]; m[i:i+len(x)]+=x*g
def noise(d,lo,hi): N=int(d*SR); f=np.fft.rfft(r.normal(size=N)); q=np.fft.rfftfreq(N,1/SR); f*=np.exp(-(q/hi)**2)*(1-np.exp(-(q/max(lo,1))**2)); y=np.fft.irfft(f,N); return y/np.abs(y).max()
def env(y,a,b): k=np.ones(len(y)); A,B=int(a*SR),int(b*SR); k[:A]=np.linspace(0,1,A); k[-B:]*=np.linspace(1,0,B); return y*k
def span(a,b=None): b=b or a; e=dict(SH); return S[a],S[b]+e[b]-S[a]
for a,b,g in(('B1',None,.16),('D1','E2',.18),('I1',None,.11),('N1',None,.13),('P1',None,.16)): s,d=span(a,b); w=noise(d+.4,120,700)*(1+.5*np.sin(np.arange(int((d+.4)*SR))/SR*1.9)); put(env(w,.25,.35),s-.1,g)
s,d=span('C1','C2'); put(env(noise(d,80,350),.2,.3),s,.07)
hum=lambda d:(lambda q:np.sin(2*np.pi*59.5*q)+.6*np.sin(2*np.pi*119*q+np.sin(q*3))+.35*np.sin(2*np.pi*238*q)+.25*noise(d,60,420)[:len(q)])(np.arange(int(d*SR))/SR)
for a,b,g in(('A1','A3',.035),('F1','G2',.022),('H1',None,.085),('H2',None,.05),('J1','K1',.04),('Q2','Z1',.025)): s,d=span(a,b); put(env(hum(d),.15,.25),s,g)
q=np.arange(int(1.4*SR))/SR; boom=np.sin(2*np.pi*(36*q+3.6*(1-np.exp(-q*9))))*np.exp(-q*4.2); thud=noise(.35,40,500)*np.exp(-np.arange(int(.35*SR))/SR*16)
def whoosh(d): y=noise(d,250,1500); return y*np.sin(np.pi*np.linspace(0,1,len(y)))**2.5
put(whoosh(1.5),.0,.45); put(boom,S['A2']+.55,.7); put(thud,S['A2']+.55,.5); put(whoosh(1.2),S['G1']+1.4,.45); put(boom,S['G1']+2.45,.75); put(thud,S['G1']+2.45,.5)
def steps(a,rate,g,kind,st=0):
    s,d=span(a); k=s+st
    while k<s+d-.1: N=int(.13*SR); y=noise(.13,*kind)*np.exp(-np.arange(N)/SR*30); put(y*(1-np.exp(-np.arange(N)/SR*400)),k,g*r.uniform(.7,1)); k+=math.pi/rate
SN=(500,4200); FL=(90,900)
for a,w,g in(('D1',10.5,.16),('D2',10.5,.24),('E1',9.5,.15),('I1',5.6,.11),('P1',10.5,.15)): steps(a,w,g,SN)
for a,w,g in(('F1',6.2,.2),('H2',6,.16),('O1',5.8,.24)): steps(a,w,g,FL)
steps('G1',6,.2,FL); y=noise(1.5,150,1100)*(1+.7*np.sign(np.sin(np.cumsum(r.normal(55,25,int(1.5*SR)))/SR*6))); put(env(y,.15,.3),S['O2']+.1,.16); put(boom,S['O2']+1.5,.55)
for a in('O3','J1','Q2'): put(boom,S[a],.35)
bell=lambda f,d=3.2:(lambda q:sum(a*np.sin(2*np.pi*f*k*q)*np.exp(-q*(1.1+.9*k)) for k,a in((1,1),(2,.35),(3.01,.14)))*np.minimum(q*120,1))(np.arange(int(d*SR))/SR)
for i in range(4): put(thud,S['K1']+1.2*i,.18); put(bell(880,.5),S['K1']+1.2*i,.035)
ch=[(110,130.8,164.8),(87.3,110,130.8),(98,116.5,146.8),(82.4,103.8,123.5)]; b=4.; k=0
while k*b<T:
    c=ch[k%4]; q=np.arange(int((b+1.2)*SR))/SR; put(env(sum(np.sin(2*np.pi*f*q+.6*np.sin(2*np.pi*.2*q+j))+.4*np.sin(2*np.pi*f*1.003*q) for j,f in enumerate(c)),1.1,1.2),k*b-.3,.017)
    for j,o in enumerate((0,1.,2.,3.)): put(bell(c[(j*2+k)%3]*(4 if j%2 else 2)),k*b+o,.030)
    k+=1
put((np.sin(2*np.pi*98*q)+.7*np.sin(2*np.pi*103.8*q)+.4*np.sin(2*np.pi*196*q))*np.exp(-q*.9)*np.minimum(q*20,1),S['Z1']+.05,.10); put(boom,S['Z1'],.8)
v=np.zeros(n)
for at,x in V: k=int(at*SR); x=x[:n-k]; v[k:k+len(x)]+=x
g=np.convolve(np.abs(v)>.01,np.ones(9600)/9600,'same'); mix=m*(1-.5*np.clip(g*1.6,0,1))+v*1.15; z=int(.45*SR); mix[-z:]*=np.linspace(1,0,z); mix=np.tanh(mix*.95)
wv=OUT+'.wav'
with wave.open(wv,'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32000).astype('<i2').tobytes())
ft=ImageFont.truetype(R+'/../fonts/NotoSans-Bold.ttf',round(W*.066)); fy=ImageFont.truetype(R+'/../fonts/NotoSans-Bold.ttf',round(W*.135))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',wv,'-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart',OUT],stdin=subprocess.PIPE); last=None; im=None; miss=0
for s,f0,nn in cuts:
    for j in range(nn+(round(TAIL*24) if s=='Z1' else 0)):
        k=int(min(j,nn-1)/24*RF+1e-6); u=(f0+j)/24
        while k>0 and not os.path.exists(fi(s,k)): k-=1; miss+=1
        if (s,k)!=last:
            try: im=Image.open(fi(s,k)).convert('RGB').resize((W,H),Image.LANCZOS)
            except (OSError,SyntaxError): im=im or Image.new('RGB',(W,H))
            last=(s,k)
        fr=im.copy(); D=ImageDraw.Draw(fr)
        if s=='K1': D.text((W/2,H*.13),('2009','2011','2013','2016')[min(3,int(j/24/1.2))],font=fy,fill=(255,206,60),anchor='mm',stroke_width=round(W*.006),stroke_fill='black')
        c=next((c for c in CAP if c[0]<=u<c[1]),None)
        if c: D.text((W/2,H*.777),c[2],font=ft,fill='white',anchor='mm',stroke_width=round(W*.007),stroke_fill='black'); 
        p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); os.remove(wv); print(f'{T:.2f}s, held frames {miss}, widest caption {max(ft.getlength(c[2]) for c in CAP)/W:.2f}')
