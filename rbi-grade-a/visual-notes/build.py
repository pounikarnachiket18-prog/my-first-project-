"""Builds visual_recall_notes.html (then render.js turns it into the PDF).

Sources: RBI Annual Report of the Ombudsman Scheme 2025-26 (RB-IOS, 2021), UNDP Human
Development Report 2026 (overview, full report, press release, country ranks) and the
Nature Relationship Index (NRI) site printout.
"""

from pathlib import Path
from charts import hbar, vgroup, donut, line_chart, stacked_100, MUTED

OUT = Path(__file__).with_name("visual_recall_notes.html")

NAVY, TEAL, ORANGE, RED, GREEN = "#14365d", "#0f7c8c", "#d9480f", "#c92a2a", "#2b8a3e"
UN = "#0468b1"
pct = lambda v: f"{v:.2f}%"
pct1 = lambda v: f"{v:.1f}%"


def mark(s):
    return f'<mark>{s}</mark>'


def card(title, body, cls=""):
    return f'<section class="card {cls}"><h3>{title}</h3>{body}</section>'


def stat(num, label, sub="", color=NAVY):
    return (f'<div class="stat"><div class="num" style="color:{color}">{num}</div>'
            f'<div class="lbl">{label}</div><div class="sub">{sub}</div></div>')


def tip(text):
    return f'<div class="tip"><b>Recall hook:</b> {text}</div>'


def flow(steps, cls=""):
    """Horizontal/vertical flow of boxes. steps: list of (title, text, colour)."""
    parts = []
    for i, (t, d, c) in enumerate(steps):
        parts.append(f'<div class="fbox" style="border-color:{c}"><div class="ft" style="background:{c}">{t}</div><div class="fd">{d}</div></div>')
        if i < len(steps) - 1:
            parts.append('<div class="arrow">➜</div>')
    return f'<div class="flow {cls}">{"".join(parts)}</div>'


pages = []

# ------------------------------------------------------------------ COVER
pages.append(f"""
<div class="cover">
  <div class="cover-top">RBI GRADE A 2027 · PHASE I GA + PHASE II ESI / F&amp;M</div>
  <h1>Visual Recall Notes</h1>
  <p class="cover-sub">Charts, diagrams and flowcharts for quick recall</p>
  <div class="cover-grid">
    <div class="cbox" style="border-color:{NAVY}"><div class="ctag" style="background:{NAVY}">PART A</div>
      <h2>RBI Ombudsman: Annual Report 2025-26</h2>
      <p>Reserve Bank – Integrated Ombudsman Scheme (RB-IOS), 2021 · April 1, 2025 to March 31, 2026 · plus the new RB-IOS 2026 and the complaint-typology study</p></div>
    <div class="cbox" style="border-color:{UN}"><div class="ctag" style="background:{UN}">PART B</div>
      <h2>UNDP Human Development Report 2026</h2>
      <p><i>Thriving Together: Advancing Human Development on a Shared Path for People and Nature</i> · HDI 2025 ranks · India profile · Planetary Hazards Index · Nature Relationship Index</p></div>
  </div>
  <div class="legend-box">
    <b>How to read these notes</b><br>
    <mark>Yellow highlight</mark> = must-memorise number, name or "first". &nbsp;
    <span class="pill" style="background:{ORANGE}">Orange bar</span> = the bar to remember (India / the biggest share). &nbsp;
    <span class="tipmini">Recall hook</span> = a short memory trick.
  </div>
  <blockquote>"Success is the sum of small efforts, repeated day in and day out." <span>— Robert Collier</span></blockquote>
  <div class="cover-foot">Prepared December 2026 · Sources: RBI CEPD Annual Report of the Ombudsman Scheme 2025-26; UNDP HDR 2026 (overview, full report, press release of 1 Dec 2026, HDI country ranks); UNDP Nature Relationship Index site</div>
</div>
""")

# ------------------------------------------------------------------ CONTENTS
pages.append(f"""
<div class="page-break"></div>
<h2 class="part" style="background:{NAVY}">Contents</h2>
<div class="toc">
<div class="tocpart" style="color:{NAVY}">PART A · RBI Ombudsman Annual Report 2025-26</div>
<ol>
<li>RB-IOS 2021 at a glance: what, who and where (mind map)</li>
<li>Who is covered? (coverage tree + exclusions)</li>
<li>Complaint journey: the full flowchart from bank to appeal</li>
<li>Big-number dashboard FY 2025-26</li>
<li>How complaints arrived: mode, complainant type, 3-year trend</li>
<li>Against whom? Regulated-entity share and YoY growth</li>
<li>What about? Category-wise complaints</li>
<li>Disposal: maintainable vs non-maintainable, reasons, outcomes, appeals</li>
<li>CRPC Chandigarh and Contact Centre 14448</li>
<li>RB-IOS 2026 vs RB-IOS 2021 and Internal Ombudsman Directions 2026</li>
<li>Timeline of customer-service policy measures (Apr 2025 – Feb 2026)</li>
<li>Supplement: study of complaint typologies</li>
<li>Awareness, way forward and a one-page recall sheet</li>
</ol>
<div class="tocpart" style="color:{UN}">PART B · UNDP Human Development Report 2026</div>
<ol start="14">
<li>Report at a glance: title, people, dates, launch</li>
<li>How the HDI is built + group cut-offs (incl. "ultra high")</li>
<li>Human development is stalling: 2030 becomes 2060</li>
<li>HDI 2025 rankings: top 10, bottom 5, South Asia</li>
<li>India's profile card: HDI, IHDI, GDI, GII, MPI, PHDI</li>
<li>The family of indices: what each one measures</li>
<li>Planetary Hazards Index (PHI): six hazards</li>
<li>Nature Relationship Index (NRI): the flower diagram</li>
<li>Key numbers, quotes and policy levers</li>
<li>One-page recall sheet + practice questions</li>
</ol>
</div>
""")

# ================================================================== PART A
pages.append(f"""
<div class="page-break"></div>
<h2 class="part" style="background:{NAVY}">PART A · RBI Ombudsman: Annual Report 2025-26</h2>
<p class="lead">The RB-IOS, 2021 is the RBI's <b>Alternate Grievance Redress (AGR)</b> mechanism: <b>cost-free and quick</b> redress of complaints that a Regulated Entity (RE) has not resolved satisfactorily, or <b>has not answered within 30 days</b>.</p>

{card("1 · RB-IOS 2021 at a glance (mind map)", f'''
<div class="mind">
  <div class="mind-center">RB-IOS<br>2021<small>"One Nation, One Ombudsman"</small></div>
  <div class="mind-node n1"><b>Launched</b><br>{mark("12 November 2021")}</div>
  <div class="mind-node n2"><b>Administered by</b><br>{mark("CEPD")} – Consumer Education &amp; Protection Department, RBI</div>
  <div class="mind-node n3"><b>Offices</b><br>{mark("24 ORBIOs")} (Offices of RBI Ombudsman)</div>
  <div class="mind-node n4"><b>CRPC</b><br>Centralised Receipt &amp; Processing Centre, {mark("Chandigarh")} (set up Nov 2021)</div>
  <div class="mind-node n5"><b>Contact Centre</b><br>Toll-free {mark("14448")} · Chandigarh, Kochi, Bhubaneswar</div>
  <div class="mind-node n6"><b>Appellate Authority</b><br>{mark("Executive Director in charge of CEPD")} · ED: Sonali Sen Gupta (signed the foreword)</div>
  <div class="mind-node n7"><b>Online portal</b><br>CMS (Complaint Management System) → goes straight to ORBIOs</div>
  <div class="mind-node n8"><b>Annual report</b><br>Mandated under RB-IOS 2021 · covers FY 2025-26</div>
</div>
<p class="small"><b>Background (not in this report, but often asked):</b> RB-IOS 2021 merged three earlier schemes: the Banking Ombudsman Scheme 2006, the Ombudsman Scheme for NBFCs 2018 and the Ombudsman Scheme for Digital Transactions 2019.</p>
{tip("<b>24-7-14448</b>: 24 offices, and the helpline number starts with <b>1-4-4</b>. The three Contact Centre cities are <b>C-K-B</b> (Chandigarh, Kochi, Bhubaneswar).")}
''')}
""".replace('<section class="card ">','<section class="card nobreak">',1))

coverage = f'''
<div class="tree">
  <div class="troot">Who is covered by RB-IOS?</div>
  <div class="tkids">
    <div class="tk" style="border-color:{NAVY}"><div class="tkh" style="background:{NAVY}">① Banks</div>
      <ul><li>All Commercial Banks</li><li>Regional Rural Banks</li><li>{mark("State Co-op Banks + Central Co-op Banks")} <b>(added 1 Nov 2025)</b></li>
      <li>Scheduled Primary (Urban) Co-op Banks</li><li>Non-Scheduled UCBs with deposits {mark("≥ ₹50 crore")}</li></ul></div>
    <div class="tk" style="border-color:{TEAL}"><div class="tkh" style="background:{TEAL}">② NBFCs</div>
      <ul><li>Deposit-taking NBFCs, <i>or</i></li><li>NBFCs with a customer interface and assets {mark("≥ ₹100 crore")}</li></ul>
      <div class="excl"><b>✗ Excluded NBFCs:</b> {mark("HFCs")}, Core Investment Companies, IDF-NBFCs, NBFC-IFCs, NOFHCs, Primary Dealers, Mortgage Guarantee Companies</div></div>
    <div class="tk" style="border-color:{ORANGE}"><div class="tkh" style="background:{ORANGE}">③ System Participants</div>
      <ul><li>All System Participants as defined in the Scheme (non-bank payment system participants, e.g. wallets and payment aggregators)</li></ul></div>
    <div class="tk" style="border-color:{GREEN}"><div class="tkh" style="background:{GREEN}">④ CICs</div>
      <ul><li>Credit Information Companies</li></ul></div>
  </div>
  <p class="small">Thresholds are taken from the audited balance sheet of the previous financial year.</p>
</div>
<div class="pyq"><b>Asked in an exam (PFRDA Grade A 2021, Phase 2):</b> Which of these is NOT covered under the Integrated Ombudsman Scheme? A) Banks B) NBFCs C) Payment System Operators <b>D) Housing Finance Companies ✔</b> E) None of these</div>
{tip("Thresholds: <b>50</b> for co-operative banks, <b>100</b> for NBFCs (in ₹ crore). Remember &quot;Co-op 50, NBFC 100&quot;.")}
'''
pages.append(card("2 · Who is covered? (coverage tree)", coverage))

journey = f'''
<div class="vflow">
  <div class="vstep" style="border-color:{NAVY}"><span class="vn" style="background:{NAVY}">1</span><b>Customer complains to the Regulated Entity first</b> (bank / NBFC / payment system participant / CIC)</div>
  <div class="vdown">▼ <i>no reply within {mark("30 days")}, or an unsatisfactory reply</i></div>
  <div class="vstep" style="border-color:{NAVY}"><span class="vn" style="background:{NAVY}">2</span><b>File with the RBI Ombudsman</b>
     <div class="split"><div><b>Online: CMS portal</b> → auto-allocated to an ORBIO, no manual step ({mark("71.25%")} of ORBIO complaints)</div>
     <div><b>Email or physical letter</b> → goes to the <b>CRPC Chandigarh</b> for preliminary scrutiny and digitisation</div></div></div>
  <div class="vdown">▼ scrutiny under {mark("Clause 10")}</div>
  <div class="split2">
    <div class="vstep red"><span class="vn" style="background:{RED}">✗</span><b>Non-maintainable</b> → closed.<br>Top reason: <b>First Resort Complaint</b> (the customer did not go to the RE first). The customer can file again if the RE does not reply in 30 days.</div>
    <div class="vstep" style="border-color:{GREEN}"><span class="vn" style="background:{GREEN}">✓</span><b>Maintainable</b> → the RBIO tries for a <b>settlement</b>:<br>{mark("facilitation · conciliation · mediation")}</div>
  </div>
  <div class="vdown">▼ if there is no settlement</div>
  <div class="split2">
    <div class="vstep" style="border-color:{ORANGE}"><span class="vn" style="background:{ORANGE}">A</span><b>Award</b>: the RE is directed to perform specifically (only <b>67 Awards</b>, 0.03%, in FY26)</div>
    <div class="vstep" style="border-color:{MUTED}"><span class="vn" style="background:{MUTED}">R</span><b>Rejection</b>: the RE followed the norms and fair practices (no service deficiency)</div>
  </div>
  <div class="vdown">▼ the complainant <i>or</i> the RE can appeal (appealable clauses only)</div>
  <div class="vstep" style="border-color:{TEAL}"><span class="vn" style="background:{TEAL}">⚖</span><b>Appellate Authority</b> = <b>Executive Director in charge of CEPD</b>. FY26: 270 appeals received (264 from complainants, 6 from REs); 107 disposed.</div>
</div>
{tip("<b>R-30-C-S-A</b>: go to the <b>R</b>E first → wait <b>30</b> days → <b>C</b>MS/CRPC → <b>S</b>ettle → <b>A</b>ward or Appeal.")}
'''
pages.append(card("3 · Complaint journey under RB-IOS (flowchart)", journey))

dash = f'''
<div class="stats">
  {stat("3,67,855", "Complaints received at ORBIOs", "↑ 24.14% from 2,96,321")}
  {stat("3,77,001", "Complaints disposed by ORBIOs", "incl. 21,637 brought forward · ↑ 29.75%")}
  {stat("96.36%", "Disposal rate", "up from 93.07% in FY25", GREEN)}
  {stat("10,81,604", "Complaints received at CRPC", "↑ 18.68% · 10,62,483 disposed", TEAL)}
  {stat("13,67,707", "Calls at Contact Centre 14448", "↑ 47.45% from 9,27,598", ORANGE)}
  {stat("93.45%", "Received digitally", "CMS 71.25% + email 22.20%", UN)}
  {stat("1.07 lakh", "Disposed in the 2-month special campaign", "1 Jan 2026 → 0 pending > 30 days on 28 Feb 2026", RED)}
  {stat("5.5", "Maintainable complaints per lakh accounts (SCBs)", "up from 4.8 in FY25", MUTED)}
</div>
<h4>3-year trend at the ORBIOs</h4>
{vgroup(["Received", "Disposed"], [("2023-24", [2.94, 2.84]), ("2024-25", [2.96, 2.91]), ("2025-26", [3.68, 3.77])], height=230, maxv=4.3, value_fmt=lambda v: f"{v:.2f} L")}
<p class="small">L = lakh. Disposal rate: 95.10% (FY24) → 93.07% (FY25) → {mark("96.36% (FY26)")}.</p>
{tip("<b>24</b> ORBIOs, and complaints grew <b>24</b>.14%. <b>NBFC</b> complaints grew fastest (43.54%) and <b>calls</b> grew most of all (47.45%).")}
'''
pages.append(card("4 · Big-number dashboard: FY 2025-26", dash))

mode = f'''
<div class="two">
<div>
<h4>Mode of receipt at ORBIOs (%)</h4>
{vgroup(["CMS portal", "Email", "Physical letter"], [("2023-24", [65.16, 23.61, 11.23]), ("2024-25", [65.92, 25.30, 8.78]), ("2025-26", [71.25, 22.20, 6.55])], width=420, height=250, maxv=82, value_fmt=lambda v: f"{v:.1f}")}
<p class="small">The portal share is <b>rising</b>; email and physical letters are <b>falling</b>.</p>
</div>
<div>
<h4>Who complained? (FY26)</h4>
{donut([("Individual 86.44%", 86.44, NAVY), ("Others 4.14%", 4.14, "#adb5bd"), ("Limited Company 3.53%", 3.53, TEAL), ("Individual-Business 2.09%", 2.09, ORANGE), ("Partnership 1.71%", 1.71, GREEN), ("PSU 0.99%", 0.99, "#7048e8"), ("Govt Dept 0.83%", 0.83, "#e64980"), ("Trust + Association 0.27%", 0.27, "#fab005")], size=180, center_top="86.44%", center_bottom="individuals", width=430)}
<p class="small">The individuals' share fell slightly (87.19% → 86.44%), but their number rose <b>23.06%</b> (2,58,365 → 3,17,956).</p>
</div></div>
{tip("Almost <b>9 out of 10</b> complainants are individuals, and about <b>7 in 10</b> complaints come through the CMS portal.")}
'''
pages.append(card("5 · How the complaints arrived", mode))

re_share = f'''
<h4>Share of complaints by RE type: 3-year trend (%)</h4>
{vgroup(["Banks", "NBFCs", "NBPSPs", "CICs", "Others"], [("2023-24", [82.28, 14.53, 1.66, 1.31, 0.22]), ("2024-25", [81.53, 14.80, 1.90, 1.55, 0.22]), ("2025-26", [79.17, 17.12, 2.00, 1.50, 0.21])], height=240, maxv=95, value_fmt=lambda v: f"{v:.1f}")}
<h4>FY26: RE group-wise complaints, share and year-on-year change</h4>
{hbar([("Private Sector Banks", 39.01, "+29.04%"), ("Public Sector Banks", 31.52, "+12.43%"), ("NBFCs", 17.12, "+43.54%"), ("Payments Banks", 2.47, "+23.03%"), ("Small Finance Banks", 2.05, "+33.47%"), ("Foreign Banks", 2.04, "−4.32%"), ("NBPSPs", 2.00, "+31.26%"), ("Credit Information Cos", 1.50, "+20.26%"), ("Co-operative Banks", 1.14, "+24.40%"), ("Regional Rural Banks", 0.94, "+14.84%"), ("Others", 0.21, "+17.92%")], color=NAVY, value_fmt=pct, note_col="YoY change", highlight={"Private Sector Banks", "NBFCs"})}
<div class="two small">
<div class="hl-box"><b>Private banks</b> have the largest share for the <b>2nd year running</b>: 1,43,490 complaints (39.01%, up from 37.53%).<br><b>PSBs</b> fell to 31.52% (from 34.80%).</div>
<div class="hl-box"><b>NBFCs</b> had the highest YoY rise: {mark("+43.54%")} (62,962 complaints).<br><b>Foreign banks</b> were the <b>only group with a decline</b> (−4.32%).</div>
</div>
{tip("Order of the four RE types: <b>B-N-N-C</b> (Banks 79 → NBFC 17 → NBPSP 2 → CIC 1.5).")}
'''
pages.append(card("6 · Against whom? Regulated-entity breakdown", re_share))

cat = f'''
{hbar([("Loans and Advances", 32.09, "+36.15%"), ("Credit Card", 17.95, "+29.98%"), ("Deposit accounts (opening/operation)", 16.13, "+18.88%"), ("Mobile / Electronic Banking", 14.92, "+9.90%"), ("ATM / CDM / Debit card", 4.40, "−10.39%"), ("Remittance & Collection", 1.22, "+21.45%"), ("Para-Banking", 0.81, "−10.69%"), ("Pension related", 0.68, "−7.83%"), ("Notes and Coins", 0.15, "+42.46%"), ("Other products & services", 11.65, "+39.29%")], color=TEAL, value_fmt=pct, note_col="YoY change", highlight={"Loans and Advances"}, label_w=260)}
<div class="two small">
<div class="hl-box"><b>Top 5 categories = {mark("85.49%")}</b> of all complaints: Loans → Credit card → Deposit accounts → Mobile/e-banking → ATM/Debit card.<br>All of the top 5 increased <b>except ATM/CDM/Debit card</b> (−10.39%).</div>
<div class="hl-box"><b>Banks and NBFCs:</b> the top category is <b>Loans and advances</b>.<br><b>NBPSPs:</b> the top category is <b>Mobile / Electronic banking</b> (4,841 of 7,373).<br>Credit-card complaints mostly concern <b>private banks</b> (45,068 of 66,043).</div>
</div>
{tip("<b>L-C-D-M-A</b> = &quot;<b>L</b>oan <b>C</b>ard <b>D</b>eposit <b>M</b>obile <b>A</b>TM&quot;. Fall-outs: ATM, Para-banking and Pension went <b>down</b>.")}
'''
pages.append(card("7 · What were people complaining about? (FY26 category share)", cat))

disp = f'''
<div class="two">
<div>
<h4>Maintainable vs non-maintainable (% of disposals)</h4>
{stacked_100([("2023-24", [("M", 67.83), ("NM", 32.17)]), ("2024-25", [("M", 62.16), ("NM", 37.84)]), ("2025-26", [("M", 57.24), ("NM", 42.76)])], [GREEN, RED], width=420, label_w=70)}
<p class="small">M = maintainable · NM = non-maintainable. The NM share is <b>rising every year</b>.</p>
</div>
<div>
<h4>How the 2,15,789 maintainable complaints ended</h4>
{donut([("Settlement / agreement 48.23%", 48.23, GREEN), ("Rejected 45.25%", 45.25, MUTED), ("Withdrawn 6.49%", 6.49, ORANGE), ("Award 0.03% (67)", 0.03, RED)], size=170, center_top="48%", center_bottom="settled", width=430)}
</div></div>
<h4>Why 1,61,212 complaints were non-maintainable at the ORBIOs</h4>
{hbar([("First Resort Complaint", 31.88), ("Pending / already dealt with", 17.39), ("Complete info not provided", 14.47), ("Commercial judgement of the RE", 11.71), ("RE acted on LEA orders", 5.11), ("Outside RBI's regulatory purview", 4.46), ("Addressed to other authorities", 4.43), ("Sub judice", 2.99), ("Not represented properly", 2.43), ("Beyond time limit", 1.16), ("Others", 3.97)], color=RED, value_fmt=pct, highlight={"First Resort Complaint"}, label_w=250)}
<h4>Appeals disposed in FY26: 107</h4>
{hbar([("In favour of complainant", 37), ("RBIO decision upheld", 35), ("Withdrawn / resolved", 25), ("In favour of the RE", 10)], color=TEAL, label_w=250, bar_h=16, maxv=45)}
{tip("<b>FRC</b> (First Resort Complaint) is the number-one reason for closure at both the ORBIOs (31.88%) and the CRPC (45.54%). Always go to the bank first!")}
'''
pages.append(card("8 · Disposal: what happened to the complaints", disp))

crpc = f'''
<div class="sankey">
  <div class="sk-in"><b>10,81,604</b><br>received at CRPC<br><small>+16,128 brought forward</small></div>
  <div class="sk-arrows">➜</div>
  <div class="sk-out">
    <div class="sk-o" style="background:{RED};flex:946600"><b>9,46,600 closed at CRPC</b> (89.09%), non-maintainable</div>
    <div class="sk-o" style="background:{NAVY};flex:107460"><b>1,07,460 → ORBIOs</b></div>
    <div class="sk-o" style="background:{TEAL};flex:28000"><b>8,423 → CEPCs</b></div>
  </div>
</div>
<p class="small">CRPC disposal rate: 98.82% → 98.25% → <b>96.79%</b> (FY24 → FY26). Email is <b>95.12%</b> of CRPC receipts. CPGRAMS complaints have been handled <b>outside RB-IOS since 1 Jan 2025</b>.</p>
<div class="two">
<div>
<h4>Why the CRPC closed complaints</h4>
{hbar([("First Resort Complaints", 45.54), ("Addressed to other authorities", 28.51), ("Not a complaint", 17.85), ("Pending / already dealt", 3.69), ("Outside RBI purview", 1.88), ("RE not under Scheme", 1.58), ("Incomplete info", 0.45), ("Not represented properly", 0.31)], width=430, label_w=190, color=RED, value_fmt=pct1, highlight={"First Resort Complaints"}, bar_h=17, gap=6)}
</div>
<div>
<h4>Contact Centre 14448: how the calls were handled</h4>
{donut([("IVRS 58.26%", 58.26, UN), ("CC staff 40.14%", 40.14, GREEN), ("Abandoned 1.60%", 1.60, RED)], size=150, center_top="13.68 L", center_bottom="calls", width=420)}
<h4>Language of calls taken by staff</h4>
{stacked_100([("5.71 L calls", [("Hindi", 69.90), ("Eng", 5.74), ("Regional", 24.36)])], [ORANGE, NAVY, TEAL], width=420, label_w=90)}
<p class="small">Of the regional-language calls (1,39,067), the most were in <b>Telugu (28.50%)</b>, then Tamil (17.02%).</p>
</div></div>
<div class="hl-box small"><b>Contact Centre facts:</b> staff available <b>Mon–Sat, 8 am–10 pm</b> in Hindi, English and <b>10 regional languages</b> (Assamese, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu); <b>IVRS 24×7×365</b>.</div>
{tip("At the CRPC about <b>9 out of 10</b> complaints are closed without going to an ORBIO. Most CC calls are in <b>Hindi</b> (about 70%).")}
'''
pages.append(card("9 · CRPC Chandigarh and Contact Centre: complaint flow", crpc))

rbios26 = f'''
<div class="timeline-h">
  <div class="th"><div class="td">12 Nov 2021</div><div class="tt">RB-IOS 2021 launched</div></div>
  <div class="th"><div class="td">1 Nov 2025</div><div class="tt">State and Central Co-op Banks brought in (announced 7 Oct 2025)</div></div>
  <div class="th"><div class="td">14 Jan 2026</div><div class="tt">6 entity-specific Internal Ombudsman Directions</div></div>
  <div class="th hlt"><div class="td">16 Jan 2026</div><div class="tt">RB-IOS 2026 notified/released</div></div>
  <div class="th"><div class="td">11 Feb 2026</div><div class="tt">2021 circular on "Strengthening grievance redress in banks" withdrawn</div></div>
  <div class="th hlt"><div class="td">1 Jul 2026</div><div class="tt">RB-IOS 2026 in force (supersedes the 2021 Scheme)</div></div>
</div>
<table class="cmp">
<tr><th>Feature</th><th>RB-IOS 2021</th><th>RB-IOS 2026</th></tr>
<tr><td>Compensation for consequential loss</td><td>up to ₹20 lakh</td><td>{mark("up to ₹30 lakh")}</td></tr>
<tr><td>Compensation for time, expenses, harassment and mental anguish</td><td>up to ₹1 lakh</td><td>{mark("up to ₹3 lakh")}</td></tr>
<tr><td>Complaint registration</td><td>—</td><td>Simplified</td></tr>
<tr><td>Deputy RBIO</td><td>—</td><td>Powers delegated to the Deputy Ombudsman</td></tr>
<tr><td>Clarity on RBIO powers</td><td>—</td><td>Settlement, closure, advisories, Awards, and making <b>another RE a party</b> to a complaint</td></tr>
<tr><td>Nature</td><td colspan="2">Cost-effective, expeditious, <b>non-adversarial</b> alternate grievance redress</td></tr>
</table>
<h4>Internal Ombudsman (IO) Directions 2026: the bank-level layer</h4>
{flow([("RE's own CMS", "Each decision recorded as <b>Fully Resolved / Partially Resolved / Wholly Rejected</b>", NAVY),
       ("Senior-level review", "Partly resolved or wholly rejected cases are reviewed at a fairly senior level", TEAL),
       ("Internal Ombudsman", "Independent review; {}; can seek the complainant's comments through the RE".format(mark("can now award compensation")), ORANGE),
       ("Board / Board committee", "Decides the number of IOs and Deputy IOs; reviews RBIO-resolved cases to fix gaps", GREEN)])}
<p class="small">Six Master Directions, one per RE category, were issued on <b>14 January 2026</b> after public consultation. They replace the single Master Direction of <b>29 Dec 2023</b>.</p>
{tip("&quot;<b>20 → 30, 1 → 3</b>&quot;: the two compensation caps under RB-IOS 2026. Notified <b>16 Jan</b>, in force <b>1 July</b> 2026.")}
'''
pages.append(card("10 · RB-IOS 2026 vs RB-IOS 2021 + Internal Ombudsman Directions 2026", rbios26))

tl_items = [
    ("21 Apr 2025", "Minors' deposit accounts", "Any age through a guardian (incl. the <b>mother</b>); <b>above 10 years</b> can open and operate independently"),
    ("23 Apr 2025", "Bharat Mart (UAE) exports", "Full export proceeds may be realised within <b>9 months</b> of sale from the warehouse"),
    ("28 Apr 2025", "ATMs", "Must regularly dispense <b>₹100 / ₹200</b> notes"),
    ("8 May 2025", "Digital Lending Directions 2025", "Show <b>all loan offers</b> when several lenders are involved; <b>public directory of Digital Lending Apps</b>"),
    ("6 Jun 2025", "Gold & silver collateral", "Harmonised lending framework across REs"),
    ("12 Jun 2025", "KYC updation eased", "Low-risk individuals (incl. PMJDY): update within 1 year of the due date or by <b>30 Jun 2026</b>; BCs may update KYC"),
    ("12 Jun 2025", "Inoperative / unclaimed deposits", "Revised instructions (Amendment) 2025"),
    ("13 Jun 2025", "Shipping-vessel imports", "Advance remittance without a bank guarantee up to <b>US$ 50 million</b>"),
    ("2 Jul 2025", "Pre-payment charges", "Harmonised framework for loans to <b>individuals and MSEs</b>"),
    ("13 Aug 2025", "CTS continuous clearing", "Settlement on realisation; Phase 1 went live on <b>4 Oct 2025</b>"),
    ("14 Aug 2025", "PwD accessibility", "Follows the SC order of 30 Apr 2025 (<i>Pragya Prasun</i>; <i>Amar Jain</i>); flexible <b>liveness check</b> in V-CIP"),
    ("10 Sep 2025", "Indian Currency microsite", "indiancurrency.rbi.org.in replaces <b>'Paisa Bolta Hai'</b>"),
    ("15 Sep 2025", "Payment Aggregator MD", "PA-Physical, PA-Online and PA-Cross Border; {}".format(mark("PA-Physical brought under regulation"))),
    ("25 Sep 2025", "Authentication Directions 2025", "Alternative authentication mechanisms for digital payments"),
    ("26 Sep 2025", "Deceased customers' claims", "Standard documents for deposits, lockers and safe custody"),
    ("30 Sep 2025", "Accelerated payout scheme", "1 Oct 2025 – 30 Sep 2026: banks incentivised to return <b>DEA Fund</b> unclaimed deposits"),
    ("1 Oct 2025", "Merchanting Trade", "Forex outlay period raised from <b>4 → 6 months</b>"),
    ("28 Oct 2025", "Nomination rules", "Banking Laws (Amendment) Act 2025 and the Banking Companies (Nomination) Rules 2025"),
    ("28 Nov 2025", "Consolidation", "Rules consolidated RE-wise into Responsible Business Conduct, Credit Facilities and KYC Directions"),
    ("4 Dec 2025", "BSBD account (free)", "<b>25 cheque leaves a year</b>, internet/mobile banking, passbook or e-statement, no minimum balance"),
    ("4 Dec 2025", "Credit info reporting", "More frequent reporting to CICs from <b>1 Jul 2026</b>"),
    ("8 Dec 2025", "Nepal & Bhutan currency", "Notes up to ₹100: any amount; notes above ₹100: up to <b>₹25,000</b> (not for citizens of Pakistan or Bangladesh)"),
    ("29 Dec 2025", "KYC & CKYCR", "Roles for uploading to and downloading from CKYCR"),
    ("9 Feb 2026", "MSE collateral-free loans", "Limit raised from {} from 1 Apr 2026".format(mark("₹10 lakh → ₹20 lakh"))),
]
tl = '<div class="vtl">' + "".join(
    f'<div class="vt"><div class="vtd">{d}</div><div class="vtdot"></div><div class="vtb"><b>{t}</b> · {x}</div></div>' for d, t, x in tl_items) + "</div>"
tl += tip("Numbers to remember: <b>10</b> (minor's age), <b>9</b> months (Bharat Mart), <b>50</b> million US$ (vessels), <b>4→6</b> months (MTT), <b>25</b> cheque leaves (BSBD), <b>25,000</b> (Nepal/Bhutan), <b>10→20</b> lakh (MSE loans).")
pages.append(card("11 · Timeline: customer-service policy measures (Appendix 3.1)", tl))

typ = f'''
<p class="small">CEPD studied complaints <b>resolved with some relief</b> under RB-IOS 2021 in 2025-26. A <b>typology</b> groups complaints by their underlying issue, which is finer than the product category.</p>
<div class="two">
<div>
<h4>Fig I: Share by complaint category</h4>
{hbar([("Digital payments & txn failures", 21.6), ("Credit reporting / CIC", 13.7), ("Loan servicing & closure", 13.2), ("Credit card servicing & billing", 11.2), ("Mis-selling, consent, disclosure", 8.6), ("Recovery conduct", 8.4), ("Deposits, pension, SGB", 4.7), ("Fees, charges, interest", 4.3), ("Unauthorised txns & fraud", 3.2), ("Account freeze / lien", 3.2), ("Account ops & service", 2.7), ("KYC & due diligence", 2.0), ("Cheque, remittance, forex", 1.0)], width=430, label_w=200, color=TEAL, value_fmt=pct1, bar_h=15, gap=5, highlight={"Digital payments & txn failures"})}
<p class="small">Top 4 = <b>59.7%</b>; top 8 = <b>85.8%</b>.</p>
</div>
<div>
<h4>Fig II: Top 5 recurring typologies (= 30.7%)</h4>
{hbar([("Merchant refund / chargeback", 8.7), ("Recovery despite repayment", 7.2), ("Loan closure / NOC / documents", 5.0), ("Failed digital txn reversal", 4.9), ("Closed loan or card shown active", 4.9)], width=430, label_w=200, color=ORANGE, value_fmt=pct1, bar_h=18)}
<h4>Fig III: Vulnerability indicators (in 27.1% of cases)</h4>
{hbar([("Digital literacy difficulty", 58.4), ("Medical / hospitalised", 19.2), ("Rural / remote access", 10.8), ("Low income / welfare-linked", 9.2), ("Widow / nominee / legal heir", 7.9), ("Senior citizen", 6.3), ("Person with disability", 3.2), ("Low literacy", 1.2)], width=430, label_w=200, color=RED, value_fmt=pct1, bar_h=14, gap=5, highlight={"Digital literacy difficulty"})}
</div></div>
<div class="three small">
<div class="hl-box"><b>Inside digital payments:</b> merchant refunds 40.5% · failed debits 22.9% · ATM disputes 16.0% · mistaken transfers 11.0%</div>
<div class="hl-box"><b>Inside credit reporting:</b> closed loans/cards shown active 35.8% · wrong overdue/DPD 28.7% · delayed updates 15.4% → about 4/5 are about <b>stale data</b></div>
<div class="hl-box"><b>Inside loans and recovery:</b> closure/NOC 37.6% · repayment adjustment 25.9% · interest/charges 25.4% · recovery despite repayment <b>85.1%</b> of recovery complaints</div>
</div>
<div class="three small">
<div class="hl-box"><b>Credit cards:</b> fees and charges 40.8% · closure/blocking 28.8% · unauthorised 19.9%</div>
<div class="hl-box"><b>Mis-selling:</b> enrolment/digital consent 56.8% · cashback/rewards not given 29.2%</div>
<div class="hl-box"><b>Account freeze:</b> {mark("77.3%")} came from LEA / cyber-police directions</div>
</div>
<h4>The 3 insights (flowchart)</h4>
{flow([("Incomplete follow-through", "The main transaction happened, but the follow-up actions (closing the account, stopping recovery, refunding, updating the CIC) did not", NAVY), ("Interdependent processes", "Many systems, units and providers are involved, so poor coordination leaves the outcome incomplete", TEAL), ("Vulnerable customers", "Digital literacy is the biggest barrier; channels must be accessible", RED)])}
{tip("The typology study in one line: <b>&quot;The loan was paid, but the bank forgot to finish the job&quot;</b> (closure, NOC, CIC update, recovery stop).")}
'''
pages.append(card("12 · Supplement: study of complaint typologies (CEPD)", typ))

aw = f'''
<div class="two">
<div class="hl-box">
<h4>Awareness 2025-26</h4>
<ul>
<li>Two multimedia campaigns: {mark("'Grievance Redressal'")} and {mark("'Digital Arrest' scam")}</li>
<li>Media: SMS, print, hoardings, TV/radio, social media, Google/YouTube display ads, <b>WhatsApp</b></li>
<li>RBIOs held <b>21 town halls</b> and <b>179 awareness programmes</b> (topics include money mules and digital arrest)</li>
<li>Podcast series <b>"RBI Talks: From Paisa to Policy"</b>: the episode "RBI's Grievance Redressal Mechanism: From Filing to Resolution" was released on 16 Jan 2026</li>
<li>Booklet {mark("'Raju and the Forty Thieves'")} → <b>15 short animation films</b> in English, Hindi and 11 vernacular languages (incl. Urdu)</li>
</ul></div>
<div class="hl-box">
<h4>Way forward: CEPD goals for FY 2026-27</h4>
<ol><li>A Master Direction on the <b>internal grievance-redress framework</b> in REs</li>
<li>Development of {mark("Complaint Management System (CMS) 2.0")}</li></ol>
<h4>Other developments</h4>
<ul><li>Top management of REs was urged to dedicate time to customer service</li>
<li>Regular interaction with REs' nodal officers</li>
<li>Capacity-building workshops for RBIO staff</li></ul>
</div></div>
'''
pages.append(card("13 · Awareness and way forward", aw))

recallA = f'''
<table class="recall">
<tr><th colspan="2">RBI Ombudsman: last-minute recall</th></tr>
<tr><td>Scheme / launch</td><td>RB-IOS 2021 · <b>12 Nov 2021</b> · CEPD · <b>24 ORBIOs</b></td></tr>
<tr><td>New scheme</td><td>RB-IOS 2026: notified <b>16 Jan 2026</b>, in force <b>1 Jul 2026</b>; compensation caps <b>₹30 lakh + ₹3 lakh</b></td></tr>
<tr><td>Newly covered</td><td>StCBs + DCCBs from <b>1 Nov 2025</b></td></tr>
<tr><td>Coverage thresholds</td><td>Non-scheduled UCBs ≥ ₹50 cr deposits · NBFCs ≥ ₹100 cr assets · HFCs excluded</td></tr>
<tr><td>Complaints at ORBIOs</td><td><b>3,67,855</b> (+24.14%) · disposed 3,77,001 · disposal rate <b>96.36%</b></td></tr>
<tr><td>Maintainable / NM</td><td><b>57.24% / 42.76%</b> · of maintainable: settled 48.23%, rejected 45.25%, withdrawn 6.49%, Awards 67</td></tr>
<tr><td>Biggest group</td><td>Banks 79.17% → Private banks <b>39.01%</b> (2nd year top) · PSBs 31.52%</td></tr>
<tr><td>Fastest growth</td><td>NBFCs <b>+43.54%</b> · only fall: Foreign banks −4.32%</td></tr>
<tr><td>Top category</td><td>Loans and advances <b>32.09%</b> → Credit card 17.95% → Deposit a/c 16.13%</td></tr>
<tr><td>Top NM reason</td><td>First Resort Complaint (ORBIO 31.88% · CRPC 45.54%)</td></tr>
<tr><td>CRPC</td><td>Chandigarh · 10,81,604 received · 89.09% closed there · email 95.12%</td></tr>
<tr><td>Contact Centre</td><td><b>14448</b> · 13,67,707 calls (+47.45%) · IVRS 58.26% · Hindi 69.90%</td></tr>
<tr><td>Appeals</td><td>Appellate Authority = ED (CEPD) · 270 received · 107 disposed</td></tr>
<tr><td>Special campaign</td><td>1 Jan 2026, 2 months · 1.07 lakh disposed (0.33 lakh in the complainant's favour)</td></tr>
<tr><td>Typology study</td><td>Digital payments 21.6% top · vulnerability in 27.1% of cases · digital literacy 58.4%</td></tr>
<tr><td>Next</td><td>CMS 2.0 · MD on internal grievance redress</td></tr>
</table>
'''
pages.append(card("A · One-page recall sheet: RBI Ombudsman 2025-26", recallA, "recall-card"))

# ================================================================== PART B
hdr_glance = f'''
<div class="mind">
  <div class="mind-center" style="background:{UN}">HDR<br>2026<small>"Thriving Together"</small></div>
  <div class="mind-node n1"><b>Full title</b><br><i>Thriving Together: Advancing Human Development on a Shared Path for People and Nature</i></div>
  <div class="mind-node n2"><b>Publisher</b><br>{mark("UNDP")} · Human Development Report Office (HDRO)</div>
  <div class="mind-node n3"><b>Released</b><br>{mark("1 Dec 2026, New York")}</div>
  <div class="mind-node n4"><b>Global launch</b><br>{mark("4 Dec 2026, Bonn, Germany")} (about 250 participants)</div>
  <div class="mind-node n5"><b>UNDP Administrator</b><br>{mark("Alexander De Croo")}: his first HDR</div>
  <div class="mind-node n6"><b>HDRO Director and lead author</b><br>{mark("Pedro Conceição")}</div>
  <div class="mind-node n7"><b>New indices</b><br>{mark("Planetary Hazards Index (PHI)")} + {mark("Nature Relationship Index (NRI)")}</div>
  <div class="mind-node n8"><b>Coverage</b><br>HDI for <b>193</b> countries · NRI for <b>152</b> · MPI for <b>108</b></div>
</div>
<div class="two small">
<div class="hl-box"><b>Organisation file: UNDP</b><br>HQ: <b>New York</b> · Est. <b>1965</b> · works in 170 countries and territories · its mission is to end poverty, inequality and climate change.</div>
<div class="hl-box"><b>About the HDR</b><br>First HDR: <b>1990</b> (36 years ago), by <b>Mahbub ul Haq</b> with <b>Amartya Sen</b>. Sen called a single-number index "vulgar". Haq's reply: it must be as simple as GDP to be used.</div>
</div>
<div class="quote2">"Human development is stalling at a historic low just as global challenges are accelerating. And the poorest countries are paying the highest price." <span>— Alexander De Croo</span></div>
'''
pages.append(f'<div class="page-break"></div><h2 class="part" style="background:{UN}">PART B · UNDP Human Development Report 2026</h2>' + card("14 · The report at a glance", hdr_glance, "nobreak"))

hdi_build = f'''
<div class="hdi-tree">
  <div class="hrow">
    <div class="hdim" style="border-color:#e8590c"><div class="hdh" style="background:#e8590c">❤ A long and healthy life</div>Life expectancy at birth<br>→ Life expectancy index</div>
    <div class="hdim" style="border-color:{UN}"><div class="hdh" style="background:{UN}">🎓 Knowledge</div>Expected years of schooling + Mean years of schooling<br>→ Education index (mean of two)</div>
    <div class="hdim" style="border-color:{GREEN}"><div class="hdh" style="background:{GREEN}">₹ Decent standard of living</div>GNI per capita (2021 PPP $)<br>→ GNI index</div>
  </div>
  <div class="hdown">▼ ▼ ▼</div>
  <div class="hres">HDI = <b>geometric mean</b> of the 3 dimension indices (0 to 1)</div>
</div>
<h4>HDI groups (2026 HDR cut-offs)</h4>
<div class="bands">
  <div class="band" style="background:#e03131;flex:55">LOW<br>&lt; 0.550</div>
  <div class="band" style="background:#f08c00;flex:15">MEDIUM<br>0.550–0.699</div>
  <div class="band" style="background:#2f9e44;flex:10">HIGH<br>0.700–0.799</div>
  <div class="band" style="background:{UN};flex:10">VERY HIGH<br>0.800+</div>
  <div class="band" style="background:#5f3dc4;flex:10">ULTRA HIGH*<br>0.900+</div>
</div>
<p class="small">* {mark("New highlight in 2026:")} within the very-high group, countries with HDI ≥ 0.900 are shown as an <b>"ultra high human development"</b> group (ranks 1–29, Iceland to Andorra).</p>
<div class="stats">
  {stat("0.764", "World HDI 2025", "only +0.001 from 0.763 in 2024", UN)}
  {stat("0.685", "South Asia HDI", "LDCs 0.569 · developing 0.722")}
  {stat("40%", "World population in very-high-HDI countries", "")}
  {stat("0.800", "&quot;Very high&quot; threshold the world was meant to reach", "by 2030 → now about 2060", RED)}
</div>
{tip("HDI = <b>H-E-I</b>: Health, Education, Income. Cut-offs <b>.55 / .70 / .80 / .90</b>. India's 0.700 is exactly on the High line!")}
'''
pages.append(card("15 · How the HDI is built + the group cut-offs", hdi_build))

years = list(range(1990, 2061))
xl = [str(y) if y % 10 == 0 else "" for y in years]
I = lambda y: y - 1990
stall = f'''
{line_chart([
    {"name": "Observed", "points": [(I(1990), .607), (I(2000), .651), (I(2010), .705), (I(2020), .741), (I(2022), .754), (I(2023), .760), (I(2024), .763), (I(2025), .764)], "color": UN, "width": 3.5},
    {"name": "Pre-2020 pace", "points": [(I(2019), .742), (I(2030), .800)], "color": GREEN, "dash": "7 5", "width": 2.5},
    {"name": "Current pace", "points": [(I(2025), .764), (I(2060), .800)], "color": RED, "dash": "7 5", "width": 2.5},
], xl, height=320, ymin=.58, ymax=.83, yticks=[.6, .65, .7, .75, .8], hlines=[(.800, "Very-high threshold 0.800", "#5f3dc4")],
   annotations=[(I(2030), .800, "On the old trend: 2030", GREEN), (I(2060), .800, "At today's pace: about 2060", RED, "end"), (I(2025), .764, "2025: 0.764", UN)], y_fmt=lambda v: f"{v:.2f}")}
<div class="three small">
<div class="hl-box"><b>Slowest progress</b> since the HDI began 35+ years ago (leaving out the Covid years). Global HDI rose just {mark("0.001")} in 2025, <b>one-fifth</b> of the 1999–2019 average yearly rise.</div>
<div class="hl-box"><b>Every developing region</b> is still <b>below its pre-2020 trend</b>. The LDCs' HDI shortfall is {mark("about 2.5×")} the OECD's, and it has "exploded" since 2022.</div>
<div class="hl-box"><b>MPI:</b> multidimensional poverty <b>rose for the first time</b> since 2010: {mark("1.2 billion")} people (about 19% of 108 countries).<br><b>Gender:</b> the GDI has stalled for 2 years; the GII is stagnating.</div>
</div>
<div class="three small">
<div class="hl-box">Expected years of schooling <b>fell in a third</b> of countries (2022–2025).</div>
<div class="hl-box">{mark("16%")} of people worldwide feel <b>lonely</b>, more in poorer countries. The health risk is compared to smoking <b>15 cigarettes a day</b>.</div>
<div class="hl-box">Climbers in 2025: {mark("India → High")}, <b>China → Very High</b>, <b>Pakistan → Medium</b> (three of the five most populous countries).</div>
</div>
{tip("<b>2030 → 2060</b>: &quot;a 30-year delay&quot;. At +0.001 a year, closing the 0.036 gap to 0.800 takes <b>36 years</b>.")}
'''
pages.append(card("16 · Human development is stalling: the 2030 → 2060 chart", stall))

ranks = f'''
<div class="two">
<div>
<h4>Top 10 (HDI 2025)</h4>
{hbar([("1 Iceland", .975), ("2 Norway", .973), ("3 Switzerland", .971), ("4 Hong Kong, China", .970), ("5 Denmark", .964), ("6 Germany", .963), ("7 Sweden", .962), ("8 Australia", .961), ("9 Netherlands", .960), ("10 Belgium / Ireland", .956)], width=430, label_w=150, color=UN, value_fmt=lambda v: f"{v:.3f}", maxv=1.0, bar_h=17, gap=6, highlight={"1 Iceland"})}
<h4>Bottom 5</h4>
{hbar([("189 Chad", .435), ("190 Central African Rep.", .432), ("191 Mali", .427), ("192 Somalia", .416), ("193 South Sudan", .410)], width=430, label_w=150, color=RED, value_fmt=lambda v: f"{v:.3f}", maxv=1.0, bar_h=17, gap=6)}
</div>
<div>
<h4>South Asia + neighbours (rank · HDI)</h4>
{hbar([("74 China", .813), ("90 Maldives", .780), ("91 Sri Lanka", .779), ("125 Bhutan", .710), ("127 India", .700), ("134 Bangladesh", .681), ("144 Nepal", .633), ("153 Myanmar", .614), ("166 Pakistan", .560), ("182 Afghanistan", .502)], width=430, label_w=130, color="#868e96", value_fmt=lambda v: f"{v:.3f}", maxv=1.0, bar_h=19, gap=7, highlight={"127 India"})}
<div class="hl-box small">Other notable ranks: UAE 12 · Singapore 14 · Korea and UK 15 · USA 18 · Japan 25 · Saudi Arabia 30 · Russia 58 · Brazil 83 · Indonesia 104 · South Africa 118.</div>
</div></div>
{tip("<b>I-N-S</b> top three: <b>I</b>celand, <b>N</b>orway, <b>S</b>witzerland. Last: <b>South Sudan (193)</b>. India <b>127</b> sits between Bhutan (125) and Bangladesh (134).")}
'''
pages.append(card("17 · HDI 2025 rankings: 193 countries", ranks))

india = f'''
<div class="india-head">
  <div class="ibig">127<small>HDI rank</small></div>
  <div class="ibig">0.700<small>HDI 2025 · {mark("now HIGH")}</small></div>
  <div class="ibig">+8<small>rank change 2020–25</small></div>
  <div class="ibig">0.669<small>PHDI · +18 ranks vs HDI</small></div>
</div>
<div class="two">
<div>
<h4>India's HDI journey 1990 → 2025</h4>
{line_chart([{"name": "India", "points": [(0, .436), (10, .505), (20, .589), (30, .652), (32, .676), (33, .692), (34, .699), (35, .700)], "color": ORANGE, "labels": False, "width": 3.5}],
             [str(y) if y % 10 == 0 else "" for y in range(1990, 2026)], width=430, height=240, ymin=.4, ymax=.75, yticks=[.4, .5, .55, .6, .7],
             hlines=[(.700, "High threshold", GREEN), (.550, "Medium threshold", "#f08c00")],
             annotations=[(0, .436, "1990: 0.436", ORANGE), (20, .589, "2010: 0.589", ORANGE), (34, .699, "2024: 0.699", ORANGE)])}
<p class="small">The jump from 0.699 (2024) to 0.700 (2025) moved India from <b>Medium to High</b>. Average yearly HDI growth 1990–2025: 1.36%.</p>
</div>
<div>
<h4>The HDI components</h4>
<table class="mini">
<tr><td>Life expectancy</td><td><b>72.5 yrs</b></td></tr>
<tr><td>Expected years of schooling</td><td><b>13.0</b></td></tr>
<tr><td>Mean years of schooling</td><td><b>7.3</b></td></tr>
<tr><td>GNI per capita (2021 PPP $)</td><td><b>10,332</b></td></tr>
<tr><td>GNI rank minus HDI rank</td><td>−6</td></tr>
</table>
<h4>Women vs men (GDI = 0.880, group 5)</h4>
{hbar([("Female HDI", .648), ("Male HDI", .736)], width=430, label_w=110, color="#e64980", value_fmt=lambda v: f"{v:.3f}", maxv=.9, bar_h=16, gap=6, highlight={"Male HDI"}, hl_color=UN)}
<table class="mini"><tr><th></th><th>Female</th><th>Male</th></tr>
<tr><td>Life expectancy</td><td>74.1</td><td>71.0</td></tr><tr><td>Mean yrs schooling</td><td>6.2</td><td>8.5</td></tr>
<tr><td>GNI per capita ($)</td><td>5,290</td><td>15,069</td></tr><tr><td>Labour force participation</td><td>34.0%</td><td>77.1%</td></tr></table>
</div></div>
<div class="stats">
  {stat("0.490", "IHDI (inequality-adjusted)", "30.0% lost to inequality", RED)}
  {stat("0.380", "GII (Gender Inequality)", "rank 106 · MMR 80 · women MPs 14.7%", "#e64980")}
  {stat("16.4%", "MPI headcount (2019/21)", "MPI 0.069 · intensity 42.0% · about 23.8 crore people (2024)", ORANGE)}
  {stat("2.2 t", "CO₂ per capita (production)", "PHDI only 4.4% below the HDI", GREEN)}
</div>
<div class="small hl-box"><b>India in the HDR's stories:</b> {mark("89%")} of Indians favour the 30×30 nature target · the collapse of vultures raised human mortality by over 4% (about $70 bn a year in damages) · nature loss could add up to <b>$49 bn</b> a year to India's sovereign debt costs (China $70 bn) · 548 women run community water ATMs in 23 cities across 11 states · Bibifathima Self Help Group won the <b>Equator Prize 2025</b>, supporting 5,000+ millet farmers.</div>
{tip("India = <b>127 · 0.700 · High</b>. Remember <b>&quot;one-two-seven, seven-zero-zero&quot;</b>.")}
'''
pages.append(card("18 · India's profile card: HDR 2026", india))

fam = f'''
<table class="cmp">
<tr><th>Index</th><th>What it measures</th><th>World</th><th>India</th></tr>
<tr><td><b>HDI</b></td><td>Health, education, income (geometric mean)</td><td>0.764</td><td>0.700 (rank 127)</td></tr>
<tr><td><b>IHDI</b></td><td>HDI adjusted for inequality within each dimension</td><td>0.600 (21.5% loss)</td><td>0.490 (30.0% loss)</td></tr>
<tr><td><b>GDI</b></td><td>Ratio of female HDI to male HDI (groups 1–5; 1 = most equal)</td><td>0.954</td><td>0.880 (group 5)</td></tr>
<tr><td><b>GII</b></td><td>Gender inequality: reproductive health, empowerment, labour market (lower is better)</td><td>0.441</td><td>0.380 (rank 106)</td></tr>
<tr><td><b>MPI</b></td><td>Acute poverty across health, education and living standards (with OPHI); poor = deprivation score ≥ 33.33%</td><td>1.2 bn poor (108 countries)</td><td>0.069 · 16.4%</td></tr>
<tr><td><b>PHDI</b></td><td>HDI adjusted for planetary pressures (CO₂ per person + material footprint)</td><td>—</td><td>0.669 (4.4% below HDI)</td></tr>
<tr class="new"><td><b>PHI</b> {mark("NEW")}</td><td>Human exposure to 6 planetary hazards (district level)</td><td colspan="2">Correlation with HDI: <b>r = −0.47</b> (countries)</td></tr>
<tr class="new"><td><b>NRI</b> {mark("NEW")}</td><td>Is nature accessible, respected and safeguarded? (3 dimensions, 6 indicators)</td><td>0.592 (avg of 152)</td><td>not in the extract</td></tr>
</table>
<div class="small hl-box"><b>MPI cut-offs:</b> vulnerable = 20% to under 33.33% · poor = ≥ 33.33% · severely poor = ≥ 50% deprivation score.</div>
{tip("Gender pair: <b>GDI</b> = <b>D</b>ifference between women and men (higher is better); <b>GII</b> = <b>I</b>nequality (lower is better).")}
'''
pages.append(card("19 · The family of HDR indices: what each one measures", fam))

phi = f'''
<div class="hazards">
  <div class="hz" style="background:#e03131">🔥<b>Extreme heat & humidity</b><small>heat index</small></div>
  <div class="hz" style="background:#f08c00">🏜<b>Drought stress</b><small>SPEI-12</small></div>
  <div class="hz" style="background:{UN}">🌧<b>Extreme precipitation</b><small>days with &gt;20 mm rain</small></div>
  <div class="hz" style="background:#1971c2">🌊<b>Flooding</b><small>100-year flood height</small></div>
  <div class="hz" style="background:#5f3dc4">🌀<b>Tropical cyclones</b></div>
  <div class="hz" style="background:#a61e4d">🌲<b>Wildfires</b></div>
</div>
{flow([("6 hazards", "Exposure is measured locally (district / grid level)", NAVY), ("Percentile scores", "Each hazard is converted to relative human exposure", TEAL), ("Equal weights", "Combined linearly into one composite PHI", ORANGE), ("Finding", "Lower-HDI places face {}".format(mark("more overlapping hazards")), RED)])}
<h4>The link between PHI and HDI at four scales (correlation r)</h4>
{hbar([("Country (n = 191)", .47), ("State / province (n = 3,219)", .30), ("District (n = 46,857)", .26), ("Grid cells (n = 118,941)", .17)], color=RED, label_w=230, value_fmt=lambda v: f"r = −{v:.2f}", maxv=.6, bar_h=18)}
<div class="small hl-box">All four correlations are <b>negative</b> (higher HDI, less exposure). People in lower-HDI countries with the highest exposure <b>worry the most</b> about extreme weather and feel they have the <b>least agency</b> (Gallup / Lloyd's Register Foundation World Risk Poll 2026).</div>
{tip("Six hazards: <b>H-D-P-F-C-W</b>: &quot;<b>H</b>ot <b>D</b>ry <b>P</b>ouring <b>F</b>looding <b>C</b>yclone <b>W</b>ildfire&quot;.")}
'''
pages.append(card("20 · Planetary Hazards Index (PHI): new in HDR 2026", phi))

# NRI flower svg
import math
petals = [("1A", "Shared landscapes", "#2f9e44", 1), ("1B", "Urban open space", "#69db7c", 1),
          ("2A", "Climate-friendly economy", "#1971c2", 2), ("2B", "Biodiversity-friendly consumption", "#74c0fc", 2),
          ("3A", "Habitat conserved", "#e8590c", 3), ("3B", "Clean air & water", "#ffa94d", 3)]
fl = ['<svg viewBox="0 0 440 360" width="100%" xmlns="http://www.w3.org/2000/svg">']
cx, cy = 220, 180
for i, (code, name, col, d) in enumerate(petals):
    a = -90 + i * 60
    fl.append(f'<ellipse cx="{cx}" cy="{cy-75}" rx="38" ry="72" fill="{col}" opacity=".9" transform="rotate({a+90} {cx} {cy})"/>')
for i, (code, name, col, d) in enumerate(petals):
    a = math.radians(-90 + i * 60)
    tx, ty = cx + 112 * math.cos(a), cy + 112 * math.sin(a)
    fl.append(f'<text x="{tx:.0f}" y="{ty+5:.0f}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" font-family="Inter">{code}</text>')
    lx, ly = cx + 168 * math.cos(a), cy + 168 * math.sin(a)
    anchor = "middle" if abs(math.cos(a)) < .3 else ("start" if math.cos(a) > 0 else "end")
    fl.append(f'<text x="{lx:.0f}" y="{ly+4:.0f}" text-anchor="{anchor}" font-size="11" font-weight="700" fill="#1b2333" font-family="Inter">{name}</text>')
fl.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#fff" stroke="#1b2333" stroke-width="2"/><text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="16" font-weight="800" font-family="Inter">NRI</text></svg>')
flower = "".join(fl)

nri = f'''
<div class="two">
<div>{flower}<p class="small" style="text-align:center">The report draws the NRI as a <b>flower</b>: 6 indicators = 6 petals. "No group of countries has the whole flower."</p></div>
<div>
<table class="cmp">
<tr><th>Dimension</th><th>Indicators (each 1/6 weight)</th></tr>
<tr><td style="color:#2f9e44"><b>1 · Nature is ACCESSIBLE</b></td><td>1A Shared landscapes (≥ 20% habitat cover in working lands)<br>1B Accessible urban open space (within 400 m; SDG 11.7.1)</td></tr>
<tr><td style="color:#1971c2"><b>2 · Nature is RESPECTED</b></td><td>2A Climate-friendly economy (CO₂ per person, inverted)<br>2B Biodiversity-friendly consumption (extinction risk, inverted)</td></tr>
<tr><td style="color:#e8590c"><b>3 · Nature is SAFEGUARDED</b></td><td>3A Habitat conserved (KBAs under protected areas / OECMs)<br>3B Clean air and water (AQI + water BOD)</td></tr>
</table>
<p class="small"><b>Maths:</b> arithmetic mean within a dimension, <b>geometric mean across dimensions</b> (same skeleton as the HDI).</p>
</div></div>
<div class="stats">
  {stat("152", "Countries scored", "of 194; 42 lack one indicator", UN)}
  {stat("0.592", "Average score", "0.54 when weighted by population")}
  {stat("0.334–0.803", "Range", "no country reaches 1", GREEN)}
  {stat("+0.091", "Correlation with HDI", "almost none: you cannot predict one from the other", RED)}
</div>
'''
nri2 = f'''
<div class="two">
<div>
<h4>NRI by HDI group: a "U-shape"</h4>
{vgroup(["Low HDI", "Medium HDI", "High HDI", "Very high HDI"], [("NRI average", [.62, .57, .55, .61])], width=430, height=210, maxv=.75, value_fmt=lambda v: f"{v:.2f}", colors=(UN,))}
<p class="small">The bottom and the top score <b>almost the same</b>; the <b>middle is lowest</b>.</p>
</div>
<div>
<h4>NRI by UNDP region</h4>
{hbar([("Outside UNDP regions", .65), ("Sub-Saharan Africa", .61), ("Latin America & Caribbean", .57), ("South Asia", .56), ("Europe & Central Asia", .56), ("East Asia & Pacific", .54), ("Arab States", .51)], width=430, label_w=180, color="#2f9e44", value_fmt=lambda v: f"{v:.2f}", maxv=.8, bar_h=16, gap=6, highlight={"South Asia"})}
</div></div>
<div class="two small">
<div class="hl-box"><b>Poorer countries are strong on:</b> shared landscapes (1A) and a climate-friendly economy (2A), because people live closer to nature and emit less.</div>
<div class="hl-box"><b>Richer countries are strong on:</b> urban open space (1B) and habitat conserved (3A), but they emit more per person.</div>
</div>
<div class="small hl-box">Built through consultations from <b>2023</b> with about <b>390–400 experts in 50+ countries</b>, considering <b>200+ candidate indicators</b>. The NRI correlates most with the <b>Environmental Performance Index (r = 0.43)</b>. Countries with <b>both high HDI and high NRI</b> report the <b>lowest loneliness</b>.</div>
{tip("NRI = <b>A-R-S</b>: nature is <b>A</b>ccessible, <b>R</b>espected, <b>S</b>afeguarded. Group averages <b>.62 / .57 / .55 / .61</b>: a U-shape.")}
'''
pages.append(card("21 · Nature Relationship Index (NRI): the flower diagram", nri))
pages.append(card("21b · NRI results: who scores what", nri2))

nums = f'''
<div class="stats">
  {stat("30 : 1", "Nature-harmful vs nature-protective investment", "", RED)}
  {stat("$1 → $15", "Return on integrated climate + clean-air action", "could avoid 144 million premature deaths by 2050", GREEN)}
  {stat("51% vs 10%", "Americans who see climate change as very serious vs what they think others believe", "&quot;pluralistic ignorance&quot;", ORANGE)}
  {stat("~7 in 10", "People willing to cooperate on climate goals", "but many doubt that others are", UN)}
  {stat("$400 mn + 10,000 jobs", "OECS 30×30 programme (Eastern Caribbean)", "protect 30% of land and ocean by 2030")}
  {stat("1%", "of South Africa's social-protection budget", "to manage a 10% coal-job displacement", MUTED)}
  {stat("5–10 min", "Walk to green space (300–800 m)", "city policy, e.g. Bangkok", GREEN)}
  {stat("39%", "Trust leaders to decide right for a sustainable future", "9-country survey", RED)}
</div>
<h4>Three levers for better people–nature relationships</h4>
{flow([("PEOPLE", "Broaden human–nature capabilities: restore everyday contact with nature, citizen agency, community stewardship, ecological-law movements. Reverse the &quot;extinction of experience&quot;.", GREEN),
       ("ECONOMICS", "Treat the relationship as a development asset: economic multipliers, regenerative farming, managed transitions, scale effects, inclusive metrics beyond GNI, sovereign risk.", UN),
       ("POLITICS", "Mobilise action in a polarised world: correct misperceptions, move from fear to reciprocity, anchor expectations, use the NRI as a focal point.", ORANGE)])}
<div class="quote2">"Rather than seeing people as a destructive force to be constrained, it is time to empower them by mobilizing their shared aspirations for a better future so that people and nature can thrive together." <span>— Pedro Conceição</span></div>
<div class="quote2">"COP31 ended without consensus, but this report gives us reason for hope… People are often closer together than they think." <span>— Alexander De Croo</span></div>
<p class="small">Other names cited: <b>Aldo Leopold</b> (<i>A Sand County Almanac</i>, 1949, "land ethic") · <b>Partha Dasgupta</b> (2021: cultivate "an affection for Nature") · Advisory Board co-chairs <b>Laura Chinchilla</b> and <b>A. Michael Spence</b> · Indian board member <b>Kaushik Basu</b>.</p>
'''
pages.append(card("22 · Key numbers, quotes and policy levers", nums))

recallB = f'''
<table class="recall">
<tr><th colspan="2">HDR 2026: last-minute recall</th></tr>
<tr><td>Title</td><td><i>Thriving Together</i>: Advancing Human Development on a Shared Path for People and Nature</td></tr>
<tr><td>Released / launched</td><td>1 Dec 2026 (New York) · global launch <b>4 Dec 2026, Bonn</b></td></tr>
<tr><td>People</td><td>UNDP Administrator <b>Alexander De Croo</b> · HDRO Director <b>Pedro Conceição</b></td></tr>
<tr><td>World HDI</td><td><b>0.764</b> (+0.001) · very-high (0.800) by <b>2060</b>, not 2030</td></tr>
<tr><td>Top / bottom</td><td>1 Iceland 0.975 · 2 Norway · 3 Switzerland · 193 South Sudan 0.410</td></tr>
<tr><td>India</td><td><b>127 · 0.700 · High</b> (up from Medium) · LE 72.5 · EYS 13.0 · MYS 7.3 · GNI $10,332</td></tr>
<tr><td>India other indices</td><td>IHDI 0.490 · GDI 0.880 · GII 0.380 (106) · MPI 16.4% · PHDI 0.669</td></tr>
<tr><td>Neighbours</td><td>China 74 (Very High) · Sri Lanka 91 · Bhutan 125 · Bangladesh 134 · Nepal 144 · Pakistan 166 (Medium)</td></tr>
<tr><td>Poverty</td><td><b>1.2 bn</b> in acute MPI poverty, the first rise since 2010</td></tr>
<tr><td>New index 1</td><td><b>PHI</b>: 6 hazards; higher exposure where HDI is lower (r = −0.47)</td></tr>
<tr><td>New index 2</td><td><b>NRI</b>: 152 countries · 3 dimensions / 6 indicators · avg 0.592 · range 0.334–0.803</td></tr>
<tr><td>NRI by HDI group</td><td>Low 0.62 · Medium 0.57 · High 0.55 · Very high 0.61 (the middle is lowest)</td></tr>
<tr><td>Loneliness</td><td>16% globally · lowest where both HDI and NRI are high</td></tr>
<tr><td>Ultra high</td><td>HDI ≥ 0.900 highlighted inside the very-high group</td></tr>
</table>
'''
qsB = f'''
<h4>Practice questions (answers at the bottom)</h4>
<ol class="qs">
<li>Under RB-IOS 2026, the maximum compensation for consequential loss is: (a) ₹20 lakh (b) ₹25 lakh (c) ₹30 lakh (d) ₹50 lakh</li>
<li>Which RE group recorded the highest YoY rise in complaints in FY26? (a) Private banks (b) NBFCs (c) SFBs (d) NBPSPs</li>
<li>The CRPC under RB-IOS is located in: (a) Mumbai (b) Kochi (c) Chandigarh (d) Bhubaneswar</li>
<li>State and Central Co-operative Banks came under RB-IOS from: (a) 1 Jul 2026 (b) 1 Nov 2025 (c) 16 Jan 2026 (d) 12 Nov 2021</li>
<li>India's HDI rank in HDR 2026 is: (a) 130 (b) 127 (c) 134 (d) 125</li>
<li>Which is NOT a dimension of the NRI? (a) Accessible (b) Respected (c) Restored (d) Safeguarded</li>
<li>The 2026 HDR global launch took place in: (a) New York (b) Geneva (c) Bonn (d) Belém</li>
<li>Which category had the largest share of complaints at the ORBIOs in FY26? (a) Credit card (b) Mobile banking (c) Loans and advances (d) ATM/Debit card</li>
</ol>
<p class="ans">Answers: 1-c · 2-b · 3-c · 4-b · 5-b · 6-c · 7-c · 8-c</p>
'''
pages.append(card("B · One-page recall sheet: HDR 2026", recallB, "recall-card"))
pages.append(card("Practice questions: both parts", qsB))

pages.append(f'''<div class="endq">"The secret of getting ahead is getting started." <span>— Mark Twain</span><br><small>Revise these pages once more the night before the exam. You've got this!</small></div>''')

CSS = Path(__file__).with_name("style.css").read_text()
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Visual Recall Notes: RBI Ombudsman 2025-26 and UNDP HDR 2026</title>
<style>{CSS}</style></head><body><div class="wm">RBI GRADE A</div>{''.join(pages)}</body></html>"""
OUT.write_text(html)
print("wrote", OUT)
