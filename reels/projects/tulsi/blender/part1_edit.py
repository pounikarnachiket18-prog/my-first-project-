"""Part 1: sound mix, captions, labels, end card, join. usage: part1_edit.py FRAMES_DIR FONT OUT.mp4 [sound]"""
import sys,os,wave,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); FR,FONT,OUT=sys.argv[1:4]
N=dict(s01=92,s02=94,s03=72,s04=72,s05=148,s06=106,s07=103,s08=34,s09=62,s10=68,s11=84,s12=106,s13=62,s14=60,s15=60,s16=100,s17=112)
T={};c=0
for k,v in N.items(): T[k]=c/24; c+=v
END=c/24; BLACK=.7; CARD=2.6; DUR=END+BLACK+CARD; R=48000
# ---------- sound
n=int(R*DUR)+R; rg=np.random.default_rng(4); t=np.arange(n)/R
def band(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);return np.fft.irfft(f,len(x))
nz=rg.standard_normal; nrm=lambda x:x/np.abs(x).max()
def rd(p):
    w=wave.open(f'{D}/voice/wav/{p}.wav');return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
def env(points): return np.interp(t,[p[0] for p in points],[p[1] for p in points])
def level(shots,default):
    g=np.full(n,default)
    for s,v in shots.items(): g[int(T[s]*R):int((T[s]+N[s]/24)*R)]=v
    k=int(.05*R); return np.convolve(np.pad(g,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]
def sound():
    L=level(dict(s03=.2,s05=.16,s07=.2,s04=.55,s12=1.9,s14=1.6,s15=1.6,s17=.9),.85)
    L*=env([(0,1),(T['s14']+.2,1),(T['s14']+2.4,.12),(T['s16'],.06),(T['s17'],.1),(T['s17']+2.,.1),(T['s17']+3.5,1.3),(END,1.6),(END+.01,0),(DUR+1,0)])   # the storm falls away as she understands
    m=(nrm(band(nz(n),400,5000))*.1+nrm(band(nz(n),90,350))*.06)*L
    dr=(np.sin(2*np.pi*49*t)+.6*np.sin(2*np.pi*51.9*t)+.35*np.sin(2*np.pi*98.6*t))*.05
    m+=dr*env([(0,.5),(T['s05'],.7),(T['s08'],1.1),(T['s12'],.7),(T['s13']+.5,.15),(T['s14'],.3),(T['s16'],1.1),(END-.02,1.7),(END,0),(DUR+1,0)])
    hi=(np.sin(2*np.pi*(587+1.5*np.sin(t*5))*t)+.7*np.sin(2*np.pi*622*t))*.012; m+=hi*env([(0,0),(T['s14']+.3,0),(T['s16'],.9),(T['s17']+3,1.3),(END,1.6),(END+.01,0),(DUR+1,0)])
    pad=sum(np.sin(2*np.pi*f*t+i) for i,f in enumerate((146.8,185,220,293.7)))*.014; m+=pad*env([(0,0),(T['s12']+2,0),(T['s13'],1),(T['s13']+2,1),(T['s14']+.8,0),(DUR+1,0)])
    def add(x,at,v=1):
        i=int(at*R);k=min(len(x),n-i);m[i:i+k]+=x[:k]*v
    def thunder(d): k=int(d*R);q=np.arange(k)/R;return nrm(band(nz(k),25,160)*np.exp(-q*1.5)*np.minimum(1,q/.05)*(1+.6*np.sin(q*9)))
    def thump(f=46,d=3.2,l=1.2): q=np.arange(int(l*R))/R;return np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*9))))*np.exp(-q*d)
    def clang(fs,d,l=.9): q=np.arange(int(l*R))/R;return nrm(sum(np.sin(2*np.pi*f*q+i)*np.exp(-q*d*(1+i*.35)) for i,f in enumerate(fs))+.8*band(nz(len(q)),800,6000)*np.exp(-q*45)/2)
    def scrape(l,rate=13): k=int(l*R);q=np.arange(k)/R;return nrm(band(nz(k),900,3800)*(.5+.5*np.abs(np.sin(2*np.pi*rate*q+3*np.sin(q*5))))*np.sin(np.pi*q/l)**.8)
    def knock(): q=np.arange(int(.5*R))/R;return nrm(band(nz(len(q)),60,420)*np.exp(-q*16)+.9*np.sin(2*np.pi*72*q)*np.exp(-q*11))
    def step(): q=np.arange(int(.3*R))/R;return nrm(band(nz(len(q)),80,600)*np.exp(-q*30)+.5*np.sin(2*np.pi*95*q)*np.exp(-q*24))
    def payal(): q=np.arange(int(.4*R))/R;return nrm(sum(np.sin(2*np.pi*f*q)*np.exp(-q*(18+j*4))*(q>j*.018) for j,f in enumerate((4200,5100,6350,4700))))
    def creak(l=.5): q=np.arange(int(l*R))/R;f=240+90*q/l+14*np.sin(q*37);return nrm(np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*.3+band(nz(len(q)),300,1500)*.5)*np.sin(np.pi*q/l)
    for s,o,d,v in (('s01',.05,3,.3),('s05',4.9,3,.12),('s09',2.2,2,.2),('s12',.2,4,.62),('s12',3.85,3,.5),('s13',1.95,2.6,.28),('s14',.45,2.5,.35),('s16',3.9,2.4,.25),('s17',4.1,.56,.7)): add(thunder(d),T[s]+o,v)
    add(scrape(1.9),T['s01']+.65,.2); add(thump(),T['s01']+2.75,.5)
    for i in range(4): add(scrape(.28,31)*.5,T['s04']+.6+i*.5,.13)
    q=np.arange(int(.35*R))/R; add(np.sin(2*np.pi*(900+700*np.exp(-q*40))*q)*np.exp(-q*16),T['s04']+.25,.16)   # one drip
    add(scrape(.35,40),T['s08']+.35,.3); add(clang((410,985,1630,2710),9),T['s08']+.72,.6); add(thump(60,7,.6),T['s08']+.72,.4)
    for h in (1.15,1.77): add(knock(),T['s09']+h,.95); add(clang((230,610,1290),14,.5),T['s09']+h+.02,.22)
    add(thump(40,2.4,1.5),T['s09']+1.15,.55)
    for k in range(3): add(step(),T['s10']+k*.92+.69,.32); add(creak(.35),T['s10']+k*.92+.7,.05); add(payal(),T['s10']+k*.92+.68,.07)
    for a in (.53,2.25,3.46): add(step(),T['s11']+a,.4); add(payal(),T['s11']+a,.11); add(creak(),T['s11']+a+.03,.07)
    for j in range(9): add(payal(),T['s12']+.5+j*.13*(1+j*.12),.03*(1-j*.09))   # keys
    def beat(a,b,r,v):
        x=a
        while x<b: add(thump(48,9,.5),x,v); add(thump(44,10,.5),x+.17,v*.7); x+=r
    beat(T['s06']+.1,T['s07'],.82,.3); beat(T['s09'],T['s09']+1.1,.6,.35); beat(T['s14']+1.5,T['s16']+.3,.95,.28); beat(T['s16']+.3,END-.3,.8,.38)
    add(nrm(nz(int(2.0*R))*np.linspace(0,1,int(2.0*R))**3)*.0+band(nz(int(2.*R)),300,4000)*np.linspace(0,1,int(2.*R))**3*.35,END-2.0,.5)   # riser into the cut
    add(thump(36,1.7,2.4),END+BLACK,.7)
    V={'v01':('s01',.95),'v02':('s02',.35),'v03':('s03',.45),'v05':('s05',.5),'v06':('s06',.6),'v07':('s07',.35),'v08':('s10',.15),'v10':('s12',1.35),'v12':('s14',.3),'v13':('s16',.55),'v14':('s17',.55)}
    for v,(s,o) in V.items():
        x=rd(v); w=int((T[s]+o)*R); 
        if v in('v08',): e=np.zeros(len(x)+R//2); [e.__iadd__(np.pad(x*g,(d,len(e)-len(x)-d))) for d,g in ((0,1),(5200,.3),(10900,.16))]; x=e   # a thought: small echo
        duck=np.ones(n); duck[max(0,w-4800):w+len(x)+4800]=.55; k=4800; duck=np.convolve(np.pad(duck,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]; m*=duck; add(nrm(x),T[s]+o,.66 if v!='v02' else .6)
    mm=m[:int(DUR*R)]; mm*=np.minimum(1,t[:len(mm)]/.15)*np.minimum(1,(DUR-t[:len(mm)])/.5); mm=np.tanh(mm*1.2); w=wave.open('p1mix.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((mm*.9*32767).astype('<i2').tobytes());w.close()
sound()
if len(sys.argv)>4: sys.exit()
# ---------- picture
Y=(255,214,40);W=(255,255,255);F=lambda s:ImageFont.truetype(FONT,s)
C=[('s01',.95,2.2,[('Ek second',W),('Aaji…',Y)]),('s01',2.5,3.75,[('torch',Y),('gir gayi.',W)]),('s02',.3,1.6,[('Andar',Y),('gayi thi…',W)]),('s02',1.85,3.5,[('bahar',Y),('kaise aayi?',W)]),('s03',.4,1.1,[('Anu?',Y)]),('s03',1.2,2.8,[('Chup',Y),('kyun ho gayi?',W)]),
('s05',.5,1.5,[('Koi hai,',Y)]),('s05',1.7,3.3,[('toh bas itna bol…',W)]),('s05',3.5,5.9,[('tulsi',Y),('ko paani de diya.',W)]),('s06',.6,1.6,[('Haan Aaji…',W)]),('s06',1.95,3.9,[('tulsi',Y),('ko paani de diya.',W)]),
('s07',.35,2.05,[('Police',Y),('ko bula rahi hoon.',W)]),('s07',2.3,4.1,[('Vinayak kaka',Y),('ko bhi.',W)]),('s10',.15,.95,[('Paanch…',W)]),('s10',1.5,2.15,[('chhe…',W)]),('s10',2.8,2.83,[('saat…',Y)]),('s11',0,.95,[('saat…',Y)]),
('s12',1.35,2.6,[('Darr mat',Y),('beti.',W)]),('s12',3.0,4.3,[('Main',W),('aa gaya.',Y)]),('s14',.3,2.0,[('Bahar',W),('toofan',Y),('tha.',W)]),('s14',2.3,2.5,[('Kaka…',W)]),('s15',0,.7,[('Kaka…',W)]),('s15',.88,2.45,[('bilkul',W),('sookhe',Y),('the.',W)]),
('s16',.55,1.5,[('Aaji…',W)]),('s16',1.8,3.9,[('tulsi',Y),('ko paani de diya.',W)]),('s17',.55,2.1,[('Itni',W),('baarish',Y),('mein…',W)]),('s17',2.4,4.2,[('tulsi',Y),('ko paani?',W)])]
def line(d,parts,y,s,cx=540):
    f=F(s);sp=d.textlength(' ',f);w=sum(d.textlength(p,f) for p,_ in parts)+sp*(len(parts)-1);x=cx-w/2
    for p,c in parts: d.text((x,y),p,font=f,fill=c,stroke_width=max(2,s//11),stroke_fill=(0,0,0),anchor='lm');x+=d.textlength(p,f)+sp
yy,xx=np.mgrid[0:1920:4,0:1080:4]; vg=np.clip(1-.42*(((xx-540)/820)**2+((yy-900)/1350)**2),0,1); VG=Image.fromarray((vg*255).astype('uint8')).resize((1080,1920)); BK=Image.new('RGB',(1080,1920))
def frame(a):
    i,s,k=a; t=k/24; im=Image.composite(Image.open(f'{FR}/{s}_{k:04d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS),BK,VG); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); d.text((540,96),'JUST KNOW IT',font=F(26),fill=(255,255,255,150),anchor='mm')
    if s=='s01':
        d.text((540,1740),'Dramatised story',font=F(28),fill=(255,255,255,170),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,140))
        if t>.35: q=int(255*min(1,(t-.35)*4)); d.text((540,230),'Pune, 2:47 AM'[:int((t-.35)*20)],font=F(60),fill=(255,255,255,q),stroke_width=5,stroke_fill=(0,0,0,q),anchor='mm')
    for c,a0,b0,p in C:
        if c==s and a0<=t<b0: line(d,p,1400,int(66*(.86+.14*min(1,(t-a0)*9))))
    im.paste(ov,(0,0),ov); im.save(f'p1out/{i:04d}.jpg',quality=94)
def card(i,t):
    im=Image.new('RGB',(1080,1920))
    if t>=0:
        g=np.clip(1-(((xx-540)/900)**2+((yy-960)/1300)**2)*.75,.12,1)[...,None]*np.array([150,8,14]); im=Image.fromarray(g.astype('uint8')).resize((1080,1920),Image.BICUBIC); d=ImageDraw.Draw(im); e=min(1,t*6)
        if t>.05: d.text((540,800),'PART 2',font=F(int(150*(.9+.1*e))),fill=W,anchor='mm')
        if t>.3: d.text((540,930),'Aathvi Seedhi',font=F(70),fill=Y,anchor='mm')
        if t>.8: d.text((540,1180),'Follow Just Know It',font=F(58),fill=W,anchor='mm')
    im.save(f'p1out/{i:04d}.jpg',quality=94)
os.makedirs('p1out',exist_ok=True); J=[];i=0
for s,k in N.items():
    for f in range(k): J.append((i,s,f)); i+=1
with ThreadPoolExecutor(3) as ex: list(ex.map(frame,J))
for k in range(int((BLACK+CARD)*24)): card(i,k/24-BLACK); i+=1
subprocess.run(f'ffmpeg -v error -y -framerate 24 -i p1out/%04d.jpg -i p1mix.wav -frames:v {i} -vf "eq=contrast=1.04:saturation=1.05,noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -crf 19 -preset medium -threads 3 -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart {OUT}',shell=True,check=True); print(i,round(i/24,1),'s')
