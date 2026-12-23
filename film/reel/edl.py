"""ACTION CUT, timed to the narration in reel/voice_user.py. 144 BPM, 1 beat = 10 frames. Each clip: beats + time map [(position 0..1, Blender frame)], so speed ramps are rendered natively."""
import json,os
C=[('B2',4,5,69),('A2',2,2,60),('A5',2,10,68),('A1',6,20,80),('B3',5,36,100),('B5',3,58,90),('B7',3,10,70),('A4',2,5,30),('C1',2,5,65),('B6',4,8,70),('B4',2,2,22),('C2',3,0,58),('BLACK',1,0,0),
('C3',10,(0,20),(.2,75),(1,166)),('C4',3,10,60),('A3',7,1,71),('C6',3,5,87.5),('C5',6,10,94),('F3b',6,24,82),
('D4',3,4,46),('D2',2,5,45),('D3',2,10,46),('D5',2,10,50),('D6',2,4,28),('D7',6,(0,0),(.35,24),(.65,36),(1,65)),('D8',6,(0,0),(.25,19),(.72,31),(1,52)),
('E1',3,10,60),('E5',5,4,58),('E4b',3,3,42),
('F1',4,5,70),('F2',3,8,60),('F3',2,5,50),('F4',3,10,80),('G1',2,5,75),('G2',1,10,30),('G3',6,(0,5),(.45,32),(1,80)),('G4',2,5,65),('G5',4,6,50),('G6',4,4,56),
('H1',3,10,70),('H2',5,8,72),('H3',2,5,50),('E2',5,14,76),('E3',3,5,68),('E4',2,2,40),('I1',5,16,94),('I2',7,6,80),('I3',8,0,100)]
out=[]; t=0
for c in C:
    k,b=c[:2]; m=[(0,c[2]),(1,c[3])] if not isinstance(c[2],tuple) else list(c[2:]); n=b*10
    from bisect import bisect
    def src(u):
        i=min(len(m)-2,max(0,bisect([p[0] for p in m],u)-1)); a,b_=m[i],m[i+1]; return a[1]+(b_[1]-a[1])*(u-a[0])/(b_[0]-a[0])
    # smooth the ramp corners
    s=[sum(src(min(1,max(0,(i+d)/n))) for d in range(-4,5))/9 if len(m)>2 else src(i/n) for i in range(n)]
    out.append({'id':k,'start':t,'frames':n,'src':[round(x,3) for x in s]}); t+=n
json.dump({'fps':24,'bpm':144,'total':t,'shots':out},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'edl.json'),'w'))
print(t,t/24); print(' '.join(f"{s['id']}={s['start']/24:.2f}" for s in out))
