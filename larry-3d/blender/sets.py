"""Realistic sets: supermarket with the cooler wall and the 18-inch gap behind it; the mother's window in the snow."""
from people import *
T=R+'/../tex/'; G=.457; CY=14.0; CD=.95; W=12.0; HC=3.5     # gap, cooler front y, cooler depth, room width, ceiling
def gallon(c,i,rz=0):
    wh=mat('hdpe%d'%(i==3),(.86,.88,.86) if i!=3 else (.95,.42,.03),.35,spec=.4); cap=mat('cap%d'%i,((.03,.12,.5),(.55,.02,.03),(.05,.3,.08),(.9,.25,.0))[i],.35); lb=mat('mlab%d'%i,img=T+f'milk{i}.png',rough=.4)
    return lathe(c,[(0,0,0),(.066,0,0),(.074,.008,0),(.075,.05,0),(.0755,.05,1),(.0755,.135,1),(.075,.135,0),(.073,.17,0),(.055,.205,0),(.028,.235,0),(.021,.24,0),(.021,.25,0),(.024,.25,2),(.024,.27,2),(0,.271,2)],[wh,lb,cap],20,(0,0,rz),'gal%d'%i)
def can(c,i,rz=0):
    t=mat('tin',(.7,.7,.72),.28,1); l=mat('clab%d'%i,img=T+f'can{i}.png',rough=.32); return lathe(c,[(0,0,0),(.036,0,0),(.038,.004,0),(.0365,.006,0),(.0365,.006,1),(.0365,.104,1),(.0365,.104,0),(.038,.106,0),(.036,.110,0),(.034,.106,0),(0,.106,0)],[t,l],20,(0,0,rz),'can%d'%i)
def gondola(x,y0,y1,rnd,side=1):
    """Double-sided shelf run along y; side faces."""
    me=mat('shelfm',(.80,.79,.75),.38,.1); tg=mat('tags',img=T+'tags.png',rough=.5); dk=mat('kick',(.05,.05,.055),.5); L=y1-y0; yc=(y0+y1)/2; box((x,yc,.07),(.92,L,.14),dk); box((x,yc,.95),(.03,L,1.75),me); 
    for e in(y0,y1): box((x,e,.93),(.94,.03,1.86),me,.004)
    for s in(-1,1):
        for k,z in enumerate((.14,.50,.84,1.18,1.52)):
            d=.46-.035*k; cx=x+s*(.015+d/2); box((cx,yc,z),(d,L,.022),me); t=int(L/1.6); [box((x+s*(.017+d),y0+1.6*(i+.5),z-.012),(1.6,.008,.045),tg,0,(0,0,s*math.pi/2)) for i in range(t)]
            if s!=side and side: continue
            y=y0+.05; 
            while y<y1-.25:
                kind=rnd.choice('bbbcc') if k<4 else rnd.choice('bbc'); i=rnd.randrange(10); reps=rnd.randint(3,6)
                for _ in range(reps):
                    if kind=='b':
                        w,h,dp=.19,.27,.065
                        if y+w>y1-.05: break
                        if rnd.random()>.05:
                            for q in(0,1): box((x+s*(.015+d-.045-.075*q-rnd.uniform(0,.008)),y+w/2,z+.011+h/2),(w-.004,dp,h),mat(f'bx{i}',img=T+f'box{i}.png',rough=.38),0,(0,0,s*math.pi/2+rnd.uniform(-.03,.03)))
                        y+=w
                    else:
                        if y+.08>y1-.05: break
                        for q in(0,1):
                            for u in(0,1): can((x+s*(.015+d-.045-.08*q),y+.04,z+.012+.111*u),i%8,s*math.pi/2+rnd.uniform(-.25,.25))
                        y+=.08
                y+=.012
def cooler(rnd,full=True):
    fr=mat('cframe',(.03,.03,.033),.3,.5); wh=mat('cin',(.85,.87,.88),.35); sh=mat('wireg',(.75,.76,.78),.3,.6); nd=14; w=W/nd; gl=glass(); hd=mat('chrome',(.75,.75,.76),.2,1); tg=mat('tags')
    box((0,CY+CD-.02,1.25),(W,.04,2.5),wh); box((0,CY+CD/2,2.24),(W,CD,.05),wh); box((0,CY+CD/2,.12),(W,CD,.24),wh); box((0,CY-.01,.11),(W,.05,.22),fr); box((0,CY-.01,2.24),(W,.06,.14),fr,.006)
    em=mat('led',(.9,.96,1),emit=9)
    for i in range(nd+1): x=-W/2+i*w; box((x,CY,1.2),(.055,.05,2.0),fr,.005); i<nd+1 and box((x+(.04 if i<nd else -.04),CY+.05,1.2),(.012,.02,1.9),em)
    for i in range(nd):
        x=-W/2+(i+.5)*w; full and box((x,CY-.005,1.2),(w-.06,.006,1.94),gl); wire([(x+w*.36,CY-.02,.95),(x+w*.36,CY-.06,.97),(x+w*.36,CY-.06,1.43),(x+w*.36,CY-.02,1.45)],.009,hd); c=(0,0,1,1,2,2,3,3,0,1,1,2,3,0)[i]
        for k in range(5):
            z=.25+.375*k; box((x,CY+.42,z),(w-.02,.7,.014),sh); box((x,CY+.068,z-.004),(w-.06,.006,.042),tg)
            for q in range(5):
                for r in range(3 if k<4 else 2):
                    if r==0 and rnd.random()<.10: continue
                    gallon((x-w/2+.10+q*.163,CY+.155+.17*r,z+.008),c,rnd.uniform(-.35,.35))
    light('AREA',(0,CY+.10,2.18),42,(.88,.95,1),W*.96,(0,CY+.5,0),.08)
def cart(x,y,yaw):
    m=mat('chrome',(.75,.75,.76),.2,1); red=mat('hnd',(.6,.02,.02),.4); O=[]; w0,w1,l,z0,z1=.22,.28,.85,.45,1.0
    P=lambda u,v,t:(( (w0+(w1-w0)*t)*(2*u-1)), -l/2+l*v*(1-.1*(1-t)), z0+(z1-z0)*t)
    for i in range(13): v=i/12; O.append(wire([P(0,v,1),P(0,v,0),P(1,v,0),P(1,v,1)],.0022,m,res=1))
    for i in range(9): u=i/8; O.append(wire([P(u,0,.9),P(u,0,0),P(u,1,0),P(u,1,1)],.0022,m,res=1))
    for t in(.25,.5,.75,1): O.append(wire([P(0,0,t),P(1,0,t),P(1,1,t),P(0,1,t)],.0024 if t<1 else .006,m,True,2))
    for s in(-1,1): O.append(wire([(s*.25,l/2+.10,1.04),(s*.25,l/2,.85),(s*.24,l/2-.05,.2),(s*.24,-l/2+.05,.16),(s*.2,-l/2+.1,.45)],.011,m)); O+= [lathe((s*.24,q,.065),[(0,-.012,0),(.05,-.012,0),(.055,0,0),(.05,.012,0),(0,.012,0)],[mat('kick',(.05,.05,.055),.5)],16,(0,math.pi/2,0),'whl') for q in(-l/2+.07,l/2-.07)]
    O.append(wire([(-.26,l/2+.10,1.04),(.26,l/2+.10,1.04)],.016,red)); e=obj(None); [setattr(o,'parent',e) for o in O]; e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(yaw)); return e
def store(rnd=random.Random(4),near=-1.5):
    sky((.8,.85,.9),.10); fl=mat('tile',(.74,.72,.67),.16,bump=.02,scale=3,coat=.3); gr=mat('grout',(.42,.41,.38),.7); ta=mat('tile2',(.42,.47,.50),.18,coat=.3); t2=mat('tile3',(.70,.68,.63),.2,coat=.3)
    box((0,CY/2-3,-.02),(W,CY+8,.03),gr)
    for i in range(20):
        for j in range(int((CY-near)/.6)): 
            x=-W/2+.3+.6*i; y=CY-.3-.6*j; box((x,y,0),(.597,.597,.006),ta if (i%5==2 and j%5==2) else rnd.choice((fl,fl,t2)),.0)
    wl=mat('wall',(.72,.69,.62),.8); band=mat('band',(.50,.02,.025),.5); cl=mat('ceil',(.80,.80,.78),.9,bump=.4,scale=90); gd=mat('grid',(.85,.85,.85),.5)
    for s in(-1,1): box((s*W/2,CY/2-3,HC/2),(.1,CY+8,HC),wl)
    box((0,CY/2-3,HC+.02),(W,CY+8,.03),cl)
    for i in range(11): box((-W/2+1.2*i,CY/2-3,HC),(.025,CY+8,.012),gd)
    for j in range(18): box((0,CY-1.2*j,HC-.001),(W,.025,.012),gd)
    em=mat('panel',(1,.97,.92),emit=5.5)
    for i in(-1,0,1):
        for j in range(6): y=CY-1.8-2.4*j; box((i*3.6,y,HC-.006),(1.15,1.15,.006),em); light('AREA',(i*3.6,y,HC-.03),42,(1,.97,.91),1.1,(i*3.6,y,0))
    # wall above coolers
    box((0,CY+.05,2.95),(W,.08,1.3),mat('dwall',(.84,.82,.76),.7)); box((0,CY-.0,2.42),(W,.05,.20),band); text('DAIRY',(0,CY-.03,3.0),.56,mat('let',(.50,.02,.025),.35),ex=.03); text('MILK',(-3.9,CY-.03,2.98),.30,mat('let2',(.08,.16,.32),.35),ex=.02); text('JUICE',(3.9,CY-.03,2.98),.30,mat('let2'),ex=.02)
    cooler(rnd)
    for x in(-4.35,-1.45,1.45,4.35): gondola(x,near+2.4,CY-3.0,rnd,(1 if x<0 else -1) if abs(x)<2 else 0 if abs(x)<9 and False else (1 if x<0 else -1))
    for n,x,a in((3,-2.9,'PASTA\nSAUCES'),(4,0,'CEREAL\nCOFFEE'),(5,2.9,'SOUP\nSNACKS')):
        y=6.2; box((x,y,2.85),(1.15,.03,.50),band,.004); box((x,y-.018,2.85),(1.11,.004,.46),mat('sgn',(.93,.92,.88),.5)); text(str(n),(x-.36,y-.024,2.85),.36,mat('let'),ex=.002); text(a,(x+.17,y-.024,2.85),.125,mat('let2'),ex=.002); [wire([(x+s*.5,y,3.1),(x+s*.5,y,HC)],.003,mat('chrome')) for s in(-1,1)]
def backgap(larry=True,rnd=random.Random(8)):
    """Space behind the coolers: metal cooler backs, block wall, dust, pipes, and the mustard jacket."""
    y0=CY+CD; y1=y0+G; gal=mat('galv',(.33,.35,.37),.42,.75,bump=.15,scale=12,var=.25); H=3.66
    for i in range(10): box((-W/2+.6+1.2*i,y0-.01,H/2),(1.19,.02,H),gal,.003); [lathe((-W/2+.04+1.2*i+1.12*s,y0+.002,.2+.45*k),[(0,.004,0),(.006,.003,0),(.009,0,0)],[mat('chrome',(.75,.75,.76),.2,1)],8,(-math.pi/2,0,0),'rivet') for k in range(8) for s in(0,1)]
    bl=[mat('blk%d'%i,c,.95,bump=.9,scale=55,var=.25) for i,c in enumerate(((.25,.24,.23),(.29,.28,.26),(.21,.205,.20)))]; box((0,y1+.12,H/2),(W,.2,H+1),mat('mort',(.16,.155,.15),.95))
    for k in range(19):
        for i in range(-15,16): box((i*.4+(k%2)*.2,y1+.02,.1+.2*k),(.39,.04,.19),rnd.choice(bl),.004)
    fl=mat('conc',(.17,.16,.15),.95,bump=.9,scale=30,var=.35); box((0,(y0+y1)/2,-.02),(W,G,.04),fl)
    for i in range(140): a=rnd.uniform(.004,.013); box((rnd.uniform(-3.4,3.4),rnd.uniform(y0+.02,y1-.02),a/2),(a,a*.8,a),bl[i%3],0,(0,0,rnd.uniform(0,3)))
    for z,r_ in((.95,.014),(1.05,.010),(2.1,.018)): wire([(-6,y0+.045,z),(-1.6,y0+.045,z+.01),(1.2,y0+.05,z-.015),(6,y0+.045,z)],r_,mat('copper',(.62,.26,.12),.35,1,bump=.1,scale=30),smooth=True)
    wire([(-4,y1-.03,2.6),(-1.2,y1-.03,1.8),(.6,y1-.03,2.2),(4,y1-.03,2.5)],.008,mat('cable',(.015,.015,.015),.5),smooth=True)
