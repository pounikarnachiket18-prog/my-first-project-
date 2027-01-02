"""Backroom of the reference video: walk-in cooler (x -3.1..0, y 0..4.2), 18-inch gap (x 0..G), block wall. Floor z=0."""
from sets import *
H=3.66
def crate(c,rz=0,s=1):
    k=('crate',s)
    if k not in MESH:
        m=mat('crate',(.55,.23,.02),.45,bump=.05); w,d,h=.5*s,.36*s,.24*s; O=[]
        bm=bmesh.new()
        def b(c,z): 
            v=bmesh.ops.create_cube(bm,size=1)['verts']; bmesh.ops.scale(bm,vec=z,verts=v); bmesh.ops.translate(bm,vec=c,verts=v)
        b((0,0,.01),(w,d,.02))
        for z in(.03,.09,.15,.22): 
            for q in(-1,1): b((0,q*d/2,z*s),(w,.014,.028)); b((q*w/2,0,z*s),(.014,d,.028))
        for i in range(8):
            for q in(-1,1): b((-w/2+w*i/7,q*d/2,h/2),(.014,.014,h))
        for i in range(6):
            for q in(-1,1): b((q*w/2,-d/2+d*i/5,h/2),(.014,.014,h))
        me=bpy.data.meshes.new('crate'); bm.to_mesh(me); bm.free(); me.materials.append(m); MESH[k]=me
    o=obj(MESH[k]); o.location=c; o.rotation_euler=(0,0,rz); return o
def carton(c,s,rz=0):
    m=mat('card',(.50,.33,.18),.8,bump=.15,scale=30,var=.15); t=mat('tape',(.62,.50,.33),.3); box(c,s,m,.006,(0,0,rz)); box((c[0],c[1],c[2]),(.05,s[1]+.003,s[2]+.003),t,0,(0,0,rz))
def cooler_outside(bay=True):
    steel=mat('steelp',(.30,.32,.34),.42,.55,bump=.12,scale=6,var=.18); al=mat('alu',(.72,.72,.70),.3,.8); dk=mat('dkst',(.045,.05,.055),.4,.6,bump=.1,scale=10); cu=mat('copper',(.72,.30,.13),.28,1,bump=.06,scale=30); wood=mat('ply',(.42,.28,.16),.55)
    box((-1.55,2.1,H-.03),(3.1,4.2,.06),steel); box((-.03,2.1,H+.003),(.075,4.2,.02),al,.003)
    [box((-.03,.3+.9*i,H+.014),(.012,.012,.006),mat('chrome',(.75,.75,.76),.2,1)) for i in range(5)]
    # side facing the gap: panels, condenser bay with grille, coil pipes
    for i in range(4): i!=0 and box((-.02,.55+1.05*i,H/2),(.04,1.04,H),dk,.004)
    if not bay: box((-.02,.55,H/2),(.04,1.04,H),dk,.004); return
    box((-.02,.55,2.75),(.04,1.04,1.8),dk,.004); box((-.30,.55,.95),(.02,1.0,1.8),wood); box((-.15,1.04,.95),(.3,.03,1.8),wood); box((-.02,.06,.95),(.05,.05,1.9),al,.004); box((-.02,1.05,.95),(.05,.05,1.9),al,.004)
    gm=mat('grl',(.5,.5,.5),.3,.9)
    for i in range(12): wire([(-.012,.62+.035*i,.95),(-.012,.62+.035*i,1.8)],.003,gm)
    for i in range(18): wire([(-.010,.62,.95+.05*i),(-.010,1.0,.95+.05*i)],.003,gm)
    lathe((-.16,.42,.03),[(0,0,0),(.10,0,0),(.12,.05,0),(.12,.22,0),(.09,.30,0),(0,.32,0)],[mat('comp',(.02,.02,.022),.3)],28)
    wire([(-.16,.42,.34),(-.1,.40,.55),(.02,.36,.62),(.025,.36,1.0),(-.02,.5,1.12),(-.1,.55,1.12)],.016,cu,smooth=True); wire([(-.1,.30,.3),(.0,.28,.5),(.02,.27,1.3),(.02,.27,2.3),(.02,.9,2.5),(.02,4.1,2.5)],.014,cu,smooth=True); wire([(.015,.22,0),(.015,.22,3.5)],.010,cu); wire([(-.08,.2,.5),(.03,.12,.35),(.05,.14,.1),(.03,.3,.02)],.007,mat('cable',(.02,.02,.02),.5),smooth=True)
def wall(y0=-.25,y1=4.4):
    rnd=random.Random(2); w=mat('conc2',(.33,.315,.29),.92,bump=.8,scale=26,var=.22); mo=mat('mort2',(.20,.19,.18),.95); box((G+.20,(y0+y1)/2,2.9),(.36,y1-y0,5.8),mo)
    for k in range(29):
        for i in range(-1,int((y1-y0)/.4)+2):
            a=y0+i*.4+(k%2)*.2; b=min(a+.394,y1); a=max(a,y0)
            if b-a>.03: box((G+.012,(a+b)/2,.1+.2*k),(.03,round(b-a,3),.194),w,.003)
def floor():
    rnd=random.Random(9); gr=mat('grnd',(.16,.145,.125),.95,bump=1,scale=35,var=.35); box((G/2,1.9,-.03),(G,5,.06),gr); box((-1.5,1,-.06),(5,8,.06),mat('blackf',(.02,.02,.022),.7)); st=[mat('st%d'%i,c,.9,bump=.5,scale=60) for i,c in enumerate(((.30,.27,.23),(.20,.18,.16),(.38,.36,.33)))]
    for i in range(420):
        a=rnd.uniform(.003,.012); o=lathe((rnd.uniform(.01,G-.01),rnd.triangular(-.45,3,.1),a*.5),[(0,-1,0),(.8,-.5,0),(1,.1,0),(.6,.8,0),(0,1,0)],[st[i%3]],6,(rnd.uniform(0,3),rnd.uniform(0,3),0),'peb%d'%(i%3)); o.scale=(a,a*.8,a*.7)
    c=can((.335,.10,.04),8%8,0); c.scale=(1.15,)*3; c.rotation_euler=(math.radians(96),0,math.radians(32)); box((.235,.02,.004),(.055,.035,.002),mat('paper',(.72,.68,.58),.8),0,(.05,0,.5))
def top_clutter():
    rnd=random.Random(5)
    for x,y,n in((-.45,1.35,1),(-.50,2.05,3),(-.55,2.75,4),(-1.1,3.5,3)):
        z=H+.01
        for k in range(n): s=(rnd.uniform(.36,.44),rnd.uniform(.30,.36),rnd.uniform(.17,.22)); carton((x+rnd.uniform(-.03,.03),y+rnd.uniform(-.03,.03),z+s[2]/2),s,rnd.uniform(-.25,.25)); z+=s[2]
    for x,y,n in((-1.15,1.5,2),(-1.2,2.3,3),(-1.05,.75,1)): [crate((x,y,H+.01+.25*k),rnd.uniform(-.2,.2)) for k in range(n)]
    carton((-.95,1.0,H+.13),(.50,.36,.24),.35); bk=mat('bkw',(.13,.125,.12),.95,bump=.6,scale=20); box((-1.5,4.6,4.3),(6,.1,3),bk)
def cooler_inside():
    wh=mat('ciw',(.72,.77,.82),.3,.15,bump=.03,scale=4); tr=mat('trimb',(.40,.29,.19),.5); ch=mat('chrome',(.75,.75,.76),.2,1); D=4.2; z0=.02
    box((-1.55,D,H/2),(3.1,.05,H),wh); box((-3.07,D/2,H/2),(.05,D,H),wh); box((-.055,D/2,H/2),(.03,D,H),wh); box((-1.55,D/2,.03),(3.1,D,.05),mat('cifl',(.45,.49,.53),.25,.3)); box((-1.55,D/2,H-.085),(3.1,D,.04),wh)
    for x in(-3.08,-.03): box((x,-.01,H/2),(.09,.05,H),tr,.004)
    for z in(.0,H-.03): box((-1.55,-.01,z),(3.14,.05,.10),tr,.004)
    em=mat('tube',(.92,.97,1),emit=14); box((-1.55,1.0,H-.14),(1.5,.14,.05),em); light('AREA',(-1.55,1.0,H-.2),120,(.88,.95,1),1.5,(-1.55,1.0,0),.3); light('AREA',(-1.55,3.0,H-.2),80,(.88,.95,1),1.2,(-1.55,3,0))
    u=mat('evap',(.78,.80,.82),.35); dk=mat('fan',(.05,.055,.06),.4); box((-1.55,1.9,2.95),(1.25,.45,.48),u,.02)
    for s in(-1,1):
        cx=-1.55+s*.30; lathe((cx,1.66,2.95),[(0,0,0),(.19,0,0),(.205,.012,0),(.215,0,0)],[dk],32,(math.pi/2,0,0),'fanr')
        for i in range(7): a=i*math.tau/7; box((cx+.095*math.cos(a),1.645,2.95+.095*math.sin(a)),(.16,.006,.05),u,0,(.3,-a,0))
        for r in(.07,.13,.19): wire([(cx+r*math.cos(a*math.tau/28),1.625,2.95+r*math.sin(a*math.tau/28)) for a in range(28)],.0025,ch,True)
    rnd=random.Random(6); pk=mat('pinkb',(.80,.16,.36),.4); wl=mat('whl',(.9,.9,.88),.4)
    for x,side in((-2.68,0),(-.43,1)):
        for y in(.25,1.45,2.7): [wire([(x+s*.31,y,.05),(x+s*.31,y,2.55)],.014,ch) for s in(-1,1)]
        for k,z in enumerate((.25,.85,1.45,2.05)):
            box((x,1.5,z),(.62,2.5,.02),ch); kind=(('m','c','p','m'),('m','p','c','m'))[side][k] if side else ('c','m','p','c')[k]
            for j in range(7 if kind!='m' else 14):
                if kind=='c': crate((x,.45+.36*j,z+.012),0,.95)
                elif kind=='p': [box((x-.21+.21*i,.40+.34*j,z+.135),(.19,.10,.25),mat(f'pk{i}',img=T+f'box9.png',rough=.4)) for i in range(3)]
                else: [gallon((x-.23+.155*i,.34+.17*j,z+.012),1 if side else 0,rnd.uniform(-.3,.3)) for i in range(4)]
    for s in(-1,1): box((-1.55+s*.85,1.2,H-.16),(.5,.3,.05),mat('card',(.50,.33,.18),.8))
def racks():
    m=mat('rk',(.05,.035,.03),.6); cu=mat('copper',(.72,.30,.13),.28,1)
    for x in(-2.0,-1.05):
        for s in(-1,1): box((x+s*.42,1.9,H+.55),(.05,.05,1.1),m)
        for k in range(4): box((x,1.9,H+.2+.26*k),(.84,.3,.03),m)
    carton((-.55,.75,H+.12),(.45,.35,.22),.1); carton((-.55,1.1,H+.34),(.4,.3,.2),-.1)
SIT=dict(hips=(0,0,-.50),legL=((.10,-1,-.06),(.02,-.12,-1),(.1,-1,-.25)),legR=((-.10,-1,-.06),(-.02,-.05,-1),(-.1,-1,-.25)))
