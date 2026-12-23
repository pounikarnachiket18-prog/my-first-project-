"""Action score (144 BPM, D minor) + synced effects for the reel. Synthesised from scratch with the film's instruments."""
import sys,os,json
import numpy as np
from scipy import signal
from scipy.io import wavfile
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R+'/../audio'); import sound as A
from sound import *
E=json.load(open(R+'/edl.json')); SH={s['id']:s for s in E['shots']}; T={k:s['start']/24 for k,s in SH.items()}; L={k:s['frames']/24 for k,s in SH.items()}; DUR=E['total']/24; N=int(DUR*SR)+SR; A.N=N; A.DUR=DUR; B=10/24
def at(k,fr): s=SH[k]['src']; return T[k]+float(np.interp(fr,s,np.arange(len(s))))/24
def kick(): t=ax(.42); y=np.sin(2*np.pi*np.cumsum(48+150*np.exp(-t*38))/SR)*np.exp(-t*8.5); y[:200]+=.5*rng.standard_normal(200)*np.linspace(1,0,200); return fade(np.tanh(2.6*y),.0005,.05)
def snare(): t=ax(.32); return fade(np.tanh(2*(filt(noise(.32),'band',[900,7500])*np.exp(-t*17)+.7*np.sin(2*np.pi*(190+90*np.exp(-t*60))*t)*np.exp(-t*22))),.0005,.05)
def hat(o=False): d=.16 if o else .045; t=ax(d); return fade(filt(noise(d),'high',7500)*np.exp(-t*(22 if o else 90)),.0005,.01)
def bass(f,d,cut): t=ax(d); y=signal.sawtooth(2*np.pi*f*t)+.7*signal.square(2*np.pi*f*1.006*t)+.6*np.sin(2*np.pi*f/2*t); return fade(np.tanh(2.4*filt(y,'low',cut,3))*np.exp(-t*3.2),.003,.02)
def stab(s,d=.55): return fade(filt(np.tanh(1.8*sum(saw(73.416*2**(x/12),d,cut=2600) for x in s)),'low',2800)*np.exp(-ax(d)*4.5),.004,.08)
def down(d=1.6): t=ax(d); return fade(np.sin(2*np.pi*np.cumsum(30+190*np.exp(-t*2.6))/SR)*np.exp(-t*1.1),.002,.3)
def music():
    M=np.zeros((N,2)); K=np.zeros(N); b=lambda t:int(round(t/B)); a=lambda x,t,g,p=0.:add(M,x,t,g,p); D=36.708
    def groove(x0,x1,mode,g=1.):
        for i in range((x1-x0)*4):
            t=(x0+i/4)*B; q=i%16; bar=i//16
            if mode=='build':
                if q%4==0: a(kick(),t,.55*g*min(1,.35+i/((x1-x0)*4)))
                a(hat(),t,.10+.10*(q%4==2),(-.4,.4)[i%2])
            elif mode=='half':
                if q in(0,7,10): a(kick(),t,.85*g)
                if q==8: a(snare(),t,.75*g)
                a(hat(q==14),t,.16 if i%2==0 else .09,(-.4,.4)[i%2])
            else:
                if q in((0,6,8,14) if bar%2 else (0,3,8,11)): a(kick(),t,.95*g)
                if q in(4,12): a(snare(),t,.8*g)
                if q in(13,15) and bar%2: a(snare(),t,.28*g)
                a(hat(q in(2,10)),t,.18 if i%2==0 else .11,(-.4,.4)[i%2])
                if q in(2,7,10,15): a(drum(95,.4,.6),t,.24*g,(-.5,.5)[i%2])
    PT=[0,0,12,0,3,0,0,10,0,0,12,0,7,5,3,2]; RT=[0,0,-4,-2]
    def riff(x0,x1,g,c0,c1):
        for i in range((x1-x0)*4):
            u=i/((x1-x0)*4); s=PT[i%16]+RT[(i//16)%4]; a(bass(D*2**(s/12)*2,B/4*1.05,c0+(c1-c0)*u),(x0+i/4)*B,g*(1.15 if i%4==0 else .9))
            if i%2==0: a(saw(D*8*2**((s%12)/12),.13,det=(0,.1),cut=2200)*np.exp(-ax(.13)*14),(x0+i/4)*B,g*.55,(-.55,.55)[(i//2)%2])
    R0=b(T['BLACK']); V=b(T['C3']); W=b(T['D4']); X=b(T['E5']); Fz=b(T['F1']); G=b(T['G1']); H=b(T['H2']); Z=b(T['E2']); I=b(T['I2']); O=b(T['I3']); END=E['total']//10
    groove(4,R0,'build'); riff(4,R0,.30,220,900); a(braam(),0,.8); a(boom(3,110,28),0,.8); a(braam(),T['B3'],.6); a(boom(3,90,28),T['B3'],.6); a(braam(),T['B6'],.45); a(riser(4*B*3),T['BLACK']-12*B,.55)
    for i in range(12): a(snare(),T['BLACK']-3*B+i*B/4,.15+.04*i)
    a(down(3.),T['C3'],1.1); a(boom(5,120,25,2.6),T['C3'],1.); a(braam(36.7,5),T['C3'],.8); groove(V+4,W-1,'half',.85); riff(V+4,W-1,.28,500,1500); a(riser(4*B),T['D4']-4*B,.55)
    groove(W,X,'full'); riff(W,X,.42,900,2000); a(boom(3,120,27),T['D4'],.9); a(braam(),T['D4'],.7)
    a(down(2.4),at('D7',26)-.05,.6); a(boom(4,120,26),at('D8',26),.8)
    groove(X,Fz-1,'half'); riff(X,Fz-1,.36,1500,1100); groove(Fz,G,'full',.9); riff(Fz,G,.40,1000,2000); a(braam(),T['F1'],.7)
    groove(G,H,'full',1.); riff(G,H,.44,1300,2400); a(braam(),T['G1'],.7); a(braam(43.65),T['G5'],.6)
    groove(H,Z-1,'half'); riff(H,Z-1,.38,1700,1200); a(riser(3*B),T['E2']-3*B,.4); groove(Z,I-2,'build',1.2); riff(Z,I-1,.40,700,2600); a(riser(8*B),T['I2']-8*B,.65)
    for i in range(16): a(snare(),T['I2']-4*B+i*B/4,.14+.035*i)
    groove(I,O,'full',1.05); riff(I,O,.46,2000,2600); a(braam(36.7,5),T['I2'],.9); a(boom(5,120,25),T['I2'],1.)
    a(braam(36.7,5),T['I3'],.75); a(boom(5,100,25),T['I3'],.9); a(braam(27.5,4),T['I3']+2*B*2,.35); a(boom(4,120,24,2.8),(END-1)*B-.4,.8)
    for t0,ch in((W,(0,7,12)),(W+8,(-4,3,8)),(W+16,(-2,5,10)),(Fz,(0,7,12)),(G,(0,7,15)),(G+8,(-4,3,12)),(G+16,(-2,5,10)),(I,(0,7,15)),(I+4,(-2,5,14))):
        for o in(0,.75,1.5): a(stab(ch),(t0+o)*B,.30)
    P=np.zeros((N,2))
    for s,p in((0,-.3),(7,.3),(12,0)): add(P,fade(saw(D*2*2**(s/12),4.2,cut=900),1.2,1.5),T['I3'],.10,p); add(P,fade(saw(D*2*2**(s/12),6.5,cut=700),1.,1.),T['C3']+.2,.09,p)
    M=rev(M+P,1.6,.16); g=np.interp(np.arange(N)/SR,[0,T['BLACK']-.01,T['BLACK'],T['C3']-.003,T['C3'],DUR-.7,DUR-.02,DUR+1],[1,1,0,0,1,1,0,0])[:,None]; return M*g
def sfx():
    X=np.zeros((N,2)); a=lambda x,t,g=1.,p=0.:add(X,x,max(0,t),g,p)
    for k in SH:  # whoosh into cuts
        if k not in('B2','BLACK','C3','G2'): a(whoosh(.3),T[k]-.16,.26,rng.uniform(-.5,.5))
    for t0 in(0,.83,T['A2'],T['A5'],T['A1'],T['A1']+1.25,T['A4'],T['B4'],T['A3'],T['A3']+1.25,T['C5'],T['C5']+.83,T['C5']+1.67,T['F3b'],T['F3b']+1.25): a(ping(),t0,.4)
    a(alarm(L['C1']),T['C1'],.25); a(alarm(L['B6'],430,560,.6),T['B6'],.14); a(alarm(L['C2']),T['C2'],.3); a(alarm(L['F2']+L['F3']),T['F2'],.22)
    a(flyby(1.6,.75,2600,1.2,.2),at('B5',81)-.75,.9); a(flyby(1.2,.5,1500,.8),T['B3']+.5,.4); a(jet(L['B7'],500),T['B7'],.18)
    a(wind(L['C3']+L['C4']),T['C3'],.2); a(whoosh(.9),T['C3']+.5,.5)
    u=np.linspace(0,1,int(L['D4']*SR))**1.4; a((jet(L['D4'],1600)*u)[:len(u)]+.2*np.sin(2*np.pi*np.cumsum(600+3000*u)/SR)*u,T['D4'],.6)
    for i in range(3): a(step(),T['D3']+.1+i*.3,.6)
    a(fade(jet(L['D5'],1000,1.3),.05,.05),T['D5'],.35); a(fade(jet(L['D6'],1800,.6),.02,.03),T['D6'],.5)
    e=np.interp(ax(L['D7']),[0,at('D7',26)-T['D7'],L['D7']],[.8,1,.7]); a(fade(np.tanh(jet(L['D7'],2800)*1.4)*e,.02,.1),T['D7'],.75); a(flyby(3.2,1.2,4200,1.4,.3),at('D8',26)-1.2,1.25); a(boom(2.5,80,26),at('D8',26),.6)
    a(jet(L['E1'],900),T['E1'],.35)
    for k,F in(('E5',((14,.15,1.),(29,-.3,.85),(41,.3,.85))),('H2',((16,-.2,1.1),(34,.35,.95),(46,-.4,.8))),('I2',((14,-.35,1.1),(30,.35,.95),(44,0,1.15),(56,.5,.8)))):
        for fr,p,g in F: a(whoosh(.35),at(k,fr)-.33,.5*g,p); a(expl(4.),at(k,fr),1.05*g,p)
    for f0,p in((96,-.4),(103,.4)): a(buzz(L['F1'],f0),T['F1'],.22,p)
    a(alarm(L['E4b'],430,560,.6),T['E4b'],.16); [a(step(),T['E4b']+.03+i*.11,.4,rng.uniform(-.6,.6)) for i in range(10)]; a(jet(L['E4b'],380,.6),T['E4b'],.18)
    for i in range(8): a(step(),T['F2']+.05+i*.155,.4,rng.uniform(-.5,.5))
    for fr,p in((14,-.5),(30,.2),(47,-.1),(62,.4)): a(filt(expl(3.),'low',1300),at('F4',fr),.5,p)
    for k in('G1','G2','G4','H1','B6'): a(servo(max(.7,L[k])),T[k],.32)
    a(clank(),T['G2']-.1,.7); a(clank(),T['G5']-.1,.6); a(launch(1.),at('G3',8),.7); a(boom(2,110,30),at('G3',8),.6); a(launch(2.6),at('G3',28),1.1); a(boom(3,85,27),at('G3',28),.7); a(launch(2.4),at('G5',10),1.15); a(boom(2.6,95,28),at('G5',10),.7)
    for fr,p in((8,-.3),(20,.3),(33,0),(44,.4)): a(expl(3.,.8),at('G6',fr),.65,p)
    a(clank(),at('E2',17),.8); a(launch(2.4),at('E2',42),1.); a(boom(2.,90,30),at('E2',42),.6); a(fade(np.tanh(jet(L['E3'],3000)*1.3),.02,.05),T['E3'],.65); a(fade(np.tanh(jet(L['E4'],2400)*1.3),.02,.05),T['E4'],.6); a(flyby(1.6,.5,1500),T['I1'],.35)
    fr=fade(filt(noise(L['I3']),'low',420)+filt(noise(L['I3']),'band',[700,4000])*(rng.random(int(L['I3']*SR))<.003)*14,.3,.6); a(fr,T['I3'],.25)
    X=rev(X,1.8,.14,3); return X*np.interp(np.arange(N)/SR,[0,T['BLACK']-.01,T['BLACK'],T['C3']-.35,T['C3']-.003,T['C3'],DUR-.6,DUR-.02,DUR+1],[1,1,0,0,0,1,1,0,0])[:,None]
def out(x,n,gl):
    x=x[:int(DUR*SR)]; x=signal.sosfilt(signal.butter(2,28,'high',fs=SR,output='sos'),x,axis=0); lo=signal.sosfiltfilt(signal.butter(2,120,'low',fs=SR,output='sos'),x,axis=0); x=lo*gl+(x-lo)*1.35; x=x/np.percentile(np.abs(x),99.7)*.72; x=np.tanh(x/.92)*.92; wavfile.write(f'{R}/{n}',SR,(x*32767).astype(np.int16)); print(n,len(x)/SR,'rms',(x**2).mean()**.5)
if __name__=='__main__': out(music(),'music.wav',.7) if sys.argv[1]=='music' else out(sfx(),'sfx.wav',.8)
