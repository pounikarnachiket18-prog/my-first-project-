"""Original score (120 BPM, D major) + synced effects for the Chenab film.  python score.py [timing.json]"""
import sys,os,json
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../film/audio',R+'/../film/reel']
import numpy as np
from scipy import signal
from scipy.io import wavfile
import importlib.util as iu
import sound as A
from sound import *
SH=json.load(open(sys.argv[1] if len(sys.argv)>1 else R+'/timing.json')); T={};L={};t=0
for k,n,_ in SH: T[k]=t/24; L[k]=n/24; t+=n
DUR=t/24; N=int(DUR*SR)+2*SR; A.N=N; A.DUR=DUR; B=.5; D=36.708; f=lambda s:D*2**(s/12)
def kick(): t=ax(.5); return fade(np.tanh(2.2*np.sin(2*np.pi*np.cumsum(46+130*np.exp(-t*34))/SR)*np.exp(-t*7)),.0005,.08)
def taiko(p=62,g=1.): t=ax(.95); return fade(np.tanh(1.8*(np.sin(2*np.pi*np.cumsum(p*(1+.9*np.exp(-t*26)))/SR)*np.exp(-t*5)+.35*filt(noise(.95),'band',[180,1400])*np.exp(-t*26))),.0008,.1)*g
def clap(): t=ax(.3); return fade(filt(noise(.3),'band',[1100,6500])*np.exp(-t*16),.0008,.05)
def shaker(): t=ax(.07); return fade(filt(noise(.07),'high',6500)*np.exp(-t*50),.004,.02)
def strings(s,d,cut=2200,att=.35,rel=.6):
    t=ax(d); y=sum(signal.sawtooth(2*np.pi*(f(s)*(1+q)*t+.0022*np.sin(2*np.pi*(5+q*90)*t+q*900))+q*5000) for q in(-.004,-.0017,.0009,.0033)); return fade(filt(y/4,'low',cut),att,rel)
def horn(s,d,g=1.): t=ax(d); e=np.minimum(1,t/.09)*np.exp(-t*.55); y=signal.sawtooth(2*np.pi*f(s)*t)+.8*signal.sawtooth(2*np.pi*f(s)*1.003*t); lo=filt(y,'low',650); hi=filt(y,'low',2600); return fade((lo*.7+hi*.6*np.exp(-((t-.12)/.35)**2)+hi*.22)*e*g,.02,.25)
def pluck(s,d=.42): t=ax(d); return fade((signal.sawtooth(2*np.pi*f(s)*t,.5)+.35*np.sin(4*np.pi*f(s)*t))*np.exp(-t*9),.002,.05)
def bell(s): t=ax(2.2); return fade((np.sin(2*np.pi*f(s)*t)+.45*np.sin(2*np.pi*f(s)*2.76*t)*np.exp(-t*4))*np.exp(-t*2.1),.001,.2)
CH={'D':(0,4,7),'Bm':(-3,0,4),'G':(-7,-3,0),'A':(-5,-1,2),'Em':(-10,-7,-3)}
PRG=['D','A','Bm','G']; DARK=['Bm','G','Em','A']
SEC=[('T0','open'),('S04','quest'),('S06','build1'),('S08','build2'),('S09','build3'),('S11','close'),('S12','triumph'),('S15','storm'),('S17','drive'),('T1','final')]
MEL=[(0,7),(1.5,9),(2,11),(3,12),(4,14),(5.5,12),(6,11),(7,9),(8,12),(9.5,11),(10,9),(11,7),(12,9),(13.5,7),(14,4),(15,2)]
def music():
    M=np.zeros((N,2)); W=np.zeros((N,2)); a=lambda x,t,g,p=0.:add(M,x,max(0,t),g,p); w=lambda x,t,g,p=0.:add(W,x,max(0,t),g,p); hit=T['S11']+41/24
    for si,(k,mode) in enumerate(SEC):
        t0=T[k]; t1=T[SEC[si+1][0]] if si+1<len(SEC) else DUR; n=int(round((t1-t0)/B)); P=DARK if mode in('quest','storm') else PRG
        lv=dict(open=.8,quest=.45,build1=.55,build2=.7,build3=.85,close=.8,triumph=1.1,storm=.7,drive=1.,final=1.2)[mode]
        for b in range(0,n,4):
            c=CH[P[(b//4)%4]]; d=min(4,n-b)*B; tb=t0+b*B
            for j,s in enumerate(c+(c[0]+12,)): w(strings(s+24,d+.5,1500+1900*(lv>.75)),tb,.085*lv,(-.55,.5,-.2,.3)[j]); 
            if mode in('triumph','final','open','drive'): [w(strings(s+36,d+.5,3800),tb,.045*lv,(.6,-.6,.2)[j]) for j,s in enumerate(c)]
            w(strings(c[0]+12,d+.3,420,.05,.3),tb,.30*lv)
        for i in range(n*4):
            tt=t0+i*B/4; q=i%16; bar=i//16; c=CH[P[bar%4]]; u=i/max(1,n*4)
            if tt>=t1-.02: break
            if mode=='close' and hit-1.0<tt<hit: continue        # breath before the arch closes
            ar=(c[0]+36,c[1]+36,c[2]+36,c[0]+48,c[2]+36,c[1]+36)
            if mode!='quest' or i%4==0: a(pluck(ar[i%6]+(12 if mode in('final','triumph') and i%2 else 0)),tt,(.10 if mode!='storm' else .06)*lv*(1.25 if i%4==0 else .85),(-.45,.45)[i%2])
            if mode in('build1','build2','build3','storm'):
                if q in((0,6,12) if mode=='build1' else (0,3,6,10,12)): a(taiko(58 if q==0 else 74),tt,(.45+.25*u)*lv,(-.25,.25)[i%2])
                if mode!='build1' and i%2==0: a(shaker(),tt,.14*lv,.4)
                if mode=='build3' and q in(4,12): a(clap(),tt,.22+.2*u)
            if mode in('triumph','drive','final','open') or (mode=='close' and tt>=hit):
                if q in(0,8) or (q in(6,14) and bar%2 and mode!='open'): a(kick(),tt,.75*lv)
                if q in(4,12) and mode!='open': a(clap(),tt,.40*lv); a(taiko(95,.6),tt,.4*lv)
                if q in(0,10,13): a(taiko(56),tt,.5*lv,(-.3,.3)[i%2])
                if i%2==0: a(shaker(),tt,.15*lv,(-.4,.4)[(i//2)%2])
        if mode in('open','triumph','drive','final'):
            for r in range(0,n,16):
                for (b0,s),(b1,_) in zip(MEL,MEL[1:]+[(16,0)]):
                    if r+b0<n-.5: x=t0+(r+b0)*B; w(horn(s+24,(b1-b0)*B+.35),x,.13*lv,-.15); (w(horn(s+36,(b1-b0)*B+.35),x,.06*lv,.25) if mode in('triumph','final') else None)
        if mode=='quest':
            for b in range(0,n,3): w(bell((55,52,48,50)[(b//3)%4]),t0+b*B,.10,(-.4,.4)[b%2])
    for t0,g in((0,.7),(hit,1.),(T['S12'],.5),(T['S15'],.8),(T['S17'],.7),(T['T1'],.95)): a(boom(4.5,105,27,2.2),t0,g)
    for t1,d,g in((T['S06'],2.,.22),(hit-.25,3.,.5),(T['S17'],2.,.4),(T['T1'],3.,.45)): a(riser(d),t1-d,g)
    for s in(12,24,31,36,40,43,48): w(strings(s,3.6,2600,.02,2.6),DUR-3.6,.09,(s%5-2)*.2)
    a(boom(3.5,95,28,2.),DUR-3.55,.9)
    y=rev(M,1.4,.13)+rev(W,2.6,.34); return y*np.interp(np.arange(N)/SR,[0,DUR-.8,DUR-.02,DUR+1],[1,1,0,0])[:,None]
def rush(d,c=1.,k=2.6):
    t=ax(d); y=filt(noise(d),'band',[120,2600]); cl=np.zeros_like(y); 
    for q in np.arange(0,d,.21):
        for o in(0,.055): i=int((q+o)*SR); z=filt(noise(.06),'band',[250,1500])*np.exp(-ax(.06)*60); z=z[:max(0,len(cl)-i)]; cl[i:i+len(z)]+=z*2.4
    return fade((y*.7+cl)*np.exp(-((t/d-c/1.)*k)**2),.05,.15)
def horn2(d=1.3): t=ax(d); return fade(np.tanh(1.5*sum(signal.sawtooth(2*np.pi*q*t)*g for q,g in((370,1),(466,.8),(554,.6))))*.4,.05,.25)
def water(d): return fade(filt(noise(d),'band',[350,3200])*(1+.3*np.sin(2*np.pi*.4*ax(d))),.4,.4)
def thunder(d=3.5): t=ax(d); return fade(np.tanh(2.*filt(noise(d),'low',240)*(np.exp(-t*1.2)+.6*np.exp(-((t-.5)/.2)**2))*3)+.5*filt(noise(d),'band',[600,4000])*np.exp(-t*14),.002,.8)
def sfx():
    X=np.zeros((N,2)); a=lambda x,t,g=1.,p=0.:add(X,x,max(0,t),g,p)
    for k,*_ in SH[1:]: a(whoosh(.45),T[k]-.25,.28,rng.uniform(-.5,.5))
    q=T['S01']; a(rush(2.4,.4,2.4),0,.5); a(boom(3,110,27),.05,.8); [a(clank(),i*.05,.2,rng.uniform(-.5,.5)) for i in range(8)]; a(rush(3.2,.38,2.8),q,.75); a(horn2(1.2),q+.15,.10); a(whoosh(1.4),q+1.1,.55); a(water(1.6),T['S02']-1.6,.18)
    a(wind(L['S02']),T['S02'],.12); a(rush(L['S02'],.5,1.2),T['S02'],.12); a(boom(2.6,80,26),T['S03']+.2,.6); a(filt(noise(L['S03']*.62),'low',160)*np.linspace(.4,1,len(ax(L['S03']*.62))),T['S03'],.5); a(bell(48),T['S03']+.66*L['S03'],.12)
    a(wind(L['S04']),T['S04'],.24); a(water(L['S04']),T['S04'],.10); a(water(L['S05']),T['S05'],.26); a(servo(.8),T['S05'],.30); a(expl(2.4,.5),T['S05']+62/24,.45); a(whoosh(.8),T['S05']+46/24,.4)
    for i in range(12): a(clank(),T['S06']+(18+i*4.2+20)*.857/24,.22,rng.uniform(-.5,.5)); a(filt(expl(1.5),'low',700),T['S06']+(8+i*.9)/24,.12,rng.uniform(-.4,.4))
    a(servo(1.7),T['S07']+.05,.36); a(clank(),T['S07']+2.2,.5); a(servo(1.7),T['S07']+3.4,.24); a(whoosh(.9),T['S07']+60/24,.4)
    a(servo(2.2),T['S08'],.32); a(wind(L['S08']),T['S08'],.12); a(clank(),T['S08']+.96*L['S08'],.85); a(boom(1.6,90,30),T['S08']+.96*L['S08'],.4)
    for i in range(1,21):
        for j in(0,.5): a(clank(),T['S09']+(((i-1+j)/20)**(1/.92)*.93*L['S09'])+7/24,.17+.10*(i%4==0),(-.6,.6)[int(j*2)])
    a(wind(L['S10']),T['S10'],.22); a(clank(),T['S10']+.5,.18,-.3); a(clank(),T['S10']+1.5,.18,.3)
    h=T['S11']+41/24; a(servo(h-T['S11']),T['S11'],.26); a(clank(),h-.02,1.2); a(boom(3,120,27),h,.9); a(clank(),h+.16,.5,.4)
    for i in range(10): a(clank(),T['S12']+(4+i*3.6+10)*.6/24,.24,rng.uniform(-.5,.5))
    a(servo(L['S13']),T['S13'],.38); a(filt(noise(L['S13']),'band',[200,900]),T['S13'],.10); a(clank(),T['S13']+.93*L['S13'],.7)
    a(servo(.9),T['S14'],.25); a(clank(),T['S14']+26/24,1.); a(boom(2,95,28),T['S14']+26/24,.6)
    a(wind(L['S15']),T['S15'],.75); a(filt(noise(L['S15']),'high',2500),T['S15'],.085); a(rush(L['S15'],.6,1.6),T['S15'],.25)
    for fr,g in((26,.95),(74,.8)): a(thunder(),T['S15']+fr/24+.04,g)
    a(rush(L['S16']+.4,.42,2.6),T['S16'],1.05); a(horn2(1.),T['S16']+.18,.17); a(rush(L['S17'],.35,1.3),T['S17'],.6); a(wind(L['S18']),T['S18'],.55); a(rush(L['S18'],.5,1.),T['S18'],.55); a(rush(L['S19'],.35,1.6),T['S19'],.6); a(rush(L['T1'],.3,1.6),T['T1'],.22); a(wind(L['T1']),T['T1'],.10)
    for i in range(6): a(servo(.8),T['A1']+(8+i*5)/24,.16,rng.uniform(-.4,.4)); a(filt(noise(.8),'band',[300,1800])*(1+signal.square(2*np.pi*26*ax(.8)))*.5,T['A1']+(8+i*5)/24,.16); a(clank(),T['A1']+(28+i*5)/24,.4)
    for i in range(18): a(clank(),T['A2']+(3+i*1.9+15)/24,.24,rng.uniform(-.5,.5)); a(filt(noise(.28),'high',3500)*(rng.random(int(.28*SR))<.25),T['A2']+(17+i*1.9)/24,.16,rng.uniform(-.4,.4))
    a(filt(servo(2.6),'low',500),T['A3']+.2,.5); a(wind(L['A3']),T['A3'],.15); [a(pluck(12+i*3,.9),T['A3']+(6+i*4)/24,.22,(-.4,.4)[i%2]) for i in range(5)]
    for i in range(13): a(boom(.9,70,34),T['A4']+.6+i*.45,.26)
    a(rush(L['A4'],.4,1.4),T['A4'],.22); a(wind(L['A5']),T['A5'],.8); a(whoosh(1.6),T['A5']+.6,.5,-.5); a(whoosh(1.6),T['A5']+1.5,.5,.5)
    a(whoosh(1.5),T['A6']+.2,.3); a(bell(48),T['A6'],.16); a(rush(3.9,.5,1.6),T['A6']+98/24,.5); a(horn2(.9),T['A6']+4.15,.10); a(bell(55),T['A6']+186/24,.30)
    for i in range(3): a(whoosh(.8),T['T1']+(50+i*10)/24,.35,(-.4,0,.4)[i]); a(boom(3,100,27),T['T1']+(72+i*8)/24,.35)
    return rev(X,1.8,.16,3)*np.interp(np.arange(N)/SR,[0,DUR-.8,DUR-.02,DUR+1],[1,1,0,0])[:,None]
def out(x,n,gl=.85):
    x=x[:int(DUR*SR)]; s=signal.butter(2,30,'high',fs=SR,output='sos'); x=signal.sosfilt(s,x,axis=0); x=x/np.percentile(np.abs(x),99.7)*.72; x=np.tanh(x/.92)*.92; wavfile.write(n,SR,(x*32767).astype(np.int16)); return x
if __name__=='__main__':
    os.makedirs(R+'/out',exist_ok=True); m=out(music(),R+'/out/music.wav'); s=out(sfx(),R+'/out/sfx.wav'); print(DUR); 
    for k in T: i,j=int(T[k]*SR),int((T[k]+L[k])*SR); print(k,'music %.3f sfx %.3f'%((m[i:j]**2).mean()**.5,(s[i:j]**2).mean()**.5),end=' | ')
