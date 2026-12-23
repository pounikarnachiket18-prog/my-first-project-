"""script.json + durs.json -> remotion/src/data.json (caption chunks timed inside each narration line)."""
import json,os,re
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); s=json.load(open(H+'/audio/script.json')); d=json.load(open(H+'/audio/durs.json')); C=[]
for i,((t,x),q) in enumerate(zip(s,d)):
    parts=[p.strip() for p in re.findall(r'.+?(?:\.\.\.|[।,?](?=\s|$)|$)',x) if p.strip()]; m=[]
    for p in parts:
        if m and len(m[-1])+len(p)<30: m[-1]+=' '+p
        else: m.append(p)
    out=[]
    for p in m:
        w=p.split()
        if len(p)>38: k=(len(w)+1)//2; out+=[' '.join(w[:k]),' '.join(w[k:])]
        else: out.append(p)
    W=[len(p)+(5 if p.endswith(('...','।')) else 0) for p in out]; u=t
    for p,w in zip(out,W): v=u+(q-.15)*w/sum(W); C.append({'from':round(u,3),'to':round(v,3),'text':p,'line':i+1}); u=v
L=[{'n':i+1,'at':t,'dur':q} for i,((t,_),q) in enumerate(zip(s,d))]
json.dump({'edl':json.load(open(H+'/edl.json')),'captions':C,'lines':L},open(H+'/remotion/src/data.json','w'),ensure_ascii=False,indent=1); print(*[c['text'] for c in C],sep='\n')
