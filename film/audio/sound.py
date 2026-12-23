"""Original score + sound design, fully synthesised (no samples), timed from ../edl.json. Writes music.wav and sfx.wav."""
import json,os,sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
SR=48000; H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/../edl.json')); T={s['id']:s['start']/24 for s in E['shots']}; DUR=E['total']/24; N=int(DUR*SR)+SR
rng=np.random.default_rng(5); ax=lambda d:np.arange(int(d*SR))/SR; noise=lambda d:rng.standard_normal(int(d*SR))
def filt(x,kind,f,o=2): return signal.sosfilt(signal.butter(o,f,kind,fs=SR,output='sos'),x)
def add(B,x,t,g=1.,pan=0.):
    i=int(t*SR); x=x[:max(0,N-i)]; a=(pan+1)*np.pi/4
    if i<0 or not len(x): return
    B[i:i+len(x),0]+=x*g*np.cos(a)*1.414; B[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def fade(x,a=.01,r=.05):
    n=len(x); A=min(n,max(1,int(a*SR))); R=min(n,max(1,int(r*SR))); x=x.copy(); x[:A]*=np.linspace(0,1,A)**1.5; x[-R:]*=np.linspace(1,0,R)**1.5; return x
def saw(f,d,det=(0,.12,-.1,.2),cut=600,sweep=None):
    t=ax(d); y=sum(signal.sawtooth(2*np.pi*f*2**(c/12)*t+rng.uniform(0,6)) for c in det)/len(det); return filt(y,'low',cut,3)
def boom(d=3.5,f0=95,f1=27,drive=2.):
    t=ax(d); f=f1+(f0-f1)*np.exp(-t*9); y=np.tanh(drive*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*1.5); y[:int(.02*SR)]+=filt(noise(.02),'low',2500)*.5; return fade(y,.001,.3)
def drum(f=62,d=.9,snap=.4):
    t=ax(d); y=np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.exp(-t*32)))/SR)*np.exp(-t*6.5)+snap*filt(noise(d),'band',[180,1500])*np.exp(-t*26); return fade(np.tanh(1.6*y),.001,.05)
def riser(d): t=ax(d)/d; n=noise(d); y=filt(n,'low',500)*(1-t)*.3+filt(n,'band',[700,5000])*t**2.6; return y*t**1.4+.25*np.sin(2*np.pi*np.cumsum(60+240*t**2)/SR)*t**2
def braam(f=36.7,d=3.6):
    t=ax(d); y=sum(saw(f*k,d,cut=900)/k**.6 for k in(1,2,3)); y=filt(np.tanh(2.2*y),'low',1100)*np.exp(-t*1.0); return fade(y,.03,.6)
def rev(B,d=2.8,wet=.25,seed=1):
    r=np.random.default_rng(seed); t=ax(d); ir=np.stack([filt(r.standard_normal(len(t)),'band',[120,4500])*np.exp(-t*3.0/d*1.9) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); return B+wet*np.stack([signal.fftconvolve(B[:,c],ir[:,c])[:len(B)] for c in(0,1)],1)
def env(points):
    x,y=zip(*points); return np.interp(np.arange(N)/SR,x,y)[:,None]
def music():
    M=np.zeros((N,2)); P=np.zeros((N,2)); R=T['BLACK']; V=T['C3']; D1=36.708; nt=lambda s,o=0:D1*2**((s+12*o)/12)
    # drones
    for a,b,g in((0,R,.30),(V+.2,T['D1']+1,.24),(T['D1'],T['E6']+1,.26),(T['E6'],T['I1']+1,.30),(T['I1'],DUR,.26)):
        d=b-a; t=ax(d); y=saw(nt(0,1),d,cut=170)*.9+np.sin(2*np.pi*nt(0)*t)*.7+saw(nt(7,1),d,cut=240)*.35; add(P,fade(y*(1+.18*np.sin(2*np.pi*.11*t)),2.2 if a else 1.5,.04 if b==R else 1.8),a,g)
    # chords: Dm Bb Gm A... slow strings pad
    CH=[(0,3,7),(-4,0,3),(-7,-4,0),(-5,-1,2)]
    def pads(a,b,bar,g,cut=750,o=3):
        k=0; t0=a
        while t0<b-.2:
            d=min(bar+.8,b-t0+.6)
            for j,s in enumerate(CH[k%4]): add(P,fade(saw(nt(s,o),d,cut=cut),.9,.9),t0,g,(-.5,0,.5)[j])
            t0+=bar; k+=1
    pads(T['B1'],T['C1'],6,.05); pads(T['C4'],T['D1'],5,.07,1100); pads(T['D1'],T['E5'],5,.085,1300); pads(T['F1'],T['I1'],4.5,.08,1100); pads(T['I3'],DUR,2.6,.05,800)
    # glass tone for the reveal
    for i,(s,t0) in enumerate(((0,.9),(7,2.4),(3,3.9),(2,5.6),(0,7.4),(7,9.2),(8,11.),(7,13.))):
        d=4.; t=ax(d); f=nt(s,4); add(P,fade((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.004*f*t)*np.exp(-t*2)+.15*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*4))*np.exp(-t*.9),.02,.5),V+t0,.085,(-1)**i*.35)
    # ostinato (muted low strings)
    PT=[0,0,3,0,7,0,3,2]
    def ost(a,b,bpm,g0,g1,o=2,cut=700,step=.5):
        dt=60/bpm*step; k=0; t0=a
        while t0<b:
            u=(t0-a)/(b-a); root=CH[int((t0-a)/(dt*16))%4][0] if o!=9 else 0; d=dt*.9; y=saw(nt(PT[k%8]+root,o),d+.12,det=(0,.08),cut=cut*(.7+.8*u)); y*=np.exp(-ax(d+.12)*7); add(P,fade(y,.004,.04),t0,(g0+(g1-g0)*u)*(1.25 if k%4==0 else 1),(-.3,.3)[k%2]); t0+=dt; k+=1
    ost(T['A2'],T['C2'],96,.05,.20); ost(T['D1'],T['E1'],112,.12,.34); ost(T['E1'],T['E5'],112,.30,.36); ost(T['F1'],T['H3'],120,.20,.38); ost(T['I1'],T['I2'],120,.15,.25)
    # percussion
    def perc(a,b,bpm,g0,g1,pat='x..x..x.'):
        dt=60/bpm/2; k=0; t0=a
        while t0<b:
            u=(t0-a)/(b-a); c=pat[k%len(pat)]
            if c!='.': add(M,drum(58 if c=='x' else 92,.9 if c=='x' else .45,.4),t0,(g0+(g1-g0)*u)*(1 if c=='x' else .55),(-1)**k*.18)
            t0+=dt; k+=1
    perc(T['B1'],T['C1'],96,.12,.32,'x.......x.....o.'); perc(T['C1'],T['C2']+2.,96,.35,.5,'x..x..x.'); perc(T['D4'],T['D7'],112,.25,.5,'x..x..x.'); perc(T['D7'],T['E5'],112,.5,.55,'x.oxo.xo'); perc(T['F2'],T['H3'],120,.40,.6,'x.oxo.xo'); perc(T['I1'],T['I2'],120,.3,.4,'x..x....')
    # heartbeat ticks in the control room
    for t0 in np.arange(.8,T['B1'],.625): add(M,fade(filt(noise(.03),'high',5000)*np.exp(-ax(.03)*180),.0005,.005),t0,.09,.3)
    for k,g in(('A2',.35),('B3',.55),('B7',.5),('C1',.6),('D7',.55),('E5',.6),('F1',.65),('G1',.5),('H2',.6),('I2',.7)): add(M,braam(),T[k],g)
    for k,d in(('B3',3.5),('B7',2.5),('BLACK',4.8),('D7',3.6),('E5',2.),('F1',2.),('G3',2.),('H2',2.5),('I2',3.)): add(M,riser(d),T[k]-d,.22 if k!='BLACK' else .42)
    add(M,boom(6,120,24,2.6),V,1.05); add(M,braam(27.5,6),V,.45)
    add(M,fade(boom(6,60,29),.01,1.),DUR-3.2,.55)
    M=rev(M+P,3.2,.30); g=env([(0,0),(1.2,1),(R-.012,1),(R,0),(V-.004,0),(V,1),(DUR-2.2,1),(DUR-.15,0),(DUR+1,0)]); return M*g
def expl(d=5.,big=1.):
    t=ax(d); n=noise(d); y=filt(n,'low',220,3)*3.2*np.exp(-t*1.1)+filt(n,'band',[250,2200])*1.1*np.exp(-t*3.4)+filt(n,'high',2500)*.5*np.exp(-t*16); c=filt(noise(d),'band',[400,3000])*(rng.random(len(t))<.004)*9*np.exp(-t*1.4); return fade(np.tanh(1.25*(y+c))*.8+boom(d,80,24,2)*.9*big,.002,.8)
def jet(d,cut=900,whine=0.):
    t=ax(d); n=noise(d); y=filt(n,'low',cut)*1.0+filt(n,'low',140,3)*1.7; y*=1+.16*filt(noise(d),'low',18)*6; return y+whine*sum(np.sin(2*np.pi*f*t+rng.uniform(0,6)) for f in(2950,3010,5900))*.05
def flyby(d,tp,cut=2600,g=1.,w=.38):
    t=ax(d); a=np.where(t<tp,(1/(1+((t-tp)/(w*1.3))**2)),(1/(1+((t-tp)/(w*2.6))**2))); n=noise(d); hi=filt(n,'band',[500,cut])*np.where(t<tp,1,.55); lo=filt(n,'low',230,3)*2.2*np.where(t<tp,.5,1.25); return fade((hi*a**1.1+lo*a**.8)*g,.05,.3)
def launch(d,tig=.0): t=ax(d); n=noise(d); e=np.where(t<tig,.15*np.exp(-t*2),np.exp(-(t-tig)*.75)); y=filt(n,'low',300,3)*2.4+filt(n,'band',[400,3800])*.9; return fade(np.tanh(y*1.2)*e*(1+.2*np.sign(filt(noise(d),'low',30))),.004,.4)
def beep(f,d=.09): t=ax(d); return fade(np.sin(2*np.pi*f*t)+.2*np.sin(4*np.pi*f*t),.004,.03)
def alarm(d,f1=520,f2=690,p=.62): t=ax(d); f=np.where((t%p)<p/2,f1,f2); return fade(filt(signal.square(2*np.pi*np.cumsum(f)/SR),'low',1700)*.5,.02,.05)
def hum(d): t=ax(d); return fade(sum(np.sin(2*np.pi*f*t)/k for k,f in enumerate((50,100,150,300),1))*.4+filt(noise(d),'band',[200,900])*.12,.3,.3)
def wind(d): t=ax(d); return fade(filt(noise(d),'band',[180,900])*(1+.5*np.sin(2*np.pi*.23*t+1))+filt(noise(d),'low',160)*1.0,.25,.25)
def servo(d,f=130): t=ax(d); w=np.interp(t,[0,.25,d-.3,d],[.6,1,1,.7]); return fade(filt(signal.sawtooth(2*np.pi*np.cumsum(f*w)/SR),'band',[120,1500])*.6+filt(noise(d),'band',[900,2600])*.18,.12,.2)
def clank(): t=ax(.6); return fade(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((310,18),(742,24),(1291,30),(93,9)))*.5+filt(noise(.6),'band',[600,4000])*np.exp(-t*50),.001,.1)
def ping(): t=ax(1.8); return fade(np.sin(2*np.pi*1180*t)*np.exp(-t*3.2)+.3*np.sin(2*np.pi*2362*t)*np.exp(-t*6),.003,.2)
def step(): t=ax(.14); return fade(filt(noise(.14),'band',[150,1600])*np.exp(-t*45)+.7*np.sin(2*np.pi*85*t)*np.exp(-t*40),.001,.03)
def buzz(d,f=96): t=ax(d); v=f*(1+.02*np.sin(2*np.pi*.8*t+rng.uniform(0,6))); return fade(filt(signal.sawtooth(2*np.pi*np.cumsum(v)/SR)+.6*signal.sawtooth(2*np.pi*np.cumsum(v*1.51)/SR),'band',[90,1400]),.2,.3)
def whoosh(d=.7): t=ax(d)/d; return fade(filt(noise(d),'band',[300,3200])*np.sin(np.pi*t)**2.2,.01,.05)
def sfx():
    X=np.zeros((N,2)); L={s['id']:s['frames']/24 for s in E['shots']}; f=lambda k,fr:T[k]+fr/24; A=lambda x,t,g=1.,p=0.:add(X,x,t,g,p)
    for a,b in(('A1','B1'),('B2','B3'),('B4','B5'),('C1','BLACK'),('C5','D1'),('F3','F4')): A(hum(T[b]-T[a]),T[a],.16)
    for t0,g in((.35,.55),(2.4,.45),(5.2,.25),(7.6,.35),(9.6,.3),(12.6,.22),(19.2,.4),(20.6,.4),(21.4,.35),(26.4,.25),(56.,.35),(57.4,.35)): A(ping(),t0,g,.1)
    for a,b,n in(('A3','B1',14),('B2','B3',10),('B4','B5',9),('C1','BLACK',22),('C5','D1',14),('F3','F4',14)):
        for t0 in np.sort(rng.uniform(T[a],T[b]-.15,n)): A(beep(rng.choice([1400,1760,2100,980])),t0,.07,rng.uniform(-.6,.6))
    A(alarm(T['BLACK']-T['C1']),T['C1'],.16); A(alarm(L['C6']),T['C6'],.07); A(alarm(L['B6'],430,560,.9),T['B6'],.08); A(alarm(L['F2'],470,630,.8),T['F2'],.14,-.3); A(alarm(L['F3']),T['F3'],.10)
    for k in('B1','B5','B7','C3','C4','E1'): A(wind(L[k]),T[k],.24)
    for k,g in(('B1',.18),('B3',.2),('B7',.3)): A(jet(L[k],420),T[k],g*.6)
    A(flyby(L['B5']+.6,3.6,1700),T['B5'],.7); A(jet(L['C3'],300)*np.linspace(.25,1,int(L['C3']*SR)),T['C3'],.10); A(whoosh(1.2),T['C3']+3.0,.22)
    for k,s,d in(('B6',0,L['B6']),('G1',0,3.2),('G2',0,L['G2']),('G4',.1,2.4),('H1',0,L['H1'])): A(fade(servo(d,{'G4':165,'G2':95,'H1':90}.get(k,125)),.1,.2),T[k]+s,.26 if k!='H1' else .12)
    A(clank(),T['G1']+3.15,.55); A(clank(),T['G4']+2.45,.45); A(clank(),T['B6']+2.8,.35)
    for k in('D1','D2','D3','D3b'): A(wind(L[k]),T[k],.16); A(jet(L[k],500,.5),T[k],.09)
    for i in range(8): A(step(),T['D3']+.15+i*.31,.35,(-.3,.3)[i%2])
    A(fade(servo(1.35,150),.1,.15),T['D3b']+.15,.30); A(clank(),T['D3b']+1.52,.6)   # canopy down, latch
    A(fade(jet(L['D5b'],1000,1.),.06,.08),T['D5b'],.34)
    u=np.linspace(0,1,int(L['D4']*SR))**1.6; tt=ax(L['D4']); A(fade((jet(L['D4'],1200)*u+.16*np.sin(2*np.pi*np.cumsum(500+2300*u)/SR)*(.2+u))[:len(tt)],.05,.12),T['D4'],.5)
    A(fade(jet(L['D5'],900,1.2),.1,.1),T['D5'],.26); A(fade(jet(L['D6'],1500,.6)+filt(noise(L['D6']),'band',[60,300])*1.5,.02,.05),T['D6'],.45)
    d=L['D7']; e=np.interp(ax(d),[0,1.10,d],[.65,1,.8]); A(fade(np.tanh(jet(d,2400)*1.3)*e,.02,.15),T['D7'],.62); A(boom(3,70,28),T['D7']+1.10,.4)
    A(flyby(L['D8']+1.,1.10,3600,1.25,.42),T['D8'],1.05); A(boom(3,75,26),T['D8']+1.10,.5)
    A(jet(L['E1'],650),T['E1'],.26); A(jet(L['E2'],650),T['E2'],.22); A(clank(),T['E2']+.7,.7); A(launch(2.4),T['E2']+1.75,.8); A(boom(2.,90,30),T['E2']+1.75,.45)
    A(fade(np.tanh(jet(L['E3'],2600)*1.2),.02,.1),T['E3'],.5); A(flyby(L['E4']+.3,1.0,3000,1.,.8),T['E4'],.7)
    def hit(t0,g=1.,p=0.,w=1.4): A(whoosh(.45)[::1],t0-.42,.4*g,p); A(expl(5.5),t0,g,p)
    for fr,p,g in((14,.15,.95),(29,-.3,.8),(41,.3,.75)): hit(f('E5',fr),g,p)
    A(alarm(L['E4b'],400,520,1.1),T['E4b'],.09,.4)   # evacuation: siren, running feet, vehicles, distant blast
    for i in range(26): A(step(),T['E4b']+.03+i*.083,rng.uniform(.12,.30),rng.uniform(-.7,.7))
    A(fade(filt(jet(L['E4b'],380),'high',50),.1,.2),T['E4b'],.22,-.2); A(filt(expl(3.5),'low',600),T['E4b']+.45,.5,.5)
    fire=lambda d:fade(filt(noise(d),'low',420)*.9+filt(noise(d),'band',[700,4000])*(rng.random(int(d*SR))<.003)*14,.4,.4)
    A(fire(L['E6']),T['E6'],.4); A(fire(L['H3']),T['H3'],.55); A(fire(L['I3']),T['I3'],.22)
    for f0,p in((96,-.4),(103,.4),(88,0)): A(buzz(L['F1'],f0),T['F1'],.15,p)
    for i in range(18): A(step(),T['F2']+.1+i*.16,.28,rng.uniform(-.5,.5))
    for fr,p in((14,-.5),(30,.2),(47,-.1),(62,.4)): A(filt(expl(4.),'low',900),f('F4',fr),.42,p)
    A(launch(1.2),f('G3',8),.55); A(boom(2.4,110,30),f('G3',8),.6); A(launch(3.6),f('G3',28),.95); A(boom(3,85,27),f('G3',28),.6)
    A(launch(3.),f('G5',10),1.); A(boom(2.6,95,28),f('G5',10),.6)
    for fr,p in((8,-.3),(20,.3),(33,0),(44,.4)): A(expl(4.,.7),f('G6',fr),.55,p)
    for fr,p,g in((16,-.2,1.05),(34,.35,.9),(46,-.4,.7)): hit(f('H2',fr),g,p)
    A(wind(L['I1']),T['I1'],.2)
    for fr,p,g in((14,-.35,1.),(30,.35,.9),(44,0,1.),(56,.5,.7)): hit(f('I2',fr),g,p)
    X=rev(X,2.2,.16,3); return X*env([(0,1),(T['BLACK']-.01,1),(T['BLACK'],0),(T['C3']-.004,0),(T['C3'],1),(DUR-2,1),(DUR-.1,0),(DUR+1,0)])
def out(x,n,pk):
    x=x[:int(DUR*SR)]; lo=signal.sosfiltfilt(signal.butter(2,150,'low',fs=SR,output='sos'),x,axis=0); x=lo*(.42 if n=='music.wav' else .75)+(x-lo)*(1.9 if n=='music.wav' else 1.15)+(.35*np.tanh(3*lo/np.abs(lo).max()*2)*np.abs(lo).max()*.35 if n=='music.wav' else 0); x=signal.sosfilt(signal.butter(2,24,'high',fs=SR,output='sos'),x,axis=0); x=x/np.percentile(np.abs(x),99.95)*pk; x=np.tanh(x/.95)*.95; wavfile.write(f'{H}/{n}',SR,(x*32767).astype(np.int16)); print(n,len(x)/SR,'rms',np.sqrt((x**2).mean()))
if __name__=='__main__': w=sys.argv[1]; out(music(),'music.wav',.72) if w=='music' else out(sfx(),'sfx.wav',.80)
