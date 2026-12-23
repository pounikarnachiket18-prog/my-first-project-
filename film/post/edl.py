"""Edit decision list -> edl.json (seconds, 24 fps). Single source of timing for sound, captions and Remotion."""
import json,os
D=dict(A1=3.5,A2=3.5,A3=3,A4=2,A5=3,B1=4,B2=3,B3=4,B4=2.5,B5=4,B6=3,B7=3.5,C1=3,C2=2.5,BLACK=.75,C3=7,C4=3.5,C5=3.25,C6=3.25,D1=3,D2=2.5,D3=2.5,D4=2,D5=2.5,D6=1.25,D7=3.75,D8=3,E1=3.5,E2=3.5,E3=3,E4=2.5,E5=3.5,E6=2.75,F1=3,F2=3,F3=2.75,F4=3.25,G1=3.5,G2=2.25,G3=3.5,G4=2.75,G5=2.5,G6=2.5,H1=2.75,H2=3.5,H3=2.75,I1=3.25,I2=3.5,I3=4.5)
t=0; out=[]
for k,d in D.items(): n=round(d*24); out.append({'id':k,'start':t,'frames':n}); t+=n
json.dump({'fps':24,'total':t,'shots':out},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','edl.json'),'w'),indent=1)
print(t,t/24); print(' '.join(f"{s['id']}={s['start']/24:.2f}" for s in out))
