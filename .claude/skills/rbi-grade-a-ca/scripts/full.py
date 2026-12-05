import json,re,html
exec(open('build.py').read().split("note={")[0].split("T={")[0])  # loads d with fixed titles & cleaned hints
src=open('build.py').read()
T=eval(src[src.index("T={"):src.index("note={")].split('=',1)[1])
def norm(s): return re.sub(r'\s+',' ',s).strip()
FOOT=re.compile(r'Report Errors in the PDF.*|Copyright 2014-2026.*|^\s*\d{1,3}\s*$')
arts={}
for f in ('r1','r2'):
  t=open(f'ca/{f}.txt').read()
  w=[m.start() for m in re.finditer('Weekly Content – October 2026',t)][1]
  e=[m.start() for m in re.finditer('EXAM HINTS',t)][1]
  lines=[l for l in t[w:e].split('\n') if not FOOT.search(l)]
  body='\n'.join(lines)
  # flat string with map back
  flat=norm(body)
  sq=[];mp=[]
  for i,ch in enumerate(flat):
    if ch.isalnum(): sq.append(ch.lower()); mp.append(i)
  sq=''.join(sq)
  def key(x): return ''.join(c.lower() for c in x if c.isalnum())
  pos=[]
  for k,it in enumerate(d[f]):
    alias={('r1',60):'Tata Projects & MDS Aero Signs',('r2',6):'Philip Morris India and Litterati',('r2',42):'Overview EAM S Jaishankar'}
    tk=key(alias.get((f,k),it['title'])); p=-1
    for L in (len(tk),50,35,22):
      j=sq.find(tk[:L])
      if j>=0: p=mp[j];break
    pos.append((k,p))
  ok=sorted([(k,p) for k,p in pos if p>=0],key=lambda x:x[1])
  for n,(k,p) in enumerate(ok):
    end=ok[n+1][1] if n+1<len(ok) else len(flat)
    txt=flat[p:end]
    ti=d[f][k]['title']
    m=re.search(r'\b(In|On|From|The|As|During)\s+(?=[A-Z0-9])',txt[max(0,len(ti)-25):len(ti)+60])
    txt=txt[max(0,len(ti)-25)+m.start():] if m else txt[len(ti):]
    # remove section headers
    txt=re.sub(r'\b(NATIONAL AFFAIRS|INTERNATIONAL AFFAIRS|BANKING & FINANCE|ECONOMY & BUSINESS|AWARDS & RECOGNITIONS|APPOINTMENTS & RESIGNATIONS|ACQUISITIONS & MERGERS|SCIENCE & TECHNOLOGY|ENVIRONMENT|SPORTS|OBITUARY|BOOKS & AUTHORS|IMPORTANT DAYS|STATE NEWS)\b\s*$','',txt.strip())
    arts[(f,k)]=txt.strip()
  print(f,'found',len(ok),'of',len(d[f]),'missing',[k for k,p in pos if p<0])
json.dump({f'{f}|{k}':v for (f,k),v in arts.items()},open('arts.json','w'),ensure_ascii=False)
import statistics; print('median len',statistics.median(len(v) for v in arts.values()), 'short',[k for k,v in arts.items() if len(v)<150])
