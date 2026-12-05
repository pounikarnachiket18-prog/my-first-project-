exec(open('render_full.py').read())
DROP={('r1',18),('r1',65),('r1',5),('r1',19),('r1',20),('r1',21),('r1',23),('r1',35),('r1',45),('r1',53),('r1',54),('r1',55),('r1',74),('r1',77),('r1',85),('r1',86),
      ('r2',1),('r2',3),('r2',9),('r2',13),('r2',15),('r2',18),('r2',20),('r2',24),('r2',25),('r2',29),('r2',39),('r2',40),('r2',50),('r2',51),('r2',53),('r2',54),('r2',55),('r2',57),('r2',58),('r2',75),('r2',78),('r2',84),('r2',85)}
SKIP=re.compile(r'^(What|Purpose|Objective|Significance|Key Function|Function|Benefit|Features?|Focus(?: Areas)?|Framework|Overview|Mission|Aim|Goal|Category|Indicators|Reference Year|Fieldwork|Functioning)\b',re.I)
PRI=re.compile(r'\d|Who|Whom|Laureate|Winner|Venue|Where|Host|Theme|Chair|Appointed|Successor|Succeed|Partner|Acquirer|Rank|Location|Edition|Launched|Released|Organis|Participat|Country|State|Name',re.I)
def short(h,n=120):
  h=re.sub(r'\s+',' ',h).strip()
  h=re.sub(r'\s+Other Appointments:?.*$','',h)
  h=re.sub(r'\s+(o|in|of|the|and|to|from)$','',h)
  h=re.sub(r'\s+Applicable$','',h)
  if len(h)<=n: return h
  c=h[:n].rsplit(' ',1)[0].rstrip(',;:–-')
  return c+'…'
def brief_points(it):
  hs=[]
  for h in it['hints']:
    h=re.sub(r'\s*News_\d+:?\s*',' ',h).strip()
    if not h: continue
    if hs and ':' not in h and '?' not in h and len(h.split())<4: hs[-1]+=' '+h
    else: hs.extend(lsplit(h))
  hs=tidy(hs)
  hs=[re.sub(r'^([A-Z][\w ]{1,20})\?\s*',r'\1: ',h) for h in hs]
  hs=[h for h in hs if not re.search(r'Exam Hint',h)]
  main=[h for h in hs if not SKIP.match(h)]
  seen=set();cut=[]
  for h in main:
    m=re.match(r'([A-Za-z0-9 /]{2,30}):',h); lab=m.group(1).strip().lower() if m else None
    if lab and lab in seen and lab not in ('note',): break
    if lab: seen.add(lab)
    cut.append(h)
  main=cut
  scored=sorted(range(len(main)),key=lambda i:(0 if PRI.search(main[i]) else 1,i))[:5]
  pts=[short(main[i]) for i in sorted(scored)]
  if not pts and hs: pts=[short(hs[0])]
  return pts
TC2={1:('#FF1744','#FFE3E8','TIER 1 · MUST STUDY · Banking, Finance & Economy'),2:('#FF6D00','#FFF0E0','TIER 2 · VERY IMPORTANT · Misc GA'),3:('#2962FF','#E3ECFF','TIER 3 · IMPORTANT · Schemes & Reports (selected)')}
css2=css+'''
.cols{column-count:2;column-gap:14px}
.card{break-inside:avoid;border:2.5px solid;border-radius:6px;margin:0 0 9px;overflow:hidden}
.ct{font-weight:bold;font-size:10pt;padding:4px 8px;line-height:1.3}
.cb{padding:3px 8px 5px 8px;font-size:9.4pt;line-height:1.42}
.cb ul{margin:0;padding-left:15px}.cb li{margin:1px 0}
.wk{font-size:7.5pt;color:#fff;padding:0 8px;font-weight:bold}
.tier{page-break-before:auto;margin-top:6px}
.st{background:#B9F6CA;font-weight:bold;font-size:8.6pt;padding:2px 6px;margin-top:3px;border-left:4px solid #00C853}
'''
cnt2={};H=[f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>October 2026 CA – Quick Revision</title><style>{css2}</style></head><body>']
body=[]
for t in (1,2,3):
  items=[(f,k) for f,k in order[t] if (f,k) not in DROP]; cnt2[t]=len(items)
  col,bg,name=TC2[t]
  body.append(f'<div class="tier" style="background:{col};{"page-break-before:always" if t>1 else ""}">{E(name)} · {len(items)} items</div><div class="cols">')
  for n,(f,k) in enumerate(items,1):
    it=d[f][k]; ents=entities(it['hints'])
    pts=''.join(f'<li>{fmt_point(p,ents)}</li>' for p in brief_points(it))
    st=note.get((f,k))
    stx=f'<div class="st">📌 {E(st.split(":",1)[-1].strip() if st.startswith("Static link") else st)}</div>' if st else ''
    body.append(f'<div class="card" style="border-color:{col}"><div class="ct" style="background:{bg}">{t}.{n} {hl(it["title"],ents)}</div><div class="wk" style="background:{col}">{"W1 · Oct 1–8" if f=="r1" else "W2 · Oct 9–16"}</div><div class="cb"><ul>{pts}</ul>{stx}</div></div>')
  body.append('</div>')
tot=sum(cnt2.values())
H.append(f'''<h1>October 2026 CA — Quick Revision</h1>
<div class="sub"><b>RBI Grade A (General) · Exam 18 Jan 2027</b> · Weeks 1–2 (Oct 1–16) · <b>{tot} exam-relevant items</b>, cut down from 207. Routine MoUs, corporate deals, state news, product launches and minor portals have been removed.</div>
<div class="legend"><span class="nm">Yellow</span> numbers &amp; amounts &nbsp; <span class="dt">Cyan</span> dates &nbsp; <span class="en">Pink</span> names, places, themes &nbsp; <span style="background:#B9F6CA;padding:0 4px"><b>📌 Green</b></span> = static topic to revise with it<br>
<b>How to retain it:</b> Day 1, read Tier 1 + Tier 2 · Day 2, cover the facts and recall them from the title · Day 4 and Day 7, re-read only the highlights · then take the 40-question practice test.</div>
<h2 style="color:#D50000;font-size:13pt;margin:8px 0 4px">⭐ 1-minute cheat sheet</h2>
<table style="width:100%;font-size:9.4pt">
<tr><td style="background:#FFE3E8;width:24%"><b>RBI MPC (Oct)</b></td><td>Repo <span class="nm">5.50%</span> (+25 bps) · SDF <span class="nm">5.25%</span> · MSF/Bank rate <span class="nm">5.75%</span> · CRR <span class="nm">3%</span> · SLR <span class="nm">18%</span> · Stance: calibrated tightening · GDP FY27 <span class="nm">7.1%</span> · CPI FY27 <span class="nm">5.2%</span></td></tr>
<tr><td style="background:#FFE3E8"><b>FY27 GDP forecasts</b></td><td>RBI <span class="nm">7.1%</span> · World Bank <span class="nm">7.1%</span> · IMF <span class="nm">7.0%</span> · Fitch-BMI <span class="nm">7.5%</span> · UNCTAD <span class="nm">7.3%</span> (2026) · MoF Q2 <span class="nm">7.3%</span></td></tr>
<tr><td style="background:#FFE3E8"><b>Small savings Q3 FY27</b></td><td>SSY/SCSS <span class="nm">8.2%</span> · NSC <span class="nm">7.7%</span> · KVP <span class="nm">7.5%</span> (<span class="nm">115 months</span>) · PPF <span class="nm">7.1%</span> · MIS <span class="nm">7.4%</span> · Savings <span class="nm">4%</span> · unchanged for the <span class="nm">11th</span> quarter in a row</td></tr>
<tr><td style="background:#FFF0E0"><b>Nobel 2026</b></td><td>Medicine: <span class="en">Deisseroth, Hegemann, Nagel</span> · Physics: <span class="en">Francis Halzen</span> · Chemistry: <span class="en">Kagan &amp; Soai</span> · Literature: <span class="en">Anne Carson</span> · Peace: <span class="en">Navi Pillay</span> · Economics: <span class="en">Robert E. Hall &amp; Michael Woodford</span></td></tr>
<tr><td style="background:#FFF0E0"><b>Defence exercises</b></td><td>Mountain Guardian (<span class="en">UAE</span>, Chaubatia) · AIME-2026 (<span class="en">ASEAN</span>, Subic Bay) · KONKAN-26 (<span class="en">UK</span>, Plymouth) · IBSAMAR IX (<span class="en">Brazil, S. Africa</span>) · SAREX-2026 (Coast Guard, Odisha)</td></tr></table>
''')
H+=body; H.append('<p style="font-size:8.5pt;color:#555">Facts as printed in the AffairsCloud weekly PDFs. For the full articles, see October_2026_CA_Full_Notes_Highlighted.pdf.</p></body></html>')
open('brief.html','w').write(''.join(H)); print(cnt2,tot)
