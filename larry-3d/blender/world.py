"""Remaining sets of the film: snowy street, living room, store front, backroom, demolition hall."""
from ref_sets import *
def run(P,ph,lean=12,amp=1.,jaw=0,neck=(-8,0,0)):
    d=lambda a,x=0:(x,-math.sin(math.radians(a)),-math.cos(math.radians(a))); K={}
    for q,s,p in(('L',1,ph),('R',-1,ph+math.pi)):
        a=8+42*amp*math.sin(p); k=18+amp*(18+62*max(0,math.cos(p+.25))); u=-34*amp*math.sin(p)-6; K['leg'+q]=(d(a,s*.03),d(a-k,s*.01),(s*.08,-1,-.35+.5*math.sin(p))); K['arm'+q]=(d(u,s*.16),d(u+88,-s*.16))
    return P.pose(spine=lean,neck=neck,curl=.75,jaw=jaw,**K)
def walk(P,ph,amp=1.,neck=(0,0,0),**k):
    d=lambda a,x=0:(x,-math.sin(math.radians(a)),-math.cos(math.radians(a))); K={}
    for q,s,p in(('L',1,ph),('R',-1,ph+math.pi)):
        a=3+22*amp*math.sin(p); b=5+amp*(5+38*max(0,math.cos(p+.35))); u=-18*amp*math.sin(p); K['leg'+q]=(d(a,s*.03),d(a-b,s*.01),(s*.1,-1,-.38+.25*math.sin(p))); K['arm'+q]=(d(u,s*.12),d(u+14,s*.04))
    K.update(k); return P.pose(spine=3,neck=neck,**K)
SNOW=dict(c=(.80,.86,.96),rough=.72,bump=.45,scale=60)
def snowmat(): return mat('snow',**SNOW)
def heap(x0,x1,y0,y1,z,h,seed=0,n=40):
    """Snow lying on a ledge."""
    m=8; v=[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/m,z+h*(max(0,math.sin(math.pi*(j/m*.94+.03)))**.5)*(.8+.5*noise.noise((i*.35,j*.2,seed)))*min(1,8*min(i/n,1-i/n)+.25)) for j in range(m+1) for i in range(n+1)]
    return mesh(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],snowmat(),True)
def ground(x0=-22,x1=26,y0=-9,y1=34,amp=1):
    n,m=130,110; v=[]
    for j in range(m+1):
        for i in range(n+1): x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*j/m; v.append((x,y,amp*(.10*noise.noise((x*.35,y*.35,0))+.025*noise.noise((x*1.7,y*1.7,3)))-.06))
    return mesh(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],snowmat(),True)
class Snow:
    """Wind-blown streaks inside a box that follows the camera."""
    def __init__(s,n=420,size=(7,8,6),wind=(5.,0,-3.2),streak=.055,r=.0045,em=.5,seed=1):
        s.sz=size; s.w=V(wind); rnd=random.Random(seed); b=lathe((0,0,-90),[(0,-1,0),(.7,-.6,0),(1,0,0),(.7,.6,0),(0,1,0)],[mat('flake',(.9,.94,1),.7,emit=em)],6,key='flk'); q=s.w.to_track_quat('Z','Y'); s.o=[]
        for i in range(n): o=obj(b.data); k=rnd.uniform(.5,1.4); o.scale=(r*k,r*k,max(r*k,streak*k)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; s.o.append((o,V([rnd.uniform(0,a) for a in size]),rnd.uniform(.8,1.25)))
    def at(s,t,c,fwd):
        f=V(fwd).normalized(); o0=V(c)+f*(s.sz[1]/2+.45)-V(s.sz)/2
        for o,p,k in s.o: q=p+s.w*t*k; o.location=[o0[i]+(q[i]-o0[i])%s.sz[i] for i in range(3)]
def house(x,y,w=9.,day=False,porch=True,glow=1.):
    lg=mat('log',(.105,.085,.075) if not day else (.16,.14,.13),.75,bump=.45,scale=9,stretch=(.35,1,4),var=.3); tr=mat('htrim',(.62,.60,.56),.55); em=mat('hwin',(1,.66,.30),emit=(3.2 if not day else 1.3)*glow); dr=mat('hdoor',(.13,.014,.014),.5); H_=2.75; rf=mat('hroof',(.05,.05,.055),.8)
    for k in range(15): z=.18+.19*k; o=lathe((x-w/2,y,z),[(0,0,0),(.108,0,0),(.108,w,0),(0,w,0)],[lg],10,(0,math.pi/2,0),f'log{w}')
    box((x,y+2.6,1.4),(w-.1,5,2.8),lg)
    v=[(x-w/2-.4,y-.55,H_+.05),(x+w/2+.4,y-.55,H_+.05),(x+w/2+.4,y+2.6,H_+1.35),(x-w/2-.4,y+2.6,H_+1.35)]; mesh(v,[(0,1,2,3)],rf); mesh([(a,b,c+.13+.03*(i%2)) for i,(a,b,c) in enumerate(v)]+[(a,b,c) for a,b,c in v],[(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3)],snowmat()); box((x,y-.55,H_+.03),(w+.8,.05,.16),tr)
    for s in(-1,1):
        cx=x+s*2.1; box((cx,y-.12,1.5),(1.45,.06,1.15),tr,.006); box((cx,y-.145,1.5),(1.28,.03,.98),em); [box((cx+q*.32,y-.165,1.5),(.035,.02,.98),tr) for q in(-1,0,1)]; box((cx,y-.165,1.5),(1.28,.02,.035),tr); heap(cx-.72,cx+.72,y-.26,y-.1,.93,.07,s)
    if porch:
        box((x,y-.10,1.15),(1.12,.08,2.15),tr,.006); box((x,y-.13,1.1),(.92,.06,2.0),dr,.006); [box((x+q*.21,y-.165,z),(.30,.02,.62),dr,.008) for q in(-1,1) for z in(.6,1.5)]; lathe((x+.36,y-.19,1.08),[(0,-.03,0),(.03,0,0),(0,.03,0)],[mat('brassk',(.6,.42,.15),.3,1)])
        box((x,y-.85,.10),(3.0,1.6,.2),mat('hstep',(.42,.41,.40),.8)); heap(x-1.5,x-.6,y-1.6,y-.1,.2,.08,2); heap(x+.6,x+1.5,y-1.6,y-.1,.2,.08,5); box((x,y-.85,2.55),(3.3,1.75,.16),tr,.01); heap(x-1.68,x+1.68,y-1.78,y+.1,2.63,.18,8)
        for s in(-1,1): box((x+s*1.45,y-1.55,1.35),(.12,.12,2.35),tr,.006)
        lathe((x+.85,y-.17,1.75),[(0,-.07,0),(.06,-.05,0),(.07,0,0),(.06,.05,0),(0,.07,0)],[mat('plamp',(1,.75,.42),emit=14)],16); light('POINT',(x+.85,y-.42,1.8),26 if not day else 6,(1,.68,.36),.08); light('AREA',(x,y-.9,2.42),22 if not day else 5,(1,.72,.42),1.,(x,y-.9,0))
    if not day: [light('AREA',(x+s*2.1,y-.35,1.5),26*glow,(1,.60,.27),1.1,(x+s*2.1,y-4,-.3)) for s in(-1,1)]
def sign(x,y,a='COUNCIL BLUFFS',b='IOWA'):
    g=mat('sgreen',(.01,.15,.06),.45); w=mat('swhite',(.85,.86,.85),.5,emit=.12); ps=mat('spost',(.45,.45,.45),.6,.3); box((x,y,1.72),(2.1,.05,1.0),w,.02); box((x,y-.022,1.72),(2.02,.03,.92),g,.02); text(a,(x,y-.045,1.88),.235,w,ex=.003); text(b,(x,y-.045,1.52),.27,w,ex=.003); [box((x+s*.72,y+.05,.75),(.09,.09,1.6),ps) for s in(-1,1)]; heap(x-1.06,x+1.06,y-.06,y+.07,2.21,.09,3)
def tree(x,y,h,seed):
    r=random.Random(seed); m=mat('bark',(.035,.03,.03),.9)
    def br(p,d,l,rad,n):
        q=p+d*l; wire([p,(p+q)/2+V((r.uniform(-.05,.05)*l,r.uniform(-.05,.05)*l,0)),q],rad,m,res=1,smooth=True)
        if n: [br(p+d*l*r.uniform(.45,1),(d+V((r.uniform(-.8,.8),r.uniform(-.8,.8),r.uniform(-.1,.5)))).normalized(),l*r.uniform(.5,.72),rad*.55,n-1) for _ in range(3)]
    br(V((x,y,0)),V((0,0,1)),h*.45,h*.018,4)
def pine(x,y,h,seed):
    r=random.Random(seed); g=mat('pine',(.012,.03,.028),.9); sn=snowmat()
    for i in range(11):
        k=i/11; rr=h*.23*(1-k)+.05; z=h*(.10+.86*k); n=26; v=[(x,y,z+h*.14)]+[(x+math.cos(a)*rr*e,y+math.sin(a)*rr*e,z+r.uniform(-.03,.02)*h*(e>.8)) for j in range(n) for a,e in((2*math.pi*j/n,r.uniform(.82,1.1) if j%2 else .58),)]; mesh(v,[(0,1+j,1+(j+1)%n) for j in range(n)],g); v2=[(a,b,c+.012*h) for a,b,c in v]; mesh(v2,[(0,1+j,1+(j+1)%n) for j in range(n) if r.random()<.55],sn)
def street(day=False):
    if day: sky((.66,.72,.80),.95); light('AREA',(0,-6,14),900,(.9,.95,1),14,(0,4,0))
    else: sky((.009,.016,.036),1.); light('AREA',(-9,-9,12),900,(.36,.52,1),7,(1,3,0)); light('AREA',(12,16,12),700,(.35,.5,1),8,(2,5,0))
    ground(); house(2.2,7.2,day=day)
    if not day: house(16,15,8,porch=False,glow=.9); house(-13,13,8,porch=False,glow=.7)
    for x,y,h,s in((-4.4,8.5,6,1),(-6.5,11,7.5,2),(8.6,12,7,3),(12,20,8,4),(-9,7,5,6)): pine(x,y,h,s)
    for x,y,h,s in((-3.4,6.6,4.6,4),(7.9,8.8,5.2,9)): tree(x,y,h,s)
    if not day:
        sign(-.35,2.5); red=mat('hyd',(.45,.02,.02),.45); lathe((1.35,3.7,-.05),[(0,0,0),(.13,0,0),(.13,.05,0),(.095,.07,0),(.095,.42,0),(.12,.44,0),(.12,.48,0),(.09,.56,0),(.03,.60,0),(.03,.65,0),(0,.66,0)],[red],20); lathe((1.25,3.68,.33),[(0,0,0),(.05,0,0),(.05,.09,0),(0,.09,0)],[red],12,(0,-math.pi/2,0)); heap(1.25,1.45,3.6,3.8,.58,.06,1,8)
        ir=mat('iron',(.012,.012,.014),.5,.5); x,y=7.0,4.6; lathe((x,y,-.05),[(0,0,0),(.19,0,0),(.19,.12,0),(.13,.2,0),(.10,.75,0),(.065,.85,0),(.05,2.9,0),(.08,2.95,0),(.05,3.05,0),(0,3.05,0)],[ir],16); lathe((x,y,3.0),[(.07,0,0),(.14,.34,0)],[glass('lglass')],8); lathe((x,y,3.34),[(.17,0,0),(.12,.10,0),(.03,.2,0),(0,.3,0)],[ir],8); lathe((x,y,3.1),[(0,0,0),(.045,.03,0),(.05,.10,0),(0,.18,0)],[mat('lbulb',(1,.72,.38),emit=45)],12); light('POINT',(x,y,3.2),90,(1,.70,.38),.06)
        c=mat('carp',(.03,.035,.05),.35,.3); box((11.5,13,.55),(4.0,1.7,.6),c,.12); box((11.4,13,1.0),(2.1,1.5,.5),c,.18); heap(10.4,12.4,12.3,13.7,1.24,.14,2)
def chair(x,y,yaw,z=0):
    w=mat('chairw',(.60,.56,.50),.5,bump=.06,scale=20); e=obj(None); O=[box((0,0,.45),(.42,.42,.035),w,.01)]; O+=[box((a*.18,b*.18,.22),(.035,.035,.45),w,.004) for a in(-1,1) for b in(-1,1)]; O+=[box((a*.18,.19,.72),(.035,.03,.56),w,.004) for a in(-1,1)]+[box((0,.19,zz),(.36,.02,.07),w,.004) for zz in(.95,.80,.65)]+[box((0,b*.18,.2),(.36,.02,.025),w) for b in(-1,1)]
    for o in O: o.parent=e
    e.location=(x,y,z); e.rotation_euler=(0,0,math.radians(yaw)); return e
def room():
    """Window wall at y=2.2, floor z=0. Night snow outside."""
    sky((.02,.035,.075),.5); wl=mat('rwall',(.105,.11,.125),.85,bump=.15,scale=30); tr=mat('rtrim',(.66,.66,.66),.5); wd=mat('rfloor',(.085,.045,.027),.38,bump=.25,scale=14,stretch=(8,.6,1),var=.35)
    for i in range(30): box((-3+.2*i+.1,0,-.01),(.196,7,.02),wd)
    y=2.2; x0,x1,z0,z1=.05,1.65,.95,2.35; box(((x0-3.2)/2,y,1.5),(x0+3.2,.1,3.2),wl); box(((x1+3.2)/2,y,1.5),(3.2-x1,.1,3.2),wl); box(((x0+x1)/2,y,.45),(x1-x0,.1,1.0),wl); box(((x0+x1)/2,y,2.75),(x1-x0,.1,.8),wl); box((-3.1,0,1.5),(.1,7,3.2),wl); box((3.1,0,1.5),(.1,7,3.2),wl); box((0,0,3.02),(6.4,7,.05),mat('rceil',(.15,.15,.16),.9))
    for a,b,c,d in((x0,z0,x0,z1),(x1,z0,x1,z1),(x0,z0,x1,z0),(x0,z1,x1,z1),((x0+x1)/2,z0,(x0+x1)/2,z1),(x0,1.65,x1,1.65)): box(((a+c)/2,y-.04,(b+d)/2),(abs(c-a)+.07,.07,abs(d-b)+.07),tr,.004)
    box(((x0+x1)/2,y-.1,z0-.06),(x1-x0+.3,.2,.045),tr,.004); box((0,y-.07,.07),(6.3,.03,.14),tr)
    mesh([(-6,6,-2),(8,6,-2),(8,6,7),(-6,6,7)],[(0,1,2,3)],mat('nsky',(.016,.045,.12),.9,emit=.55)); cu=mat('rcurt',(.20,.035,.025),.9,bump=.3,scale=200)
    for a,b in((-.42,.10),): N=90; v=[]; [v.extend([(a+(b-a)*i/N,y-.13+.035*math.sin(i*.62)+.012*math.sin(i*.27),z) for z in(.55,2.62)]) for i in range(N+1)]; mesh(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],cu,True)
    wire([(-.6,y-.13,2.62),(2.1,y-.13,2.62)],.014,mat('brassk',(.6,.42,.15),.3,1)); light('AREA',(.85,1.95,1.7),30,(.45,.62,1),1.4,(.2,-1,.4)); light('AREA',(-2.4,-2.6,2.7),75,(1,.88,.74),1.2,(.1,.6,.8))
def lampdesk(x=1.15,y=1.55):
    w=mat('tablew',(.085,.04,.022),.45,bump=.1,scale=12); box((x,y,.72),(.95,.5,.04),w,.005); [box((x+a*.42,y+b*.2,.35),(.05,.05,.7),w) for a in(-1,1) for b in(-1,1)]; lathe((x,y,.74),[(0,0,0),(.07,0,0),(.06,.02,0),(.018,.06,0),(.03,.14,0),(.012,.24,0),(0,.24,0)],[mat('brassk',(.6,.42,.15),.3,1)]); lathe((x,y,.95),[(.13,0,0),(.085,.19,0)],[mat('lshade',(1,.78,.52),.8,emit=3.5)],28); light('POINT',(x,y-.02,1.05),24,(1,.68,.38),.08)
def frame(img):
    """Photo frame, origin at centre, faces -Y."""
    e=obj(None); w=mat('pframe',(.10,.045,.022),.4,bump=.08,scale=20); O=[box((0,0,0),(.27,.012,.34),w),box((0,-.0095,0),(.235,.004,.305),mat('photo',img=img,rough=.45))]+[box((s*.135,-.008,0),(.028,.032,.368),w,.004) for s in(-1,1)]+[box((0,-.008,s*.17),(.298,.032,.028),w,.004) for s in(-1,1)]
    for o in O: o.parent=e
    return e
def storefront(closed=False):
    sky((.008,.014,.032),1.); ground(-20,20,-12,14,.8); light('AREA',(-7,-10,11),900,(.38,.54,1),7,(0,2,0)); br=mat('sbrick',(.14,.13,.13),.85,bump=.6,scale=18,var=.2); g=mat('sfr',(.04,.04,.045),.4,.4); W_=15; y=6; cr=mat('sfas',(.30,.30,.32) if closed else (.16,.16,.18),.6)
    box((0,y+4,2.1),(W_,8,4.2),br) if closed else [box((s*(W_/2-.9),y,1.9),(1.8,.4,3.8),br) for s in(-1,1)]; box((0,y-.3,3.35),(W_,1.0,1.1),cr,.02); box((0,y-.35,2.78),(W_+.2,1.2,.10),mat('htrim',(.62,.60,.56),.55)); heap(-W_/2,W_/2,y-.85,y+.3,3.9,.20,4,90); heap(-W_/2,W_/2,y-.98,y-.78,2.83,.06,7,90)
    sg=mat('neon',(1,.05,.04),emit=.55 if closed else 9); text('SUPERMARKET',(0,y-.84,3.36),.72,sg,ex=.05)
    if closed:
        pw=mat('plank',(.20,.18,.165),.85,bump=.7,scale=10,stretch=(5,1,.5),var=.35); rnd=random.Random(2)
        for i in range(44): box((-5.8+.27*i,y-.45+rnd.uniform(0,.02),1.38),(.262,.03,2.72),pw,0,(0,rnd.uniform(-.008,.008),0))
        [box((-5.95+2.98*i,y-.48,1.38),(.10,.08,2.76),g) for i in range(5)]; text('CLOSED',(0,y-.56,1.5),.70,mat('cpaint',(.55,.03,.02),.7,emit=1.6),ex=.01); heap(-6,6,y-1.1,y-.45,-.05,.25,9,80); light('AREA',(0,1,5),60,(.5,.65,1),3,(0,y,1.5))
    else:
        box((0,y+5,.0),(W_,10,.04),mat('tile',(.74,.72,.67),.16)); box((0,y+8,1.9),(W_,.1,3.8),mat('wall',(.72,.69,.62),.8)); box((0,y+4,3.25),(W_,8,.05),mat('ceil',(.8,.8,.78),.9)); rnd=random.Random(3)
        for i in range(8): box((-5.9+1.69*i,y-.4,1.38),(.07,.08,2.8),g); i<7 and box((-5.05+1.69*i,y-.4,1.38),(1.6,.01,2.7),glass())
        box((0,y-.4,2.0),(11.9,.07,.06),g); box((0,y-.4,.12),(11.9,.09,.25),g)
        for sy in(1.6,4.2):
            for k in range(5):
                z=.25+.40*k; box((0,y+sy,z),(11,.45,.03),mat('shelfm',(.80,.79,.75),.38,.1)); x=-5.4
                while x<5.3: i=rnd.randrange(10); n=rnd.randint(3,7); [box((x+.2*q,y+sy-.14,z+.15),(.185,.07,.27),mat(f'bx{i}',img=T+f'box{i}.png',rough=.38)) for q in range(n)]; x+=.2*n+.03
        em=mat('panel',(1,.97,.92),emit=6); [box((-4.5+3*i,y+b,3.2),(1.6,.3,.03),em) for i in range(4) for b in(1,3.4)]; [light('AREA',(-4.5+3*i,y+1.2,3.1),90,(1,.96,.9),1.4,(-4.5+3*i,y+1.2,0)) for i in range(4)]; light('AREA',(0,y-1,1.6),120,(1,.90,.8),6,(0,-3,-.3)); light('AREA',(0,y-1.3,3.4),45,(1,.06,.05),5,(0,y-5,0),.6)
def backroom(clutter=True):
    """Front of the 12-foot cooler (face at y=0, x -11..4), deck on top, block wall behind."""
    sky((.02,.024,.03),.6); st=mat('bpanel',(.46,.475,.49),.36,.55,bump=.10,scale=5,var=.10); dk=mat('seam',(.03,.03,.033),.5); ch=mat('chrome',(.75,.75,.76),.2,1); cf=mat('bfloor',(.16,.165,.17),.32,bump=.08,scale=5,var=.25); bk=[mat('bw%d'%i,c,.95,bump=.8,scale=40,var=.2) for i,c in enumerate(((.17,.17,.17),(.20,.20,.20),(.145,.145,.15)))]; rnd=random.Random(4)
    box((-3.5,-3,-.02),(17,16,.04),cf); box((-3.5,2.1,H/2),(15,4.18,H-.01),st); box((-3.5,4.75,3.6),(17,.1,7.4),mat('bmo',(.09,.09,.09),.95))
    for i in range(16): x=-11+i; box((x,-.004,H/2),(.018,.012,H),dk); i%2 and box((x-.14,-.03,1.25),(.035,.05,.22),dk,.006); i%4==1 and box((x-.5,-.008,1.05),(.94,.01,2.08),st,.004)
    box((-3.5,0,H-.03),(15,.05,.07),mat('alu',(.72,.72,.70),.3,.8))
    for k in range(17):
        for i in range(-23,11): box((i*.5+(k%2)*.25,4.68,H+.12+.24*k),(.485,.04,.228),rnd.choice(bk),.004)
    for x,y in((-1.0,-2.3),(-5.2,-2.6),(-8.5,-2.4)): wire([(x,y,8),(x,y,5.6)],.01,dk); lathe((x,y,5.2),[(.24,0,0),(.20,.12,0),(.07,.3,0),(.05,.42,0),(0,.42,0)],[mat('lampsh',(.55,.55,.53),.35,.6)],24); lathe((x,y,5.19),[(0,0,0),(.19,0,0)],[mat('ldisc',(1,.95,.85),emit=12)],20); l=light('SPOT',(x,y,5.1),520,(1,.94,.84),.15,(x+.3,y+.9,0)); l.data.spot_size=2.0; l.data.spot_blend=.7
    light('AREA',(2.5,-4.5,5.5),150,(.8,.88,1),2,(-1,0,2.2)); light('AREA',(-1,.6,7.6),170,(.85,.92,1),2,(-1,3,H))
    if clutter:
        for x,y,n in((-4.6,.8,2),(-6.3,1.0,3),(-8.0,.7,1)): [crate((x,y,H+.01+.24*k),rnd.uniform(-.2,.2)) for k in range(n)]
        carton((-5.4,.6,H+.13),(.5,.4,.24),.2); carton((-6.9,.7,H+.13),(.5,.4,.24),-.2); z=0
        for k in range(3): carton((-4.9,-1.0,.16+.28*k),(.62,.45,.27),.1*k); carton((-1.55,-2.5,.13),(.62,.42,.24),.3)
def bracket(a,b,label,tx,size,rot=0,w=.035,m=None):
    m=m or mat('glowb',(1,.74,.25),emit=3.2); a,b=V(a),V(b); wire([a,b],w*.4,m); d=(b-a).normalized(); s=V((1,0,0)) if abs(d.z)>.5 else V((0,0,1)); [wire([p-s*w*4,p+s*w*4],w*.4,m) for p in(a,b)]; return text(label,tx,size,m,(math.pi/2,rot,0),.008)
def handtruck():
    r=mat('hnd',(.6,.02,.02),.4); e=obj(None); O=[wire([(s*.2,0,.15),(s*.2,0,1.15),(s*.14,.10,1.3)],.014,r,smooth=True) for s in(-1,1)]+[wire([(-.2,0,z),(.2,0,z)],.011,r) for z in(.3,.6,.9,1.12)]+[box((0,-.16,.13),(.44,.30,.014),mat('dkst',(.045,.05,.055),.4,.6))]+[lathe((s*.25,.05,.11),[(0,-.025,0),(.10,-.025,0),(.11,0,0),(.10,.025,0),(0,.025,0)],[mat('kick',(.05,.05,.055),.5)],20,(0,math.pi/2,0)) for s in(-1,1)]
    n=len(bpy.data.objects); k0=set(bpy.data.objects); [carton((.01*k,-.19,.14+.155+.315*k),(.50,.34,.30),.04*(k-1)) for k in range(3)]; O+=[o for o in bpy.data.objects if o not in k0]
    for o in O: o.parent=e
    return e
def helmet(P,c=(.85,.60,.02)):
    bpy.context.view_layer.update(); hb=P.arm.data.bones['head']; m=mat('helm',c,.3,coat=.4); h=P.arm.matrix_world@hb.head_local; top=max(v[2] for v in P.Y[P.W[:,P.bn.index('head')]>.5])-P.z0+P.root.location.z
    yc=P.Y[P.W[:,P.bn.index('head')]>.5][:,1].mean(); O=[lathe((0,yc,top-.075),[(.118,0,0),(.116,.03,0),(.100,.075,0),(.065,.108,0),(0,.122,0)],[m],32),lathe((0,yc-.012,top-.078),[(.100,0,0),(.142,-.004,0),(.144,.004,0),(.112,.010,0)],[m],32),box((0,yc,top+.045),(.03,.17,.016),m,.006)]
    for o in O: o.scale=(.90,1.07,1.0); o.location.z-=.018
    for o in O: bpy.context.view_layer.update(); mw=o.matrix_world.copy(); o.parent=P.arm; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=P.root.matrix_world@mw
def hall():
    sky((.01,.012,.016),.6); fl=mat('hfloor',(.10,.105,.11),.22,bump=.5,scale=4,var=.3); wl=mat('hwall',(.05,.052,.056),.9,bump=.5,scale=10); box((0,2,-.03),(16,22,.06),fl); y=9
    for a,b,c,d in((-8,-1.5,0,7),(1.5,8,0,7),(-1.5,1.5,3.2,7)): box(((a+b)/2,y,(c+d)/2),(b-a,.3,d-c),wl)
    [box((s*6,2,3.5),(.2,22,7),wl) for s in(-1,1)]; mesh([(-3,11,-.5),(3,11,-.5),(3,11,5),(-3,11,5)],[(0,1,2,3)],mat('white',(.95,.98,1),emit=7)); light('AREA',(0,9.6,1.7),900,(.92,.96,1),2.8,(0,0,.4)); st=mat('bpanel',(.46,.475,.49),.36,.55,bump=.10,scale=5,var=.10)
    box((2.35,2.6,1.8),(.10,2.4,3.7),st,.01,(0,-.13,.10)); box((2.75,1.4,1.7),(.10,2.2,3.5),st,.01,(0,-.17,-.06)); carton((-2.6,4.5,.13),(.5,.4,.25),.3); light('AREA',(-3,-3,5),35,(.6,.72,1),2,(0,2,1))
def pile(x,y,z=0):
    """Empty clothes crumpled on the floor."""
    def lump(c,s,m,sd):
        n,k=70,46; v=[]
        for j in range(k+1):
            for i in range(n): a=2*math.pi*i/n; e=math.pi/2*j/k; p=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); f=1+.34*noise.noise(p*1.6+V((sd,0,0)))+.22*abs(noise.noise(p*4.2+V((0,sd,0))))-.16*abs(noise.noise(p*8+V((0,0,sd)))); v.append((c[0]+p.x*s[0]*f,c[1]+p.y*s[1]*f,c[2]+max(0,p.z*s[2]*f)))
        mesh(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)],m,True)
    ja=mat('pj',(.55,.27,.035),.9,bump=.4,scale=260,var=.25); je=mat('pd',(.07,.10,.17),.9,bump=.4,scale=320,var=.25); lump((x,y,z),(.30,.16,.16),ja,1); lump((x-.26,y-.05,z),(.17,.08,.09),ja,4); lump((x+.34,y+.01,z),(.28,.14,.13),je,7); lump((x+.16,y-.09,z),(.15,.08,.11),ja,9)
def group(name,fn,at=(0,0,-60)):
    """Build fn() once into its own collection and return a function that places cheap copies."""
    k0=set(bpy.data.objects); fn(); c=bpy.data.collections.new(name)
    for o in [o for o in bpy.data.objects if o not in k0]:
        [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    def put(x,y,z=0,rz=0): e=obj(None); e.instance_type='COLLECTION'; e.instance_collection=c; e.location=(x,y,z); e.rotation_euler=(0,0,rz); return e
    return put
def cart():
    ch=mat('chrome',(.75,.75,.76),.2,1); rd=mat('hnd',(.6,.02,.02),.4); k=mat('kick',(.05,.05,.055),.5); a,b=.27,.45
    for z,w in((1.0,1.),(.8,.95),(.6,.9)): wire([(-a*w,b,z),(a*w,b,z),(a*w*.8,-b,z),(-a*w*.8,-b,z)],.008,ch,True)
    for i in range(9): t=i/8; y=b-2*b*t; w=a*(1-.2*t); wire([(-w,y,1),(-w*.9,y,.55),(w*.9,y,.55),(w,y,1)],.004,ch)
    wire([(-a,b+.07,1.03),(a,b+.07,1.03)],.016,rd)
    for s in(-1,1): wire([(s*a*.9,b,.55),(s*a*.9,b-.1,.14),(s*a*.7,-b,.14)],.011,ch); [lathe((s*a*.8,y,.06),[(0,-.015,0),(.06,-.015,0),(.06,.015,0),(0,.015,0)],[k],14,(0,math.pi/2,0)) for y in(b-.1,-b+.05)]
    for i in range(6): box((-.12+.24*(i%2),-.25+.25*(i//2),.70),(.20,.20,.28),mat(f'bx{i}',img=T+f'box{i}.png',rough=.38))
def gondola(seed,L=4.8,h=2.3):
    rnd=random.Random(seed); sh=mat('shelfm',(.80,.79,.75),.38,.1); tg=mat('ptag',(.95,.70,.05),.5); box((0,0,h/2),(.06,L,h),sh); box((0,0,.06),(1.0,L,.12),mat('kick',(.05,.05,.055),.5))
    for s in(-1,1):
        for k in range(5):
            z=.14+.44*k; box((s*.27,0,z),(.48,L,.03),sh); box((s*.515,0,z),(.012,L,.026),tg); y=-L/2+.05
            while y<L/2-.2:
                i=rnd.randrange(10); pc=rnd.randrange(8) if rnd.random()<.55 else None; M=mat(f'bx{i}',img=T+f'box{i}.png',rough=.38) if pc is None else mat(f'pc{pc}',((.02,.12,.42),(.03,.30,.12),(.70,.72,.72),(.45,.03,.05),(.05,.38,.50),(.30,.08,.35),(.75,.30,.05),(.10,.10,.13))[pc],.4); w=rnd.uniform(.16,.26); hh=rnd.uniform(.26,.36); n=rnd.randint(2,5)
                for q in range(n):
                    if y<L/2-.15: box((s*.33,y+w/2,z+.015+hh/2),(.30,w*.94,hh),M); y+=w
                y+=.02
def endcap(seed):
    rnd=random.Random(seed); i=rnd.randrange(10); box((0,.2,.9),(1.0,.05,1.8),mat('shelfm',(.80,.79,.75),.38,.1)); box((0,-.02,2.02),(1.0,.05,.42),mat('esign',((.75,.03,.03),(.95,.62,.03),(.02,.16,.55))[seed%3],.5,emit=.35))
    for k in range(4): z=.1+.44*k; box((0,0,z),(1.0,.42,.03),mat('shelfm',(.80,.79,.75),.38,.1)); [box((-.4+.2*q,-.05,z+.19),(.185,.28,.33),mat(f'bx{i}',img=T+f'box{i}.png',rough=.38)) for q in range(5)]
def megastore():
    """Big-box store around the cooler cutaway: x -24..24, y -14..62, ceiling 9.6 m."""
    Z=9.6; box((0,24,-.10),(50,78,.1),mat('tile2',(.70,.69,.66),.13,bump=.02,scale=3)); wl=mat('mwall',(.60,.60,.57),.8); box((0,62,Z/2),(50,.2,Z),wl); [box((s*24.5,24,Z/2),(.2,78,Z),wl) for s in(-1,1)]; box((0,24,Z+.05),(50,78,.1),mat('mceil',(.55,.56,.58),.85,bump=.4,scale=1,stretch=(20,1,1)))
    bl=mat('mblue',(.02,.13,.50),.45,emit=.25); wt=mat('swhite',(.85,.86,.85),.5,emit=.5); box((0,61.8,8.0),(50,.1,3.0),bl); text('SUPERMARKET',(-1.2,61.7,8.0),2.9,mat('neon',(1,.05,.04),emit=5),ex=.05)
    st=mat('truss',(.62,.63,.65),.45,.4)
    for i in range(11):
        y=-10+7*i; [box((0,y,z),(49,.10,.10),st) for z in(Z-.15,Z-1.0)]
        for j in range(32): x=-24+1.5*j; wire([(x,y,Z-1.0),(x+.75,y,Z-.15),(x+1.5,y,Z-1.0)],.025,st)
    em=mat('strip',(.94,.97,1),emit=7)
    for i in range(11): box((-20+4*i,25,Z-1.15),(.22,70,.07),em)
    for y in(2,17,32,47): light('AREA',(-11,y,Z-1.3),900,(.95,.97,1),13,(-11,y,0)); light('AREA',(11,y,Z-1.3),900,(.95,.97,1),13,(11,y,0))
    G_=[group('gon%d'%s,lambda s=s:gondola(s)) for s in range(3)]; E_=[group('end%d'%s,lambda s=s:endcap(s)) for s in range(3)]; rnd=random.Random(7)
    for i in range(-6,7):
        x=-1.5+3.5*i; y0=7. if -4<x<2 else 1.5
        for r in range(5):
            a=y0+(0 if r==0 else r*11.2-(y0-1.5)); E_[(i+r)%3](x,a-.25)
            for k in range(2): (r==0 and y0>2 and k==1) or G_[rnd.randrange(3)](x,a+2.4+4.8*k)
    for x,y,a in((-5.9,8.5,'DAIRY'),(3.6,8.5,'GROCERY'),(-9.6,20,'BAKERY'),(-9.6,34,'FROZEN'),(7.2,20,'HOME'),(-6,34,'TOYS'),(5,34,'PHARMACY')):
        box((x,y,5.9),(3.1,.10,1.0),bl,.03); text(a,(x,y-.07,5.9),.58,wt,ex=.01); [wire([(x+s*1.3,y,6.4),(x+s*1.3,y,Z-1)],.012,st) for s in(-1,1)]
