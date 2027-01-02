"""The whole film. film.py ID OUT [--still t..] [--fps 12] [--pct 60] [--samples 12]; `film.py list` prints the edit."""
import sys,argparse; from world import *; import ref_shots as RS
S={}; ORDER=[]; LZ=[None]; TEX=R+'/../tex/'
def shot(i,d):
    def f(g): S[i]=(d,g); ORDER.append(i); return g
    return f
def wrap(i,d,src):
    def g():
        fr=RS.S[src][1](); n=RS.S[src][0]; return lambda t:fr(min(t*24,n-1 if src!='Z1' else 71))
    S[i]=(d,g); ORDER.append(i)
def path(K,t):
    """Camera keys [(t,pos,target,lens)] with smooth interpolation."""
    if t<=K[0][0]: return [V(K[0][1]),V(K[0][2]),K[0][3]]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: u=ss(a[0],b[0],t); return [V(a[1]).lerp(V(b[1]),u),V(a[2]).lerp(V(b[2]),u),a[3]+(b[3]-a[3])*u]
    return [V(K[-1][1]),V(K[-1][2]),K[-1][3]]
def cam(c,K,t,focus=None,f=2.8,shk=0,roll=0):
    p,q,l=path(K,t); s=V((math.sin(t*7.1)+.5*math.sin(t*17),0,math.sin(t*9.3)+.5*math.sin(t*21)))*shk; aim(c,p+s,q+s*.6,l,focus,f,roll); return p,(q-p)
wrap('A1',1.375,'A1'); wrap('A2',3.585,'A2'); wrap('A3',1.62,'A3')
@shot('B1',8.0)
def _():
    street(); sn=Snow(520,(8,9,6)); c=camera(); K=[(0,(.0,-4.6,1.35),(-.15,2.5,2.05),30),(3.1,(-.3,-1.9,1.55),(-.25,2.5,1.95),30),(5.4,(2.2,-1.2,1.5),(2.2,7,1.95),30),(8.0,(4.6,-1.5,1.5),(6.2,7,2.3),30)]
    return lambda t:sn.at(t,*cam(c,K,t))
def sad(L,t): L.pose(armL=((.50,-.80,.10),(-.50,.35,.62),(-.8,.5,.0)),armR=((-.50,-.80,.10),(.50,.35,.62),(.8,.5,.0)),spine=30+2*math.sin(t*2.2),neck=(24+3*math.sin(t*3.1),4*math.sin(t*1.7),0),curl=.6,jaw=4,hips=(0,0,-.40),legL=((.10,-1,-.06),(.02,.08,-1)),legR=((-.10,-1,-.06),(-.02,.02,-1)))
@shot('C1',2.62)
def _():
    room(); lampdesk(1.55,1.6); chair(.2,.75,-12); L=cast('larry').place((.2,.80,0),-12); sn=Snow(160,(5,2.5,4),(2,0,-1.6),.02,.008,1.); c=camera()
    def fr(t): sad(L,t); L.root.location.z=0; L.plant(.0); sn.at(t,(1,2.0,1.5),(0,1,0)); cam(c,[(0,(-.9,-3.6,1.35),(.25,.9,1.25),30),(2.7,(-.55,-2.35,1.2),(.25,.9,1.10),30)],t)
    return fr
@shot('C2',3.0)
def _():
    room(); chair(.2,.2,-30); L=cast('larry').place((.2,.25,0),-30); M=cast('mother').place((-1.15,1.35,0),30); sn=Snow(160,(5,2.5,4),(2,0,-1.6),.02,.008,1.); c=camera(); light('AREA',(-2.2,-.4,2.4),16,(1,.8,.6),.6,(-1.1,1.3,1.3))
    def fr(t): sad(L,t+2); L.root.location.z=0; L.plant(0); M.pose(armR=((-.30,-.35,-.8),(.38,-.45,.85),(.3,.2,1)),armL=((.14,-.05,-1),(-.45,-.6,.15)),neck=(6,2,-14+4*math.sin(t*1.6)),jaw=3+3*abs(math.sin(t*6)),spine=4); sn.at(t,(1,2.0,1.5),(0,1,0)); cam(c,[(0,(.75,-1.95,1.25),(-.10,.5,1.12),30),(3,(.62,-1.62,1.2),(-.10,.5,1.08),30)],t,(.2,.0,1.05),4)
    return fr
@shot('D1',2.62)
def _():
    street(); L=cast('larry'); sn=Snow(460,(7,7,5)); c=camera(); light('AREA',(.2,-3,3.2),60,(.55,.68,1),1.5,(1.8,3,1))
    def fr(t): y=5.9-2.75*t; x=2.2-.28*t; L.root.location=(x,y,0); L.root.rotation_euler=(0,0,math.radians(-6)); run(L,t*10.5,jaw=8); L.plant(.18 if y>5.5 else -.03+.21*ss(5.0,5.5,y)); cy=min(y-3.1+.35*t,3.0); sn.at(t,*cam(c,[(0,(x-.05,cy,1.25),(x+.05,y+.4,1.28),27),(9,(x-.05,cy,1.25),(x+.05,y+.4,1.28),27)],0,shk=.008))
    return fr
@shot('D2',2.85)
def _():
    street(); L=cast('larry'); sn=Snow(200,(4,4,3),streak=.03,r=.0035); c=camera(); light('AREA',(1.5,-1.5,1.8),30,(.6,.72,1),1,(1.5,1.6,.2))
    def fr(t): x=-.9+2.5*t; L.root.location=(x,2.95,0); L.root.rotation_euler=(0,0,math.pi/2); run(L,t*10.5); L.plant(-.045); sn.at(t,*cam(c,[(0,(x+.16,.95,.30),(x+.14,2.95,.20),54)],0,(x,2.9,.2),2.2,.006))
    return fr
@shot('E1',3.95)
def _():
    storefront(); L=cast('larry'); sn=Snow(480,(8,9,6)); c=camera()
    def fr(t): y=-4.2+1.75*t; L.root.location=(-.25+.05*t,y,0); L.root.rotation_euler=(0,0,math.pi); run(L,t*9.5,lean=9,amp=.85); L.plant(-.03); cy=-7.6+.95*t; sn.at(t,*cam(c,[(0,(.45,cy,1.45),(.1,y+5,1.85),30)],0,shk=.006))
    return fr
@shot('E2',2.5)
def _():
    sky((.03,.045,.08),1.); ground(-16,16,-8,26,1); light('AREA',(2.5,-3,2.6),60,(1,.22,.17),1.2,(0,0,1.2)); light('AREA',(-3,-3,4),120,(.5,.64,1),2,(0,0,1.2)); light('AREA',(0,8,7),700,(.35,.48,.9),6,(0,12,0)); L=cast('larry').place((0,0,-.04),12); sn=Snow(460,(6,6,4.5)); c=camera()
    def fr(t): L.pose(armL=((.16,-.22,-1),(-.85,-.42,.12),(-1,-.1,.1)),armR=((-.16,-.28,-1),(.85,-.48,.02),(1,-.1,.2)),neck=(3,2,-26+42*ss(.4,1.7,t)),spine=7+.8*math.sin(t*14),jaw=4,curl=.5); sn.at(t,*cam(c,[(0,(0,-3.5,1.35),(0,0,1.25),34),(2.5,(0,-2.9,1.38),(0,0,1.28),34)],t))
    return fr
def boxhold(P,ph=None,neck=(0,0,0)):
    a=dict(armL=((.16,-.30,-1),(-.05,-1,.10),(-.25,-1,0)),armR=((-.16,-.30,-1),(.05,-1,.10),(.25,-1,0)),curl=.3); return walk(P,ph,.9,neck,**a) if ph is not None else P.pose(neck=neck,**a)
@shot('F1',2.25)
def _():
    backroom(); W1=cast('staff'); W2=cast('shopA').place((-.1,.28,H-.36),-20); k0=set(bpy.data.objects); carton((0,0,0),(.52,.36,.30)); bx=[o for o in bpy.data.objects if o not in k0]; bracket((1.0,-.06,.06),(1.0,-.06,H-.04),'12 FEET',(.78,-.07,1.9),.30,-math.pi/2); c=camera()
    def fr(t):
        x=-1.9+1.25*t; y=-1.15-.25*t; W1.root.location=(x,y,0); W1.root.rotation_euler=(0,0,math.radians(78)); boxhold(W1,t*6.2); W1.plant(0); d=V((math.sin(math.radians(78)),-math.cos(math.radians(78)),0)); [setattr(o,'location',V((x,y,1.10))+d*.47) or setattr(o,'rotation_euler',(0,0,math.radians(78))) for o in bx]
        W2.pose(armR=((-.22,-.35,-1),(.1,-.85,.35+.15*math.sin(t*4))),armL=((.25,-.35,-1),(-.1,-.9,.15)),neck=(6,0,-20),**SIT); cam(c,[(0,(3.5,-4.2,1.05),(-.6,0,2.35),25),(2.3,(3.2,-3.9,1.2),(-.05,0,2.2),25)],t)
    return fr
@shot('F2',1.62)
def _():
    backroom(False); [crate((-.75+.0*k,.62,H+.01+.24*k),.06*k) for k in range(3)]; crate((.05,.42,H+.01),.1); carton((.95,.5,H+.14),(.62,.42,.26),-.15); [crate((-1.7,1.0,H+.01+.24*k),-.1*k) for k in range(2)]; W1=cast('staff').place((.28,1.0,H),-62); k0=set(bpy.data.objects); carton((0,0,0),(.50,.36,.28)); bx=[o for o in bpy.data.objects if o not in k0]; c=camera()
    def fr(t): u=ss(.15,1.35,t); W1.pose(armL=((.12,-.35-.1*u,-1),(.0,-1,.14-.45*u),(0,-1,-.1)),armR=((-.12,-.35-.1*u,-1),(.0,-1,.14-.45*u),(0,-1,-.1)),spine=6+16*u,neck=(14,0,0)); [setattr(o,'location',V((-.30,.72,H+1.20)).lerp(V((-.68,.64,H+.89)),u)) or setattr(o,'rotation_euler',(0,0,.15)) for o in bx]; cam(c,[(0,(.35,-3.6,H+.75),(-.05,.6,H+.55),28),(1.7,(.2,-3.25,H+.75),(-.05,.6,H+.55),28)],t)
    return fr
@shot('F3',1.66)
def _():
    backroom(False); [crate((-.95,.95,H+.01+.24*k),.05*k) for k in range(3)]; crate((.35,.95,H+.01),.1); carton((-.1,1.05,H+.14),(.45,.36,.26),.2); carton((1.25,.8,H+.14),(.5,.4,.26),-.2); A=cast('staff').place((-.42,.27,H-.36),16); B=cast('shopA').place((.50,.27,H-.36),-20); cup=lathe((0,0,0),[(0,0,0),(.03,0,0),(.038,.10,0),(0,.10,0)],[mat('cup',(.8,.78,.72),.5)],16); c=camera()
    def fr(t): A.pose(armR=((-.25,-.35,-1),(.35,-.9,.30)),armL=((.22,-.3,-1),(-.15,-.95,.0)),neck=(6,0,26),spine=9,jaw=2+3*abs(math.sin(t*7)),**SIT); B.pose(armR=((-.22,-.35,-1),(.1,-.85,.30+.2*math.sin(t*5))),armL=((.25,-.35,-1),(-.1,-.9,.15+.2*math.sin(t*5+1))),neck=(4,0,-26),spine=7,jaw=2,**SIT); M=A.arm.matrix_world@A.arm.pose.bones['finger3-1.R'].head; cup.location=M+V((0,-.02,-.05)); cam(c,[(0,(.05,-3.0,H+.62),(.03,.3,H+.22),28),(1.7,(.05,-2.7,H+.60),(.03,.3,H+.24),28)],t)
    return fr
@shot('G1',3.2)
def _():
    sky((.012,.016,.025),1); cooler_outside(); wall(-1.5); top_clutter(); floor(); L=cast('larry'); c=camera(); light('SPOT',(-2.2,-.6,7.2),900,(.72,.84,1),.25,(.1,1.5,3.6)).data.spot_size=1.1; light('AREA',(.2,1.9,.7),22,(1,.55,.22),.3,(.3,1.9,3)); light('AREA',(-2,-1.5,5.5),25,(.6,.75,1),1,(0,1,3.7))
    def fr(t):
        if t<1.35: L.root.rotation_euler=(0,0,math.pi); L.root.location=(-.42+.42*ss(.5,1.35,t),.30+.95*t,H); walk(L,t*6,neck=(18,0,10)); L.plant(H+.012); LZ[0]=L.root.location.copy()
        else:
            u=t-1.35; a=math.radians(172*ss(0,.75,u)); L.pose(armL=((.30,-.75,.35),(.05,-.8,.6)),armR=((-.30,-.75,.45),(-.05,-.8,.6)),legL=((.05,-.25,-1),(.02,.35,-1),(.1,-1,-.7)),legR=((-.05,.10,-1),(-.02,.65,-1),(-.1,-1,-.7)),neck=(-14,0,0),curl=.2,jaw=16); q=LZ[0]+V((.22*ss(0,.28,u),.55*u,.95-max(0,u-.10)**2*4.3)); L.root.rotation_euler=(a,0,math.pi); L.root.location=q-L.root.rotation_euler.to_matrix()@V((0,0,.95))
        cam(c,[(0,(-.75,-1.65,5.0),(-.15,1.9,4.3),27),(1.5,(-.55,-.7,5.3),(-.0,1.9,4.1),27),(2.4,(-.15,.5,5.3),(.12,1.75,2.7),27)],t,shk=.004)
    return fr
@shot('G2',2.35)
def _():
    sky((.010,.013,.02),1); cooler_outside(); wall(-.9); floor(); top_clutter(); L=cast('larry'); L.pose(armL=((.30,-.50,.30),(.10,-.55,.85)),armR=((-.10,-.45,.70),(.05,-.55,.85)),legL=((.06,-.10,-1),(.02,.22,-1),(.1,-1,-.6)),legR=((-.02,-.30,-1),(-.02,.45,-1),(-.1,-1,-.6))); L.root.location=(.215,1.6,1.93); L.root.rotation_euler=(0,math.pi,0); bracket((.012,.95,H+.05),(G-.012,.95,H+.05),'18 INCH',(G/2,.94,H+.19),.125,0,.014); c=camera(); light('AREA',(.22,1.4,5.7),60,(.7,.84,1),.5,(.22,1.5,0)); light('AREA',(.1,2.4,1.2),16,(.8,.9,1),.3,(.2,1.6,1.5)); light('AREA',(-1.5,-1,5.5),30,(.6,.75,1),1,(0,1,3.7)); light('AREA',(.05,1.2,.6),6,(1,.55,.25),.25,(.2,1.6,1.5))
    return lambda t:cam(c,[(0,(.20,-.95,5.35),(.225,1.25,3.15),30),(2.4,(.21,-.35,5.0),(.225,1.25,3.0),30)],t)
def trapped(L,t,jaw=16): L.pose(armL=((.30,-.50,.30),(.10,-.55,.85+.05*math.sin(t*5)),(0,-.4,.9)),armR=((.0,-.50,.66),(.10,-.50,.85),(.05,-.6,.8)),legL=((.06,-.10,-1),(.02,.22,-1),(.1,-1,-.6)),legR=((-.02,-.30,-1),(-.02,.45,-1),(-.1,-1,-.6)),neck=(8+2*math.sin(t*6),3*math.sin(t*4),0),curl=.25,jaw=jaw)
@shot('H1',2.75)
def _():
    sky((.010,.013,.02),1); cooler_outside(); wall(-.9); floor(); L=cast('larry'); L.root.location=(.215,.42,1.93); L.root.rotation_euler=(0,math.pi,math.radians(4)); c=camera(); light('AREA',(.22,1.5,5.6),150,(.62,.80,1),.45,(.22,1.2,0)); light('AREA',(-.10,.30,.72),9,(1,.55,.24),.28,(.25,-.1,.35)); light('AREA',(.12,-.72,.75),6.5,(1,.72,.48),.25,(.22,.3,.45)); light('AREA',(-.5,-.9,1.6),10,(1,.62,.32),.4,(-.1,.7,1.1))
    def fr(t): trapped(L,t,4+20*ss(1.0,1.7,t)+3*math.sin(t*9)); cam(c,[(0,(.42,-1.05,.85),(-.02,.8,.95),24),(1.1,(.34,-.92,.55),(.10,.5,.72),25),(2.75,(.225,-.50,.27),(.212,.42,.40),27)],t,shk=.003)
    return fr
@shot('H2',1.75)
def _():
    backroom(); W1=cast('staff'); e=handtruck(); c=camera()
    def fr(t): x=-3.1+1.15*t; W1.root.location=(x,-1.3,0); W1.root.rotation_euler=(0,0,math.pi/2); walk(W1,t*6,armL=((.12,-.25,-1),(0,-.95,-.12)),armR=((-.12,-.25,-1),(0,-.95,-.12)),curl=.8); W1.plant(0); e.location=(x+.62,-1.3,0); e.rotation_euler=(math.radians(-22),0,math.pi/2); cam(c,[(0,(.9,-5.3,1.5),(-2.1,0,2.0),27),(1.75,(.9,-5.0,1.5),(-1.8,0,1.95),27)],t)
    return fr
@shot('I1',4.2)
def _():
    street(True); A=cast('father'); B=cast('mother'); C=cast('friend'); sn=Snow(300,(7,8,5),(1.2,0,-1.4),.012,.008,.6); c=camera()
    def fr(t):
        for P,x,p,n in((A,1.62,0,-22),(B,2.25,1.4,14),(C,2.88,2.6,24)): y=4.4-.95*t-(.35 if P is B else 0); P.root.location=(x-.05*t,y,0); P.root.rotation_euler=(0,0,0); walk(P,t*5.6+p,neck=(4,0,n*math.sin(t*1.5+p))); P.plant(-.035)
        sn.at(t,*cam(c,[(0,(2.2,-2.6,1.45),(2.2,4,1.5),29),(4.2,(2.2,-2.3,1.45),(2.2,4,1.45),29)],t))
    return fr
def cutaway(lit=1.,people=True):
    sky((.008,.014,.032),1); cooler_outside(False); wall(.0); floor(); cooler_inside(); racks(); light('AREA',(-1.2,-2.6,6.4),150*lit,(1,.90,.78),1.2,(-1.5,.3,H+.4)); light('AREA',(.9,-1.8,5.9),32*lit,(.85,.90,1),.5,(.3,.6,2.2)); light('AREA',(.35,-1.3,1.2),7,(.85,.9,1),.4,(.22,.4,.9))
def hang(): L=cast('larry'); trapped(L,0,10); L.root.location=(.22,.35,1.93); L.root.rotation_euler=(0,math.pi,0); return L
@shot('J1',3.2)
def _(): cutaway(); hang(); c=camera(); return lambda t:cam(c,[(0,(-1.5,-7.0,2.2),(-1.45,.3,1.85),34),(.5,(-1.5,-6.8,2.2),(-1.40,.3,1.85),34),(3.0,(.10,-3.0,1.25),(.12,.35,1.0),34)],t)
@shot('K1',4.85)
def _():
    cutaway(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='blackf']; megastore(); sky((.75,.82,.95),.25); hang(); PP={n:cast(n) for n in('staff','shopA','shopB')}; c=camera(); Y=[(0,'staff','shopA'),(1.2,'shopA','shopB'),(2.4,'shopB','staff'),(3.6,None,'shopA')]; ct=group('cart',cart)
    Q=[(cast(n),x,y,yw,v,ct(0,0)) for n,x,y,yw,v in(('friend',-4.05,-3.2,178,.75),('mother',3.75,3.4,-3,.7),('father',-6.75,4.4,2,.65))]
    for i,(P,x,y,yw) in enumerate(((Q[0][0],3.75,14,0),(Q[1][0],-6.75,13,180),(Q[2][0],7.25,7,0),(Q[0][0],-3.25,17,180),(Q[1][0],7.25,19,180),(Q[2][0],-1,23.1,90))): Q.append((None,x,y,yw,.6,(P,obj(None),ct(0,0))))
    cols={}
    for P,*_ in Q[:3]:
        k=bpy.data.collections.new('p_'+P.arm.name); [k.objects.link(o) for o in [P.arm]+list(P.arm.children_recursive)]; cols[id(P)]=k
    for q in Q[3:]: P,e,_c=q[5]; e.instance_type='COLLECTION'; e.instance_collection=cols[id(P)]
    def fr(t):
        k=[y for y in Y if t>=y[0]][-1]; [P.show(n in k[1:]) for n,P in PP.items()]
        for n,x,yw,nk in((k[1],-2.05,12,22),(k[2],-1.05,-14,-20)):
            if n: PP[n].place((x,.27,H-.36),yw).pose(armR=((-.24,-.35,-1),(.25,-.9,.15+.12*math.sin(t*4))),armL=((.24,-.32,-1),(-.2,-.9,.05+.1*math.sin(t*3.3))),neck=(4,0,nk),spine=7,**SIT)
        for i,(P,x,y,yw,v,o) in enumerate(Q):
            a=math.radians(yw); d=V((math.sin(a),-math.cos(a),0)); p=V((x,y,-.05))+d*v*t
            if P: P.root.location=p; P.root.rotation_euler=(0,0,a); walk(P,t*5+i,armL=((.14,-.35,-1),(-.05,-1,.05)),armR=((-.14,-.35,-1),(.05,-1,.05)),curl=.7); P.plant(-.05); cr=o; p=V((P.root.location.x,P.root.location.y,-.05))
            else:
                S0,e,cr=o; bpy.context.view_layer.update(); e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')@S0.root.matrix_world.inverted()
            cr.location=p+d*.98; cr.rotation_euler=(0,0,a)
        cam(c,[(0,(-.7,-12.2,6.6),(-1.15,8,2.75),25),(4.9,(-.75,-9.6,5.6),(-1.15,8,2.15),25)],t)
    return fr
def holding(M,fr_,t,look=0,dn=18):
    M.pose(hips=(0,0,-.36),legL=((.07,-1,-.10),(.02,.04,-1)),legR=((-.07,-1,-.10),(-.02,-.02,-1)),armR=((-.25,-.30,-1),(.20,-.97,.05),(.1,-.9,.35)),armL=((.25,-.30,-1),(-.20,-.97,.05),(-.1,-.9,.35)),spine=8+math.sin(t*1.5),neck=(dn-dn*.8*look,2,10*look),curl=.5); M.root.location.z=0; M.plant(0); bpy.context.view_layer.update(); W=M.arm.matrix_world; P=M.arm.pose.bones; m=(W@P['finger3-1.L'].head+W@P['finger3-1.R'].head)/2; fr_.rotation_euler=(math.radians(-14),0,M.root.rotation_euler.z); fr_.location=m+V((0,0,.0))
def momroom(x=.75,y=.95,yaw=-22):
    room(); chair(x,y,yaw); M=cast('mother').place((x,y+.04,0),yaw); light('AREA',(x-1.2,y-2.0,1.9),26,(1,.80,.60),.6,(x,y,1.1)); return M,frame(TEX+'larry.png'),Snow(160,(5,2.5,4),(.8,0,-1.0),.01,.010,1.),camera()
@shot('M1',4.2)
def _():
    M,F,sn,c=momroom()
    def fr(t): holding(M,F,t,ss(2.0,3.4,t)); sn.at(t,(1,2.0,1.5),(0,1,0)); cam(c,[(0,(-.75,-3.1,1.35),(.55,1.0,1.10),30),(4.2,(-.35,-1.75,1.25),(.62,1.0,1.02),30)],t)
    return fr
@shot('N1',2.7)
def _(): storefront(True); sn=Snow(300,(8,9,6),(.9,0,-1.5),.012,.010,.6); c=camera(); return lambda t:sn.at(t,*cam(c,[(0,(.5,-5.2,1.7),(0,6,2.35),30),(2.7,(.3,-3.9,1.7),(0,6,2.25),30)],t))
@shot('O1',3.25)
def _():
    hall(); A=cast('lab1'); B=cast('lab2'); helmet(A); helmet(B); c=camera()
    def fr(t):
        for P,x,p,v in((A,-.75,0,1.35),(B,.25,2.,1.5)): P.root.location=(x,7.6-v*t,0); P.root.rotation_euler=(0,0,0); walk(P,t*5.8+p); P.plant(0)
        cam(c,[(0,(-.2,-1.6,1.2),(.1,6,1.9),28),(3.3,(-.2,-1.1,1.2),(.1,6,1.75),28)],t)
    return fr
@shot('O2',2.0)
def _():
    sky((.01,.012,.016),.6); fl=mat('hfloor',(.10,.105,.11),.3,bump=.5,scale=4,var=.3); box((0,0,-.03),(14,12,.06),fl); rnd=random.Random(4); bk=[mat('bw%d'%i,k,.95,bump=.8,scale=40,var=.2) for i,k in enumerate(((.17,.17,.17),(.20,.20,.20),(.145,.145,.15)))]; box((0,3.2,2.5),(12,.1,5),mat('bmo',(.09,.09,.09),.95))
    for k in range(21):
        for i in range(-10,10): box((i*.5+(k%2)*.25,3.13,.12+.24*k),(.485,.04,.228),rnd.choice(bk),.004)
    k0=set(bpy.data.objects); dk=mat('dkst',(.045,.05,.055),.4,.6,bump=.1,scale=10); al=mat('alu',(.72,.72,.70),.3,.8); box((0,0,1.75),(2.3,.5,3.45),dk); [box((x,-.26,1.75),(.05,.03,3.45),al) for x in(-1.13,0,1.13)]; [box((0,-.26,z),(2.3,.03,.05),al) for z in(.05,1.2,2.4,3.45)]; pn=[o for o in bpy.data.objects if o not in k0]; X0=[o.location.copy() for o in pn]
    pile(.45,2.72); A=cast('lab2').place((-2.3,1.55,0),90); B=cast('lab1').place((.95,.55,0),165); helmet(A); helmet(B); light('AREA',(-3,-4,5),90,(.55,.68,1),2,(0,2,1)); sp=light('SPOT',(.70,.62,1.15),420,(1,.95,.85),.02,(.45,2.8,.15)); sp.data.spot_size=.36; sp.data.spot_blend=.25; c=camera()
    def fr(t):
        u=ss(.1,1.5,t); [setattr(o,'location',x+V((.15-1.75*u,2.05,0))) for o,x in zip(pn,X0)]; A.root.location=(-1.75-1.75*u+.15,1.9,0); walk(A,t*4,armL=((.1,-.8,-.25),(0,-1,.1)),armR=((-.1,-.8,-.25),(0,-1,.1))); A.plant(0); A.root.location.y=1.9; B.pose(armR=((-.12,-.3,-1),(.05,-1,.05)),neck=(8,0,0)); cam(c,[(0,(.2,-4.1,1.5),(.1,2.5,1.55),29),(2.0,(.35,-2.7,1.4),(.35,2.6,.85),29)],t)
    return fr
@shot('O3',1.45)
def _():
    sky((.006,.007,.01),1); A=cast('lab1').place((-.34,0,0),14); B=cast('lab2').place((.36,.1,0),-12); helmet(A); helmet(B); light('AREA',(.1,-1.9,.9),26,(1,.95,.86),.35,(0,0,1.5)); light('AREA',(-2.5,1.6,2.8),45,(.45,.6,1),.8,(0,0,1.4)); light('AREA',(2.5,1.8,2.6),35,(.45,.6,1),.8,(0,0,1.4)); c=camera()
    def fr(t): u=ss(.25,.7,t); A.pose(neck=(12-4*u,0,0),spine=4-6*u,jaw=9*u); B.pose(neck=(14-4*u,0,0),spine=4-6*u,jaw=8*u,armR=((-.2,-.4-.2*u,-1+.5*u),(.45,-.6,.1+.95*u),(.4,.1,1))); cam(c,[(0,(.0,-2.25,1.42),(0,0,1.38),33),(1.5,(.0,-1.95,1.45),(0,0,1.42),33)],t)
    return fr
@shot('P1',1.62)
def _():
    street(); L=cast('larry'); sn=Snow(420,(7,7,5)); c=camera(); light('AREA',(1,-3.5,2.8),75,(.62,.74,1),1.5,(.4,.8,1))
    def fr(t): x=-1.3+2.6*t; L.root.location=(x,.9,0); L.root.rotation_euler=(0,0,math.radians(78)); run(L,t*10.5+1,jaw=7); L.plant(-.03); sn.at(t,*cam(c,[(0,(x+1.0,-2.2,1.25),(x+.10,1.2,1.12),29)],0,shk=.008))
    return fr
@shot('P2',2.4)
def _():
    M,F,sn,c=momroom()
    def fr(t): holding(M,F,t,0); sn.at(t,(1,2.0,1.5),(0,1,0)); q=F.location; n=F.matrix_world.to_3x3()@V((0,-1,0)) if t>9 else V((math.sin(math.radians(-22)),-math.cos(math.radians(-22)),.25)); u=ss(0,2.4,t); aim(c,q+n*(.95-.33*u)+V((0,0,.02)),q+V((0,0,.02)),34,q,2.8)
    return fr
@shot('Q1',1.7)
def _():
    M,F,sn,c=momroom()
    def fr(t): holding(M,F,t,0,26); sn.at(t,(1,2.0,1.5),(0,1,0)); cam(c,[(0,(.10,-.75,1.22),(.68,1.0,1.17),32),(1.7,(.20,-.52,1.22),(.68,1.0,1.19),32)],t,(.68,.72,1.15),2.5)
    return fr
@shot('Q2',2.75)
def _():
    cutaway(.25); [o.data.__setattr__('energy',o.data.energy*.25) for o in bpy.data.objects if o.type=='LIGHT' and o.location.z<3.6 and o.location.x<-.5]; bsdf(MATS['tube']).inputs['Emission Strength'].default_value=.4; light('AREA',(.25,-.9,5.2),45,(.75,.86,1),.35,(.23,.8,0)); c=camera()
    return lambda t:cam(c,[(0,(-.55,-7.6,2.35),(-1.0,.3,2.0),35),(2.75,(.20,-2.6,1.15),(.20,.6,1.0),32)],t)
wrap('Z1',3.9,'Z1')
def portrait():
    reset(); sky((.6,.57,.5),.5); box((0,1.2,1.5),(5,.1,5),mat('pbg',(.72,.66,.55),.9)); L=cast('larry').place((0,0,0),6); L.pose(neck=(0,2,0)); light('AREA',(-1.5,-2,2.4),55,(1,.95,.88),.9,(0,0,1.5)); setup((470,610),40); h=L.arm.matrix_world@L.arm.pose.bones['head'].head; c=camera(); aim(c,(0,-1.9,h.z+.06),(0,0,h.z+.01),85); bpy.context.scene.render.filepath=TEX+'larry.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('id'); p.add_argument('out',nargs='?'); p.add_argument('--still',type=float,nargs='*'); p.add_argument('--fps',type=int,default=12); p.add_argument('--pct',type=int,default=60); p.add_argument('--samples',type=int,default=12); a=p.parse_args()
    if a.id=='list': import json; print(json.dumps([(i,S[i][0]) for i in ORDER])); sys.exit()
    if a.id=='portrait': portrait(); sys.exit()
    reset(); d,g=S[a.id]; fr=g(); setup(samples=a.samples,pct=a.pct); os.makedirs(a.out,exist_ok=True); sc=bpy.context.scene
    for i,t in enumerate(a.still if a.still is not None else [k/a.fps for k in range(math.ceil(d*a.fps))]):
        q=f'{a.out}/{a.id}_{i:04d}.png'
        if a.still is None and os.path.exists(q): continue
        fr(t); sc.cycles.seed=i; sc.render.filepath=q[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(q[:-4]+'.part.png',q)
