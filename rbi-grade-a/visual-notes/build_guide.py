"""Beginner's guide (explains everything from zero) -> beginner_guide.html -> PDF via render_guide.js."""

from pathlib import Path
from charts import hbar, vgroup, donut, line_chart, stacked_100, MUTED

OUT = Path(__file__).with_name("beginner_guide.html")
NAVY, TEAL, ORANGE, RED, GREEN, UN = "#14365d", "#0f7c8c", "#d9480f", "#c92a2a", "#2b8a3e", "#0468b1"
pct = lambda v: f"{v:.2f}%"
pct1 = lambda v: f"{v:.1f}%"


def m(s):
    return f"<mark>{s}</mark>"


def simple(body):
    return f'<div class="bx simple"><div class="bxh">💡 In simple words</div>{body}</div>'


def example(body, title="Example"):
    return f'<div class="bx ex"><div class="bxh">🧾 {title}</div>{body}</div>'


def exam(body):
    return f'<div class="bx exam"><div class="bxh">🎯 Why this matters for the exam</div>{body}</div>'


def remember(body):
    return f'<div class="bx rem"><div class="bxh">🧠 Remember it like this</div>{body}</div>'


def chartbox(title, svg, shows, means):
    return (f'<div class="chartbox"><div class="cbt">📊 {title}</div>{svg}'
            f'<div class="cbx"><p><b>What the chart shows:</b> {shows}</p><p><b>What it means:</b> {means}</p></div></div>')


def check(qs):
    items = "".join(f"<li>{q}<div class='qa'>Answer: {a}</div></li>" for q, a in qs)
    return f'<div class="bx check"><div class="bxh">✅ Check yourself</div><ol>{items}</ol></div>'


def chapter(num, title, color, body, sub=""):
    return (f'<section class="chap"><div class="chead" style="background:{color}"><span class="cnum">{num}</span>'
            f'<div><div class="ctitle">{title}</div><div class="csub">{sub}</div></div></div>{body}</section>')


def gloss(rows):
    r = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td class='eg'>{c}</td></tr>" for a, b, c in rows)
    return f'<table class="gl"><tr><th>Word</th><th>What it means</th><th>Everyday example</th></tr>{r}</table>'


P = []

# ---------------------------------------------------------------- COVER
P.append(f"""
<div class="cover">
  <div class="cover-top">RBI GRADE A · BEGINNER'S GUIDE</div>
  <h1>Learn It From Zero</h1>
  <p class="cover-sub">The RBI Ombudsman Report 2025-26 and the UN Human Development Report 2026, explained step by step in simple words</p>
  <div class="cover-grid">
    <div class="cbox" style="border-color:{NAVY}"><div class="ctag" style="background:{NAVY}">PART A</div>
      <h2>How does a bank customer get justice?</h2><p>What an "Ombudsman" is, how a complaint travels, and what happened to 3.68 lakh complaints in 2025-26.</p></div>
    <div class="cbox" style="border-color:{UN}"><div class="ctag" style="background:{UN}">PART B</div>
      <h2>How do we measure a good life?</h2><p>What the HDI is, how India's score of 0.700 is calculated, and why the world's progress is slowing down.</p></div>
  </div>
  <div class="legend-box">
    <b>How to read this guide.</b> Each chapter follows the same path:<br>
    <span class="pill" style="background:#e7f5ff;color:#1864ab">💡 In simple words</span> → <span class="pill" style="background:#fff4e6;color:#d9480f">🧾 Example</span> →
    <span class="pill" style="background:#f3f0ff;color:#5f3dc4">📊 Chart + what it means</span> → <span class="pill" style="background:#ebfbee;color:#2b8a3e">🎯 Exam angle</span> →
    <span class="pill" style="background:#fff9db;color:#e67700">🧠 Remember it</span> → <span class="pill" style="background:#e6fcf5;color:#0f7c8c">✅ Check yourself</span><br>
    <mark>Yellow highlight</mark> = a fact to memorise. Read slowly: understand first, memorise later.
  </div>
  <blockquote>"An investment in knowledge pays the best interest." <span>— Benjamin Franklin</span></blockquote>
</div>
""")

# ================================================================ PART A
P.append(f'<div class="page-break"></div><h2 class="part" style="background:{NAVY}">PART A · The RBI Ombudsman: how bank customers get justice</h2>')

P.append(chapter("A1", "Start here: the big picture", NAVY, f"""
<p class="big">Imagine this. Your bank wrongly deducts <b>₹2,000</b> from your account. You call the bank and write to them. Nothing happens. A month passes.</p>
<p class="big">Where do you go now? Going to court is slow and costly, and you need a lawyer. So the <b>Reserve Bank of India (RBI)</b> created a <b>free, simple and fast</b> option: the <b>RBI Ombudsman</b>.</p>
{simple(f'''An <b>Ombudsman</b> is a neutral officer who listens to complaints from common people against big organisations and tries to settle them fairly.<br>
The <b>RBI Ombudsman</b> is like a <b>free referee</b> between <b>you</b> and your <b>bank</b> (or NBFC, payment app or credit bureau).<br>
The rules for how this referee works are written in a scheme called the {m("Reserve Bank – Integrated Ombudsman Scheme, 2021 (RB-IOS)")}.''')}
<div class="flow3">
  <div class="f3" style="border-color:{RED}"><div class="f3h" style="background:{RED}">😟 Problem</div>The bank does not solve your complaint, or does not reply within <b>30 days</b></div>
  <div class="ar">➜</div>
  <div class="f3" style="border-color:{NAVY}"><div class="f3h" style="background:{NAVY}">⚖️ RBI Ombudsman</div>You complain online for <b>free</b>, with no lawyer needed</div>
  <div class="ar">➜</div>
  <div class="f3" style="border-color:{GREEN}"><div class="f3h" style="background:{GREEN}">🙂 Solution</div>A settlement, an order to the bank (an "Award") or a clear rejection</div>
</div>
<h4>What is the "Annual Report" you were given?</h4>
<p>Every year the RBI publishes a report card for this scheme. It says <b>how many complaints came in</b>, <b>against whom</b>, <b>about what</b>, <b>how many were solved</b> and <b>what changed</b> during the year. The report you studied covers {m("1 April 2025 to 31 March 2026")} (financial year 2025-26). It is published by the RBI's <b>Consumer Education and Protection Department (CEPD)</b>.</p>
{exam("Questions usually ask three kinds of things: (1) <b>basic facts about the scheme</b> (launch date, who is covered, the 30-day rule, the helpline number); (2) <b>numbers from the report</b> (total complaints, the biggest category, the biggest group); (3) <b>what's new</b> (RB-IOS 2026, higher compensation, co-operative banks added).")}
{remember("Ombudsman = <b>free referee</b>. Customer → Bank first → wait 30 days → then the RBI Ombudsman.")}
"""))

P.append(chapter("A2", "Words you must know first", NAVY, f"""
<p>Banking reports use many short forms. Learn these first and the rest of the report becomes easy.</p>
{gloss([
 ("Regulated Entity (RE)", "Any company that the RBI controls with its rules", "SBI, HDFC Bank, Bajaj Finance, Paytm, CIBIL"),
 ("Bank", "Takes deposits and gives loans", "SBI, ICICI Bank, a Regional Rural Bank"),
 ("NBFC", "Non-Banking Financial Company: gives loans but is not a full bank", "Bajaj Finance, Muthoot Finance (gold loans)"),
 ("NBPSP", "Non-Bank Payment System Participant: a payment company that is not a bank", "Mobile wallets, payment gateways"),
 ("CIC", "Credit Information Company (credit bureau): keeps your loan history and credit score", "CIBIL, Experian"),
 ("RBIO / ORBIO", "RBI Ombudsman / Office of the RBI Ombudsman. There are <b>24</b> such offices", "An ombudsman office in Mumbai, Delhi or Patna"),
 ("CEPD", "Consumer Education and Protection Department of the RBI, which runs the scheme", "The department in charge"),
 ("CMS", "Complaint Management System: the RBI's online complaint website (cms.rbi.org.in)", "Like a 'file a complaint' form online"),
 ("CRPC", "Centralised Receipt and Processing Centre in <b>Chandigarh</b>. It receives email and paper complaints and checks them first", "A sorting office for letters"),
 ("Contact Centre (CC)", "RBI's helpline <b>14448</b>, which answers questions about complaints", "A customer-care number"),
 ("IVRS", "Interactive Voice Response System: the automatic phone menu", "'Press 1 for Hindi…'"),
 ("Maintainable", "A complaint that is allowed and will be examined", "A valid case"),
 ("Non-maintainable", "A complaint that cannot be accepted under the rules (Clause 10)", "Filed in the wrong place, or the bank was never approached"),
 ("First Resort Complaint (FRC)", "A complaint sent to the Ombudsman <b>without first going to the bank</b>", "Skipping the bank and going straight to the RBI"),
 ("Settlement", "The problem is solved by agreement. Three ways: facilitation, conciliation, mediation", "The bank agrees to refund"),
 ("Award", "A formal order by the Ombudsman telling the bank to fix the problem or pay", "Like a judge's order"),
 ("Appellate Authority", "Where you appeal if you're unhappy with the decision: the Executive Director in charge of CEPD", "A higher officer who re-checks the case"),
 ("Internal Ombudsman (IO)", "A senior person inside a bank who re-checks rejected complaints before they reach the RBI", "The bank's own internal judge"),
])}
{remember("<b>RE</b> = whoever the RBI regulates (Bank, NBFC, NBPSP, CIC). <b>RBIO</b> = the referee. <b>CRPC</b> = the sorting office in Chandigarh. <b>CMS</b> = the website. <b>14448</b> = the helpline.")}
"""))

P.append(chapter("A3", "Why was RB-IOS 2021 created?", NAVY, f"""
<p>Before 2021 there were <b>three separate Ombudsman schemes</b>, one for each kind of company. A customer first had to work out which scheme applied. That was confusing.</p>
<div class="merge">
  <div class="mold">Banking Ombudsman Scheme <b>2006</b><br><small>for banks</small></div>
  <div class="mold">Ombudsman Scheme for NBFCs <b>2018</b><br><small>for NBFCs</small></div>
  <div class="mold">Ombudsman Scheme for Digital Transactions <b>2019</b><br><small>for payment apps</small></div>
  <div class="mdown">▼ merged into one ▼</div>
  <div class="mnew">Reserve Bank – Integrated Ombudsman Scheme, 2021<br><small>launched {m("12 November 2021")} · "One Nation, One Ombudsman"</small></div>
</div>
{simple("<b>Integrated</b> means joined together. Now there is <b>one scheme, one website and one helpline</b> for all customers of all RBI-regulated companies. It no longer matters which Ombudsman office is in your city, because complaints are shared out among all <b>24</b> offices.")}
<h4>Key facts about the scheme</h4>
<table class="facts">
<tr><td>Purpose</td><td>An <b>Alternate Grievance Redress (AGR)</b> system: quick and <b>free of cost</b>, an alternative to courts</td></tr>
<tr><td>When can you use it?</td><td>When the RE rejects your complaint, gives an unsatisfactory reply, or {m("does not reply within 30 days")}</td></tr>
<tr><td>Who runs it?</td><td>The RBI's <b>CEPD</b>, through {m("24 Ombudsman offices (ORBIOs)")}</td></tr>
<tr><td>Sorting office</td><td>{m("CRPC, Chandigarh")}, set up in November 2021 along with the scheme</td></tr>
<tr><td>Helpline</td><td>{m("14448")}, run from <b>Chandigarh, Kochi and Bhubaneswar</b></td></tr>
<tr><td>Appeal goes to</td><td>{m("The Executive Director in charge of CEPD")} (the Appellate Authority)</td></tr>
</table>
{check([("Which three schemes were merged into RB-IOS 2021?", "Banking Ombudsman Scheme 2006, Ombudsman Scheme for NBFCs 2018 and Ombudsman Scheme for Digital Transactions 2019"),
        ("After how many days without a reply from the bank can you go to the RBI Ombudsman?", "30 days"),
        ("Where is the CRPC?", "Chandigarh")])}
"""))

P.append(chapter("A4", "Who can you complain against?", NAVY, f"""
<p>The scheme does <b>not</b> cover every financial company. Think of it as a list of "players" the referee can blow the whistle on.</p>
<div class="tree">
  <div class="tkids">
    <div class="tk" style="border-color:{NAVY}"><div class="tkh" style="background:{NAVY}">① Banks</div>
      <ul><li>All commercial banks (public, private, foreign, small finance, payments banks)</li><li>Regional Rural Banks</li><li>{m("State and Central Co-operative Banks")}: <b>newly added from 1 Nov 2025</b></li>
      <li>Urban Co-operative Banks (scheduled ones, plus non-scheduled ones with deposits of {m("₹50 crore or more")})</li></ul></div>
    <div class="tk" style="border-color:{TEAL}"><div class="tkh" style="background:{TEAL}">② NBFCs</div>
      <ul><li>NBFCs that take deposits, <b>or</b></li><li>NBFCs that deal with customers and have assets of {m("₹100 crore or more")}</li></ul></div>
    <div class="tk" style="border-color:{ORANGE}"><div class="tkh" style="background:{ORANGE}">③ System Participants</div>
      <ul><li>Payment companies (wallets, payment aggregators and others defined in the Scheme)</li></ul></div>
    <div class="tk" style="border-color:{GREEN}"><div class="tkh" style="background:{GREEN}">④ CICs</div>
      <ul><li>Credit bureaus such as CIBIL</li></ul></div>
  </div>
</div>
{simple("Why the ₹50 crore and ₹100 crore limits? Very small co-operative banks and NBFCs are left out so that the scheme focuses on companies that serve many customers. The size is checked from the <b>audited balance sheet of the previous year</b>.")}
<div class="bx no"><div class="bxh">⛔ NBFCs that are NOT covered</div>{m("Housing Finance Companies (HFCs)")}, Core Investment Companies, Infrastructure Debt Fund-NBFCs, NBFC-Infrastructure Finance Companies, Non-Operative Financial Holding Companies, Primary Dealers and Mortgage Guarantee Companies.</div>
{example("Ravi has a home loan from a Housing Finance Company and a gold loan from a large NBFC. He <b>can</b> use the RBI Ombudsman for the gold loan, but <b>not</b> for the home loan, because HFCs are excluded.")}
{exam("A real past question (PFRDA Grade A 2021): <i>Which of the following is not covered under the Integrated Ombudsman Scheme?</i> Answer: <b>Housing Finance Companies</b>.")}
{remember("\"<b>Co-op 50, NBFC 100, HFC zero</b>\": co-op banks from ₹50 cr deposits, NBFCs from ₹100 cr assets, HFCs not at all.")}
"""))

P.append(chapter("A5", "The journey of a complaint: Priya's story", NAVY, f"""
<p>Let's follow one complaint from start to finish. Read it like a story; it covers the whole process.</p>
<div class="story">
<div class="st"><span class="sn">1</span><div><b>The problem.</b> Priya buys a phone online with her credit card and later returns it. The shop says it has refunded the money, but her card bill still shows the charge.</div></div>
<div class="st"><span class="sn">2</span><div><b>Go to the bank first.</b> Priya writes to her card-issuing bank. {m("This step is compulsory.")} If she skips it, her complaint is closed as a <b>First Resort Complaint</b>.</div></div>
<div class="st"><span class="sn">3</span><div><b>Wait 30 days.</b> The bank does not reply for 30 days. (If the bank had rejected her complaint or replied unsatisfactorily, she could also move ahead.)</div></div>
<div class="st"><span class="sn">4</span><div><b>File with the RBI.</b> She files online on the <b>CMS portal</b>. Online complaints go <b>automatically to an Ombudsman office (ORBIO)</b>. If she had sent an email or a letter instead, it would first go to the <b>CRPC in Chandigarh</b>, which scans it and checks that it is valid.</div></div>
<div class="st"><span class="sn">5</span><div><b>Is it a valid case?</b> The office checks the complaint against the rules in <b>Clause 10</b>. Priya's case is valid (<b>maintainable</b>).</div></div>
<div class="st"><span class="sn">6</span><div><b>Try to settle.</b> The Ombudsman first tries to get both sides to agree, through <b>facilitation, conciliation or mediation</b>. The bank checks again and refunds Priya. Case closed by <b>settlement</b>. 🎉</div></div>
<div class="st"><span class="sn">7</span><div><b>If there were no settlement</b>, the Ombudsman could either pass an <b>Award</b> (an order to the bank to refund or pay compensation) or <b>reject</b> the complaint if the bank had followed all the rules.</div></div>
<div class="st"><span class="sn">8</span><div><b>Appeal.</b> If Priya (or the bank) disagrees with the decision, she can appeal to the <b>Appellate Authority: the Executive Director in charge of CEPD</b>.</div></div>
</div>
<div class="vflow">
  <div class="vstep">Customer → <b>RE first</b></div><div class="vdown">▼ no reply in 30 days / not satisfied</div>
  <div class="vstep">File on <b>CMS portal</b> (direct to ORBIO) <i>or</i> by email or letter (via <b>CRPC</b>)</div><div class="vdown">▼ check under Clause 10</div>
  <div class="split2"><div class="vstep red">❌ Non-maintainable → closed</div><div class="vstep green">✔ Maintainable → settlement attempt</div></div>
  <div class="vdown">▼ no settlement</div>
  <div class="split2"><div class="vstep">📜 Award (order to the RE)</div><div class="vstep">✖ Rejection (no fault of the RE)</div></div>
  <div class="vdown">▼ unhappy?</div>
  <div class="vstep">⚖️ Appeal to the <b>Appellate Authority</b> (ED, CEPD)</div>
</div>
{remember("Priya's 8 steps in one line: <b>Problem → Bank → 30 days → CMS → Check → Settle → Award/Reject → Appeal</b>.")}
"""))

clause = [
 ("Addressed to other authorities", "You wrote to someone else (a ministry, the police) and only copied the RBI", "10(1)(c)"),
 ("General grievance against management", "You are unhappy with a bank's top management in general, not a service problem", "10(1)(d)"),
 ("Outside the RBI's purview", "The service is not regulated by the RBI (e.g. insurance or mutual funds)", "10(1)(f)"),
 ("Dispute between two REs", "Bank vs bank fights are not covered", "10(1)(g)"),
 ("Employee–employer dispute", "A bank staff member complaining about their job", "10(1)(h)"),
 ("RE not under the scheme", "e.g. a Housing Finance Company", "10(1)(j)"),
 ("First Resort Complaint", "You did not go to the bank first", "10(2)(a)(i)"),
 ("Duplicate", "The same complaint is already pending or decided", "10(2)(b)(i)"),
 ("Sub judice", "The matter is already in a court, tribunal or arbitration", "10(2)(b)(ii)"),
 ("Abusive / frivolous", "Not a genuine complaint", "10(2)(c)"),
 ("Incomplete", "Required details are missing (Clause 11)", "10(2)(e)"),
 ("Not properly represented", "Filed by a lawyer or third party without authorisation", "10(2)(f)"),
 ("Not a complaint", "Just a suggestion or a question", "12(1)"),
]
P.append(chapter("A6", "When is a complaint NOT accepted?", NAVY, f"""
<p>Many complaints are closed without being examined because they break a rule. These rules are in <b>Clause 10</b> of the scheme. Knowing them helps you understand the numbers later.</p>
<table class="gl"><tr><th>Reason</th><th>What it means (simple)</th><th>Clause</th></tr>
{"".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td class='eg'>{c}</td></tr>" for a, b, c in clause)}
</table>
{simple("The single biggest reason is the <b>First Resort Complaint</b>: people go straight to the RBI without giving their bank a chance. The RBI then tells them to approach the bank first and come back if the bank does not reply within 30 days.")}
{remember("If the RBI didn't make the rule, or you didn't go to the bank first, the Ombudsman can't help.")}
"""))

P.append(chapter("A7", "2025-26 in numbers: how many complaints?", NAVY, f"""
<p>Now we look at what actually happened in the year. Big numbers are easier to remember if you <b>round them</b> and <b>compare</b> them with last year.</p>
<div class="stats">
  <div class="stat"><div class="num">3,67,855</div><div class="lbl">complaints reached the 24 Ombudsman offices</div><div class="sub">≈ {m("3.68 lakh")} · last year 2,96,321 · ↑ {m("24.14%")}</div></div>
  <div class="stat"><div class="num" style="color:{GREEN}">96.36%</div><div class="lbl">disposal rate</div><div class="sub">3,77,001 disposed out of everything handled (last year 93.07%)</div></div>
  <div class="stat"><div class="num" style="color:{TEAL}">10,81,604</div><div class="lbl">complaints received at the CRPC</div><div class="sub">≈ 10.8 lakh · ↑ 18.68%</div></div>
  <div class="stat"><div class="num" style="color:{ORANGE}">13,67,707</div><div class="lbl">calls to helpline 14448</div><div class="sub">≈ 13.7 lakh · ↑ {m("47.45%")}</div></div>
</div>
{simple("Why are the CRPC's numbers bigger than the ORBIOs'? Every email or letter goes to the CRPC first. Most of these (about 9 in 10) are closed there because they are invalid. Only the valid ones are passed on to the Ombudsman offices. So the CRPC is the <b>big filter</b>, and the ORBIOs handle the <b>filtered cases</b>.")}
{chartbox("Complaints received and disposed at the Ombudsman offices (in lakh)",
          vgroup(["Received", "Disposed"], [("2023-24", [2.94, 2.84]), ("2024-25", [2.96, 2.91]), ("2025-26", [3.68, 3.77])], height=220, maxv=4.3, value_fmt=lambda v: f"{v:.2f}"),
          "Three years side by side. Both bars jumped in 2025-26.",
          "More people are complaining (complaints jumped by about 71,500 in one year), but the RBI also cleared more cases than it received, because it also finished old pending ones (21,637 brought forward from last year).")}
{example("<b>What is a \"disposal rate\"?</b> If 100 complaints were waiting and 96 were decided, the disposal rate is 96%. In 2025-26 the ORBIOs handled 3,91,242 complaints and decided 3,77,001, so the rate is 96.36%.", "Understanding the term")}
{example("In January 2026 the RBI ran a <b>2-month special campaign</b> to clear every complaint pending for <b>more than 30 days</b>. The offices disposed of <b>1.07 lakh</b> complaints (0.33 lakh in the complainant's favour), and by <b>28 Feb 2026</b> no complaint was pending for more than 30 days.", "Special campaign")}
{exam("Learn the headline: <b>3.68 lakh complaints, up 24.14%, with 96.36% disposed</b>. Also: helpline calls were up 47.45% (the fastest growth of all).")}
"""))

P.append(chapter("A8", "How did people complain, and who complained?", NAVY, f"""
{chartbox("How complaints reached the Ombudsman offices (%)",
          vgroup(["Online portal (CMS)", "Email", "Physical letter"], [("2023-24", [65.16, 23.61, 11.23]), ("2024-25", [65.92, 25.30, 8.78]), ("2025-26", [71.25, 22.20, 6.55])], height=230, maxv=82, value_fmt=lambda v: f"{v:.1f}"),
          "The share of each mode over three years.",
          "The online portal is growing (71.25%), and letters are disappearing (6.55%). Together, portal + email = <b>93.45% digital</b>. India is complaining online now.")}
{chartbox("Who filed the complaints in 2025-26",
          donut([("Individuals 86.44%", 86.44, NAVY), ("Others 4.14%", 4.14, "#adb5bd"), ("Limited companies 3.53%", 3.53, TEAL), ("Individual businesses 2.09%", 2.09, ORANGE), ("Partnerships 1.71%", 1.71, GREEN), ("PSUs, Govt depts, trusts, associations 2.09%", 2.09, "#7048e8")], size=170, center_top="86%", center_bottom="individuals", width=520),
          "A donut chart: each slice is one type of complainant.",
          "Nearly <b>9 out of 10</b> complaints come from ordinary individuals like you and me, not companies. That shows the scheme is mainly protecting common people.")}
{remember("<b>7 in 10</b> complaints come online, and <b>9 in 10</b> come from individuals.")}
"""))

P.append(chapter("A9", "Against whom were the complaints?", NAVY, f"""
<p>Think of 100 complaints. Here is roughly how they divide among the four types of companies:</p>
<div class="hundred">
  <div style="flex:79;background:{NAVY}">Banks 79</div><div style="flex:17;background:{TEAL}">NBFCs 17</div><div style="flex:2;background:{ORANGE}">2</div><div style="flex:1.5;background:{GREEN}">1.5</div>
</div>
<p class="small">Banks 79.17% · NBFCs 17.12% · payment companies (NBPSPs) 2.00% · credit bureaus (CICs) 1.50% · others 0.21%</p>
{simple("Why are banks on top? The report gives the reason: banks have the <b>largest customer base and the most transactions</b>. More customers means more complaints. It does not necessarily mean banks are worse.")}
{chartbox("Complaints by type of bank or company (share of total, with change from last year)",
          hbar([("Private Sector Banks", 39.01, "+29.04%"), ("Public Sector Banks", 31.52, "+12.43%"), ("NBFCs", 17.12, "+43.54%"), ("Payments Banks", 2.47, "+23.03%"), ("Small Finance Banks", 2.05, "+33.47%"), ("Foreign Banks", 2.04, "−4.32%"), ("Payment cos (NBPSPs)", 2.00, "+31.26%"), ("Credit bureaus (CICs)", 1.50, "+20.26%"), ("Co-operative Banks", 1.14, "+24.40%"), ("Regional Rural Banks", 0.94, "+14.84%")], color=NAVY, value_fmt=pct, note_col="vs last year", highlight={"Private Sector Banks", "NBFCs"}),
          "The length of each bar is that group's share of complaints. The right-hand column shows how much their complaints grew or fell compared with last year.",
          f"(1) <b>Private banks</b> received the most complaints ({m('39.01%')}), the top spot for the <b>second year in a row</b>, and their share is rising. (2) Public sector banks' share <b>fell</b> from 34.80% to 31.52%. (3) <b>NBFCs</b> saw the fastest rise: {m('+43.54%')}. (4) <b>Foreign banks</b> were the only group whose complaints <b>fell</b>.")}
{exam("Typical questions: \"Which group had the highest share?\" (private sector banks) · \"Which group had the highest growth?\" (NBFCs) · \"Which group declined?\" (foreign banks).")}
{remember("<b>Private is Most, NBFC is Fastest, Foreign is Falling.</b>")}
"""))

P.append(chapter("A10", "What were people complaining about?", NAVY, f"""
{chartbox("Complaint categories in 2025-26",
          hbar([("Loans and Advances", 32.09, "+36.15%"), ("Credit Card", 17.95, "+29.98%"), ("Deposit accounts", 16.13, "+18.88%"), ("Mobile / Electronic Banking", 14.92, "+9.90%"), ("Other products & services", 11.65, "+39.29%"), ("ATM / CDM / Debit card", 4.40, "−10.39%"), ("Remittance & collection", 1.22, "+21.45%"), ("Para-banking", 0.81, "−10.69%"), ("Pension", 0.68, "−7.83%"), ("Notes and coins", 0.15, "+42.46%")], color=TEAL, value_fmt=pct, note_col="vs last year", highlight={"Loans and Advances"}, label_w=230),
          "What the complaints were about, and how each topic changed from last year.",
          f"<b>Loans</b> are the number-one headache ({m('32.09%')}, about 1 in 3 complaints), then credit cards and deposit accounts. The top 5 categories make up {m('85.49%')} of all complaints. ATM/debit card complaints <b>fell</b> (−10.39%).")}
{example("<b>Loans and advances</b>: EMI wrongly calculated, loan closed but documents not returned, harsh recovery agents.<br><b>Credit card</b>: wrong charges, card not closed, a refund not credited.<br><b>Deposit accounts</b>: account frozen, minimum-balance charges, KYC problems.<br><b>Mobile/e-banking</b>: a UPI payment failed but money was deducted.<br><b>ATM/Debit card</b>: the ATM didn't give cash but the account was debited.", "What these categories look like in real life")}
<div class="bx simple"><div class="bxh">💡 Two useful details</div>For <b>banks and NBFCs</b>, the top category is <b>loans and advances</b>. For <b>payment companies (NBPSPs)</b>, it is <b>mobile/electronic banking</b>, which makes sense because that is their whole business. Most <b>credit card</b> complaints are against <b>private banks</b> (45,068 of 66,043).</div>
{remember("Top 5 in order: <b>L-C-D-M-A</b>: \"<b>L</b>oan <b>C</b>ard <b>D</b>eposit <b>M</b>obile <b>A</b>TM\".")}
"""))

P.append(chapter("A11", "What happened to the complaints?", NAVY, f"""
<p>Every complaint is first sorted into <b>maintainable</b> (valid) or <b>non-maintainable</b> (rejected at the door). Remember the rules from chapter A6.</p>
{chartbox("Out of every 100 complaints decided",
          stacked_100([("2023-24", [("Valid", 67.83), ("Invalid", 32.17)]), ("2024-25", [("Valid", 62.16), ("Invalid", 37.84)]), ("2025-26", [("Valid", 57.24), ("Invalid", 42.76)])], [GREEN, RED], label_w=80),
          "Green = maintainable (examined). Red = non-maintainable (closed at the door).",
          "In 2025-26, about <b>57 of every 100</b> were valid and <b>43 were invalid</b>. The invalid share is <b>rising every year</b>. One big reason is people skipping the bank (First Resort Complaints).")}
{chartbox("Why 1,61,212 complaints were invalid",
          hbar([("Didn't go to the bank first (FRC)", 31.88), ("Already pending / decided", 17.39), ("Complete info not given", 14.47), ("Bank's commercial judgement", 11.71), ("Bank acted on police (LEA) orders", 5.11), ("Not under RBI's control", 4.46), ("Addressed to other authorities", 4.43), ("Already in court (sub judice)", 2.99)], color=RED, value_fmt=pct, highlight={"Didn't go to the bank first (FRC)"}, label_w=250),
          "The reasons complaints were rejected at the door.",
          "About <b>1 in 3</b> invalid complaints were from people who did not approach their bank first. \"Commercial judgement\" means things like the bank deciding whether to give you a loan; the Ombudsman does not interfere in such business decisions.")}
{chartbox("How the 2,15,789 valid complaints ended",
          donut([("Settled / agreed 48.23%", 48.23, GREEN), ("Rejected (bank was right) 45.25%", 45.25, MUTED), ("Withdrawn by customer 6.49%", 6.49, ORANGE), ("Award passed 0.03% (just 67)", 0.03, RED)], size=170, center_top="48%", center_bottom="settled", width=520),
          "The outcome of the valid complaints.",
          "Almost <b>half were solved by agreement</b>. That is the system working as designed: settle first, order last. Only <b>67 Awards</b> were needed. About 45% were rejected because the bank had followed all the rules.")}
{example("<b>Appeals in 2025-26:</b> 270 appeals were received (264 from customers, 6 from banks). 107 were disposed: 37 went in the customer's favour, the Ombudsman's decision was upheld in 35, 25 were withdrawn or resolved, and 10 went in the bank's favour.", "Appeals")}
{remember("<b>57-43</b> (valid vs invalid) and <b>48-45-6</b> (settled, rejected, withdrawn). The number-one invalid reason is FRC.")}
"""))

P.append(chapter("A12", "The sorting office (CRPC) and the helpline (14448)", NAVY, f"""
{simple("The <b>CRPC</b> in Chandigarh is like a post office's <b>sorting room</b>. Emails and letters arrive there. Staff scan them into the computer system, check whether they are valid, and send only the valid ones to the 24 Ombudsman offices.")}
<div class="sankey">
  <div class="sk-in"><b>10.8 lakh</b><br>complaints arrive at the CRPC</div><div class="sk-arrows">➜</div>
  <div class="sk-out">
    <div class="sk-o" style="background:{RED};flex:9">9.47 lakh closed right there ({m("89.09%")}), invalid</div>
    <div class="sk-o" style="background:{NAVY};flex:1">1.07 lakh sent to the Ombudsman offices</div>
    <div class="sk-o" style="background:{TEAL};flex:.4">8,423 sent to CEPCs</div>
  </div>
</div>
<p>Why were so many closed? The top reasons at the CRPC: <b>First Resort Complaints (45.54%)</b>, <b>complaints addressed to other authorities (28.51%)</b> and <b>"not a complaint" (17.85%)</b>, i.e. only a query or a suggestion. <b>95.12%</b> of what the CRPC receives comes by <b>email</b>.</p>
<h4>The helpline: Contact Centre 14448</h4>
{chartbox("How the 13.68 lakh calls were handled",
          donut([("Automatic menu (IVRS) 58.26%", 58.26, UN), ("Answered by staff 40.14%", 40.14, GREEN), ("Abandoned 1.60%", 1.60, RED)], size=160, center_top="13.68 L", center_bottom="calls", width=520),
          "Most callers got their answer from the automatic menu.",
          "The helpline runs from <b>Chandigarh, Kochi and Bhubaneswar</b>. Staff are available <b>Mon–Sat, 8 am–10 pm</b> in Hindi, English and <b>10 regional languages</b>. The automatic menu works <b>24×7</b>. Of the calls answered by staff, <b>69.90% were in Hindi</b>, 5.74% in English and 24.36% in regional languages (Telugu was the top regional language).")}
{remember("The CRPC is a <b>filter</b> (89% stop there). The helpline <b>14448</b> is run from <b>C-K-B</b>: Chandigarh, Kochi, Bhubaneswar.")}
"""))

P.append(chapter("A13", "What's NEW: RB-IOS 2026 and the Internal Ombudsman", NAVY, f"""
<p>After five years of running the 2021 scheme, the RBI reviewed it and brought out an improved version.</p>
<div class="timeline-h">
  <div class="th"><div class="td">1 Nov 2025</div><div class="tt">Rural co-operative banks (State and Central Co-op Banks) added to the old scheme</div></div>
  <div class="th"><div class="td">14 Jan 2026</div><div class="tt">New Internal Ombudsman rules: 6 Directions</div></div>
  <div class="th hlt"><div class="td">16 Jan 2026</div><div class="tt">RB-IOS 2026 released</div></div>
  <div class="th hlt"><div class="td">1 Jul 2026</div><div class="tt">RB-IOS 2026 comes into force and replaces the 2021 scheme</div></div>
</div>
<table class="cmp">
<tr><th>What changed?</th><th>Old (2021)</th><th>New (2026)</th></tr>
<tr><td>Compensation for your actual money loss (consequential loss)</td><td>up to ₹20 lakh</td><td>{m("up to ₹30 lakh")}</td></tr>
<tr><td>Compensation for your time, expenses, harassment and mental agony</td><td>up to ₹1 lakh</td><td>{m("up to ₹3 lakh")}</td></tr>
<tr><td>Filing a complaint</td><td>—</td><td>Made simpler</td></tr>
<tr><td>Deputy Ombudsman</td><td>—</td><td>Can now use delegated powers, so cases move faster</td></tr>
<tr><td>Powers of the Ombudsman</td><td>—</td><td>Clearer: settlement, closure, advisories, Awards, and can add <b>another bank as a party</b> (useful when two banks are involved, e.g. a transfer between banks)</td></tr>
</table>
{simple("The <b>Internal Ombudsman (IO)</b> is a senior, independent person <b>inside</b> a bank. Before a rejected complaint can reach the RBI, the bank's IO must review it. Think of it as the <b>bank's own internal judge</b>. The new rules of 14 Jan 2026 (six sets, one for each type of RE) make this layer stronger.")}
<div class="flow3">
  <div class="f3" style="border-color:{NAVY}"><div class="f3h" style="background:{NAVY}">Step 1</div>The bank records each complaint as <b>Fully Resolved / Partially Resolved / Wholly Rejected</b></div><div class="ar">➜</div>
  <div class="f3" style="border-color:{TEAL}"><div class="f3h" style="background:{TEAL}">Step 2</div>Partly resolved or rejected cases are re-checked by a <b>senior officer</b></div><div class="ar">➜</div>
  <div class="f3" style="border-color:{ORANGE}"><div class="f3h" style="background:{ORANGE}">Step 3</div>The <b>Internal Ombudsman</b> reviews independently and {m("can now award compensation")}</div><div class="ar">➜</div>
  <div class="f3" style="border-color:{GREEN}"><div class="f3h" style="background:{GREEN}">Step 4</div>The bank's <b>Board</b> decides how many IOs to have and learns from the RBI Ombudsman's cases</div>
</div>
{exam("This is the most \"current\" part, so expect questions on it: <b>₹30 lakh and ₹3 lakh</b>, <b>16 Jan 2026</b> (released), <b>1 July 2026</b> (in force), and <b>the IO can award compensation</b>.")}
{remember("New scheme: \"<b>20 becomes 30, 1 becomes 3</b>\".")}
{check([("What is the maximum compensation for consequential loss under RB-IOS 2026?", "₹30 lakh (earlier ₹20 lakh)"), ("From when were State and Central Co-operative Banks covered?", "1 November 2025"), ("What new power does the Internal Ombudsman get?", "The power to award compensation")])}
"""))

rules = [
 ("21 Apr 2025", "Bank accounts for minors", "Children of any age can have a bank account through a guardian (the <b>mother</b> can be the guardian). Children <b>above 10 years</b> can open and run their own savings or FD account if they want."),
 ("28 Apr 2025", "₹100 and ₹200 notes from ATMs", "Banks must make sure their ATMs regularly give out ₹100/₹200 notes, so people get small change."),
 ("8 May 2025", "Digital Lending Directions", "If a loan app works with many lenders, it must <b>show you all the loan offers</b>. The RBI keeps a <b>public list of genuine Digital Lending Apps</b>, so you can check whether an app is linked to a real lender."),
 ("6 Jun 2025", "Gold and silver loans", "One common set of rules for loans against gold or silver, with fairer practices."),
 ("12 Jun 2025", "Easier KYC updating", "Low-risk customers (including <b>Jan Dhan</b> accounts) can keep using their accounts and update KYC within a year of the due date (or by 30 Jun 2026). <b>Business Correspondents</b> can help with KYC."),
 ("2 Jul 2025", "Pre-payment charges", "One fair rule for charges when individuals or small businesses (MSEs) repay a loan early."),
 ("13 Aug 2025", "Faster cheque clearing", "Cheques are now cleared continuously during the day (Phase 1 began on 4 Oct 2025), so money comes faster."),
 ("14 Aug 2025", "Banking for persons with disabilities", "Following a Supreme Court order, banks must make services accessible to PwDs, including a flexible \"liveness check\" in video KYC."),
 ("10 Sep 2025", "New currency website", "indiancurrency.rbi.org.in replaced the old <b>'Paisa Bolta Hai'</b> site and explains banknotes and how to exchange them."),
 ("15 Sep 2025", "Payment Aggregators", "One Master Direction for online, physical (in-store) and cross-border payment aggregators. {}".format(m("Physical (in-store) PAs are now regulated too."))),
 ("26 Sep 2025", "Claims of deceased customers", "Standard, simpler documents for families to claim a deceased person's deposits or locker."),
 ("30 Sep 2025", "Returning unclaimed money", "A 1-year scheme (1 Oct 2025 – 30 Sep 2026) that pays banks incentives to return unclaimed deposits lying in the <b>DEA Fund</b> to their owners."),
 ("28 Oct 2025", "Nomination rules", "New nomination rules for deposits and lockers under the <b>Banking Laws (Amendment) Act, 2025</b>."),
 ("4 Dec 2025", "Free facilities in BSBD (zero-balance) accounts", "Free <b>25 cheque leaves a year</b>, internet and mobile banking, and a passbook or monthly statement, with no minimum balance."),
 ("8 Dec 2025", "Carrying rupees to Nepal and Bhutan", "Notes up to ₹100: any amount. Notes above ₹100: up to <b>₹25,000</b> (not for citizens of Pakistan or Bangladesh)."),
 ("9 Feb 2026", "Collateral-free loans for small businesses", "Micro and small enterprises can get loans <b>without collateral up to {}</b> (earlier ₹10 lakh), from 1 Apr 2026.".format(m("₹20 lakh"))),
]
P.append(chapter("A14", "Other customer-friendly RBI rules in the year", NAVY, f"""
<p>The report lists RBI rules from the year that help customers. Here they are in simple words. Each line is a possible exam question.</p>
<div class="vtl">{"".join(f'<div class="vt"><div class="vtd">{d}</div><div class="vtdot"></div><div class="vtb"><b>{t}</b>: {x}</div></div>' for d, t, x in rules)}</div>
<p class="small">On <b>28 Nov 2025</b> many of these rules were combined, separately for each type of RE, into <b>Responsible Business Conduct</b>, <b>Credit Facilities</b> and <b>KYC</b> Directions.</p>
{remember("Number trail: <b>10</b> (minor's age) · <b>25</b> cheque leaves · <b>₹25,000</b> Nepal/Bhutan · <b>₹10 → 20 lakh</b> MSE loans · <b>4 → 6 months</b> merchanting trade forex.")}
"""))

P.append(chapter("A15", "The special study: what kinds of problems keep repeating?", NAVY, f"""
{simple("Apart from counting complaints, the RBI studied complaints where customers <b>got some relief</b>, to find <b>patterns</b>, i.e. problems that keep happening again and again. A <b>typology</b> is simply a <b>type of problem</b>, more detailed than a category. For example, the category \"loans\" can be split into types like \"loan closed but documents not returned\".")}
{chartbox("Which areas had the most problems",
          hbar([("Digital payments & failed transactions", 21.6), ("Credit reports (CIBIL etc.)", 13.7), ("Loan servicing & closure", 13.2), ("Credit card service & billing", 11.2), ("Mis-selling / consent", 8.6), ("Recovery agents' conduct", 8.4)], color=TEAL, value_fmt=pct1, highlight={"Digital payments & failed transactions"}, label_w=250),
          "The share of each problem area in the study.",
          "Digital payments are the top problem area (<b>21.6%</b>). The top four areas together make up <b>59.7%</b>.")}
<h4>The 5 most common repeat problems (together 30.7%)</h4>
<ol class="biglist">
<li><b>Refund not received</b> after returning or cancelling an online purchase (8.7%)</li>
<li><b>Recovery calls continue</b> even after the loan is repaid or settled (7.2%)</li>
<li><b>Loan closed but no NOC</b> or documents not returned (5.0%)</li>
<li><b>Failed UPI/online payment</b> where the money is not reversed (4.9%)</li>
<li><b>A closed loan or card still shows as \"active\"</b> in the credit report (4.9%)</li>
</ol>
{simple("Notice the common thread: <b>the main thing happened (the loan was repaid, the item was returned), but the follow-up work was not done</b> (closing the account, refunding, updating CIBIL). The report calls this <b>\"incomplete follow-through\"</b>. It happens because many systems and departments are involved and they do not coordinate.")}
{chartbox("Who finds it hardest to get justice? (in 27.1% of cases, the customer was vulnerable)",
          hbar([("Difficulty using digital tools", 58.4), ("Illness / hospitalised", 19.2), ("Rural or remote area", 10.8), ("Low income / welfare-linked", 9.2), ("Widow / nominee / legal heir", 7.9), ("Senior citizen", 6.3), ("Person with disability", 3.2)], color=RED, value_fmt=pct1, highlight={"Difficulty using digital tools"}, label_w=250),
          "Signs of vulnerability among the complainants.",
          "<b>Digital illiteracy</b> is by far the biggest barrier (58.4%). Banks need helpful, accessible channels, not only apps.")}
{remember("The study in one line: \"<b>The loan was paid, but the bank forgot to finish the job.</b>\"")}
"""))

P.append(chapter("A16", "Awareness work and what comes next", NAVY, f"""
<div class="two">
<div class="bx simple"><div class="bxh">📢 How the RBI spread awareness</div><ul>
<li>Two campaigns: <b>"Grievance Redressal"</b> (go to your bank first) and <b>"Digital Arrest"</b> (a scam where fraudsters pretend to be police on video calls)</li>
<li><b>21 town-hall meetings</b> and <b>179 awareness programmes</b> for students, senior citizens, women and others</li>
<li>Podcast series <b>"RBI Talks: From Paisa to Policy"</b>: an episode on the grievance system released on 16 Jan 2026</li>
<li>The booklet <b>"Raju and the Forty Thieves"</b> was turned into <b>15 short animation films</b> on fraud tricks</li>
</ul></div>
<div class="bx exam"><div class="bxh">🔭 Way forward (April 2026 – March 2027)</div><ol>
<li>A Master Direction on the <b>internal grievance redress framework</b> in REs</li>
<li>Building {m("Complaint Management System (CMS) 2.0")}</li></ol>
<p>The foreword is signed by <b>Sonali Sen Gupta</b>, Executive Director and Appellate Authority.</p></div>
</div>
<h4>The whole of Part A in one paragraph</h4>
<div class="summary">The <b>RB-IOS 2021</b> (launched 12 Nov 2021) is the RBI's free "referee" for complaints against banks, NBFCs, payment companies and credit bureaus, run by <b>CEPD</b> through <b>24 offices</b>, a sorting office (<b>CRPC, Chandigarh</b>) and helpline <b>14448</b>. You must go to your bank first and wait <b>30 days</b>. In <b>2025-26</b> the offices received <b>3.68 lakh complaints (+24.14%)</b> and decided 96.36%. Most were against <b>banks (79%)</b>, led by <b>private banks (39%)</b>; <b>NBFC</b> complaints grew fastest (+43.54%). <b>Loans</b> were the top topic (32%). 57% of complaints were valid; of those, about half were settled. The new <b>RB-IOS 2026</b> (in force <b>1 July 2026</b>) raises compensation to <b>₹30 lakh + ₹3 lakh</b>, and rural co-operative banks joined from <b>1 Nov 2025</b>.</div>
{check([("Which RE group got the most complaints?", "Private sector banks (39.01%)"), ("Which category was the largest?", "Loans and advances (32.09%)"), ("What does FRC mean, and why does it matter?", "First Resort Complaint: the customer did not go to the bank first. It is the top reason complaints are rejected."), ("What will CMS 2.0 be?", "A new version of the RBI's online complaint system, planned for 2026-27")])}
"""))

# ================================================================ PART B
P.append(f'<div class="page-break"></div><h2 class="part" style="background:{UN}">PART B · The Human Development Report 2026: how do we measure a good life?</h2>')

P.append(chapter("B1", "Start here: what is \"human development\"?", UN, f"""
<p class="big">Two countries can have the <b>same income per person</b>. In one, people live to 80, every child goes to school and people feel free. In the other, people die young and children leave school early. Are they equally "developed"? <b>No.</b></p>
{simple("For many years, countries measured progress only with <b>GDP</b> (how much money the economy makes). But money is only a <b>means</b>. The real goal is people's lives: <b>Can people live long and healthy lives? Can they learn? Can they have a decent standard of living?</b> Measuring these things is called <b>human development</b>.")}
<div class="two">
<div class="bx ex"><div class="bxh">👤 The thinkers behind it</div><b>Mahbub ul Haq</b> (Pakistani economist) and <b>Amartya Sen</b> (Indian economist, Nobel Prize 1998) created the idea. Sen's "<b>capability approach</b>" says development means expanding people's <b>real freedoms and choices</b>.</div>
<div class="bx ex"><div class="bxh">🏛️ Who publishes the report?</div>The <b>United Nations Development Programme (UNDP)</b>, headquartered in <b>New York</b>, set up in <b>1965</b>. Its Human Development Report Office (HDRO) has published the report since <b>1990</b>.</div>
</div>
<h4>The 2026 report in one table</h4>
<table class="facts">
<tr><td>Title</td><td>{m("Thriving Together: Advancing Human Development on a Shared Path for People and Nature")}</td></tr>
<tr><td>Released</td><td>{m("1 December 2026")}, New York. Global launch event on <b>4 December 2026 in Bonn, Germany</b></td></tr>
<tr><td>UNDP Administrator</td><td>{m("Alexander De Croo")}: his first report as head of UNDP</td></tr>
<tr><td>Director of the HDR Office</td><td>{m("Pedro Conceição")} (lead author)</td></tr>
<tr><td>Countries ranked</td><td><b>193</b></td></tr>
<tr><td>Two NEW indices</td><td><b>Planetary Hazards Index (PHI)</b> and <b>Nature Relationship Index (NRI)</b></td></tr>
<tr><td>Main message</td><td>Human progress is <b>slowing down badly</b>; the poorest countries are falling behind. Improving people's lives and protecting <b>nature</b> can go hand in hand.</td></tr>
</table>
{remember("HDR = UNDP's \"report card of people's lives\". <b>2026 theme: people + nature, \"Thriving Together\"</b>.")}
"""))

P.append(chapter("B2", "How the HDI is calculated: India as a worked example", UN, f"""
<p>The <b>Human Development Index (HDI)</b> turns three things into one number between <b>0 and 1</b>. The closer to 1, the better.</p>
<div class="hrow">
  <div class="hdim" style="border-color:#e8590c"><div class="hdh" style="background:#e8590c">❤️ Health</div><p>Life expectancy at birth: how many years a newborn is expected to live</p></div>
  <div class="hdim" style="border-color:{UN}"><div class="hdh" style="background:{UN}">🎓 Education</div><p>Expected years of schooling (for a child starting now) + mean years of schooling (for adults 25+)</p></div>
  <div class="hdim" style="border-color:{GREEN}"><div class="hdh" style="background:{GREEN}">💰 Income</div><p>Gross National Income (GNI) per person, adjusted for prices (PPP $)</p></div>
</div>
<h4>Step-by-step with India's 2025 numbers</h4>
{simple("Each part is converted to a 0–1 score using fixed <b>minimum and maximum \"goalposts\"</b> set by the UNDP: <b>score = (actual − minimum) ÷ (maximum − minimum)</b>. Then the three scores are combined.")}
<table class="calc">
<tr><th>Part</th><th>India's value</th><th>Goalposts (min–max)</th><th>Working</th><th>Score</th></tr>
<tr><td>Life expectancy</td><td>72.5 years</td><td>20 – 85</td><td>(72.5 − 20) ÷ 65</td><td><b>0.808</b></td></tr>
<tr><td>Expected schooling</td><td>13.0 years</td><td>0 – 18</td><td>13.0 ÷ 18 = 0.722</td><td rowspan="2"><b>0.604</b><br><small>(average of 0.722 and 0.487)</small></td></tr>
<tr><td>Mean schooling</td><td>7.3 years</td><td>0 – 15</td><td>7.3 ÷ 15 = 0.487</td></tr>
<tr><td>Income</td><td>$10,332</td><td>$100 – $75,000</td><td>uses logarithms (ln), because extra money matters less when you're already rich</td><td><b>0.701</b></td></tr>
<tr class="tot"><td colspan="4">HDI = <b>geometric mean</b> = ∛(0.808 × 0.604 × 0.701) = ∛0.342</td><td><b>≈ 0.700</b> ✅</td></tr>
</table>
{simple("Why a <b>geometric mean</b> (multiplying, then taking the cube root) instead of a simple average? Because a country cannot hide a very weak area behind a strong one. If education is very poor, the whole HDI drops sharply. India's weakest part is <b>education (0.604)</b>, especially adults' <b>mean years of schooling (7.3)</b>.")}
<h4>The HDI groups</h4>
<div class="bands">
  <div class="band" style="background:#e03131;flex:1">LOW<br>below 0.550</div><div class="band" style="background:#f08c00;flex:1">MEDIUM<br>0.550–0.699</div>
  <div class="band" style="background:#2f9e44;flex:1">HIGH<br>0.700–0.799</div><div class="band" style="background:{UN};flex:1">VERY HIGH<br>0.800 and above</div><div class="band" style="background:#5f3dc4;flex:1">"ULTRA HIGH"<br>0.900 and above</div>
</div>
<p class="small"><b>New in 2026:</b> inside the very-high group, countries at <b>0.900 or above</b> are highlighted as "ultra high human development" (29 countries, from Iceland down to Andorra).</p>
{remember("HDI = <b>Health + Education + Income</b>, combined by a <b>geometric mean</b>. Cut-offs: <b>0.55 · 0.70 · 0.80</b> (+ 0.90 ultra high).")}
"""))

years = list(range(1990, 2061))
I = lambda y: y - 1990
P.append(chapter("B3", "The main message: progress is slowing down", UN, f"""
{simple("Think of the world as a train heading to a station called <b>\"Very High Human Development\" (HDI 0.800)</b>. Before 2020 the train was on schedule to arrive around <b>2030</b>. Then Covid hit, and since then the train has slowed almost to a crawl. At today's speed it will arrive only around <b>2060</b>, <b>30 years late</b>.")}
{chartbox("World HDI: the old path vs today's path",
          line_chart([{"name": "Observed", "points": [(I(1990), .607), (I(2000), .651), (I(2010), .705), (I(2020), .741), (I(2022), .754), (I(2023), .760), (I(2024), .763), (I(2025), .764)], "color": UN, "width": 3.5},
                      {"name": "old", "points": [(I(2019), .742), (I(2030), .800)], "color": GREEN, "dash": "7 5", "width": 2.5},
                      {"name": "now", "points": [(I(2025), .764), (I(2060), .800)], "color": RED, "dash": "7 5", "width": 2.5}],
                     [str(y) if y % 10 == 0 else "" for y in years], height=300, ymin=.58, ymax=.83, yticks=[.6, .65, .7, .75, .8],
                     hlines=[(.800, "Very-high threshold 0.800", "#5f3dc4")],
                     annotations=[(I(2030), .800, "Old path: 2030", GREEN), (I(2060), .800, "Today's pace: about 2060", RED, "end"), (I(2025), .764, "2025: 0.764", UN)]),
          "The blue line is the real world HDI. The green dashed line is where the old (pre-2020) speed would have taken us; the red dashed line is the current speed.",
          f"The world HDI rose by only {m('0.001')} in 2025 (0.763 → 0.764). That is just <b>one-fifth</b> of the normal yearly rise from 1999–2019, and the <b>slowest progress</b> since the HDI was created over 35 years ago (leaving out the Covid years).")}
<h4>Why is it slowing? Who suffers most?</h4>
<div class="two">
<div class="bx ex"><div class="bxh">🧩 Causes named in the report</div><ul><li>Wars and conflict</li><li>Food insecurity</li><li>Climate shocks (heat, floods, droughts)</li><li>Health and education progress weakening: expected years of schooling <b>fell in one-third of countries</b> (2022–2025)</li></ul></div>
<div class="bx no"><div class="bxh">📉 Who is hurt the most</div><ul><li><b>Every developing region</b> is still below its pre-2020 path</li><li>The poorest countries (LDCs) have fallen behind about {m("2.5 times")} more than rich OECD countries</li><li>People in multidimensional poverty <b>increased for the first time since 2010</b>, to {m("1.2 billion")}</li><li>Gender progress has stalled too</li></ul></div>
</div>
{example("{} of people worldwide say they feel <b>lonely</b>, more in poorer countries. Weak social connections are as harmful to health as <b>smoking up to 15 cigarettes a day</b>. The report links this to people feeling disconnected from their economies, their politics, each other and nature.".format(m("16%")), "A surprising finding: loneliness")}
{exam("Key lines: <b>very high HDI by 2060 instead of 2030</b> · global HDI <b>0.764</b> · <b>+0.001</b> in 2025 · <b>1.2 billion</b> multidimensionally poor · loneliness <b>16%</b>.")}
{remember("<b>\"2030 became 2060\"</b>: a 30-year delay.")}
"""))

P.append(chapter("B4", "Where does India stand?", UN, f"""
<div class="india-head">
  <div class="ibig">127<small>rank out of 193</small></div><div class="ibig">0.700<small>HDI value 2025</small></div>
  <div class="ibig">HIGH<small>{m("moved up from Medium")}</small></div><div class="ibig">+8<small>ranks gained since 2020</small></div>
</div>
{simple("India's HDI went from <b>0.699 in 2024</b> to <b>0.700 in 2025</b>. That tiny rise of 0.001 matters because <b>0.700 is exactly where the \"High\" group begins</b>. So India has <b>entered the High Human Development group</b>. The report notes that 3 of the world's 5 most populous countries moved up a group: <b>India → High, China → Very High, Pakistan → Medium</b>.")}
{chartbox("India's HDI journey, 1990 → 2025",
          line_chart([{"name": "India", "points": [(0, .436), (10, .505), (20, .589), (30, .652), (32, .676), (33, .692), (34, .699), (35, .700)], "color": ORANGE, "width": 3.5}],
                     [str(y) if y % 5 == 0 else "" for y in range(1990, 2026)], height=250, ymin=.4, ymax=.75, yticks=[.4, .5, .55, .6, .7],
                     hlines=[(.700, "High group starts (0.700)", GREEN), (.550, "Medium group starts (0.550)", "#f08c00")],
                     annotations=[(0, .436, "1990: 0.436", ORANGE), (20, .589, "2010: 0.589", ORANGE), (35, .700, "2025: 0.700", ORANGE, "end")]),
          "India's HDI value over 35 years.",
          "India's HDI has risen by about <b>60%</b> since 1990 (0.436 → 0.700), growing about <b>1.36% a year</b> on average. India crossed into Medium around 2010 and into High in 2025.")}
{chartbox("India and its neighbours (rank · HDI)",
          hbar([("74 China", .813), ("90 Maldives", .780), ("91 Sri Lanka", .779), ("125 Bhutan", .710), ("127 India", .700), ("134 Bangladesh", .681), ("144 Nepal", .633), ("153 Myanmar", .614), ("166 Pakistan", .560), ("182 Afghanistan", .502)], color="#868e96", value_fmt=lambda v: f"{v:.3f}", maxv=1.0, highlight={"127 India"}, label_w=150),
          "HDI values of India and its neighbours.",
          "China, Maldives, Sri Lanka and Bhutan are <b>ahead</b> of India. Bangladesh, Nepal, Myanmar, Pakistan and Afghanistan are <b>behind</b>. The South Asia average is <b>0.685</b>, so India (0.700) is slightly above it.")}
<div class="two">
<div class="bx ex"><div class="bxh">🏆 Top of the world</div>1 <b>Iceland</b> (0.975) · 2 Norway · 3 Switzerland · 4 Hong Kong, China · 5 Denmark</div>
<div class="bx no"><div class="bxh">⬇️ Bottom</div>189 Chad · 190 Central African Republic · 191 Mali · 192 Somalia · 193 <b>South Sudan</b> (0.410)</div>
</div>
{remember("India: <b>\"127 – 0.700 – High\"</b>. The world's top three: <b>Iceland, Norway, Switzerland</b>.")}
"""))

P.append(chapter("B5", "The other indices, explained simply", UN, f"""
<p>The HDI shows the <b>average</b>. But averages can hide problems, so the report adds other indices. Here is each one with an easy example and India's value.</p>
<div class="idx">
<div class="ix"><div class="ixh" style="background:{RED}">IHDI · Inequality-adjusted HDI</div>
<p><b>Idea:</b> if only some people live well and others don't, the "real" development is lower than the average shows.</p>
<p class="eg">🧾 Example: in one village everyone earns ₹500 a day; in another, one person earns ₹4,500 and nine earn nothing. The average is the same (₹500), but the second village is clearly worse off.</p>
<p><b>India:</b> HDI 0.700 → IHDI {m("0.490")}, so {m("30%")} is "lost" to inequality (world average loss: 21.5%).</p></div>
<div class="ix"><div class="ixh" style="background:#e64980">GDI · Gender Development Index</div>
<p><b>Idea:</b> calculate the HDI separately for <b>women</b> and <b>men</b>, then compare (female ÷ male). 1.000 means equal.</p>
<p><b>India:</b> women 0.648 vs men 0.736 → GDI {m("0.880")} (group 5, the least equal group). Women live longer (74.1 vs 71.0 years) but have less schooling (6.2 vs 8.5 years) and much lower income ($5,290 vs $15,069).</p></div>
<div class="ix"><div class="ixh" style="background:#ae3ec9">GII · Gender Inequality Index</div>
<p><b>Idea:</b> measures the disadvantage women face in <b>health</b> (maternal deaths, teenage births), <b>empowerment</b> (seats in parliament, education) and <b>jobs</b>. {m("Lower is better.")}</p>
<p><b>India:</b> {m("0.380, rank 106")} · maternal mortality 80 per lakh births · women hold 14.7% of parliament seats · only 34% of women are in the labour force (77.1% of men).</p></div>
<div class="ix"><div class="ixh" style="background:{ORANGE}">MPI · Multidimensional Poverty Index</div>
<p><b>Idea:</b> poverty is not only low income. It looks at <b>10 deprivations</b> in health (nutrition, child deaths), education (years of school, attendance) and living standards (cooking fuel, toilet, water, electricity, house, assets). You are "poor" if you lack at least <b>one-third</b> of these. Made with Oxford's <b>OPHI</b>.</p>
<p><b>India (survey 2019/21):</b> {m("16.4%")} of people are poor (about 23.8 crore in 2024) · MPI 0.069. <b>World:</b> 1.2 billion.</p></div>
<div class="ix"><div class="ixh" style="background:{GREEN}">PHDI · Planetary pressures-adjusted HDI</div>
<p><b>Idea:</b> lowers the HDI for countries that put heavy pressure on the planet (high <b>CO₂ per person</b> and high <b>material use</b>).</p>
<p><b>India:</b> PHDI {m("0.669")}, only 4.4% below its HDI, because India's emissions per person are low (2.2 tonnes). India <b>rises 18 places</b> on this measure. Rich, high-emitting countries fall a lot (e.g. Luxembourg loses 48.5%).</p></div>
</div>
{remember("<b>IHDI</b> = average minus Inequality · <b>GDI</b> = women ÷ men (higher is better) · <b>GII</b> = women's disadvantage (<b>lower</b> is better) · <b>MPI</b> = 10 deprivations · <b>PHDI</b> = HDI minus planet damage.")}
{check([("Which gender index is better when it is lower?", "GII (Gender Inequality Index)"), ("Why does India rank better on the PHDI than on the HDI?", "Because India's CO₂ emissions and material use per person are low"), ("How much of India's HDI is lost to inequality?", "About 30% (IHDI 0.490)")])}
"""))

P.append(chapter("B6", "NEW index 1: the Planetary Hazards Index (PHI)", UN, f"""
{simple("The <b>PHI</b> measures how much people in a place are <b>exposed to dangerous natural hazards</b> that are getting worse with climate change. It is measured very locally, down to the <b>district</b> level, and combines <b>six hazards</b> with equal weight.")}
<div class="hazards">
  <div class="hz" style="background:#e03131">🔥<b>Extreme heat & humidity</b></div><div class="hz" style="background:#f08c00">🏜️<b>Drought</b></div>
  <div class="hz" style="background:{UN}">🌧️<b>Extreme rainfall</b></div><div class="hz" style="background:#1971c2">🌊<b>Flooding</b></div>
  <div class="hz" style="background:#5f3dc4">🌀<b>Tropical cyclones</b></div><div class="hz" style="background:#a61e4d">🌲<b>Wildfires</b></div>
</div>
<h4>What did it find?</h4>
<div class="bx no"><div class="bxh">⚠️ The unfair truth</div><b>Places with lower human development face more hazards, often several at once.</b> The poorest suffer the most from climate dangers they did the least to cause. The link appears at every scale: country, state, district and small grid squares (at country level the correlation is r = −0.47).</div>
{example("A poor coastal district may face heat, cyclones and floods all together, while having weaker hospitals, houses and savings to recover. People there also <b>worry the most</b> about extreme weather but feel they have the <b>least power to act</b> (from the Gallup / Lloyd's Register Foundation World Risk Poll).", "Picture it")}
{remember("PHI's six hazards: \"<b>Hot, Dry, Pouring, Flooding, Cyclone, Wildfire</b>\". Lower HDI means more hazards.")}
"""))

import math
petals = [("1A", "Shared landscapes", "#2f9e44"), ("1B", "Urban open space", "#69db7c"), ("2A", "Climate-friendly economy", "#1971c2"),
          ("2B", "Biodiversity-friendly consumption", "#74c0fc"), ("3A", "Habitat conserved", "#e8590c"), ("3B", "Clean air & water", "#ffa94d")]
fl = ['<svg viewBox="0 0 440 340" width="70%" style="margin:auto" xmlns="http://www.w3.org/2000/svg">']
cx, cy = 220, 170
for i, (c, n, col) in enumerate(petals):
    fl.append(f'<ellipse cx="{cx}" cy="{cy-72}" rx="36" ry="68" fill="{col}" transform="rotate({i*60} {cx} {cy})"/>')
for i, (c, n, col) in enumerate(petals):
    a = math.radians(-90 + i * 60)
    fl.append(f'<text x="{cx+106*math.cos(a):.0f}" y="{cy+106*math.sin(a)+5:.0f}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" font-family="Inter">{c}</text>')
    lx, ly = cx + 160 * math.cos(a), cy + 160 * math.sin(a)
    anc = "middle" if abs(math.cos(a)) < .3 else ("start" if math.cos(a) > 0 else "end")
    fl.append(f'<text x="{lx:.0f}" y="{ly+4:.0f}" text-anchor="{anc}" font-size="11" font-weight="700" fill="#1b2333" font-family="Inter">{n}</text>')
fl.append(f'<circle cx="{cx}" cy="{cy}" r="32" fill="#fff" stroke="#1b2333" stroke-width="2"/><text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="16" font-weight="800" font-family="Inter">NRI</text></svg>')

P.append(chapter("B7", "NEW index 2: the Nature Relationship Index (NRI)", UN, f"""
{simple("The HDI asks: <i>Are people living well?</i> The NRI asks a new question: <b><i>Is the relationship between people and nature healthy?</i></b> It checks whether a country creates conditions where <b>both people and nature can thrive together</b>. Like the HDI, it runs from 0 to 1.")}
<h4>Three simple questions = three dimensions</h4>
<table class="cmp">
<tr><th>Question</th><th>Indicator</th><th>In plain words</th></tr>
<tr><td rowspan="2" style="color:#2f9e44"><b>1. Is nature ACCESSIBLE?</b></td><td>1A Shared landscapes</td><td>Do the areas where people live and farm still have at least <b>20% natural habitat</b>?</td></tr>
<tr><td>1B Urban open space</td><td>Do city people have a public open space within <b>400 m</b> (SDG 11.7.1)?</td></tr>
<tr><td rowspan="2" style="color:#1971c2"><b>2. Is nature RESPECTED?</b></td><td>2A Climate-friendly economy</td><td>Low CO₂ emissions per person</td></tr>
<tr><td>2B Biodiversity-friendly consumption</td><td>Does what we consume (food, crops) avoid destroying wildlife habitats?</td></tr>
<tr><td rowspan="2" style="color:#e8590c"><b>3. Is nature SAFEGUARDED?</b></td><td>3A Habitat conserved</td><td>Are important nature areas (Key Biodiversity Areas) protected?</td></tr>
<tr><td>3B Clean air & water</td><td>Is the air clean, and are rivers and lakes free of pollution?</td></tr>
</table>
<div style="text-align:center">{"".join(fl)}</div>
<p class="small" style="text-align:center">The report draws the NRI as a <b>flower with 6 petals</b>. The longer a petal, the better the country does on it.</p>
<div class="stats">
  <div class="stat"><div class="num">152</div><div class="lbl">countries scored</div></div>
  <div class="stat"><div class="num">0.592</div><div class="lbl">average score</div></div>
  <div class="stat"><div class="num">0.334–0.803</div><div class="lbl">lowest to highest</div><div class="sub">no country reaches 1</div></div>
  <div class="stat"><div class="num">≈ 0</div><div class="lbl">link with HDI (r = +0.09)</div><div class="sub">being rich does not mean being kind to nature</div></div>
</div>
{chartbox("Average NRI by HDI group: the surprising \"U-shape\"",
          vgroup(["Low HDI", "Medium HDI", "High HDI", "Very high HDI"], [("NRI average", [.62, .57, .55, .61])], height=200, maxv=.75, value_fmt=lambda v: f"{v:.2f}", colors=(UN,)),
          "The average NRI score of countries in each HDI group.",
          "The <b>poorest and the richest score almost the same</b> (0.62 and 0.61), and the <b>middle groups score lowest</b>. Poor countries do well because people live close to nature and emit little. Rich countries do well because they have parks and protected habitats, though they emit much more. Middle countries are often growing fast without yet protecting nature. <b>\"No group has the whole flower.\"</b>")}
{remember("NRI = <b>A-R-S</b>: nature is <b>A</b>ccessible, <b>R</b>espected, <b>S</b>afeguarded. 3 dimensions, 6 indicators, a U-shape.")}
"""))

P.append(chapter("B8", "The big ideas and what the report suggests", UN, f"""
<h4>Idea 1: "People care more than we think"</h4>
{simple("Most people care about nature and want climate action, but they <b>wrongly believe others don't care</b>. So everyone waits, and nothing happens. This is called <b>pluralistic ignorance</b> (a false social reality).")}
{example("In the USA, <b>51%</b> of people see climate change as a very serious threat, but people <b>think only 10%</b> do. Worldwide, nearly <b>7 in 10</b> people are willing to cooperate on climate goals but doubt that others are. <b>89% of Indians</b> support protecting 30% of land and sea by 2030 (the \"30×30\" target).", "Numbers that show it")}
<h4>Idea 2: People are not just destroyers of nature</h4>
<p>History shows people can <b>protect and improve</b> nature: Amazon peoples enriched soils, indigenous fire practices in Australia and North America, and Sri Lanka's ancient <b>water tanks</b> created wetlands. Fear-based messages ("we are doomed") often cause <b>anxiety, not action</b>. Hope and shared goals work better.</p>
<h4>Idea 3: Act at three levels</h4>
<div class="flow3">
  <div class="f3" style="border-color:{GREEN}"><div class="f3h" style="background:{GREEN}">👥 PEOPLE</div>Bring nature into daily life (green spaces within a 5–10 minute walk), community forest management, citizen participation</div><div class="ar">➜</div>
  <div class="f3" style="border-color:{UN}"><div class="f3h" style="background:{UN}">💰 ECONOMICS</div>Treat nature as an asset. Today, harmful investments outweigh protective ones by <b>30 to 1</b>. Every <b>$1</b> spent on climate + clean-air action returns about <b>$15</b></div><div class="ar">➜</div>
  <div class="f3" style="border-color:{ORANGE}"><div class="f3h" style="background:{ORANGE}">🗳️ POLITICS</div>Correct the misperceptions, use hope instead of fear, and give clear policy signals. Use the NRI as a shared goal</div>
</div>
<h4>India-related facts in the report</h4>
<ul class="biglist">
<li>The collapse of <b>vultures</b> in India raised human deaths by over 4% (dead animals rotted and spread disease), costing about <b>$70 billion a year</b>.</li>
<li>Losing nature could raise India's government borrowing costs by up to <b>$49 billion a year</b> (China: $70 billion).</li>
<li><b>548 women</b> run community water ATMs in 23 cities across 11 states.</li>
<li>The Bibifathima Self Help Group won the <b>Equator Prize 2025</b> for millet farming and seed banks, supporting more than 5,000 farmers.</li>
</ul>
<div class="quote2">"Human development is stalling at a historic low just as global challenges are accelerating. And the poorest countries are paying the highest price." <span>— Alexander De Croo, UNDP Administrator</span></div>
<h4>The whole of Part B in one paragraph</h4>
<div class="summary">UNDP's <b>HDR 2026, "Thriving Together"</b> (released 1 Dec 2026; launched in Bonn on 4 Dec; Administrator <b>Alexander De Croo</b>) says human progress has slowed to its slowest pace in 35 years: the world HDI is <b>0.764</b>, up only 0.001, so "very high" development will come around <b>2060 instead of 2030</b>, and multidimensional poverty rose to <b>1.2 billion</b>. <b>Iceland</b> is first and <b>South Sudan</b> last. <b>India is 127th with an HDI of 0.700</b> and has moved up to the <b>High</b> group. Two new indices: the <b>PHI</b> (six climate hazards, which hit low-HDI places hardest) and the <b>NRI</b> (whether nature is accessible, respected and safeguarded; 152 countries; a U-shaped result). Its message: people and nature can thrive together, and people care more than they think.</div>
{check([("Who is the UNDP Administrator?", "Alexander De Croo"), ("Which country ranks first on the HDI?", "Iceland (0.975)"), ("What are the three dimensions of the NRI?", "Nature is accessible, respected and safeguarded"), ("By when will the world reach very high human development at the current pace?", "Around 2060 (instead of 2030)")])}
"""))

P.append(f'''<div class="endq">"It always seems impossible until it's done." <span>— Nelson Mandela</span><br>
<small>Next step: once you have understood this guide, revise with the <b>Visual Recall Notes</b> PDF, which has the same facts in quick-recall form.</small></div>''')

CSS = Path(__file__).with_name("style.css").read_text() + Path(__file__).with_name("guide.css").read_text()
OUT.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Beginner's Guide: RBI Ombudsman 2025-26 and UNDP HDR 2026</title>
<style>{CSS}</style></head><body><div class="wm">RBI GRADE A</div>{''.join(P)}</body></html>""")
print("wrote", OUT)
