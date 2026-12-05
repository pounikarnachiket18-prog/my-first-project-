import json,html,re
d=json.load(open('ca/items.json'))
fix={('r1',19):'NRIDA & IIM Kolkata Sign MoU for 4-Year Impact Assessment of PMGSY-IV & PM-JANMAN Rural Roads',
     ('r1',60):'Tata Projects & MDS Aero Support (Canada) Sign MoU for Aero-Engine Testing Facilities in India',
     ('r1',94):'International Coffee Day 2026 – October 1',
     ('r2',6):'Philip Morris India & Litterati Collaborate to Address Littering Through Evidence-Based Solutions',
     ('r2',33):'TDB-DST & Peptris Technologies Sign Agreement under RDI for AI-driven Drug Development',
     ('r2',42):'EAM Dr S. Jaishankar Visits Ghana, Côte d’Ivoire and Ethiopia (Oct 6–10, 2026)'}
for (f,k),t in fix.items(): d[f][k]['title']=t
# strip stray title text glued to the end of hints
for f in d:
  for k,it in enumerate(d[f]):
    nxt=d[f][k+1]['title'] if k+1<len(d[f]) else ''
    it['hints']=[re.sub(r'\s*Exam Hints:?$','',h).strip() for h in it['hints']]
    if nxt and it['hints']:
      for w in (nxt[:20],):
        p=it['hints'][-1].find(w)
        if p>0: it['hints'][-1]=it['hints'][-1][:p].strip()
T={'r1':{1:[0,7,8,15,16,24,39,50,51,52,56,57,59,61,63,71,72],
         2:[1,2,3,5,12,18,33,41,42,44,46,48,49,65,66,67,68,70,73,75,80,82,84,87,88,89]+list(range(90,100)),
         3:[9,10,11,17,19,20,21,23,25,26,27,28,31,32,35,38,40,43,45,47,53,54,55,58,74,76,77,81,85,86]},
   'r2':{1:[17,36,47,48,49,52,56,59,63,64,65,77],
         2:[2,4,7,16,22,23,28,32,41,42,44,45,46,67,68,69,70,71,72,73,74,76,78,79,80,81,82,83,86,87,88,89,90,91,92]+list(range(93,101)),
         3:[0,1,3,5,8,9,13,15,18,20,21,24,25,27,29,30,34,39,40,43,50,51,53,54,55,57,58,75,84,85]}}
note={('r2',47):'Static link: repo, SDF, MSF, CRR/SLR, MPC (6 members, RBI Act Sec 45ZB), inflation target 4% ±2%. Expect 2–3 questions from this one item.',
      ('r2',48):'Static link: payments banks (2014 Nachiket Mor Committee), Second Schedule of the RBI Act (scheduled banks), licence cancellation under BR Act Sec 22.',
      ('r2',77):'Static link: disinvestment and strategic sale, DIPAM, IDBI Bank history (LIC as promoter).',
      ('r2',17):'Static link: GST Council, Article 279A (101st Amendment), chaired by the Union Finance Minister.',
      ('r2',36):'Static link: the GST Council and its committees.',
      ('r2',49):'Static link: SEBI (1992 Act), credit rating agencies, debt market basics.',
      ('r2',56):'Static link: SEBI regulations, IPO process.',
      ('r2',52):'Static link: FEMA 1999, forex reserves, the RBI as forex manager.',
      ('r1',8):'Static link: small savings schemes (NSC, PPF, SSY, SCSS, KVP); rates are reset every quarter by DEA, Ministry of Finance.',
      ('r1',7):'Static link: MSP, CACP (fixes MSP recommendations), the 1.5× cost-of-production rule, PSS/PM-AASHA.',
      ('r1',52):'Static link: CBDC (e₹-R / e₹-W, pilot since 2022), programmable money.',
      ('r1',51):'Static link: card networks (Visa, Mastercard, RuPay), digital payments.',
      ('r1',56):'Static link: PFRDA (2013 Act), NPS, pension fund managers.',
      ('r1',59):'Static link: SEBI investor-awareness initiatives.',
      ('r1',61):'Remember the GDP numbers in a table with the WB, IMF, RBI and other forecasts.',
      ('r1',63):'Make a table of all FY27 GDP forecasts: WB 7.1%, IMF 7%, RBI 7.1%, Fitch-BMI 7.5%, UNCTAD 7.3%, MoF Q2 7.3%.',
      ('r1',57):'Static link: NABARD (1982), social and green bonds.',
      ('r1',71):'Static link: the RBI approves MD & CEO appointments in private banks (BR Act Sec 35B).',
      ('r1',15):'Static link: windfall tax, Special Additional Excise Duty (SAED).',
      ('r1',16):'Static link: RoDTEP (replaced MEIS, WTO-compliant), RoSCTL for textiles.',
      ('r1',39):'Static link: AIFs (SEBI-regulated), MSME financing.',
      ('r1',24):'Static link: the Annual Survey of Industries (MoSPI/NSO), GVA vs GDP.',
      ('r1',0):'Static link: MoSPI/NSO, IIP vs the new Index of Services Production.'}
tiers={1:('TIER 1 · MUST STUDY — Banking, Finance & Economy','#b71c1c',
 'The video ranks this as <b>high weight</b>: RBI, SEBI, IRDAI and PFRDA regulatory changes, Ministry of Finance news, monetary policy and economic data. Learn every number here and revise it 3 times. It also ties into the static banking awareness you are studying.'),
 2:('TIER 2 · VERY IMPORTANT — Miscellaneous GA','#e65100',
 'The video also ranks this as <b>high weight</b>: awards, appointments, defence and military exercises, summits and visits, sports, obituaries, books, important days, environment and heritage. Learn the who, what and where.'),
 3:('TIER 3 · IMPORTANT, BUT LOWER WEIGHT — Schemes, Reports & Indices, RBI Notifications','#1565c0',
 'The video calls this <b>low weight (5–8 questions)</b>, but says not to skip it: in a merit-based exam, 5–8 marks can mean thousands of ranks. Learn the key facts (name, ministry, amount, number) and practise with MCQs.'),
 4:('TIER 4 · LEAST IMPORTANT — Routine MoUs, Corporate Deals, State News, Minor Launches','#455a64',
 'Rarely asked in RBI-level GA. Skim the headline only, if you have time in the last week.')}
wk={'r1':'W1 (Oct 1–8)','r2':'W2 (Oct 9–16)'}
def tier(f,k):
  for t in (1,2,3):
    if k in T[f][t]: return t
  return 4
buckets={1:[],2:[],3:[],4:[]}
top=[('r2',47),('r2',48),('r2',77),('r2',52),('r2',49),('r2',56),('r1',8),('r1',63),('r2',63),('r2',65),('r2',64),('r1',61),('r1',7),('r1',52),('r1',51),('r1',56),('r1',71),('r1',72),('r2',17),('r2',36)]
for f,k in top: buckets[1].append((f,k,d[f][k]))
for f in ('r1','r2'):
  for k,it in enumerate(d[f]):
    if (f,k) in top: continue
    buckets[tier(f,k)].append((f,k,it))
E=html.escape
cnt={t:len(v) for t,v in buckets.items()}; tot=sum(cnt.values())
H=[]
H.append(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>RBI Grade A – October 2026 Current Affairs, Ranked</title><style>
body{{font-family:"DejaVu Sans",Arial,sans-serif;font-size:9.6pt;line-height:1.4;color:#1a1a1a;margin:0}}
h1{{font-size:19pt;color:#0b3d6e;margin:0 0 4px}} h2{{font-size:13pt;color:#0b3d6e;margin:16px 0 6px;border-bottom:1.5px solid #0b3d6e;padding-bottom:3px}}
.sub{{color:#555;font-size:10pt;margin-bottom:10px}}
table{{border-collapse:collapse;width:100%;margin:6px 0;font-size:9pt}} th,td{{border:1px solid #bbb;padding:4px 6px;text-align:left;vertical-align:top}} th{{background:#e8eef5}}
.box{{background:#fff8e1;border-left:4px solid #e0a800;padding:6px 10px;margin:8px 0}}
.tierhead{{color:#fff;padding:8px 12px;margin:18px 0 6px;font-size:12.5pt;font-weight:bold;page-break-after:avoid}}
.tierdesc{{font-size:9.4pt;margin:0 0 8px;padding:6px 10px;background:#f5f5f5}}
.item{{border:1px solid #ddd;border-left-width:5px;padding:5px 9px;margin:0 0 6px;page-break-inside:avoid}}
.item .t{{font-weight:bold;font-size:10pt}} .item .w{{font-size:8pt;color:#777;font-weight:normal}}
.item ul{{margin:3px 0 0 0;padding-left:16px}} .item li{{margin:1px 0}}
.note{{background:#e8f5e9;border-left:3px solid #2e7d32;padding:3px 7px;margin-top:4px;font-size:8.8pt}}
.t4 li{{margin:2px 0}}
.pb{{page-break-before:always}}
</style></head><body>
<h1>RBI Grade A (General) — October 2026 Current Affairs, Ranked by Priority</h1>
<div class="sub">Source: AffairsCloud Weekly CA PDFs, October 2026 Week 1 (Oct 1–8) and Week 2 (Oct 9–16), "Exam Hints" sections · Ranking based on the EduTap RBI Grade A 6-week strategy · Exam: 18 January 2027</div>
<h2>1. The strategy this ranking follows</h2>
<table><tr><th style="width:30%">What the strategy says</th><th>What it means for these two PDFs</th></tr>
<tr><td>GA = 50 questions, counts for merit, negative marking is 1/3</td><td>Every GA mark matters. Learn facts accurately, and don't guess in the exam.</td></tr>
<tr><td>October, November and December (and January to the 10th) are <b>high-priority months</b></td><td>These two PDFs cover the first half of October, which is high priority. Study them properly; don't just skim.</td></tr>
<tr><td><b>High weight:</b> finance and economy CA (RBI, SEBI, IRDAI, PFRDA, MoF, monetary policy), and miscellaneous GA (awards, defence, environment, books, summits, days, obituaries, MoUs, sports)</td><td>These make up <b>Tier 1</b> (finance and economy) and <b>Tier 2</b> (miscellaneous GA).</td></tr>
<tr><td><b>Low weight, but still 5–8 questions:</b> reports, schemes, RBI notifications</td><td>These make up <b>Tier 3</b>. Learn the key facts only.</td></tr>
<tr><td>Static GK and banking awareness are asked alongside CA</td><td>Tier 1 items have a green <b>"Static link"</b> note: revise that static topic together with the news item.</td></tr>
<tr><td>Revise 30 minutes every day; revise October and November CA again in week 5</td><td>Read Tier 1 and 2 now, and again in your Phase B revision (31 Dec / 2 Jan in your plan).</td></tr></table>
<h2>2. How the {tot} news items break down</h2>
<table><tr><th>Tier</th><th>Priority</th><th>Items</th><th>How to study</th><th>Time (both PDFs)</th></tr>
<tr><td style="color:#b71c1c"><b>Tier 1</b></td><td>Must study: banking, finance &amp; economy</td><td>{cnt[1]}</td><td>Read every hint and learn every number. Make a one-page table of rates and GDP forecasts.</td><td>~1.5 h</td></tr>
<tr><td style="color:#e65100"><b>Tier 2</b></td><td>Very important: miscellaneous GA</td><td>{cnt[2]}</td><td>Who, what, where, which edition. Make flashcards for awards, appointments and exercises.</td><td>~1.5 h</td></tr>
<tr><td style="color:#1565c0"><b>Tier 3</b></td><td>Important, lower weight: schemes, reports, RBI notifications</td><td>{cnt[3]}</td><td>Name, ministry, amount and one key number. Revise with MCQs.</td><td>~1 h</td></tr>
<tr><td style="color:#455a64"><b>Tier 4</b></td><td>Least important: MoUs, corporate deals, state news</td><td>{cnt[4]}</td><td>Headline only. Skip if short of time.</td><td>~15 min</td></tr></table>
<div class="box"><b>Where this fits in your plan:</b> October week 1 is Day 1 (5 Dec) and October week 2 is Day 2 (6 Dec), in the 1-hour current-affairs block. Do Tier 1 and Tier 2 on those days; you can spread Tier 3 over Days 3–4. Ask Claude for "October week 1 MCQs" to test yourself.</div>
<h2>3. One-page cheat sheet: numbers to memorise</h2>
<table><tr><th>Topic</th><th>Key facts</th></tr>
<tr><td>RBI MPC (4th bi-monthly, FY27)</td><td>Repo <b>5.50%</b> (+25 bps) · SDF 5.25% · MSF 5.75% · Reverse repo 3.35% · Stance: calibrated tightening · GDP FY27 7.1% · CPI FY27 5.2% · Governor Sanjay Malhotra</td></tr>
<tr><td>FY27 GDP forecasts</td><td>RBI 7.1% · World Bank 7.1% · IMF WEO 7.0% · Fitch-BMI 7.5% · UNCTAD 7.3% (2026) · MoF Q2 FY27 7.3%</td></tr>
<tr><td>Small savings (Q3 FY27, unchanged 11th quarter in a row)</td><td>SSY 8.2% · SCSS 8.2% · NSC 7.7% · 5-yr TD 7.5% · KVP 7.5% (115 months) · MSSC 7.5% · MIS 7.4% · PPF 7.1% · RD 6.7% · Savings 4.0%</td></tr>
<tr><td>Banking events</td><td>PPBL removed from the list of scheduled banks · IDBI Bank: 60.72% stake sold to a Fairfax arm for ₹52,878 crore · BoI programmable CBDC · Apple Pay launched with Axis Bank · BoB is the 2nd PSU bank to sponsor a PFRDA pension fund · Kotak MD &amp; CEO Anup Kumar Saha · HDFC Bank MD &amp; CEO Anup Bagchi (first external candidate)</td></tr>
<tr><td>Nobel Prizes 2026</td><td>Medicine: Deisseroth, Hegemann, Nagel · Physics: Francis Halzen · Chemistry: Kagan &amp; Soai · Literature: Anne Carson · Peace: Navi Pillay · Economics: Robert E. Hall &amp; Michael Woodford</td></tr>
<tr><td>Defence</td><td>Air Marshal Ashutosh Dixit, 29th Chief of the Air Staff · Exercises: Mountain Guardian (India–UAE), AIME-2026 (ASEAN, Philippines), KONKAN-26 (UK), IBSAMAR IX (South Africa), SAREX-2026 (Odisha) · INS Mangrol, INS Shreyas</td></tr></table>
<p style="font-size:8.6pt;color:#666">These facts are taken as printed in the PDFs. Before relying on them, check against official sources (rbi.org.in, PIB).</p>
''')
for t in (1,2,3,4):
  name,col,desc=tiers[t]
  H.append(f'<div class="tierhead pb" style="background:{col}">{E(name)} &nbsp;·&nbsp; {cnt[t]} items</div><div class="tierdesc">{desc}</div>')
  if t==4:
    H.append('<ul class="t4">'+''.join(f'<li>{E(it["title"])} <span style="color:#888;font-size:8pt">[{wk[f]}]</span></li>' for f,k,it in buckets[t])+'</ul>')
    continue
  for f,k,it in buckets[t]:
    hs=it['hints'] if t<3 else it['hints'][:5]
    hs=[h for h in hs if h and h!='•']
    sp=[]
    for h in hs:
      if len(h)>110:
        parts=re.split(r'\s(?=(?:[A-Z][\w&/().’\'-]*\s){0,4}[A-Z][\w&/().’\'-]*\??:\s)',h)
        sp+= [p.strip() for p in parts if p.strip()]
      else: sp.append(h)
    hs=[];
    for h in sp:
      h=re.sub(r'\s*News_\d+:?\s*',' ',h).strip()
      if not h: continue
      if hs and ':' not in h and '?' not in h and len(h.split())<4: hs[-1]=hs[-1]+' '+h
      elif hs and re.match(r'^(Acquire|Entities|Total)\b',h) and hs[-1].endswith(('to','Applicable','Total')): hs[-1]=hs[-1]+' '+h
      else: hs.append(h)
    lis=''.join(f'<li>{E(h)}</li>' for h in hs)
    n=note.get((f,k))
    H.append(f'<div class="item" style="border-left-color:{col}"><div class="t">{E(it["title"])} <span class="w">· {wk[f]} · {E((it["sec"] or "").title())}</span></div><ul>{lis}</ul>'+(f'<div class="note">{E(n)}</div>' if n else '')+'</div>')
H.append('<p style="margin-top:14px;font-size:8.6pt;color:#666">Prepared for personal study. The priority tiers are a judgement based on the strategy video and past RBI and banking exam trends, not an official weighting.</p></body></html>')
open('ca_ranked.html','w').write(''.join(H))
print(cnt,tot)
