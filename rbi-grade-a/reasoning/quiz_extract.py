import json,re,sys
src=open(sys.argv[1]).read()
head,body=src.split('# ---------------- document ----------------',1)
g={}
exec(head,g)
class Dummy:
    def __init__(s,*a,**k): pass
    def __getattr__(s,n): return lambda *a,**k: None
REC=[]
g.update(
 P=lambda t,s='body':('p',s,t),
 box=lambda flows,*a,**k:('box',flows),
 banner=lambda t,*a,**k:('banner',t),
 grid=lambda rows,*a,**k:('grid',rows),
 clues=lambda lst:[('clue',i+1,c) for i,c in enumerate(lst)],
 circle_drawing=lambda n,f:('draw','circle',{'names':n,'fin':f}),
 path_drawing=lambda pts,path,extra=None,**k:('draw','path',{'pts':pts,'path':path,'extra':extra or []}),
 tree_drawing=lambda nodes,edges,marr,W=330,H=170:('draw','tree',{'nodes':nodes,'edges':[[list(p) if isinstance(p,tuple) else p,k] for p,k in edges],'marr':marr,'W':W,'H':H}),
 Table=Dummy,TableStyle=Dummy,BaseDocTemplate=Dummy,PageTemplate=Dummy,Frame=Dummy,
 KeepTogether=lambda x:x[0] if len(x)==1 else ('kt',x),
 Spacer=lambda *a:None,PageBreak=lambda *a:None,CondPageBreak=lambda *a:None)
qn=[0];ANS={}
def question(text,opts,ans):
    qn[0]+=1; ANS[qn[0]]=ans; return ('q',qn[0],text,opts,ans)
g['question']=question; g['ANS']=ANS
exec(body,g)
st=[x for x in g['st'] if x is not None]
def clean(t):
    t=t.replace('<br/>','<br>'); t=re.sub(r'</?font[^>]*>','',t); return t
conv=[];sets=[];sols=[];mode=None;section=''
for x in st:
    if isinstance(x,tuple) and x[0]=='banner':
        t=x[1]
        if t.startswith('Before'): mode='conv'
        elif t.startswith('Section'): mode='q'; section=re.sub(r'^Section [A-D]: ','',t).split(' (')[0]
        elif t.startswith('Answer'): mode=None
        elif t.startswith('Detailed'): mode='sol'
        continue
    if mode=='conv' and x[0]=='box':
        conv=[[f[1],clean(f[2])] for f in x[1]]
    elif mode=='q':
        if x[0]=='p' and x[1]=='h2':
            sets.append({'section':section,'title':clean(x[2]).replace('&nbsp;',' '),'setup':[],'qs':[]})
        elif x[0]=='box':
            for f in x[1]:
                if f[0]=='clue': sets[-1]['setup'].append(['clue',f'{f[1]}. '+clean(f[2])])
                else: sets[-1]['setup'].append([f[1],clean(f[2])])
        elif x[0]=='q':
            sets[-1]['qs'].append({'n':x[1],'text':clean(x[2]),'opts':[clean(o) for o in x[3]],'ans':'abcde'.index(x[4])})
    elif mode=='sol':
        if x[0]=='p' and x[1]=='h2': sols.append([]); continue
        if x[0]=='p': sols[-1].append(['p',clean(x[2])])
        elif x[0]=='grid': sols[-1].append(['grid',[[clean(str(c)) for c in r] for r in x[1]]])
        elif x[0]=='draw': sols[-1].append(['draw',x[1],x[2]])
        elif x[0]=='box': pass
# per-question explanations
expl={}
for s in sols:
    for it in s:
        if it[0]!='p': continue
        t=it[1]; ms=list(re.finditer(r'(?:<b>)?Q(\d+)\s*\(([a-e])\)',t))
        for i,m in enumerate(ms):
            e=t[m.end():ms[i+1].start() if i+1<len(ms) else len(t)]
            e=re.sub(r'^\s*</b>','',e); e=re.sub(r'(<b>|&nbsp;|\s)+$','',e).strip()
            if e.startswith('<b>') is False and e.count('</b>')>e.count('<b>'): e='<b>'+e
            expl[int(m.group(1))]=e
            assert 'abcde'[ANS[int(m.group(1))]=='' or 0] or True
for s,sol in zip(sets,sols):
    s['sol']=[it for it in sol if not (it[0]=='p' and (it[1].startswith('<b>Answers:') or re.match(r'<b>Q\d+',it[1])))]
    for q in s['qs']: q['ex']=expl[q['n']]
assert len(sets)==11 and sum(len(s['qs']) for s in sets)==50 and len(expl)==50
json.dump({'conv':conv,'sets':sets},open(sys.argv[2],'w'),ensure_ascii=False)
print([ (s['section'],s['title'],len(s['qs']),len(s['sol'])) for s in sets])
print(expl[28]); print(expl[44]); print(expl[1])
