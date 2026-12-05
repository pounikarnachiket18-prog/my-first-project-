import re,json,sys
HDR=re.compile(r'^[A-Z][A-Z &,/-]{4,}$')
def norm(s): return re.sub(r'\s+',' ',s).strip()
out={}
for f in ['r1','r2']:
    txt=open(f+'.txt').read()
    i=[m.start() for m in re.finditer('EXAM HINTS',txt)][1]
    w=[m.start() for m in re.finditer('Weekly Content',txt)]
    body=norm(txt[w[1] if len(w)>1 else 0:i])
    lines=[l.rstrip() for l in open(f+'_hints.txt')]
    items=[];sec=None;start=0
    for idx,l in enumerate(lines):
        s=l.strip()
        if HDR.match(s) and s not in('NAMTECH',): sec=s
        if s in ('Exam Hints:','Exam Hints'):
            j=idx-1;coll=[]
            while j>=0:
                t=lines[j].strip()
                if t.startswith('•') or HDR.match(t) or re.fullmatch(r'\d+',t) or t=='' : break
                coll.insert(0,t);j-=1
            title=None
            for k in range(len(coll)):
                cand=norm(' '.join(coll[k:]))
                if cand in body: title=cand;break
            if title is None: title=norm(' '.join(coll[-2:]))
            items.append({'sec':sec,'title':title,'hint_start':idx+1})
    # hints: from hint_start to next item's title start
    for n,it in enumerate(items):
        end=items[n+1]['hint_start']-1 if n+1<len(items) else len(lines)
        h=[];cur=None
        for l in lines[it['hint_start']:end]:
            t=l.strip()
            if not t or re.fullmatch(r'\d+',t) or HDR.match(t): continue
            if t.startswith('•'):
                t=t.lstrip('• ').strip()
                if t: h.append(t)
            elif h: h[-1]+=' '+t
        # drop trailing pieces that are next title
        nt=items[n+1]['title'] if n+1<len(items) else ''
        if nt and h and nt[:25] in h[-1]: h[-1]=h[-1][:h[-1].find(nt[:25])].strip()
        it['hints']=[x for x in h if x]
    out[f]=items
json.dump(out,open('items.json','w'),indent=1,ensure_ascii=False)
for f in out:
    print('==',f,len(out[f]))
    for k,it in enumerate(out[f]): print(k,it['sec'][:12],'|',it['title'][:110])
