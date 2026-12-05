import json,re,html
exec(open('build.py').read().split("T={")[0])
src=open('build.py').read()
T=eval(src[src.index("T={"):src.index("note={")].split('=',1)[1])
note=eval(src[src.index("note={"):src.index("tiers={")].split('=',1)[1])
top=eval(re.search(r"top=(\[.*?\])\n",src).group(1))
arts={tuple([k.split('|')[0],int(k.split('|')[1])]):v for k,v in json.load(open('arts.json')).items()}
E=html.escape
LAB=set()
for f in d:
  for it in d[f]:
    for h in it['hints']:
      m=re.match(r'^([A-Z][\w &/()’\'-]{1,32}?)\s?[?:]\s',h)
      if m: LAB.add(m.group(1).strip())
for v in arts.values():
  for p in v.split('•'):
    m=re.match(r'^\s*([A-Z][\w &/()’\'-]{1,32}?):\s',p)
    if m: LAB.add(m.group(1).strip())
LAB={l for l in LAB if len(l)>=3 and l not in ('In','On','The')}
LABRE=re.compile(r'\s(?=(?:20\d\d\s(?=Theme|Key|Global|Observance))?(?:(?:First|Global|Key|Top|Indian|India|Other|Official|New|Total|Next|Major)\s){0,2}(?:'+'|'.join(re.escape(l) for l in sorted(LAB,key=len,reverse=True))+r')\s?[?:]\s)')
PRE=r'(?:\d{4}|First|Global|Key|Top Indian|Top|Other|Official|India|Indian)'
def tidy(lst):
  out=[]
  for x in lst:
    x=x.strip()
    if not x: continue
    if out and re.fullmatch(PRE+r'(?:\s'+PRE+r')?',out[-1]): x=out.pop()+' '+x
    m=re.search(r'\s('+PRE+r'(?:\s'+PRE+r')?)$',out[-1]) if out else None
    if m and re.search(r'\d{4}',m.group(1)) and not re.search(r'\d{4}\s\d{4}$',out[-1]): m=None
    if m and re.match(r'^[A-Z][\w &/()’\'-]{1,32}?\s?[?:]\s',x):
      out[-1]=out[-1][:m.start()].rstrip(); x=m.group(1)+' '+x
    out.append(x)
  if out and re.fullmatch(PRE+r'(?:\s'+PRE+r')?',out[-1]): out.pop()
  return out
def lsplit(x):
  if len(x)<110: return [x.strip()]
  ys=[y.strip() for y in LABRE.split(x) if y.strip()]
  out=[]
  for y in ys:
    if out and re.fullmatch(r'20\d\d|First|Global|Key|Top|Other|Official',out[-1]): out[-1]+=' '+y
    else: out.append(y)
  return out
def tier(f,k):
  for t in (1,2,3):
    if k in T[f][t]: return t
  return 4
order={1:[],2:[],3:[],4:[]}
for f,k in top: order[1].append((f,k))
for f in ('r1','r2'):
  for k in range(len(d[f])):
    if (f,k) not in top: order[tier(f,k)].append((f,k))
MON='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
NUM=re.compile(r'(?:(?<![A-Za-z])(?:Rs\.?|₹|INR|USD|US\$|\$|EUR|€)\s?[\d,]+(?:\.\d+)?(?:\s?(?:lakh crore|crore|lakh|million|billion|trillion|Cr|cr|Mn|mn|Bn|bn))?)|(?:\b\d[\d,]*(?:\.\d+)?\s?(?:%|per cent|bps|basis points|lakh crore|crore|lakh|million|billion|trillion|Cr\b|Mn\b|MW|GW|km|kN|hectares|medals|months|years|levels|hrs|hours|days|members|states|sites|personnel|languages|nations|countries|districts|units|teams|ft|feet|metres|tonnes))|(?:\b\d+(?:st|nd|rd|th)\b)')
DATE=re.compile(rf'\b\d{{1,2}}(?:\s?(?:–|-|to)\s?\d{{1,2}})?\s{MON}(?:,?\s\d{{4}})?|\b{MON}\s\d{{1,2}}(?:\s?(?:–|-|to)\s?\d{{1,2}})?,?\s?\d{{4}}|\b{MON}\s\d{{4}}')
KEYS=re.compile(r'^(Who\??|By Whom\??|Laureates?|Winner(?: Name)?|Appointed By|Chaired by|Chairmanship|Venue|Where\??|Host(?: City| Nation)?|Held at|Location|Partners?|Entities(?: Involved)?|Launched by|Organised by|Organiser|Participating (?:Countries|Navies)|Acquirer|Successor|Succeeds?|Succeeded|Banking Partner|Released by|Announced by|Developed By|Delivered (?:by|To)|Built by|Agency|Award|Name of Product|State|Name of UT|Indian Naval Ship|Participants \(India\)|Recipients|Co-[Oo]rganizers|Inaugurated by|Notified by|Removed by|Approved by|Theme(?: 2026)?|2026 Theme|Edition|Event|Report|Scheme|Act|Laureate|Indian Representative|Represented India|Book Focus|Authors|Launched By|Successor|Regulator|Digital Currency)\s*:\s*(.+)$',re.I)
def entities(hints):
  out=set()
  for h in hints:
    m=KEYS.match(h)
    if not m: continue
    v=re.split(r'\s(?=[A-Z][\w ]{1,25}:\s)',m.group(2))[0]
    if 'theme' in m.group(1).lower():
      th=m.group(2).strip(' .“”"\'‘’')
      th=re.split(r'[”"]',th)[0].strip()
      if len(th)>=4: out.add(th)
      continue
    for part in re.split(r',|;|\s&\s|\sand\s|\(|\)',v):
      p=part.strip(' .“”"\'‘’o')
      if 4<=len(p)<=60 and not re.fullmatch(r'[\d\s.,%-]+',p) and p[0].isupper() and (' ' in p or len(p)>=7 or p.isupper()): out.add(p)
      for run in re.findall(r'(?:[A-Z][\w’\'.-]+(?:\s(?:of|de|the|&|and)\s|\s)){1,5}[A-Z][\w’\'.-]+',p):
        if len(run)>=6: out.add(run.strip())
  STOP={'Union Minister','Ministry of','Government of India','The','India','RBI','New Delhi'}
  out={o for o in out if o not in STOP and not o.lower().startswith(('chaired','approved','launched','by ','the '))}
  return sorted(out,key=len,reverse=True)
def hl(text,ents):
  spans=[]
  for e in ents:
    for m in re.finditer(re.escape(e),text): spans.append((m.start(),m.end(),'en'))
  for m in DATE.finditer(text): spans.append((m.start(),m.end(),'dt'))
  for m in NUM.finditer(text): spans.append((m.start(),m.end(),'nm'))
  spans.sort(key=lambda s:(s[0],-(s[1]-s[0])))
  res=[];cur=0
  for a,b,c in spans:
    if a<cur: continue
    res.append(E(text[cur:a])); res.append(f'<span class="{c}">{E(text[a:b])}</span>'); cur=b
  res.append(E(text[cur:])); return ''.join(res)
def fmt_point(p,ents):
  m=re.match(r'^((?:20\d\d\s)?[A-Z][\w &/()’\'.,-]{1,45}?)\s*:\s+(.*)$',p)
  if m: return f'<b class="lbl">{E(m.group(1))}:</b> '+hl(m.group(2),ents)
  return hl(p,ents)
SAV=[('Post Office Savings Deposit','4.0%'),('1-Year Time Deposit','6.9%'),('2-Year Time Deposit','7.0%'),('3-Year Time Deposit','7.1%'),('5-Year Time Deposit','7.5%'),('5-Year Recurring Deposit','6.7%'),('Kisan Vikas Patra (115 months)','7.5%'),('Public Provident Fund (PPF)','7.1%'),('Sukanya Samriddhi Yojana (SSY)','8.2%'),('National Savings Certificate (NSC)','7.7%'),('Senior Citizens’ Savings Scheme (SCSS)','8.2%'),('Monthly Income Scheme (MIS)','7.4%'),('Mahila Samman Savings Certificate','7.5%')]
def article_html(f,k,ents):
  a=arts.get((f,k),'')
  if (f,k)==('r1',8):
    a=a.split('Interest Rates on Small Savings')[0]
    extra='<table class="sav"><tr><th>Scheme</th><th>Rate (Oct–Dec 2026)</th></tr>'+''.join(f'<tr><td>{E(x)}</td><td><span class="nm">{y}</span></td></tr>' for x,y in SAV)+'</table>'
  else: extra=''
  a=re.sub(r'\s*•\s*•\s*',' • ',a)
  parts=[p.strip() for p in re.split(r'\s*•\s*',a) if p.strip()]
  sp=[parts[0]] if parts else []
  for p in parts[1:]:
    sp+= lsplit(p)
  parts=tidy(sp)
  if not parts: return extra
  lead=f'<p class="lead">{hl(parts[0],ents)}</p>'
  pts=''.join(f'<li>{fmt_point(p,ents)}</li>' for p in parts[1:])
  return lead+(f'<ul class="pts">{pts}</ul>' if pts else '')+extra
TC={1:('#FF1744','#FFE3E8','TIER 1 · MUST STUDY · Banking, Finance & Economy','Highest weight in the strategy. Read every line, learn every highlighted number, and revise it 3 times.'),
    2:('#FF6D00','#FFF0E0','TIER 2 · VERY IMPORTANT · Miscellaneous GA','High weight: awards, appointments, defence, summits, sports, obituaries, books, important days. Learn who, what, where and which edition.'),
    3:('#2962FF','#E3ECFF','TIER 3 · IMPORTANT · Schemes, Reports & Indices, RBI Notifications','Lower weight, but still 5–8 questions in the exam. Learn the highlighted facts.'),
    4:('#AA00FF','#F3E5FF','TIER 4 · LEAST IMPORTANT · MoUs, Corporate Deals, State News','Read once, and revise only if you have time.')}
wk={'r1':'Week 1 · Oct 1–8','r2':'Week 2 · Oct 9–16'}
css='''
@page{size:A4;margin:12mm 11mm 14mm 11mm}
body{font-family:"DejaVu Sans",Arial,sans-serif;font-size:10.8pt;line-height:1.55;color:#111;margin:0}
h1{font-size:22pt;color:#D50000;margin:0 0 4px}
.sub{font-size:10.5pt;color:#333;margin-bottom:10px}
.legend{border:3px solid #000;padding:8px 12px;margin:10px 0;font-size:10.5pt}
.nm{background:#FFFF00;font-weight:bold;padding:0 2px;border-radius:2px}
.dt{background:#00E5FF;font-weight:bold;padding:0 2px;border-radius:2px}
.en{background:#FF80F2;font-weight:bold;padding:0 2px;border-radius:2px}
.tier{color:#fff;font-size:15pt;font-weight:bold;padding:12px 14px;margin:0 0 4px;page-break-before:always}
.tdesc{font-size:10.5pt;padding:7px 12px;margin:0 0 12px;font-weight:bold}
.item{margin:0 0 16px;border:2.5px solid;border-radius:6px;overflow:hidden}
.ititle{padding:8px 12px;font-size:12.6pt;font-weight:bold;color:#000}
.imeta{font-size:8.8pt;font-weight:bold;color:#fff;padding:2px 12px}
.ibody{padding:8px 14px 10px}
.lead{margin:2px 0 6px}
.pts{margin:0 0 6px;padding-left:20px} .pts li{margin:3px 0}
.lbl{color:#C51162}
.facts{background:#FFFDE7;border:2.5px dashed #FFAB00;border-radius:5px;padding:6px 10px 6px 10px;margin-top:8px;page-break-inside:avoid}
.facts .fh{font-weight:bold;color:#E65100;font-size:10.8pt;margin-bottom:2px}
.facts ul{margin:0;padding-left:18px} .facts li{margin:1px 0;font-size:10.2pt}
.static{background:#B9F6CA;border-left:6px solid #00C853;padding:5px 10px;margin-top:8px;font-weight:bold;font-size:10pt}
table{border-collapse:collapse;margin:6px 0} th,td{border:1.5px solid #555;padding:3px 9px} th{background:#FFD600}
.sav{width:70%}
.toc td{padding:4px 8px} 
'''
H=[f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>October 2026 Current Affairs – Full Notes for RBI Grade A</title><style>{css}</style></head><body>']
cnt={t:len(v) for t,v in order.items()}
H.append(f'''<h1>October 2026 Current Affairs — Full Notes</h1>
<div class="sub"><b>For RBI Grade A (General) · Exam 18 January 2027</b><br>Covers both PDFs: Week 1 (Oct 1–8) and Week 2 (Oct 9–16), {sum(cnt.values())} news items in full detail, ranked from most to least important using the EduTap RBI Grade A strategy.</div>
<div class="legend"><b>HOW TO READ THE COLOURS</b><br>
<span class="nm">Yellow</span> = numbers, amounts, percentages, editions (examiners love these) &nbsp;
<span class="dt">Cyan</span> = dates &nbsp; <span class="en">Pink</span> = key names: who, where, winners, partners, themes<br>
<span style="background:#FFFDE7;border:2px dashed #FFAB00;padding:0 4px"><b style="color:#E65100">⚡ Must-remember facts</b></span> box = the exam-ready summary of each news item &nbsp;
<span style="background:#B9F6CA;border-left:5px solid #00C853;padding:0 5px"><b>Static link</b></span> = the static topic to revise alongside it</div>
<table class="toc"><tr><th>Section</th><th>Items</th><th>How to study</th></tr>
<tr><td style="background:#FF1744;color:#fff"><b>Tier 1 · Must study</b></td><td>{cnt[1]}</td><td>Every line + every highlight. Revise 3×.</td></tr>
<tr><td style="background:#FF6D00;color:#fff"><b>Tier 2 · Very important</b></td><td>{cnt[2]}</td><td>Who / what / where / edition.</td></tr>
<tr><td style="background:#2962FF;color:#fff"><b>Tier 3 · Important</b></td><td>{cnt[3]}</td><td>Highlighted facts and the facts box.</td></tr>
<tr><td style="background:#AA00FF;color:#fff"><b>Tier 4 · Least important</b></td><td>{cnt[4]}</td><td>Read once.</td></tr></table>
<p style="font-size:9pt;color:#444">Content comes from the AffairsCloud weekly PDFs you provided, reorganised and highlighted for personal study. Check key numbers against official sources (rbi.org.in, PIB).</p>''')
for t in (1,2,3,4):
  col,bg,name,desc=TC[t]
  H.append(f'<div class="tier" style="background:{col}">{E(name)} · {cnt[t]} items</div><div class="tdesc" style="background:{bg};color:{col}">{E(desc)}</div>')
  for n,(f,k) in enumerate(order[t],1):
    it=d[f][k]; ents=entities(it['hints'])
    hs=[]
    for h in it['hints']:
      h=re.sub(r'\s*News_\d+:?\s*',' ',h).strip()
      if not h: continue
      if hs and ':' not in h and '?' not in h and len(h.split())<4: hs[-1]+=' '+h
      else: hs.extend(lsplit(h))
    m2=[]
    for h in hs:
      if m2 and ':' not in h and '?' not in h and len(h.split())<4: m2[-1]+=' '+h
      else: m2.append(h)
    hs=tidy(m2)
    facts=''.join(f'<li>{fmt_point(h.replace("?",":",1) if re.match(r"^[A-Z][\w ]{1,20}\?",h) else h,ents)}</li>' for h in hs)
    st=note.get((f,k))
    H.append(f'''<div class="item" style="border-color:{col}"><div class="ititle" style="background:{bg}">{t}.{n} &nbsp;{E(it["title"])}</div>
<div class="imeta" style="background:{col}">{wk[f]} · {E((it["sec"] or "").title())}</div>
<div class="ibody">{article_html(f,k,ents)}
<div class="facts"><div class="fh">⚡ Must-remember facts</div><ul>{facts}</ul></div>
{f'<div class="static">📌 {E(st)}</div>' if st else ''}</div></div>''')
H.append('</body></html>')
open('full.html','w').write(''.join(H)); print(cnt)
