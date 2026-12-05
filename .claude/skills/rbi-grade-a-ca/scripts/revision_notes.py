exec(open('simple.py').read())
exec(open('bg.py').read())
exec(open('orgs.py').read())

def org_html(fk,small=False):
  ks=ITEM_ORGS.get(fk)
  if not ks: return ''
  rows=[]
  for x in ks:
    nm,hq,hd,ex=ORG[x]
    bits=[f'<b>{nm}</b>']
    if hq: bits.append(f'HQ: <b>{hq}</b>')
    if hd: bits.append(hd)
    if ex and not small: bits.append(ex)
    rows.append('<li>'+' · '.join(bits)+'</li>')
  return f'<div class="org"><div class="fh">🏛️ Organisations: HQ &amp; heads</div><ul>{"".join(rows)}</ul></div>'
def scheme_html(fk):
  b=SCHEME.get(fk)
  return f'<div class="sch"><div class="fh">📘 Scheme background</div><ul>{"".join(f"<li>{x}</li>" for x in b)}</ul></div>' if b else ''

css3=css2+'''
body{font-size:11.2pt}
.item{margin:0 0 14px;border:1px solid #D0D0D0 !important;border-radius:5px;overflow:hidden;background:#fff}
.ititle{background:#F4F4F4 !important;padding:8px 12px;font-size:12.8pt;font-weight:bold;color:#111}
.imeta{background:none !important;color:#888 !important;font-size:8.5pt;font-weight:normal;padding:0 12px}
.ibody{padding:6px 14px 10px}
.facts{background:#FFFDF0 !important;border:1px solid #E6DFA8 !important;border-radius:4px;padding:6px 10px;margin-top:8px}
.facts .fh{color:#333 !important;font-weight:bold;font-size:10.8pt}
.facts li{font-size:10.8pt !important}
.bg{background:#F7F7F7;border-left:4px solid #9E9E9E;border-radius:3px;padding:6px 10px;margin-top:8px;font-size:10.6pt;line-height:1.5}
.bg .fh{font-weight:bold;color:#333;margin-bottom:2px}
.bg ul{margin:0;padding-left:18px} .bg li{margin:2px 0}
.org{background:#FFFFFF;border:1px solid #CFD8DC;border-left:4px solid #607D8B;border-radius:3px;padding:5px 10px;margin-top:8px;font-size:10.4pt}
.org .fh,.sch .fh{font-weight:bold;color:#333;margin-bottom:2px}
.org ul,.sch ul{margin:0;padding-left:17px} .org li,.sch li{margin:1px 0}
.cb .org,.cb .sch{font-size:9.6pt;padding:3px 7px;margin:5px 0 2px}
.sch{background:#F7F7F7;border-left:4px solid #9E9E9E;border-radius:3px;padding:5px 10px;margin-top:6px}
.cb{font-size:10.6pt !important;line-height:1.5}
.ct{font-size:11pt !important}
.st{font-size:9.6pt !important}
.facts,.bg{page-break-inside:auto !important} li{break-inside:avoid}
table.sav td,table.sav th{border:1px solid #ccc !important} th{background:#F4F4F4 !important}
.tsub{font-size:10.5pt;color:#444;margin:2px 0 10px}
'''
def facts_list(it,ents):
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
  hs=[h for h in tidy(m2) if not re.search('Exam Hint',h)]
  return ''.join(f'<li>{fmt_point(h.replace("?",":",1) if re.match(r"^[A-Z][\w ]{1,20}\?",h) else h,ents)}</li>' for h in hs)
cheat=open('simple.html').read()
cheat=cheat[cheat.index('<h2'):cheat.index('</table>')+8]
O=[f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>October 2026 CA – Revision Notes</title><style>{css3}</style></head><body>']
items={t:[(f,k) for f,k in order[t] if (f,k) not in DROP] for t in (1,2,3)}
O.append(f'''<h1>October 2026 CA — Revision Notes</h1>
<div class="sub"><b>RBI Grade A (General) · Exam 18 Jan 2027</b> · Weeks 1–2 (Oct 1–16) · {sum(len(v) for v in items.values())} exam-relevant items out of 207 (MoUs, company deals, state news and product launches removed).</div>
<div class="legend"><b>Tier 1 (Banking, Finance &amp; Economy)</b>: full news + all facts + <b>background</b> you need for the question. &nbsp;<b>Tiers 2–3</b>: short cards only.<br>
<span class="nm">Yellow</span> = numbers to memorise · <b>Bold</b> = names, places, dates, themes<br>
<b>How to revise:</b> Day 1 read everything · Day 2 recall Tier 1 from the titles · Day 4 &amp; Day 7 read only the yellow and the background boxes.</div>
{cheat}''')
O.append(f'<div class="tier" style="page-break-before:always">TIER 1 · MUST STUDY · Banking, Finance &amp; Economy · {len(items[1])} items</div><div class="tsub">Full news, every fact, and background. Expect most finance questions to come from here.</div>')
for n,(f,k) in enumerate(items[1],1):
  it=d[f][k]; ents=entities(it['hints'])
  bg=BG.get((f,k))
  if not bg and note.get((f,k)): bg=[E(note[(f,k)].split(':',1)[-1].strip())]
  bgh=f'<div class="bg"><div class="fh">📘 Background (static GA)</div><ul>{"".join(f"<li>{x}</li>" for x in bg)}</ul></div>' if bg else ''
  O.append(f'''<div class="item"><div class="ititle">1.{n} &nbsp;{E(it["title"])}</div><div class="imeta">{"Week 1 · Oct 1–8" if f=="r1" else "Week 2 · Oct 9–16"}</div>
<div class="ibody">{article_html(f,k,ents)}<div class="facts"><div class="fh">⚡ Must-remember facts</div><ul>{facts_list(it,ents)}</ul></div>{org_html((f,k))}{bgh}</div></div>''')
names={2:'TIER 2 · VERY IMPORTANT · Misc GA (brief)',3:'TIER 3 · IMPORTANT · Schemes &amp; Reports (brief)'}
for t in (2,3):
  O.append(f'<div class="tier" style="page-break-before:always">{names[t]} · {len(items[t])} items</div><div class="tsub">Only the facts likely to be asked.</div><div class="cols">')
  for n,(f,k) in enumerate(items[t],1):
    it=d[f][k]; ents=entities(it['hints'])
    pts=''.join(f'<li>{fmt_point(p,ents)}</li>' for p in brief_points(it))
    O.append(f'<div class="card"><div class="ct">{t}.{n} {hl(it["title"],ents)}</div><div class="wk">{"W1 · Oct 1–8" if f=="r1" else "W2 · Oct 9–16"}</div><div class="cb"><ul>{pts}</ul>{org_html((f,k),True)}{scheme_html((f,k))}</div></div>')
  O.append('</div>')
O.append('<p style="font-size:8.5pt;color:#666">News facts as printed in the AffairsCloud weekly PDFs; background, organisation HQs and heads are standard static GA; heads are as of mid-2026, so check any change after that. Cross-check key numbers with rbi.org.in and PIB.</p></body></html>')
open('v3.html','w').write(''.join(O))
