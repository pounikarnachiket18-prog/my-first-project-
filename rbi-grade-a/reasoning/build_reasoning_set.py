import math
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
    TableStyle, KeepTogether, PageBreak, CondPageBreak)
from reportlab.graphics.shapes import Drawing, Circle, Line, String, Polygon, Rect
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('DV',0,0,'DV'); addMapping('DV',1,0,'DVB'); addMapping('DV',0,1,'DV'); addMapping('DV',1,1,'DVB')

NAVY=colors.HexColor('#1F3A5F'); TEAL=colors.HexColor('#2A7F8E'); LIGHT=colors.HexColor('#EEF4F8')
CREAM=colors.HexColor('#FFF8E6'); GREEN=colors.HexColor('#E8F5E9'); DGREEN=colors.HexColor('#2E7D32')
ORANGE=colors.HexColor('#E07A1F'); GREY=colors.HexColor('#666666'); YEL=colors.HexColor('#FFF3B0')

ss={}
def S(name,**kw):
    base=dict(fontName='DV',fontSize=10.2,leading=14.2,textColor=colors.black)
    base.update(kw); ss[name]=ParagraphStyle(name,**base); return ss[name]
S('body'); S('small',fontSize=9,leading=12.5,textColor=GREY)
S('h1',fontName='DVB',fontSize=17,leading=22,textColor=colors.white)
S('h2',fontName='DVB',fontSize=13,leading=17,textColor=NAVY,spaceBefore=6,spaceAfter=4)
S('h3',fontName='DVB',fontSize=11,leading=15,textColor=TEAL,spaceBefore=6,spaceAfter=2)
S('clue',leftIndent=16,firstLineIndent=-16,spaceAfter=1.5)
S('q',fontName='DVB',fontSize=10.2,leading=14,spaceBefore=6)
S('opt',leftIndent=14,fontSize=10,leading=13.5)
S('step',leftIndent=12,firstLineIndent=-12,spaceAfter=2)
S('center',alignment=TA_CENTER)
S('title',fontName='DVB',fontSize=26,leading=32,textColor=NAVY,alignment=TA_CENTER)
S('sub',fontSize=12.5,leading=18,textColor=TEAL,alignment=TA_CENTER)
S('quote',fontName='DV',fontSize=11.5,leading=17,textColor=NAVY,alignment=TA_CENTER)
S('cell',fontSize=9.6,leading=12.5); S('cellb',fontName='DVB',fontSize=9.6,leading=12.5,textColor=colors.white)
S('cellc',fontSize=9.6,leading=12.5,alignment=TA_CENTER); S('cellbc',fontName='DVB',fontSize=9.6,leading=12.5,textColor=colors.white,alignment=TA_CENTER)

P=lambda t,s='body':Paragraph(t,ss[s])

def banner(text,color=NAVY):
    t=Table([[P(text,'h1')]],colWidths=[174*mm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),color),('LEFTPADDING',(0,0),(-1,-1),10),
        ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    return t

def box(flows,bg=LIGHT,border=TEAL):
    t=Table([[flows]],colWidths=[174*mm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),('BOX',(0,0),(-1,-1),0.8,border),
        ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    return t

def grid(rows,widths,header=True,center=True,hl=None):
    data=[]
    for i,r in enumerate(rows):
        st=('cellbc' if center else 'cellb') if (header and i==0) else ('cellc' if center else 'cell')
        data.append([P(str(c),st) for c in r])
    t=Table(data,colWidths=[w*mm for w in widths],repeatRows=1 if header else 0)
    sty=[('GRID',(0,0),(-1,-1),0.5,colors.HexColor('#9FB3C8')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
         ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]
    if header: sty.append(('BACKGROUND',(0,0),(-1,0),NAVY))
    for i in range(1 if header else 0,len(rows)):
        if i%2==0: sty.append(('BACKGROUND',(0,i),(-1,i),LIGHT))
    for (r,c) in (hl or []): sty.append(('BACKGROUND',(c,r),(c,r),YEL))
    t.setStyle(TableStyle(sty)); return KeepTogether([t])

qnum=[0]
ANS={}
def question(text,opts,ans):
    qnum[0]+=1; n=qnum[0]; ANS[n]=ans
    fl=[P(f'Q{n}. {text}','q')]
    letters='abcde'
    for i,o in enumerate(opts): fl.append(P(f'({letters[i]}) {o}','opt'))
    return KeepTogether(fl)

def clues(lst):
    return [P(f'{i+1}. {c}','clue') for i,c in enumerate(lst)]

# ---------------- drawings ----------------
def arrow(d,x1,y1,x2,y2,col=NAVY,w=1.2,head=5):
    d.add(Line(x1,y1,x2,y2,strokeColor=col,strokeWidth=w))
    a=math.atan2(y2-y1,x2-x1)
    p1=(x2-head*math.cos(a-0.4),y2-head*math.sin(a-0.4)); p2=(x2-head*math.cos(a+0.4),y2-head*math.sin(a+0.4))
    d.add(Polygon([x2,y2,p1[0],p1[1],p2[0],p2[1]],fillColor=col,strokeColor=col))

def circle_drawing(names,facing_in):
    W,H=300,250; d=Drawing(W,H); cx,cy=W/2,H/2; R=78
    d.add(Circle(cx,cy,R,fillColor=colors.HexColor('#F3F7FA'),strokeColor=TEAL,strokeWidth=1.5))
    d.add(String(cx,cy-4,'TABLE',fontName='DVB',fontSize=9,fillColor=GREY,textAnchor='middle'))
    for i,(nm,fin) in enumerate(zip(names,facing_in)):
        th=math.radians(90-45*i)
        x,y=cx+(R+30)*math.cos(th),cy+(R+30)*math.sin(th)
        col=DGREEN if fin else ORANGE
        d.add(Circle(x,y,13,fillColor=col,strokeColor=col))
        d.add(String(x,y-4.5,nm,fontName='DVB',fontSize=12,fillColor=colors.white,textAnchor='middle'))
        ax,ay=cx+(R+13)*math.cos(th),cy+(R+13)*math.sin(th)
        bx,by=cx+(R+2)*math.cos(th),cy+(R+2)*math.sin(th)
        ox,oy=cx+(R+47)*math.cos(th),cy+(R+47)*math.sin(th)
        ox2,oy2=cx+(R+57)*math.cos(th),cy+(R+57)*math.sin(th)
        if fin: arrow(d,ax,ay,bx,by,col)
        else: arrow(d,ox,oy,ox2,oy2,col)
    d.add(Rect(4,8,10,10,fillColor=DGREEN,strokeColor=DGREEN)); d.add(String(18,9,'faces centre',fontName='DV',fontSize=8.5))
    d.add(Rect(4,22,10,10,fillColor=ORANGE,strokeColor=ORANGE)); d.add(String(18,23,'faces outside',fontName='DV',fontSize=8.5))
    return d

def path_drawing(points,path,extra=None,W=330,H=230,scale=None,labels=None):
    xs=[p[0] for p in points.values()]; ys=[p[1] for p in points.values()]
    minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
    sc=scale or min((W-90)/max(1,maxx-minx),(H-60)/max(1,maxy-miny))
    ox=(W-(maxx-minx)*sc)/2-minx*sc; oy=(H-(maxy-miny)*sc)/2-miny*sc
    T=lambda p:(ox+p[0]*sc,oy+p[1]*sc)
    d=Drawing(W,H)
    # compass
    d.add(String(W-18,H-14,'N',fontName='DVB',fontSize=9,fillColor=GREY,textAnchor='middle'))
    arrow(d,W-18,H-44,W-18,H-18,GREY,1,4)
    for (a,b,lab) in path:
        (x1,y1),(x2,y2)=T(points[a]),T(points[b])
        d.add(Line(x1,y1,x2,y2,strokeColor=TEAL,strokeWidth=1.6))
        mx,my=(x1+x2)/2,(y1+y2)/2
        off=(8,-3) if abs(x1-x2)<1 else (0,5)
        d.add(String(mx+off[0],my+off[1],lab,fontName='DV',fontSize=8.5,fillColor=TEAL,textAnchor='start' if abs(x1-x2)<1 else 'middle'))
    for (a,b,lab) in (extra or []):
        (x1,y1),(x2,y2)=T(points[a]),T(points[b])
        d.add(Line(x1,y1,x2,y2,strokeColor=ORANGE,strokeWidth=1.2,strokeDashArray=[3,2]))
        d.add(String(x1+(x2-x1)*0.3-6,y1+(y2-y1)*0.3+4,lab,fontName='DVB',fontSize=8.5,fillColor=ORANGE,textAnchor='end'))
    for k,p in points.items():
        x,y=T(p); d.add(Circle(x,y,8.5,fillColor=NAVY,strokeColor=NAVY))
        d.add(String(x,y-3.5,k,fontName='DVB',fontSize=9.5,fillColor=colors.white,textAnchor='middle'))
    return d

def tree_drawing(nodes,edges,marriages,W=330,H=170):
    """nodes: name->(x,y,label,gender) in drawing coords"""
    d=Drawing(W,H)
    for a,b in marriages:
        (x1,y1),(x2,y2)=nodes[a][:2],nodes[b][:2]
        d.add(Line(x1,y1,x2,y2,strokeColor=colors.HexColor('#C2185B'),strokeWidth=1.4,strokeDashArray=[4,2]))
    for parent,kids in edges:
        if isinstance(parent,tuple):
            (x1,y1),(x2,y2)=nodes[parent[0]][:2],nodes[parent[1]][:2]; px,py=(x1+x2)/2,y1
        else: px,py=nodes[parent][:2]
        midy=py-28
        d.add(Line(px,py-11,px,midy,strokeColor=GREY,strokeWidth=1))
        kx=[nodes[k][0] for k in kids]
        d.add(Line(min(kx+[px]),midy,max(kx+[px]),midy,strokeColor=GREY,strokeWidth=1))
        for k in kids:
            d.add(Line(nodes[k][0],midy,nodes[k][0],nodes[k][1]+11,strokeColor=GREY,strokeWidth=1))
    for k,(x,y,lab,g) in nodes.items():
        col={'m':colors.HexColor('#1565C0'),'f':colors.HexColor('#C2185B'),'?':GREY}[g]
        d.add(Rect(x-18,y-11,36,22,rx=5,ry=5,fillColor=col,strokeColor=col))
        d.add(String(x,y-4,lab,fontName='DVB',fontSize=10,fillColor=colors.white,textAnchor='middle'))
    d.add(Rect(4,6,9,9,fillColor=colors.HexColor('#1565C0'),strokeColor=None)); d.add(String(16,7,'male',fontName='DV',fontSize=8))
    d.add(Rect(48,6,9,9,fillColor=colors.HexColor('#C2185B'),strokeColor=None)); d.add(String(60,7,'female',fontName='DV',fontSize=8))
    d.add(Rect(98,6,9,9,fillColor=GREY,strokeColor=None)); d.add(String(110,7,'gender not known',fontName='DV',fontSize=8))
    d.add(Line(190,10,206,10,strokeColor=colors.HexColor('#C2185B'),strokeDashArray=[4,2],strokeWidth=1.4)); d.add(String(210,7,'married couple',fontName='DV',fontSize=8))
    return d

# ---------------- document ----------------
def on_page(c,doc):
    c.saveState()
    c.setFont('DV',8); c.setFillColor(GREY)
    c.drawString(18*mm,10*mm,'Reasoning Practice Set · Mains-pattern, moderate level · 16 Dec 2026')
    c.drawRightString(192*mm,10*mm,f'Page {doc.page}')
    c.setStrokeColor(TEAL); c.setLineWidth(0.6); c.line(18*mm,14*mm,192*mm,14*mm)
    c.restoreState()

doc=BaseDocTemplate('Reasoning_Practice_Set_16Dec2026.pdf',pagesize=A4,
    leftMargin=18*mm,rightMargin=18*mm,topMargin=16*mm,bottomMargin=20*mm,
    title='Reasoning Practice Set – 16 Dec 2026',author='RBI Grade A prep')
doc.addPageTemplates([PageTemplate('p',frames=[Frame(18*mm,20*mm,174*mm,257*mm,id='f')],onPage=on_page)])
st=[]

# ---- cover
st+= [Spacer(1,22*mm),P('REASONING PRACTICE SET','title'),Spacer(1,4),
      P('5 Puzzles · 2 Coded Blood Relations · 2 Coded Directions · 2 Coded Inequalities','sub'),Spacer(1,3),
      P('Modelled on recent bank Mains papers (SBI / IBPS PO Mains, RBI Grade A Phase I), set at a moderate, doable level','sub'),
      Spacer(1,10*mm)]
st.append(grid([['Section','Set','Questions','Suggested time'],
    ['Puzzle 1','Floor puzzle (8 floors + city)','Q1 – Q5','6 min'],
    ['Puzzle 2','Circular seating (mixed facing)','Q6 – Q10','5 min'],
    ['Puzzle 3','Two parallel rows (facing each other)','Q11 – Q15','4 min'],
    ['Puzzle 4','Months & dates (+ colour)','Q16 – Q20','6 min'],
    ['Puzzle 5','Birth year / age (+ bank)','Q21 – Q25','5 min'],
    ['Blood Relations','2 coded sets','Q26 – Q33','4 min'],
    ['Directions','2 coded sets','Q34 – Q41','5 min'],
    ['Inequalities','2 coded sets','Q42 – Q50','4 min'],
    ['Total','','50 questions','≈ 40 min']],[34,70,34,36]))
st+=[Spacer(1,8*mm), box([P('<b>How to use this set</b>','h3'),
    P('1. Attempt all 50 questions with a timer running (about 40 minutes), marking answers on a separate sheet.'),
    P('2. Check them against the <b>Answer Key</b> on the first page after the questions.'),
    P('3. For every question you got wrong <i>or guessed</i>, read the <b>Detailed Solutions</b>. They show how to place the first person, how to split into cases, and why a case fails.'),
    P('4. Every puzzle here was checked by a computer search: each has <b>exactly one</b> possible arrangement, so if your answer differs, the clue you misread is the thing to find.')],CREAM,ORANGE),
    Spacer(1,10*mm), P('“Puzzles are not solved by speed; they are solved by order.<br/>Fix the sure things first, and the rest arranges itself.”','quote'),
    PageBreak()]

# ---- conventions page
st+=[banner('Before You Start: Quick Conventions'),Spacer(1,6)]
st.append(box([P('<b>Circular table</b>','h3'),
  P('• Facing the <b>centre</b>: your <b>left = clockwise</b>, your <b>right = anticlockwise</b>.'),
  P('• Facing <b>outside</b>: reversed. <b>Left = anticlockwise</b>, <b>right = clockwise</b>.'),
  P('• Trick: draw the person, then turn the page so that person is “looking up”. Their left is your left.'),
  P('<b>Two parallel rows</b>','h3'),
  P('• Row facing <b>north</b>: right = east, left = west. Row facing <b>south</b>: right = west, left = east.'),
  P('• In the diagrams, position 1 is the <b>west</b> end (left side of the page) and position 5 the east end.'),
  P('<b>Floor puzzle</b>','h3'),
  P('• Floor 1 is the lowest. “Only two persons live between X and Y” means the floor numbers differ by 3.'),
  P('<b>Coded inequalities</b>','h3'),
  P('• “Not greater than” → ≤ &nbsp;·&nbsp; “Not smaller than” → ≥ &nbsp;·&nbsp; “Neither greater nor smaller” → = &nbsp;·&nbsp; “Neither smaller nor equal” → &gt; &nbsp;·&nbsp; “Neither greater nor equal” → &lt;'),
  P('• <b>Either I or II</b> is the answer only when both conclusions use the <b>same two letters</b>, neither is definitely true alone, and together they cover every case (e.g. A &gt; B and A = B when we know A ≥ B).'),
  P('<b>Coded directions</b>','h3'),
  P('• “A @ B” means A is placed <i>relative to B</i>. So start from B and move to A. Always fix one point at (0, 0) and walk the chain.'),
]))
st.append(PageBreak())

# ================= PUZZLES =================
st+=[banner('Section A: Puzzles (Q1 – Q25)'),Spacer(1,6)]
# P1
st.append(P('Puzzle 1 &nbsp;·&nbsp; Floor Puzzle','h2'))
st.append(box([P('Eight persons A, B, C, D, E, F, G and H live on eight different floors of a building, one person per floor. The lowest floor is numbered 1 and the topmost is numbered 8. Each of them likes a different city: Pune, Delhi, Agra, Surat, Goa, Kochi, Patna and Ooty.')]+clues([
 'A lives on an odd-numbered floor above the fourth floor.',
 'G lives immediately below A.',
 'Only two persons live between A and the one who likes Agra, who lives below A.',
 'D lives immediately above the one who likes Agra.',
 'The one who likes Kochi lives immediately below G.',
 'The number of persons living above D is the same as the number of persons living below H.',
 'H lives above G.',
 'The one who likes Pune lives immediately below the one who likes Agra.',
 'Neither B nor E lives on the top two floors, and E lives below B.',
 'C lives on an odd-numbered floor.',
 'The one who likes Patna lives immediately below F.',
 'The one who likes Delhi lives on an odd-numbered floor.',
 'The one who likes Ooty lives on an even-numbered floor below the one who likes Delhi.',
 'The one who likes Goa lives above the one who likes Surat.'])))
st+=[question('Who lives immediately above the person who likes Ooty?',['H','D','A','F','None of these'],'c'),
 question('Which city does C like?',['Goa','Patna','Surat','Delhi','Kochi'],'b'),
 question('How many persons live between B and the person who likes Surat?',['One','Two','Four','None','Three'],'e'),
 question('Four of the following five are alike in a certain way based on the given arrangement and so form a group. Which one does not belong to the group?',['E','D','A','H','C'],'d'),
 question('Which of the following statements is true?',['H likes Goa','A lives immediately below the person who likes Surat','D likes Ooty','Three persons live below D','E likes Agra'],'b')]
st.append(CondPageBreak(120*mm))
# P2
st.append(P('Puzzle 2 &nbsp;·&nbsp; Circular Seating (Mixed Facing)','h2'))
st.append(box([P('Eight persons P, Q, R, S, T, U, V and W are sitting around a circular table. Some of them face the centre and some face outside (away from the centre).')]+clues([
 'P faces the centre. Q sits third to the right of P.',
 'S is an immediate neighbour of Q and faces outside.',
 'V sits second to the right of S.',
 'T sits immediately to the right of V.',
 'V and U face the same direction.',
 'R sits immediately to the right of U.',
 'W is not an immediate neighbour of P.',
 'Exactly three persons face outside.'])))
st+=[question('Who sits second to the left of W?',['S','Q','R','U','V'],'b'),
 question('What is the position of T with respect to R?',['Third to the left','Second to the right','Third to the right','Fourth to the left','Immediate right'],'c'),
 question('Who sit between S and T when counted from the right of S?',['Q and V','W and R','Only V','U, P and R','Only Q'],'a'),
 question('Which of the following pairs face the same direction?',['S and Q','U and R','W and T','V and P','S and W'],'c'),
 question('Who sits immediately to the left of U?',['R','T','W','P','V'],'d')]
st.append(CondPageBreak(120*mm))
# P3
st.append(P('Puzzle 3 &nbsp;·&nbsp; Two Parallel Rows','h2'))
st.append(box([P('Ten persons sit in two parallel rows of five each, with equal distance between neighbours. In Row 1, A, B, C, D and E sit facing <b>south</b>. In Row 2, P, Q, R, S and T sit facing <b>north</b>. So each person in one row faces exactly one person in the other row.')]+clues([
 'A sits in the middle of Row 1.',
 'The person who faces A sits immediately to the left of R.',
 'Only two persons sit between R and T.',
 'C sits second to the right of A.',
 'B faces the person who sits immediately to the right of P.',
 'D sits at one of the extreme ends of the row.',
 'Q is not an immediate neighbour of P.'])))
st+=[question('Who faces E?',['P','T','S','R','Q'],'c'),
 question('Who sits second to the right of T?',['S','P','R','Q','No one'],'b'),
 question('Who sit at the extreme ends of Row 2?',['T and Q','S and R','T and R','P and Q','S and Q'],'a'),
 question('What is the position of D with respect to C?',['Fourth to the right','Third to the left','Immediate left','Second to the right','Fourth to the left'],'e'),
 question('Who faces the person sitting immediately to the left of B?',['R','P','S','Q','T'],'d')]
st.append(CondPageBreak(130*mm))
# P4
st.append(P('Puzzle 4 &nbsp;·&nbsp; Months and Dates','h2'))
st.append(box([P('Eight persons K, L, M, N, O, X, Y and Z have meetings on two dates, the <b>12th</b> and the <b>23rd</b>, of four months: <b>March, June, September and December</b> of the same year. Only one person has a meeting on each date. Each of them likes a different colour: Pink, Blue, White, Red, Green, Black, Grey and Yellow.')]+clues([
 'K has a meeting on the 12th of a month that has 30 days.',
 'Only two persons have meetings between K and the one who likes Yellow, who has a meeting after K.',
 'M has a meeting in a month that has 31 days, immediately after the one who likes Grey.',
 'Y, who likes Grey, has a meeting in the same month as M.',
 'X has a meeting on the 23rd of a month, and L has a meeting immediately after X.',
 'The number of persons having meetings between X and K is the same as the number between K and M.',
 'Z has a meeting in June.',
 'The one who likes Red has a meeting immediately before K, and the one who likes Black has a meeting immediately after K.',
 'O has a meeting in a month that has 30 days, but not in June.',
 'The one who likes White has a meeting in the same month as the one who likes Red.',
 'The one who likes Pink has a meeting before the one who likes Blue. X likes neither Pink nor White.',
 'The one who likes Green has a meeting on the 12th of a month.'])))
st+=[question('Who has a meeting on 12 June?',['Z','X','L','K','N'],'c'),
 question('Which colour does K like?',['Red','Green','Blue','Black','White'],'b'),
 question('How many persons have meetings between N and the person who likes Red?',['One','Two','Three','Four','None'],'b'),
 question('Who has a meeting immediately before the person who likes Grey?',['K','M','O','Z','L'],'c'),
 question('Which of the following statements is true?',['X likes Pink','Z has a meeting in September','Only three persons have meetings after K','O likes Yellow','M has a meeting on 12 December'],'c')]
st.append(CondPageBreak(130*mm))
# P5
st.append(P('Puzzle 5 &nbsp;·&nbsp; Birth Year and Age','h2'))
st.append(box([P('Seven persons, Ravi, Sonal, Tanvi, Uday, Vikram, Waseem and Yash, were born in different years: <b>1964, 1971, 1977, 1983, 1988, 1995 and 2001</b>. Each works in a different bank: SBI, PNB, BOB, Canara, HDFC, ICICI and Axis. Ages are calculated as on 2026 (age = 2026 − birth year).')]+clues([
 'Ravi’s age is a prime number.',
 'Only one person was born between Ravi and Waseem, and Waseem is younger than Ravi.',
 'The difference between the ages of Tanvi and Vikram is 13 years.',
 'Vikram is younger than Waseem.',
 'Sonal is older than Yash but is not the oldest.',
 'The oldest person works in Canara Bank.',
 'The person who works in ICICI is exactly 12 years younger than the person who works in HDFC.',
 'Sonal does not work in HDFC.',
 'The person who works in BOB is younger than the person who works in ICICI.',
 'Only three persons were born between the person who works in Axis and the person who works in BOB.',
 'Tanvi does not work in SBI.'])))
st+=[question('Who works in Axis Bank?',['Ravi','Yash','Sonal','Tanvi','Uday'],'b'),
 question('What is the age (in 2026) of the person who works in PNB?',['31 years','43 years','49 years','38 years','25 years'],'d'),
 question('What is the sum of the ages of Sonal and Waseem in 2026?',['86 years','80 years','92 years','74 years','88 years'],'a'),
 question('How many persons are older than Ravi?',['Two','Four','One','Three','Five'],'d'),
 question('Which of the following combinations is correct?',['Vikram – 1995 – ICICI','Sonal – 1977 – SBI','Tanvi – 1983 – PNB','Yash – 1971 – Axis','Uday – 1964 – Canara'],'e')]
st.append(PageBreak())

# ================= BLOOD RELATIONS =================
st+=[banner('Section B: Coded Blood Relations (Q26 – Q33)'),Spacer(1,6)]
st.append(P('Set 1 (Q26 – Q29)','h2'))
st.append(box([P('<b>X # Y</b> means X is the father of Y &nbsp;&nbsp; <b>X $ Y</b> means X is the mother of Y'),
 P('<b>X @ Y</b> means X is the sister of Y &nbsp;&nbsp; <b>X &amp; Y</b> means X is the brother of Y'),
 P('<b>X * Y</b> means X is the wife of Y &nbsp;&nbsp; <b>X % Y</b> means X is the son of Y')]))
st+=[question('If ‘M # N @ O &amp; P $ Q’ is true, how is M related to Q?',['Father','Grandfather','Uncle','Brother','Cannot be determined'],'b'),
 question('If ‘R % S * T &amp; U $ V’ is true, how is V related to R?',['Brother','Sister','Cousin','Nephew','Cannot be determined'],'c'),
 question('Which of the following expressions means ‘K is the paternal uncle of L’?',['K &amp; J # L','K &amp; J $ L','K @ J # L','K % J # L','L % J * K'],'a'),
 question('If ‘F $ G % H &amp; I * J’ is true, how is J related to G?',['Father','Uncle','Grandfather','Brother-in-law','Cousin'],'b')]
st.append(P('Set 2 (Q30 – Q33)','h2'))
st.append(box([P('<b>X ÷ Y</b> means X is the daughter of Y &nbsp;&nbsp; <b>X + Y</b> means X is the husband of Y'),
 P('<b>X − Y</b> means X is the mother of Y &nbsp;&nbsp; <b>X × Y</b> means X is the brother of Y &nbsp;&nbsp; <b>X ^ Y</b> means X is the father of Y'),
 P('Use this expression for all four questions: <b>G ÷ H + J − K × L ^ M</b>')]))
st+=[question('How is G related to M?',['Mother','Sister','Grandmother','Aunt (father’s sister)','Cousin'],'d'),
 question('How is J related to M?',['Mother','Grandmother','Aunt','Sister','Cannot be determined'],'b'),
 question('If ‘M ÷ N’ is also true, how is N related to K?',['Sister','Wife','Mother','Daughter','Sister-in-law'],'e'),
 question('Which of the following is definitely true?',['K is the uncle of M','H is the father-in-law of J','G is the mother of L','M is the son of G','J is the sister of K'],'a')]
st.append(CondPageBreak(150*mm))

# ================= DIRECTIONS =================
st+=[banner('Section C: Coded Directions (Q34 – Q41)'),Spacer(1,6)]
st.append(P('Set 1 (Q34 – Q37)','h2'))
st.append(box([P('<b>X @ Y</b> means X is 4 m to the north of Y &nbsp;&nbsp; <b>X # Y</b> means X is 3 m to the east of Y'),
 P('<b>X $ Y</b> means X is 6 m to the south of Y &nbsp;&nbsp; <b>X &amp; Y</b> means X is 3 m to the west of Y'),
 P('Use this expression: <b>A @ B # C $ D &amp; E</b>')]))
st+=[question('Point A is in which direction and at what distance from point E?',['2 m South','2 m North','4 m South','3 m West','6 m South'],'a'),
 question('In which direction is point C with respect to point A?',['North-West','South-East','South-West','North-East','South'],'c'),
 question('If ‘F &amp; A’ is also true, what is the shortest distance between F and B?',['4 m','5 m','6 m','7 m','3 m'],'b'),
 question('Which three points lie on the same straight line?',['E, A, B','D, C, A','A, C, E','D, B, A','E, D, B'],'a')]
st.append(P('Set 2 (Q38 – Q41)','h2'))
st.append(box([P('<b>X % Y (n)</b> means X is n m to the north of Y &nbsp;&nbsp; <b>X ^ Y (n)</b> means X is n m to the east of Y'),
 P('<b>X ~ Y (n)</b> means X is n m to the south of Y &nbsp;&nbsp; <b>X ! Y (n)</b> means X is n m to the west of Y'),
 P('Statements: <b>J % K (5), &nbsp;L ^ K (12), &nbsp;M ~ L (9), &nbsp;N ! M (4), &nbsp;O % N (14)</b>')]))
st+=[question('What is the shortest distance between J and L?',['17 m','12 m','15 m','13 m','11 m'],'d'),
 question('Point O is in which direction and at what distance from point J?',['8 m East','8 m West','12 m East','5 m North','9 m East'],'a'),
 question('Point M is in which direction from K, and what is the shortest distance between them?',['15 m, North-East','15 m, South-East','21 m, South-East','13 m, South-East','15 m, South-West'],'b'),
 question('If ‘R ~ O (5)’ is also true, R is in which direction and at what distance from L?',['4 m East','5 m West','4 m West','8 m West','4 m South'],'c')]
st.append(CondPageBreak(150*mm))

# ================= INEQUALITIES =================
INEQ_OPTS=['Only conclusion I is true','Only conclusion II is true','Either I or II is true','Neither I nor II is true','Both I and II are true']
def iq(stm,c1,c2,ans):
    return question(f'Statements: {stm}<br/><font name="DV">Conclusions: &nbsp;I. {c1} &nbsp;&nbsp;&nbsp; II. {c2}</font>',INEQ_OPTS,ans)
st+=[banner('Section D: Coded Inequalities (Q42 – Q50)'),Spacer(1,6)]
st.append(P('Set 1 (Q42 – Q46)','h2'))
st.append(box([P('<b>X @ Y</b> means X is not greater than Y &nbsp;&nbsp; <b>X # Y</b> means X is not smaller than Y'),
 P('<b>X $ Y</b> means X is neither greater than nor smaller than Y'),
 P('<b>X % Y</b> means X is neither smaller than nor equal to Y &nbsp;&nbsp; <b>X &amp; Y</b> means X is neither greater than nor equal to Y'),
 P('In each question, assume the statements are true and decide which conclusion(s) definitely follow.','small')]))
st+=[iq('M # N, &nbsp;N $ O, &nbsp;O % P','M % P','N # P','e'),
 iq('A @ B, &nbsp;B &amp; C, &nbsp;D # C','A &amp; D','B $ D','a'),
 iq('R % S, &nbsp;T @ S, &nbsp;T # U','U $ S','S % U','c'),
 iq('E &amp; F, &nbsp;G # F, &nbsp;G @ H, &nbsp;I % H','E $ G','H &amp; F','d'),
 iq('F % G, &nbsp;G $ H, &nbsp;I @ H','I % G','F % I','b')]
st.append(CondPageBreak(90*mm))
st.append(P('Set 2 (Q47 – Q50)','h2'))
st.append(box([P('<b>X ★ Y</b> means X is greater than Y &nbsp;&nbsp; <b>X ◆ Y</b> means X is smaller than Y &nbsp;&nbsp; <b>X ■ Y</b> means X is equal to Y'),
 P('<b>X ● Y</b> means X is either greater than or equal to Y &nbsp;&nbsp; <b>X ▲ Y</b> means X is either smaller than or equal to Y')]))
st+=[iq('K ● L ■ M ★ N; &nbsp;O ◆ N','O ■ L','K ★ O','b'),
 iq('A ▲ B ◆ C; &nbsp;D ★ C ● E','D ★ A','B ◆ D','e'),
 iq('P ★ Q ● R; &nbsp;S ▲ R ◆ T','Q ★ S','Q ■ S','c'),
 iq('U ◆ V ■ W ● X; &nbsp;Y ★ X','U ◆ Y','X ■ W','d')]
st.append(PageBreak())

# ================= ANSWER KEY =================
st+=[banner('Answer Key',DGREEN),Spacer(1,8)]
rows=[]; ns=sorted(ANS)
for r in range(10):
    row=[]
    for c in range(5):
        n=r+10*c+1; row+= [f'Q{n}',ANS[n].upper()]
    rows.append(row)
t=Table([[P(x,'cellc') for x in r] for r in rows],colWidths=[17.4*mm,17.4*mm]*5)
sty=[('GRID',(0,0),(-1,-1),0.5,colors.HexColor('#9FB3C8')),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]
for c in range(0,10,2): sty.append(('BACKGROUND',(c,0),(c,-1),LIGHT))
for c in range(1,10,2): sty.append(('BACKGROUND',(c,0),(c,-1),GREEN))
t.setStyle(TableStyle(sty)); st.append(t)
st+=[Spacer(1,8),grid([['Score (out of 50)','What it means'],['40 +','Mains-ready on these topics. Increase speed.'],['30 – 39','Good. Revisit the solutions for the sets you lost marks in.'],['Below 30','Read every solution slowly, then reattempt this set tomorrow without looking.']],[50,124]),
     Spacer(1,8*mm),P('“Every wrong answer you understand today is a mark you keep on exam day.”','quote'),PageBreak()]

# ================= SOLUTIONS =================
st+=[banner('Detailed Solutions'),Spacer(1,6)]
def steps(lst): return [P(f'<b>Step {i+1}.</b> {s}','step') for i,s in enumerate(lst)]

# --- P1
st.append(P('Puzzle 1: Floor Puzzle','h2'))
st+=steps([
 'Clue 1 gives A = floor 5 or floor 7 (odd and above 4). Make two cases.',
 '<b>Case A = 7:</b> G = 6 (clue 2). Agra is 3 floors below A = floor 4 (clue 3). D = 5 (clue 4) and Kochi = 5 (clue 5). Above D there are 3 people, so below H there must be 3 people, so H = 4 (clue 6). But clue 7 needs H above G (6). H = 4 is below G, so <b>Case A = 7 fails</b>.',
 '<b>Case A = 5:</b> G = 4, Agra = floor 2, D = 3, Kochi = 3 (so D likes Kochi). Above D there are 5 people, so 5 people must live below H, so H = 6. H (6) is above G (4) ✓. Pune = 1 (clue 8).',
 'Floors left: 1, 2, 7, 8 for B, C, E, F. B and E are not on 7 or 8, and E is below B, so E = 1, B = 2. C is on an odd floor, so C = 7 and F = 8.',
 'Patna is just below F, so Patna = 7 (C). Delhi is on an odd floor; the odd floors still free (for a city) are only 5, so Delhi = 5 (A).',
 'Ooty is on an even floor below 5, so Ooty = 4 (G). Goa and Surat take floors 6 and 8; Goa is above Surat, so Goa = 8 (F) and Surat = 6 (H).'])
st.append(grid([['Floor','Person','City'],['8','F','Goa'],['7','C','Patna'],['6','H','Surat'],['5','A','Delhi'],['4','G','Ooty'],['3','D','Kochi'],['2','B','Agra'],['1','E','Pune']],[30,30,40]))
st.append(P('<b>Answers:</b> Q1 (c) A is on floor 5, just above Ooty (4). &nbsp;Q2 (b) Patna. &nbsp;Q3 (e) B is on 2 and Surat on 6, so floors 3, 4 and 5 lie between: three persons. &nbsp;Q4 (d) E, D, A and C live on odd floors (1, 3, 5, 7); H is on floor 6. &nbsp;Q5 (b) A (5) is just below Surat (6).'))

# --- P2
st.append(CondPageBreak(110*mm))
st.append(P('Puzzle 2: Circular Seating','h2'))
st+=steps([
 'Fix P at the top, facing the centre. For a centre-facer, right = anticlockwise. Counting 3 places anticlockwise from P gives Q’s seat.',
 'S sits next to Q and faces outside, so S is on one side of Q or the other. For an outside-facer, right = clockwise. If S sits on the side of Q nearer to P, then V (second to S’s right) lands on P’s own seat: impossible. So S sits on Q’s other side, and V lands two seats clockwise from S, which is the seat between Q and P.',
 'T is immediately to V’s right. If V faced the centre, its right (anticlockwise) is Q’s seat: impossible. So <b>V faces outside</b> and T sits clockwise next to V, which is also next to P.',
 'V and U face the same way, so <b>U faces outside</b>. R is immediately to U’s right (clockwise). The three empty seats are next to P (clockwise from P) and the two after it. U can only be in the first or second of them (otherwise R would land on S). W is not next to P, so U takes the seat next to P, R the next one and W the last.',
 'Outside-facers are S, V and U: exactly three (clue 8). So everyone else (P, Q, R, T, W) faces the centre.'])
st.append(circle_drawing(['P','U','R','W','S','Q','V','T'],[1,0,1,1,0,1,0,1]))
st.append(P('Clockwise order starting from P: P, U, R, W, S, Q, V, T.','small'))
st.append(P('<b>Answers:</b> Q6 (b) W faces the centre, so its left is clockwise: S, then Q. &nbsp;Q7 (c) R faces the centre, so its right is anticlockwise: U, P, T, which makes T third to the right. &nbsp;Q8 (a) S faces outside, so its right is clockwise: Q, V, then T. &nbsp;Q9 (c) W and T both face the centre. &nbsp;Q10 (d) U faces outside, so its left is anticlockwise, which is P.'))

# --- P3
st.append(CondPageBreak(100*mm))
st.append(P('Puzzle 3: Two Parallel Rows','h2'))
st+=steps([
 'A is in the middle: Row 1, position 3. The person facing A is at Row 2, position 3.',
 'Row 2 faces north, so “left” means west. The person at position 3 is immediately left of R, so R is at position 4.',
 'Two persons between R and T: T is at position 1.',
 'Row 1 faces south, so “right” means west. Second to the right of A (3) is position 1, so C = 1.',
 'B faces the person immediately right of P (east of P). Try P = 2: the seat east of P is 3, so B would face 3, which is A’s seat ✗. Try P = 5: there is no seat east of P ✗. So <b>P = 3</b>, the seat east of P is R (4), and B = 4.',
 'D is at an extreme end; position 1 is C, so D = 5 and E = 2. In Row 2, Q and S take 2 and 5. Q is not next to P (3), so Q = 5 and S = 2.'])
st.append(grid([['Position (west → east)','1','2','3','4','5'],['Row 1 (facing south ↓)','C','E','A','B','D'],['Row 2 (facing north ↑)','T','S','P','R','Q']],[52,24,24,24,24,24]))
st.append(P('<b>Answers:</b> Q11 (c) S faces E. &nbsp;Q12 (b) T faces north, so its right is east: S, then P. &nbsp;Q13 (a) T and Q. &nbsp;Q14 (e) Row 1 faces south, so its left is east; D (5) is fourth to the left of C (1). &nbsp;Q15 (d) The person to B’s left (east) is D, and D faces Q.'))

# --- P4
st.append(CondPageBreak(120*mm))
st.append(P('Puzzle 4: Months and Dates','h2'))
st.append(P('Order of the 8 slots: Mar 12 → Mar 23 → Jun 12 → Jun 23 → Sep 12 → Sep 23 → Dec 12 → Dec 23. (30-day months: June, September. 31-day months: March, December.)','small'))
st+=steps([
 'K is on the 12th of a 30-day month: <b>K = Jun 12 or Sep 12</b>.',
 'Clues 3 and 4: Y (Grey) is immediately before M and in the same month, so Y is on the 12th and M on the 23rd of March or December: (Y = Mar 12, M = Mar 23) or (Y = Dec 12, M = Dec 23).',
 '<b>Case K = Jun 12:</b> If M = Mar 23, 0 persons lie between M and K, so X must be next to K on a 23rd: Jun 23. But Z must be in June (clue 7) and Jun 12 is K, so Z needs Jun 23 ✗. If M = Dec 23, 4 persons lie between K and M, so X would need 4 persons between it and K, which is impossible on the 23rd before K ✗. <b>Case fails.</b>',
 '<b>Case K = Sep 12:</b> If M = Mar 23, X needs 2 persons between it and K on the other side, which gives Dec 23, and then L has no slot after X ✗. So <b>M = Dec 23, Y = Dec 12</b>. Two persons lie between K and M, so X is 2 persons before K: <b>X = Mar 23</b>, and L = Jun 12.',
 'Z is in June, so Z = Jun 23. O is in a 30-day month but not June, so O = Sep 23. N takes the last slot, Mar 12.',
 'Colours: Yellow is 3 slots after K = Dec 23 (M). Red is just before K = Jun 23 (Z); Black is just after K = Sep 23 (O). White is in the same month as Red: Jun 12 (L). Grey is Y.',
 'Pink, Blue and Green remain for N (Mar 12), X (Mar 23) and K (Sep 12). Green is on a 12th, and X (23rd) cannot be Pink, so X = Blue. Pink is before Blue, so Pink = N, leaving Green for K.'])
st.append(grid([['Month','Date','Person','Colour'],['March','12','N','Pink'],['March','23','X','Blue'],['June','12','L','White'],['June','23','Z','Red'],['September','12','K','Green'],['September','23','O','Black'],['December','12','Y','Grey'],['December','23','M','Yellow']],[36,24,28,32]))
st.append(P('<b>Answers:</b> Q16 (c) L. &nbsp;Q17 (b) Green. &nbsp;Q18 (b) Between N (Mar 12) and Z/Red (Jun 23) are X and L: two persons. &nbsp;Q19 (c) Grey is Y (Dec 12); just before Y is O (Sep 23). &nbsp;Q20 (c) After K come O, Y and M: three persons.'))

# --- P5
st.append(CondPageBreak(110*mm))
st.append(P('Puzzle 5: Birth Year and Age','h2'))
st.append(grid([['Year','1964','1971','1977','1983','1988','1995','2001'],['Age in 2026','62','55','49','43','38','31','25']],[30,20.5,20.5,20.5,20.5,20.5,20.5,20.5]))
st+=steps([
 'Prime ages in the list: 43 (born 1983) and 31 (born 1995). So Ravi was born in 1983 or 1995.',
 'Waseem is younger than Ravi with exactly one person in between. If Ravi = 1995, there is no year two places later ✗. So <b>Ravi = 1983, Waseem = 1995</b>.',
 'A 13-year gap occurs only for 1964 & 1977 and for 1988 & 2001. Vikram is younger than Waseem (1995), so <b>Vikram = 2001, Tanvi = 1988</b>.',
 'Left: 1964, 1971, 1977 for Sonal, Uday, Yash. Sonal is older than Yash but not the oldest, so <b>Sonal = 1971, Yash = 1977, Uday = 1964</b>.',
 'Banks: the oldest (Uday) works in Canara. A 12-year gap with HDFC older: (1971, 1983) or (1983, 1995). Sonal (1971) is not in HDFC, so <b>HDFC = Ravi (1983), ICICI = Waseem (1995)</b>.',
 'BOB is younger than ICICI (1995), so <b>BOB = Vikram (2001)</b>. Three persons were born between Axis and BOB, so Axis = 1977 (Yash). SBI and PNB remain for Sonal and Tanvi; Tanvi is not in SBI, so <b>Tanvi = PNB, Sonal = SBI</b>.'])
st.append(grid([['Person','Birth year','Age (2026)','Bank'],['Uday','1964','62','Canara'],['Sonal','1971','55','SBI'],['Yash','1977','49','Axis'],['Ravi','1983','43','HDFC'],['Tanvi','1988','38','PNB'],['Waseem','1995','31','ICICI'],['Vikram','2001','25','BOB']],[34,30,30,30]))
st.append(P('<b>Answers:</b> Q21 (b) Yash. &nbsp;Q22 (d) Tanvi, 38. &nbsp;Q23 (a) 55 + 31 = 86. &nbsp;Q24 (d) Uday, Sonal and Yash: three. &nbsp;Q25 (e) Uday – 1964 – Canara.'))

# --- BR
st.append(PageBreak())
st.append(P('Coded Blood Relations: Set 1','h2'))
st.append(P('<b>Method:</b> decode each symbol <i>one pair at a time</i>, write the gender wherever a word tells you (father, sister, son…), then draw a small tree.','small'))
st.append(P('<b>Q26 (b) Grandfather.</b> M # N: M is N’s father. N @ O: N is O’s sister (N female). O &amp; P: O is P’s brother (O male). P $ Q: P is Q’s mother (P female). N, O and P are siblings, so M is P’s father, and P is Q’s mother. M is Q’s (maternal) grandfather.'))
st.append(tree_drawing({'M':(60,140,'M','m'),'N':(25,80,'N','f'),'O':(70,80,'O','m'),'P':(115,80,'P','f'),'Q':(115,30,'Q','?')},[('M',['N','O','P']),('P',['Q'])],[],W=330,H=160))
st.append(P('<b>Q27 (c) Cousin.</b> R % S: R is S’s son. S * T: S is T’s wife, so T is R’s father. T &amp; U: T is U’s brother. U $ V: U (female) is V’s mother. So V’s mother is the sister of R’s father, which makes V and R cousins. (V’s gender is unknown, so “cousin” is the only safe word.)'))
st.append(tree_drawing({'S':(40,140,'S','f'),'T':(100,140,'T','m'),'U':(170,140,'U','f'),'R':(70,80,'R','m'),'V':(170,80,'V','?')},[(('S','T'),['R']),('U',['V'])],[('S','T')],W=330,H=160))
st.append(P('<b>Q28 (a) K &amp; J # L.</b> K is J’s brother and J is L’s father, so K is L’s father’s brother: paternal uncle. (b) gives maternal uncle (J is the mother), (c) gives an aunt, (d) makes K L’s brother, (e) makes K L’s father.'))
st.append(P('<b>Q29 (b) Uncle.</b> F $ G: F is G’s mother. G % H: G is H’s son, and since F is the mother, H is the father. H &amp; I: H is I’s brother, so I is G’s paternal aunt. I * J: I is J’s wife. J is the husband of G’s father’s sister, which makes J G’s uncle.'))
st.append(CondPageBreak(90*mm))
st.append(P('Coded Blood Relations: Set 2','h2'))
st.append(P('Decode <b>G ÷ H + J − K × L ^ M</b>: G is H’s daughter · H is J’s husband · J is K’s mother · K is L’s brother · L is M’s father. So H and J are the parents of G (female), K (male) and L (male), and L is M’s father.'))
st.append(tree_drawing({'H':(110,150,'H','m'),'J':(175,150,'J','f'),'G':(80,90,'G','f'),'K':(142,90,'K','m'),'L':(205,90,'L','m'),'M':(205,35,'M','?')},[(('H','J'),['G','K','L']),('L',['M'])],[('H','J')],W=330,H=175))
st.append(P('<b>Q30 (d)</b> G is the sister of M’s father L: paternal aunt. &nbsp;<b>Q31 (b)</b> J is L’s mother: M’s grandmother. &nbsp;<b>Q32 (e)</b> M ÷ N means N is M’s parent. M’s father is L, so N (a different person) is M’s mother, i.e. L’s wife. The brother’s wife is K’s <b>sister-in-law</b>. &nbsp;<b>Q33 (a)</b> K is the brother of M’s father, so K is M’s uncle. The others are false: H is J’s husband, G is L’s sister, M’s gender is unknown, and J is K’s mother.'))

# --- Directions
st.append(PageBreak())
st.append(P('Coded Directions: Set 1','h2'))
st.append(P('Walk the chain backwards from E. Put E at (0, 0). D &amp; E: D is 3 m west of E → D (−3, 0). C $ D: C is 6 m south of D → C (−3, −6). B # C: B is 3 m east of C → B (0, −6). A @ B: A is 4 m north of B → A (0, −2).'))
p1={'E':(0,0),'D':(-3,0),'C':(-3,-6),'B':(0,-6),'A':(0,-2),'F':(-3,-2)}
st.append(path_drawing(p1,[('E','D','3 m'),('D','C','6 m'),('C','B','3 m'),('B','A','4 m')],[('C','A','both 5 m'),('F','B','')],W=300,H=240,scale=28))
st.append(P('F (from Q36) is 3 m west of A. Dashed lines show the shortest distances.','small'))
st.append(P('<b>Q34 (a)</b> A (0, −2) is straight below E (0, 0): 2 m South. &nbsp;<b>Q35 (c)</b> From A, C is 3 m west and 4 m south: South-West (and √(3² + 4²) = 5 m away). &nbsp;<b>Q36 (b)</b> F is at (−3, −2) and B at (0, −6): 3 m across and 4 m down, so √(9 + 16) = 5 m. &nbsp;<b>Q37 (a)</b> E (0, 0), A (0, −2) and B (0, −6) all lie on the same north–south line.'))
st.append(CondPageBreak(110*mm))
st.append(P('Coded Directions: Set 2','h2'))
st.append(P('Put K at (0, 0). J % K (5): J is 5 m north of K → J (0, 5). L ^ K (12): L is 12 m east of K → L (12, 0). M ~ L (9): M is 9 m south of L → M (12, −9). N ! M (4): N is 4 m west of M → N (8, −9). O % N (14): O is 14 m north of N → O (8, 5).'))
p2={'K':(0,0),'J':(0,5),'L':(12,0),'M':(12,-9),'N':(8,-9),'O':(8,5),'R':(8,0)}
st.append(path_drawing(p2,[('K','J','5 m'),('K','L','12 m'),('L','M','9 m'),('M','N','4 m'),('N','O','14 m')],[('J','L','13 m'),('K','M','15 m')],W=320,H=250,scale=15))
st.append(P('R (from Q41) is 5 m south of O, so it lands on the line KL.','small'))
st.append(P('<b>Q38 (d)</b> J (0, 5) to L (12, 0): √(12² + 5²) = √169 = 13 m. &nbsp;<b>Q39 (a)</b> O (8, 5) and J (0, 5) are at the same height, so O is 8 m East of J. &nbsp;<b>Q40 (b)</b> M (12, −9) from K: 12 m east and 9 m south, so √(144 + 81) = 15 m, South-East. &nbsp;<b>Q41 (c)</b> R = (8, 0) and L = (12, 0), so R is 4 m West of L.'))

# --- Inequalities
st.append(PageBreak())
st.append(P('Coded Inequalities: Set 1','h2'))
st.append(grid([['Code','@','#','$','%','&amp;'],['Meaning','≤','≥','=','&gt;','&lt;']],[30,28,28,28,28,28]))
st.append(Spacer(1,4))
for t in [
 '<b>Q42 (e) Both.</b> M ≥ N = O &gt; P. I: M &gt; P ✓ (the chain contains a strict &gt;). II: N ≥ P: we know N &gt; P, which also satisfies ≥ ✓.',
 '<b>Q43 (a) Only I.</b> A ≤ B &lt; C ≤ D. I: A &lt; D ✓ (one strict sign in the path). II: B = D ✗ (B &lt; D for sure).',
 '<b>Q44 (c) Either.</b> R &gt; S ≥ T ≥ U, so S ≥ U. Neither S = U nor S &gt; U is certain alone, but together they cover S ≥ U, and both use the same pair, so it is Either I or II.',
 '<b>Q45 (d) Neither.</b> E &lt; F ≤ G ≤ H &lt; I. I: E = G ✗ (E &lt; G is certain). II: H &lt; F ✗ (H ≥ F is certain). This is not Either: one of them is always false.',
 '<b>Q46 (b) Only II.</b> F &gt; G = H ≥ I. I: I &gt; G ✗ (I ≤ G). II: F &gt; I ✓.']:
    st.append(P(t,'step'))
st.append(P('Coded Inequalities: Set 2','h2'))
st.append(grid([['Code','★','◆','●','▲','■'],['Meaning','&gt;','&lt;','≥','≤','=']],[30,28,28,28,28,28]))
st.append(Spacer(1,4))
for t in [
 '<b>Q47 (b) Only II.</b> K ≥ L = M &gt; N &gt; O. I: O = L ✗ (L &gt; O is certain). II: K &gt; O ✓.',
 '<b>Q48 (e) Both.</b> A ≤ B &lt; C &lt; D (D ★ C means D &gt; C). I: D &gt; A ✓. II: B &lt; D ✓.',
 '<b>Q49 (c) Either.</b> Q ≥ R and R ≥ S (S ▲ R), so Q ≥ S. I (Q &gt; S) and II (Q = S) together make Q ≥ S: Either I or II.',
 '<b>Q50 (d) Neither.</b> U &lt; V = W ≥ X and Y &gt; X. On the path U &lt; V = W ≥ X &lt; Y the signs change direction (≥ then &lt;), so U and Y have no fixed relation: I ✗. W ≥ X does not force W = X: II ✗.']:
    st.append(P(t,'step'))
st+=[Spacer(1,8*mm),box([P('<b>Five habits that make these sets easy in the exam</b>','h3'),
 P('1. Start every puzzle with the clue that names a <b>fixed position</b> (middle, extreme end, a floor number, the oldest).'),
 P('2. When a clue gives two possibilities, <b>draw both cases side by side</b>. Usually one dies within two clues.'),
 P('3. In circular puzzles, decide each person’s facing <b>before</b> you use their left/right.'),
 P('4. In blood relations, mark gender (+/−) the moment a word reveals it.'),
 P('5. In directions, convert to coordinates. Every shortest distance in an exam is usually a 3-4-5, 5-12-13 or 9-12-15 triangle.')],CREAM,ORANGE)]

doc.build(st)
print('questions:',len(ANS))
from collections import Counter; print(Counter(ANS.values()))
