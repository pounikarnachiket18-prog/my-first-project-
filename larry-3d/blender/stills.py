"""Look-development stills: stills.py store|gap|home OUT"""
import sys; from sets import *
k,out=sys.argv[1:3]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 60; reset(); c=camera()
if k=='store':
    store(); setup(samples=40,pct=pct,exp=-.15)
    cast('shopA').place((-.55,11.6,0),176).pose(armR=((-.12,-.25,-1),(.05,-.75,-.35)),armL=((.12,-.25,-1),(-.05,-.75,-.35)),legL=((.03,-.25,-1),(.02,.05,-1)),legR=((-.03,.2,-1),(-.02,.45,-1)),neck=(0,0,8)); cart(-.53,12.35,180)
    cast('shopB').place((.95,9.1,0),98).pose(armR=((-.15,-.55,-.8),(.05,-1,.12)),neck=(-4,0,-6))
    aim(c,(.12,4.6,1.5),(-.05,13.5,1.52),30,(0,11,1.4),4)
if k=='gap':
    sky((.02,.03,.05),.3); backgap(); setup(samples=64,pct=pct); y=CY+CD+G/2
    L=cast('larry'); L.place((.35,y+.02,-.0),-90); L.pose(hips=(0,0,-.80),armL=((.10,-.62,-.75),(-.42,-.80,.05),(-.5,-.7,-.5)),armR=((-.10,-.62,-.75),(.42,-.80,.0),(.5,-.7,-.5)),legL=((.02,-.80,.62),(.02,-.22,-1),(.05,-1,-.15)),legR=((-.02,-.86,.52),(-.02,-.10,-1),(-.05,-1,-.15)),spine=16,neck=(34,3,-6),curl=.45)
    light('SPOT',(-.35,y,3.5),330,(1,.84,.62),.03,(.15,y,.4)).data.spot_size=.42; light('AREA',(2.6,y,1.9),30,(.40,.58,1),.35,(.3,y,.7)); light('AREA',(-1.5,y,2.2),5,(.5,.65,1),.4,(.2,y,.5)); fog(.07,(.8,.88,1),(-6,CY+CD,0),(6,CY+CD+G,3.7))
    aim(c,(-2.35,y-.03,.80),(.3,y,.66),38,(.0,y,.6),2.0)
if k=='home':
    sky((.010,.018,.035),1); setup(samples=64,pct=pct)
    sd=mat('siding',(.20,.24,.27),.7,bump=.25,scale=14,stretch=(.15,1,6),var=.12); tr=mat('trimw',(.66,.66,.63),.55,bump=.1,scale=30); sn=mat('snow',(.82,.87,.95),.75,bump=.5,scale=70); wy=0
    for i in range(34):
        z=.05+i*.115
        for x0,x1 in(((-4,4),) if (z<.86 or z>2.36) else ((-4,-.72),(.72,4))): box(((x0+x1)/2,.0,z),(x1-x0,.018,.125),sd,0,(math.radians(6),0,0))
    for x in(-.72,.72): box((x,-.03,1.6),(.11,.08,1.62),tr,.006)
    box((0,-.03,2.43),(1.62,.09,.13),tr,.006); box((0,-.07,.83),(1.70,.20,.05),tr,.006); [box((x,.015,1.6),(.05,.04,1.5),tr,.004) for x in(-.64,.64)]; [box((0,.015,z),(1.3,.045,.05),tr,.004) for z in(.90,2.34)]
    lathe((0,0,0),[(0,0,0)],[sn],3); m=[]
    v=[];f=[]; n=60
    for j in range(8):
        for i in range(n+1): x=-.82+1.64*i/n; t=j/7; h=.055*math.sin(math.pi*t)**.6*(1-abs(x/.84)**8)*(1+.35*noise.noise((x*4,0,2))); v.append((x,-.17+.19*t,.855+h))
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(7) for i in range(n)]; mesh(v,f,sn,True)
    box((0,.02,1.62),(1.28,.004,1.46),glass('wing',rough=.015,tint=(.97,.98,1)))
    # room
    wp=mat('wallp',(.42,.33,.24),.85,bump=.1,scale=60); box((0,3.4,1.4),(5,.05,3),wp); [box((s*2.2,1.7,1.4),(.05,3.4,3),wp) for s in(-1,1)]; box((0,1.7,.15),(5,3.4,.05),mat('woodf',(.16,.08,.04),.4)); box((0,1.7,2.85),(5,3.4,.05),mat('ceil2',(.6,.55,.48),.9))
    cu=mat('curt',(.45,.36,.27),.9,bump=.3,scale=300)
    for s in(-1,1): N=70; v=[];  [v.extend([(s*(.36+.34*i/N),.13+.022*math.sin(i*.75+s)+.01*math.sin(i*.31),z) for z in(.3,2.45)]) for i in range(N+1)]; mesh(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],cu,True)
    lathe((.95,2.3,.2),[(0,0,0),(.09,0,0),(.03,.03,0),(.02,.75,0),(0,.75,0)],[mat('brass',(.6,.4,.16),.3,1)]); box((.95,2.3,.55),(.6,.5,.7),mat('woodt',(.15,.07,.035),.45),.01); lathe((.95,2.3,1.22),[(.20,0,0),(.13,.26,0)],[mat('shade',(1,.66,.34),.8,emit=3.2)],32); light('POINT',(.95,2.25,1.36),55,(1,.62,.32),.1)
    for i,(x,z,a) in enumerate(((-.75,1.85,0),(-.3,1.95,1),(.15,1.8,0))): box((x,3.36,z),(.28,.03,.36),mat('pf',(.06,.035,.02),.4),.006); box((x,3.342,z),(.2,.004,.28),mat('pp%d'%i,(.45,.42,.36),.5))
    M=cast('mother'); M.place((-.02,.50,.24),16).pose(armR=((-.16,-.10,-1),(.50,-.72,.18),(.9,-.4,.0)),armL=((.16,-.10,-1),(-.55,-.68,.10),(-.9,-.4,-.05)),neck=(5,-3,10),spine=4,curl=.4)
    light('AREA',(-.5,-.35,2.2),9,(1,.72,.45),.5,(0,.5,1.5),gloss=False); light('AREA',(-3,-4,4.5),85,(.42,.58,1),2.5,(0,0,1.4),gloss=False); light('AREA',(.75,.75,1.95),26,(1,.66,.38),.5,(-.1,.45,1.6))
    fk=mat('flake',(.9,.94,1),.6,emit=.35); rnd=random.Random(3); b=lathe((0,0,-9),[(0,-1,0),(.6,-.7,0),(1,0,0),(.6,.7,0),(0,1,0)],[fk],8,key='fl')
    for i in range(420): y=rnd.uniform(-3.3,-.25); o=obj(b.data); o.location=(rnd.uniform(-1.5,1.5),y,rnd.uniform(.3,3.2)); o.scale=(rnd.uniform(.002,.0055),)*3
    aim(c,(.30,-3.6,1.66),(0,.2,1.60),72,(-.02,.42,1.6),1.6)
bpy.context.scene.render.filepath=f'{out}/{k}.png'; bpy.ops.render.render(write_still=True)
