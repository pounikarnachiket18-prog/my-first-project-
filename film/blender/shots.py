"""All shots. Usage: shots.py ID [--still n | --frames a b] --out DIR --pct 100 --samples 5"""
import sys,argparse,time
from sets import *
SH={}; ORDER=[]; SUBJ={}
def shot(id,dur,mb=False):
    def d(fn): SH[id]=(dur,fn,mb); ORDER.append(id); return fn
    return d
rn=np.random.default_rng(11)
def place(o,p,yaw=0,pitch=0,bank=0): o.location=p; o.rotation_euler=(math.radians(bank),-math.radians(pitch),math.radians(yaw))
def shake(f,a=.02,s=1.): return Vector((a*math.sin(f*.61*s)+a*.6*math.sin(f*1.37*s+1),a*math.sin(f*.53*s+2)+a*.5*math.sin(f*1.71*s),a*math.sin(f*.47*s+4)+a*.6*math.sin(f*1.19*s+3)))
def ez(a,b,u): return Vector(a).lerp(Vector(b),smooth(0,1,u))
NZ=(.004,.008,.022); NH=[(.045,.07,.13),(.02,.035,.08)]
def night(m=2.2,rot=(62,0,200),hz=1.,st=True): world(zen=NZ,horizon=[tuple(c*hz for c in NH[0]),NH[1]]); sun(rot,m,(.6,.74,1)); st and stars()
def dawn(s=1.): world(zen=(.045,.085,.21),horizon=[(.72,.34,.14),(.42,.27,.24),(.16,.17,.27)],strength=s); sun((83,0,62),1.8*s,(1,.56,.28))
HZN=(.045,.07,.13); HZD=(.36,.22,.16)
class Sky:
    """Moonlit cloud deck flowing past a formation held near origin."""
    def __init__(s,seed=2,z=-520,speed=190,mrot=(64,0,185),mstr=2.6,md=(.0,1,.35),msize=2300,hz=5200,wn=14,wspan=(-40,900),ww=(120,420),wz=(-110,120),axis=(1,0,0),walpha=.5,size=16000,moonon=True,wy=(-300,300)):
        night(mstr,mrot); s.v=speed; s.ax=Vector(axis); s.sea=cloud_sea(size=size,seed=seed,z=z); s.sea.visible_shadow=False
        if moonon: moon(md,21000,msize)
        s.w=[]; r=np.random.default_rng(seed); s.m=[]
        for i in range(34): o=wisp((r.uniform(-2500,5200)*(1 if axis[0]>0 else -1),r.uniform(-2600,2600),z+r.uniform(60,230)),r.uniform(700,1500),i%4,(.5,.62,.9),.28,.62); o.parent=s.sea; s.m.append(o); o.location.z=r.uniform(60,230)
        for i in range(wn):
            p=Vector((r.uniform(*wspan),r.uniform(*wy),r.uniform(*wz))); o=wisp(p,r.uniform(*ww),i%4,(.5,.66,1),.34,walpha); s.w.append((o,p))
    def upd(s,f):
        d=s.ax*(-s.v*f/24); s.sea.location=d; key(s.sea,f)
        for o,p in s.w: o.location=p+d*1.; o.keyframe_insert('location',frame=f)
def done(hz=HZN,d=5200,h=None): haze(hz,d,h)

# ===== A. COMMAND CENTRE =====================================================
@shot('A1',3.5)
def _(c,n):
    im=seq_img('ppiA',lambda f:f+30); m=image_mat('w',im,2.2); mesh('s',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],m,None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); g=mat('gls',(.0,.0,.0),.06,0,coat=1,alpha=.10); mesh('g',[(-1,-1,.03),(1,-1,.03),(1,1,.03),(-1,1,.03)],[(0,1,2,3)],g,None,False)
    b=mat('bezel',(.008,.008,.009),.35); box('b1',(1.06,0,.02),(.1,2.3,.12),b,None,.02); box('b2',(0,1.06,.02),(2.3,.1,.12),b,None,.02); light('AREA',(-1.6,1.4,1.2),6,(.4,.7,1),1,(0,0,0)); world((0,0,0)); c.data.lens=50; c.data.dof.use_dof=True; c.data.dof.aperture_fstop=.6
    def u(f): t=f/n; p=ez((.95,-.75,.42),(.42,-.55,.62),t); tg=ez((.52,.18,0),(.40,.12,0),t); look(c,p,tg,roll=8-5*t); c.data.dof.focus_distance=(p-tg).length; key(c,f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    return u
def room_cam(path,lens,state='amber',seq='wallA',off=0,lang='ur',dof=None,wsp=1.,extra=None):
    def b(c,n):
        P=command_room(state,seq,lang,off,wsp); world((.0,.0,.0)); c.data.lens=lens
        if dof: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=dof[1]; c.data.dof.focus_distance=dof[0]
        if extra: extra(P)
        def u(f): p,t=path(f/n); look(c,p+shake(f,.004,.5),t); key(c,f); [ (J['neck'].__setattr__('rotation_euler',(0,-.08+.05*math.sin(f*.03+i),.22*math.sin(f*.045+i*1.9))),J['neck'].keyframe_insert('rotation_euler',frame=f),J['elR'].__setattr__('rotation_euler',(.0,-.95+.05*math.sin(f*.7+i*2),.25)),J['elR'].keyframe_insert('rotation_euler',frame=f)) for i,J in enumerate(P[:-1])]
        return u
    return b
shot('A2',3.5)(room_cam(lambda t:(ez((-5.8,1.5,2.5),(-2.6,.9,2.35),t),ez((12,.1,3.4),(12,0,3.7),t)),26,off=0))
shot('A3',3.)(room_cam(lambda t:(ez((-.35,-.72,1.62),(-.12,-.98,1.56),t),ez((3,-2.0,1.55),(3,-1.8,1.62),t)),38,off=80,dof=(1.9,1.2)))
shot('A4',2.)(room_cam(lambda t:(ez((1.55,2.75,1.22),(1.48,2.55,1.25),t),Vector((.45,1.5,1.17))),46,off=150,dof=(1.65,1.0)))
shot('A5',3.)(room_cam(lambda t:(ez((-1.8,-3.4,1.1),(-6.2,-1.2,6.3),t),ez((8,-.5,2.4),(9,0,2.7),t)),24,off=190))
# ===== B. DECOY ILLUSION =====================================================
FORM=[(0,0,0),(-22,17,-2.5),(-24,-18,1.5),(-46,33,-4),(-49,-35,2.5)]
def sil(n=5,sc=2.1,scaled=True):
    """Decoys scaled as distant silhouettes; dark, nav glow only."""
    out=[]
    for i in range(n): d=decoy_jki(); d.scale=(sc,)*3; out.append(d); [(o.data.materials.clear(),o.data.materials.append(mat('dark_sil',(.022,.024,.030),.42,.3))) for o in group_children(d) if o.type=='MESH' and not (o.data.materials and o.data.materials[0].name.startswith(('core','flame')))]
    return out
def formation(D,f,base=(0,0,0),yaw=0,amp=1.,spread=1.):
    Y=Matrix.Rotation(math.radians(yaw),3,'Z')
    for i,d in enumerate(D):
        o=Y@(Vector(FORM[i])*spread); place(d,o+Vector(base)+Vector((amp*.7*math.sin(f*.021+i*1.3),amp*.9*math.sin(f*.027+i*2.1),amp*.8*math.sin(f*.033+i))),yaw,1.2*math.sin(f*.025+i),3.5*math.sin(f*.027+i*2.1+.6)); key(d,f)
@shot('B1',4.)
def _(c,n):
    s=Sky(speed=42,mrot=(74,0,180),md=(.05,1,.16),msize=3400,wspan=(-150,900),wy=(-20,420)); D=sil(); c.data.lens=70; done(d=6500)
    def u(f): t=f/n; s.upd(f); formation(D,f,(-32+52*t,230,21),0,1.2); look(c,(0,0,-14),(4*t-4,230,14-3*t)); key(c,f)
    return u
@shot('B2',3.)
def _(c,n):
    im=seq_img('ppiB',lambda f:f); mesh('s',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],image_mat('w',im,2.3),None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); world((0,0,0)); c.data.lens=50; c.data.dof.use_dof=True; c.data.dof.aperture_fstop=.25
    mesh('g',[(-1,-1,.03),(1,-1,.03),(1,1,.03),(-1,1,.03)],[(0,1,2,3)],mat('gls',(0,0,0),.06,0,coat=1,alpha=.1),None,False); light('AREA',(-1.6,1.4,1.2),6,(.4,.7,1),1,(0,0,0))
    def u(f): t=f/n; p=ez((.15,-.75,2.0),(.62,-.18,1.05),t); tg=ez((.15,.05,0),(.66,.05,0),t); look(c,p,tg,roll=-4+4*t); c.data.dof.focus_distance=(p-tg).length; key(c,f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    return u
@shot('B3',4.5)
def _(c,n):
    night(1.6,(40,0,180)); moon((0,.52,.85),20000,4300,2.6); D=sil(5,2.2); W=[]; r=np.random.default_rng(4)
    for i in range(13): p=Vector((r.uniform(-420,420),r.uniform(120,560),r.uniform(260,640))); W.append((wisp(p,r.uniform(260,520),i%4,(.6,.74,1),.5,.62),p))
    c.data.lens=55; dr=Vector((0,.52,.85)).normalized()
    def u(f):
        t=f/n; formation(D,f,Vector(dr*430)+Vector((-105+200*t,0,0)),0,1.); look(c,(0,0,2),dr*430+Vector((0,-8+16*t,0))); key(c,f)
        for o,p in W: o.location=p+Vector((-f*.55,0,0)); o.keyframe_insert('location',frame=f)
    return u
shot('B4',2.5)(room_cam(lambda t:(ez((-2.3,2.5,1.5),(-1.9,1.5,1.42),t),ez((3,-.9,1.5),(3,-.7,1.55),t)),38,seq='wallB',off=10,dof=(3.4,1.6)))
@shot('B5',4.)
def _(c,n):
    s=Sky(seed=5,speed=-200,mrot=(70,0,0),moonon=False,wn=20,wspan=(-700,260),wy=(-160,160),wz=(-70,60),ww=(110,300),axis=(-1,0,0),walpha=.62); D=sil(5,2.1); c.data.lens=60; done(d=4200)
    N=[]
    for d in D:
        for y,cl,nm in((2.55,(1,.03,.02),'bcnR'),(-2.55,(.03,1,.12),'bcnG')): b=beacon((0,0,0),cl,.05,nm); b.parent=d; b.location=(-.4,y,0); N.append(b)
    def u(f): t=f/n; s.upd(f); formation(D,f,(-250+210*t,0,0),0,1.3); look(c,(0,-5+6*t,-7+4*t),(-200,0,2)); key(c,f)
    return u
def pkfield(town=True,seed=3,base=False):
    g=mat('pkdirt',(.135,.112,.075),.95,noise=.45,nscale=.05,bump=.5); strip(-6000,6000,-6000,6000,-.03,g); strip(-34,34,-26,26,0,mat('concpk',(.11,.103,.088),.8,noise=.25,nscale=.3,bump=.2)); r=np.random.default_rng(seed); trees([(x,y) for x,y in zip(r.uniform(-500,500,170),r.uniform(-420,520,170)) if abs(x)>42 or abs(y)>38],'round',seed)
    if town: pk_town(0,430,26,14,seed,.4,17); pk_town(330,120,10,14,seed+1,.35,17,False)
    w=mat('pkwall',(.42,.37,.28),.9,noise=.2)
    for s in(1,-1): box('bw',(0,s*48,1.2),(130,.3,2.4),w); box('bw',(s*65,0,1.2),(.3,96,2.4),w)
def hq9_site():
    m=mat('pksand',(.36,.30,.185),.78,noise=.4,nscale=.5); T=[]; P=[]
    for i,(x,y,yw) in enumerate(((-14,8,25),(10,14,-15),(18,-9,200))): t,p=s400_launcher(m,f'HQ9_{i}',True); place(t,(x,y,0),yw); T.append(t); P.append(p)
    R,tu=s400_radar(m,'HT233',True); place(R,(-6,-10,0),160); box('ctl',(-26,-10,1.6),(7,2.8,2.6),m,None,.05); box('ctl2',(-26,-15,1.6),(7,2.8,2.6),m,None,.05)
    signboard('sg_pk',29,-20,0,math.pi/2*0+math.pi/2+math.pi,4.2,1.8,1.3); return T,P,R,tu
@shot('B6',3.)
def _(c,n):
    night(1.8,(58,0,215),1.3); pkfield(); T,P,R,tu=hq9_site(); mast(-30,20,11,26000,tgt=(-6,-4,0)); light('AREA',(14,-34,9),5200,(1,.80,.55),5,(2,0,4)); c.data.lens=23; b=beacon((-26,-10,3.2)); L=light('POINT',(-26,-10,3.8),0,(1,.05,.02),.2); done(HZN,900)
    def u(f):
        t=f/n; tu.rotation_euler=(0,0,-.5+1.3*t); tu.keyframe_insert('rotation_euler',frame=f)
        for p in P: p.rotation_euler=(0,-math.radians(88*smooth(.0,1.25,t)),0); p.keyframe_insert('rotation_euler',frame=f)
        L.data.energy=700*max(0,math.sin(f*.5)); L.data.keyframe_insert('energy',frame=f); look(c,ez((4,-27,1.1),(1,-28.5,1.9),t)+shake(f,.01,.5),ez((13,0,5.4),(12.5,0,6.8),t)); key(c,f)
    return u
@shot('B7',4.,True)
def _(c,n):
    s=Sky(seed=8,z=-330,speed=210,mrot=(56,0,150),md=(1,.25,.24),msize=2600,wn=20,wspan=(-60,1000),wy=(-120,120),wz=(-60,10),ww=(80,240)); D=sil(5,2.1); c.data.lens=36; done(d=5200)
    def u(f): t=f/n; s.upd(f); formation(D,f,(10*t,0,0),0,1.2); look(c,ez((-108,-20,34),(-88,16,21),t),(40,0,-8+5*t)); key(c,f)
    return u
# ===== C. REVEAL =============================================================
shot('C1',3.5)(room_cam(lambda t:(ez((-3.6,-.9,1.9),(-1.9,-.5,1.75),t),ez((12,.0,3.6),(12,0,3.9),t)),28,'red','wallR',10))
@shot('C2',2.5)
def _(c,n):
    im=seq_img('ppiC',lambda f:f); mesh('s',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],image_mat('w',im,2.6),None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); world((0,0,0)); c.data.lens=50
    def u(f): t=f/n; look(c,ez((.25,-.1,2.3),(.42,.0,.85),max(t,0)**1.6),ez((.25,0,0),(.42,.02,0),t),roll=6*t); key(c,f)
    return u
@shot('C3',7.)
def _(c,n):
    s=Sky(seed=2,z=-480,speed=150,mrot=(72,0,265),md=(-1,.18,.20),msize=2900,wn=24,wspan=(-60,1500),wy=(-240,60),wz=(-60,40),ww=(90,260),walpha=.5); d=decoy_jki(); c.data.lens=40; done(d=6200)
    k=light('AREA',(9,-13,8),0,(.82,.9,1.),7,(0,0,0)); k2=light('AREA',(-9,-6,5),0,(1,.72,.5),4,(0,0,0))
    def u(f):
        t=f/n; s.upd(f); place(d,(0,.06*math.sin(f*.05),.10*math.sin(f*.04)),0,1.5*math.sin(f*.03),4*math.sin(f*.035)); key(d,f)
        q=smooth(.05,.80,t); a=math.radians(-4-80*q); R=21-11.6*smooth(0,.78,t)-.5*t; p=Vector((R*math.cos(a),R*math.sin(a),-1.6+2.7*q)); look(c,p+shake(f,.006,.4),Vector((.25*q,0,.12))); key(c,f)
        g=smooth(.30,.62,t); k.data.energy=2600*g; k2.data.energy=900*g; k.data.keyframe_insert('energy',frame=f); k2.data.keyframe_insert('energy',frame=f)
    return u
@shot('C4',4.)
def _(c,n):
    s=Sky(seed=6,z=-480,speed=150,mrot=(66,0,120),md=(.6,1,.3),wn=14,wspan=(-30,1000),wy=(20,320),wz=(-60,60)); d=decoy_jki(); c.data.lens=48; light('AREA',(6,-9,6),1500,(.82,.9,1),5,(1,0,0)); light('AREA',(-4,-6,-3),260,(1,.7,.5),3,(0,0,0)); done(d=6200)
    def u(f): t=f/n; s.upd(f); place(d,(0,0,.08*math.sin(f*.05)),0,1.0*math.sin(f*.03),-5+3*math.sin(f*.03)); key(d,f); look(c,ez((5.2,-3.6,1.25),(-2.2,-4.4,1.5),t)+shake(f,.005,.4),ez((1.9,0,.05),(-1.35,0,.22),t)); key(c,f)
    return u
@shot('C5',4.)
def _(c,n):
    im=seq_img('sites',lambda f:f+14); mesh('s',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],image_mat('w',im,2.3),None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); world((0,0,0)); c.data.lens=50; c.data.dof.use_dof=True; c.data.dof.aperture_fstop=.35
    def u(f): t=f/n; p=ez((-.45,-.95,1.7),(-.05,-.5,2.75),t); tg=ez((-.1,0,0),(0,.02,0),t); look(c,p,tg,roll=5-5*t); c.data.dof.focus_distance=(p-tg).length; key(c,f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    return u
shot('C6',4.)(room_cam(lambda t:(ez((-1.4,.9,1.65),(-7.2,.6,5.4),t),ez((9,.1,2.9),(9,0,2.8),t)),25,'red','wallR',110,wsp=.5))
# ===== D. INDIAN AIR FORCE RUNWAY ===========================================
CREW=[]
def crew(x,y,yaw,kind='crew'):
    J=person(mat('iafb',(.075,.10,.17),.9,noise=.12),head='defender',vest=mat('hiv',(.75,.30,.02),.7),name='crew') if kind=='crew' else person(mat('gsuit',(.10,.13,.07),.9,noise=.12),head='pilot',vest=mat('gvest',(.05,.065,.04),.85),name='pilot'); J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,math.radians(yaw)); J['shL'].rotation_euler=(.1,0,0); J['shR'].rotation_euler=(-.1,0,0); return J
def iaf(l=1.):
    dawn(l); airbase('in'); signboard('sg_iaf',-62,236,0,math.pi/2,16,4.4,3.5)
def tug(x,y,yaw):
    e=empty('tug',None,(x,y,0)); e.rotation_euler=(0,0,math.radians(yaw)); m=mat('tugy',(.62,.42,.04),.5,noise=.15); d=mat('chas',(.02,.02,.018),.8); box('t',(0,0,.85),(4.2,1.9,.75),m,e,.08); box('cab',(-.6,0,1.65),(1.5,1.7,1.0),mat('vglass',(.01,.014,.018),.05,0,coat=1),e,.06); box('rf',(-.6,0,2.2),(1.7,1.8,.1),m,e,.03); [wheel(e,a,s*.8,.45,.34) for a in(-1.4,1.4) for s in(1,-1)]; b=beacon((0,0,0),(1,.5,.03),.10,'bcnA'); b.parent=e; b.location=(-.6,0,2.35)
@shot('D1',3.)
def _(c,n):
    iaf(); c.data.lens=26
    for i,x in enumerate((-216,-144,-72,0,72,144)):
        a,_=(rafale if i%2 else su30)(f'P{i}'); place(a,(x,196,a['ground']),-90)
        crew(x+4,186,90); crew(x-6,192,20)
    tug(-36,182,30); tug(108,184,-60); done(HZD,4200)
    def u(f): t=f/n; look(c,ez((-206,146,5),(-178,152,20),t),ez((-72,196,6),(-50,192,3),t)); key(c,f)
    return u
@shot('D2',2.5)
def _(c,n):
    iaf(.9); a,_=rafale('Rafale'); place(a,(0,196,2.05),-90); set_burn(a,.05); c.data.lens=40; crew(3.6,198,200); crew(-4.5,190,20); light('AREA',(6,183,6),1600,(1,.82,.6),4,(0,190,2)); cp=[o for o in group_children(a) if o.name.startswith('canopy')]; done(HZD,4200)
    def u(f): t=f/n; look(c,ez((4.6,181.8,1.35),(3.4,184.6,3.1),t)+shake(f,.006,.5),ez((.2,190,2.3),(0,192.5,2.9),t)); key(c,f)
    return u
@shot('D3',2.5)
def _(c,n):
    iaf(.9); b,_=su30('Su30',brahmos_on=True); place(b,(0,200,2.55),-90); P=[crew(-1.5,176,82,'pilot'),crew(.6,175.2,86,'pilot')]; J=crew(6,188,200); light('AREA',(-8,180,7),2600,(1,.8,.58),4,(0,190,2)); c.data.lens=30; done(HZD,4200)
    def u(f):
        t=f/24
        for i,p in enumerate(P): walk(p,t*5.6+i*.5); p['root'].location.y=(176-i*.8)+1.45*t; key_person(p,f)
        look(c,ez((-.9,170.6,.75),(-.5,173.6,1.25),f/n)+shake(f,.01,.6),(0,192,3.2)); key(c,f)
    return u
@shot('D4',2.)
def _(c,n):
    iaf(.8); b,_=su30('Su30'); place(b,(0,200,2.55),-90); c.data.lens=48; L=light('POINT',(0,214,2.4),0,(1,.42,.14),.6); done(HZD,4200)
    def u(f):
        t=f/n; p=smooth(.12,.85,t); nt=MATS['core_Su30'].node_tree.nodes['Emission'].inputs[1]; nt.default_value=2+70*p*(1+.05*math.sin(f*2.1)); nt.keyframe_insert('default_value',frame=f); L.data.energy=2600*p+150; L.data.keyframe_insert('energy',frame=f); look(c,ez((3.8,219.5,1.5),(2.2,217.6,1.9),t)+shake(f,.004+.012*p,1.2),(0,210,2.45)); key(c,f)
    return u
def spin(W,dist,f,rs):
    for (g,w),r in zip(W,rs): w.rotation_euler=(0,dist/r,0); w.keyframe_insert('rotation_euler',frame=f)
@shot('D5',2.5)
def _(c,n):
    iaf(.95); b,W=su30('Su30',brahmos_on=True); set_burn(b,.10); c.data.lens=46; r,W2=rafale('Rafale'); set_burn(r,.1); L=light('SPOT',(0,0,0),9000,(1,.92,.78),.15,spot=38); L.parent=b; L.location=(3.8,0,-1.5); L.rotation_euler=(math.radians(0),math.radians(-84),0); disc('ll',(3.95,0,-1.5),(1,0,0),.12,emis('nohaze_ll',(1,.95,.85),220),b); done(HZD,4200)
    def u(f): t=f/24; x=-40+9*t; place(b,(x,95,2.55+.015*math.sin(f*.7))); key(b,f); place(r,(x-42,95,2.05+.012*math.sin(f*.8+1))); key(r,f); spin(W,9*t,f,(.34,.52,.52)); spin(W2,9*t,f,(.29,.4,.4)); look(c,ez((-3,87.5,.75),(1,86.6,.95),f/n)+shake(f,.008,.8),(x+3,95,3.0)); key(c,f)
    return u
@shot('D6',1.25,True)
def _(c,n):
    iaf(1.); a,W=rafale('Rafale'); set_burn(a,.8); c.data.lens=32; done(HZD,4200)
    def u(f): t=f/24; x=-900+46*t+9*t*t; place(a,(x,0,2.05+.01*math.sin(f*2.3)),0,.0); key(a,f); spin(W,46*t+9*t*t,f,(.29,.4,.4)); look(c,Vector((x+1.4,-4.6,.55))+shake(f,.015,1.8),(x-1.6,0,.95)); key(c,f)
    return u
def retract(W,k,f,main=95):
    for i,(g,w) in enumerate(W): g.rotation_euler=(0,math.radians(100*k)*(1 if i==0 else 1),0); g.scale=(1-.0*k,)*3 if k<.98 else (.001,)*3; key(g,f,True)
@shot('D7',3.75,True)
def _(c,n):
    iaf(1.); a,W=rafale('Rafale'); set_burn(a,1.,7); c.data.lens=27; L=light('POINT',(-9.8,0,0),16000,(1,.42,.14),.7,parent=a); done(HZD,4200)
    def u(f):
        t=f/24; x=-760+62*t+5.5*t*t; rot=11.5*smooth(1.0,2.0,t); h=0 if t<1.75 else 3.6*(t-1.75)**2.0; piv=2.0*math.sin(math.radians(rot)); place(a,(x,0,2.05+piv*.95+h),0,rot,0); key(a,f); spin(W,62*t,f,(.29,.4,.4))
        p=Vector((x+15-7*smooth(.3,3.6,t),-21+5*smooth(0,3.6,t),1.5+.5*t)); look(c,p+shake(f,.02,1.6),(x+.6,0,2.7+piv+h*.96)); key(c,f)
    return u
@shot('D8',3.,True)
def _(c,n):
    iaf(1.); b,W=su30('Su30',brahmos_on=True); set_burn(b,1.,9); c.data.lens=28; L=light('POINT',(-12.5,0,0),26000,(1,.42,.14),.8,parent=b); done(HZD,4200)
    def u(f):
        t=f/24; x=-150+84*t+4*t*t; h=1.5+5.5*t+4.2*t*t; pi=9+9*smooth(0,2.4,t); place(b,(x,0,2.55+h),0,pi,2*math.sin(t*2)); key(b,f); retract(W,smooth(.5,2.0,t),f); tg=Vector((x,0,2.55+h)); look(c,Vector((0,-9.5,1.3))+shake(f,.03+.10*math.exp(-((t-1.7)/.35)**2),2.),tg); key(c,f)
    return u
# ===== E. BRAHMOS ============================================================
@shot('E1',3.5)
def _(c,n):
    s=Sky(seed=9,z=-420,speed=230,mrot=(60,0,140),md=(1,.5,.32),msize=2300,wn=18,wspan=(-60,1100),wy=(-60,320),wz=(-90,30),ww=(90,260)); b,_=su30('Su30',False,brahmos_on=True); r,_=rafale('Rafale',False); set_burn(b,.35,4); set_burn(r,.35,3); light('AREA',(20,-45,28),30000,(.72,.84,1),18,(0,0,0)); c.data.lens=29; done(d=6000)
    def u(f): t=f/n; s.upd(f); place(b,(.6*math.sin(f*.03),0,.5*math.sin(f*.04)),0,2,3*math.sin(f*.03)-3); key(b,f); place(r,(-13+2*t,17,5+.5*math.sin(f*.05+1)),0,2,4*math.sin(f*.028+1)-3); key(r,f); look(c,ez((26,-19,-3.4),(13,-27,4.5),t),ez((0,3,1),(-3,6,1.6),t)); key(c,f)
    return u
@shot('E2',3.5,True)
def _(c,n):
    s=Sky(seed=9,z=-420,speed=230,mrot=(60,0,140),md=(1,.6,.30),msize=2300,wn=16,wspan=(-60,1100),wy=(20,320),wz=(-90,30),ww=(90,260)); b,_=su30('Su30',False); set_burn(b,.35,4); m=brahmos(); bm_burn(0); light('AREA',(12,-26,-14),16000,(.72,.84,1),12,(0,0,-2)); light('AREA',(16,-30,18),12000,(.72,.84,1),12,(0,0,0)); FL=light('POINT',(0,0,0),0,(1,.5,.18),.6); c.data.lens=36; done(d=6000); C=[MATS['core_bm'].node_tree.nodes['Emission'].inputs[1],MATS['flame_bm'].node_tree.nodes['POWER'].inputs[1]]
    def u(f):
        t=f/24; s.upd(f); place(b,(0,0,1.8*smooth(1.0,3.2,t)),0,2,-2); key(b,f); td=max(0,t-.7); drop=1.05+ .5*7.5*min(td,.95)**2+ (7.1*(td-.95)*math.exp(-(td-.95)*1.2) if td>.95 else 0); ig=max(0,t-1.75); x=-2.1+(-.9*td*td if ig==0 else -.9*1.05**2+26*ig*ig); place(m,(x,0,-drop),0,2-5*smooth(.7,1.6,t)+7*smooth(1.8,2.8,t)); key(m,f); p=smooth(0,.25,ig)
        C[0].default_value=70*p; C[1].default_value=34*p*(1+.1*math.sin(f*3)); [q.keyframe_insert('default_value',frame=f) for q in C]; FL.location=(x-6,0,-drop); FL.data.energy=9000*p; key(FL,f); FL.data.keyframe_insert('energy',frame=f)
        mp=Vector((min(x,60),0,-drop)); look(c,ez((13,-15,-7.0),(12,-17.5,-6.4),f/n)+shake(f,.012,1.),ez((-1,0,-1.6),(1,0,-2.4),f/n).lerp(mp,.72*smooth(.8,1.9,t))); key(c,f)
    return u
@shot('E3',3.,True)
def _(c,n):
    s=Sky(seed=12,z=-260,speed=620,mrot=(58,0,150),md=(1,.35,.22),msize=2500,wn=26,wspan=(-40,2200),wy=(-60,160),wz=(-60,20),ww=(70,220)); m=brahmos(); bm_burn(1.3); light('AREA',(6,-16,8),4200,(.75,.86,1),8,(0,0,0)); light('POINT',(-7,0,0),2600,(1,.5,.18),.5); c.data.lens=29; done(d=5200)
    def u(f): t=f/n; s.upd(f); place(m,(0,.1*math.sin(f*.2),.12*math.sin(f*.17)),0,.4*math.sin(f*.1),6*math.sin(f*.05)); key(m,f); look(c,ez((9.5,-5.2,.6),(-14,-6.5,2.4),smooth(0,1,t))+shake(f,.014,1.9),ez((1.6,0,0),(-2.4,0,.1),t)); key(c,f)
    return u
def pok(st=1.6,seed=21):
    night(st,(56,0,210),1.35); o,h=mountains(seed=seed,hmax=1050,valley=520,snow=1700,green=(.05,.055,.026)); r=np.random.default_rng(3); T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-700,1500,1500),r.uniform(-900,900,1500))]; trees([p for p in T if abs(p[1])>110 or abs(p[0])>170][:1100],'conifer',2,smin=.6,smax=1.1); return h
def compound(h,x0,y0):
    z=float(h(x0,y0)[0])-.3; w=mat('pkh1',(.42,.36,.27),.9,noise=.2,nscale=.4); g=mat('tin',(.17,.18,.19),.5,.5,noise=.2); d=mat('concpk',(.11,.103,.088),.8,noise=.25,nscale=.3,bump=.2); strip(x0-62,x0+62,y0-44,y0+44,z+.35,d)
    for (a,b,l,q,hh) in((-34,18,34,15,8),(12,20,40,16,9),(-30,-20,26,13,7),(20,-18,30,14,6.5)):
        box('sh',(x0+a,y0+b,z+hh/2),(l,q,hh),w); V=[(x0+a-l/2-.6,y0+b-q/2-.6,z+hh),(x0+a+l/2+.6,y0+b-q/2-.6,z+hh),(x0+a+l/2+.6,y0+b+q/2+.6,z+hh),(x0+a-l/2-.6,y0+b+q/2+.6,z+hh),(x0+a-l/2-.6,y0+b,z+hh+2.4),(x0+a+l/2+.6,y0+b,z+hh+2.4)]; mesh('rf',V,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],g,None,False)
        merged('w',[[(x0+a-l/2+3+4*k,y0+b-q/2-.05,z+2),(x0+a-l/2+4.6+4*k,y0+b-q/2-.05,z+2),(x0+a-l/2+4.6+4*k,y0+b-q/2-.05,z+3.4),(x0+a-l/2+3+4*k,y0+b-q/2-.05,z+3.4)] for k in range(int(l/4)-1) if k%2==0],emis('winw',(1,.75,.42),3))
    for s in(1,-1): box('bw',(x0,y0+s*44,z+1.6),(124,.4,3.2),w); box('bw',(x0+s*62,y0,z+1.6),(.4,88,3.2),w)
    for a,b in((-58,-40),(58,-40),(58,40)): box('gt',(x0+a,y0+b,z+4),(3.4,3.4,8),w); light('POINT',(x0+a,y0+b,z+9),2200,(1,.8,.5),.3)
    return z
@shot('E4',2.5,True)
def _(c,n):
    h=pok(2.4,33); m=brahmos(); bm_burn(1.3); L=light('POINT',(0,0,0),5200,(1,.5,.18),.5); K=light('AREA',(0,0,0),5200,(.75,.86,1),8); c.data.lens=30; done(HZN,2600)
    def u(f): t=f/24; x=-520+300*t; z=66-3*t; place(m,(x,0,z),0,-1.5,5*math.sin(t*3)); key(m,f); L.location=(x-7,0,z); key(L,f); K.location=(x-4,-13,z+8); K.rotation_euler=(math.radians(58),0,0); key(K,f); look(c,Vector((x-15+3*t,-5.0,z+3.4))+shake(f,.03,1.9),(x+7,1.2,z+.2)); key(c,f)
    return u
def streak(name='Mi'):
    e=empty(name); cyl('mb',(-3.5,0,0),(3.5,0,0),.35,.2,mat('bm_white',(.72,.72,.70),.35),e); rocket_flame(e,-3.5,.5,22,name,1.2); return e
@shot('E5',3.5,True)
def _(c,n):
    h=pok(1.8); z=compound(h,0,0); c.data.lens=32; M=[streak('Mi1'),streak('Mi2')]; H=[(12,14,z+4,20),(-32,14,z+3,37),(18,-20,z+2,50)]
    for i,(x,y,q,f0) in enumerate(H): fx('blast1' if i%2 else 'blast2',(x,y-6,q-3),62-8*i,f0,1.05,7.5,flip=i==1)
    fx('plume',(12,18,z+6),70,46,1.,4.5); done(HZN,2400)
    def u(f):
        for i,m in enumerate(M):
            x,y,q,f0=H[i]; dt=(f0-f)/24; place(m,(x-330*max(dt,0) if dt>=0 else 0,y+30*max(dt,0),q+95*dt if dt>=0 else -400),0,-16); key(m,f)
        k=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in H); look(c,ez((-28,-185,z+40),(-20,-172,z+36),f/n)+shake(f,.03+.55*k,2.2),ez((0,0,z+22),(0,0,z+28),f/n)); key(c,f)
    return u
@shot('E6',3.)
def _(c,n):
    h=pok(1.8); z=compound(h,0,0); c.data.lens=30
    for i,(x,y,s) in enumerate(((12,14,84),(-32,14,66),(18,-20,58),(-28,-22,40))): fx('plume',(x,y,z+2),s,-20-17*i,1.,4.5,True,i%2==1); light('POINT',(x,y-6,z+7),60000,(1,.42,.12),4)
    done(HZN,2600)
    def u(f): t=f/n; look(c,ez((-120,-150,z+34),(-150,-190,z+78),t),ez((0,0,z+34),(0,10,z+38),t)); key(c,f)
    return u
# ===== F. RETALIATION ========================================================
@shot('F1',3.)
def _(c,n):
    night(2.0,(60,0,20),1.2); o,h=mountains(seed=7,hmax=1500,valley=700,snow=1000); D=[drone(f'd{i}') for i in range(15)]; r=np.random.default_rng(8); P=[Vector((r.uniform(55,210),r.uniform(-26,26),r.uniform(-22,30))) for _ in D]; P[0]=Vector((34,-5,3)); P[1]=Vector((52,9,-4)); light('AREA',(-10,-20,440),42000,(.7,.82,1),16,(45,0,400)); c.data.lens=42; done(HZN,4200)
    def u(f):
        t=f/24
        for i,d in enumerate(D):
            q=P[i]; place(d,(q.x-13*t,q.y+.8*math.sin(f*.05+i),400+q.z+.7*math.sin(f*.06+i*2)),180,-2,5*math.sin(f*.05+i)); d.scale=(1.6,)*3; key(d,f)
        look(c,(-10,0,398+shake(f,.05,.7).z),(60,0,404)); key(c,f)
    return u
def kash_base(seed=3,s=1.9,rot=(58,0,150)):
    night(s,rot,1.4); o,h=mountains(seed=seed,hmax=1900,valley=950,snow=820); r=np.random.default_rng(1); return h,r
INM=lambda:mat('ingreen',(.075,.085,.04),.75,noise=.45,nscale=.6)
def in_post(h,r,x0=0,y0=0,houses=True):
    z=float(h(x0,y0)[0]); g=mat('kgr',(.045,.055,.022),.95,noise=.5,nscale=.15,bump=.6); strip(x0-240,x0+240,y0-200,y0+200,z+.9,g); strip(x0-30,x0+30,y0-22,y0+24,z+.95,mat('dirt',(.07,.058,.042),.95,noise=.4,nscale=.2,bump=.5)); z+=.95
    sb=mat('sandbag',(.24,.20,.13),.95,noise=.25,nscale=3)
    for a in range(-9,10):
        for k in range(4): o=box('sb',(x0+a*.72+(.36 if k%2 else 0),y0-15,z+.14+.25*k),(.70,.40,.26),sb,None,.10)
    T=[(x,y,z-.2) for x,y in zip(r.uniform(-235,235,420),r.uniform(-190,195,420)) if (abs(x-x0)>40 or abs(y-y0)>34) and not(y<y0-10 and abs(x)<60)]; trees(T,'conifer',3)
    if houses:
        for i in range(16): x,y=r.uniform(-160,160),r.uniform(70,180); kashmir_house(x0+x,y0+y,z,r.uniform(-.4,.4),r)
    return z
@shot('F2',3.5)
def _(c,n):
    h,r=kash_base(); z=in_post(h,r); m=INM(); t,_=s400_radar(m); place(t,(16,10,z),200); box('bk',(-13,12,z+1.7),(13,6,3.4),mat('bk',(.17,.18,.11),.85,noise=.3),None,.1); signboard('sg_in',-9,8.6,z,math.pi/2,3.0,1.4,1.0); signboard('sg_road',12,-10,z,math.pi/2,2.8,2.8,1.4); S=[soldier_in(f'j{i}') for i in range(5)]; L=light('POINT',(-13,8.5,z+5),0,(1,.05,.02),.25); beacon((0,0,0)).location=(-13,9.2,z+3.7); light('SPOT',(-18,-4,z+9),16000,(1,.85,.62),.4,(0,2,z),spot=100); c.data.lens=30; done(HZN,3600)
    def u(f):
        t=f/24
        for i,J in enumerate(S): walk(J,t*9.2+i*1.3,True); J['root'].location=(-12+i*2.3+3.9*t,-3+1.9*(i%3),z); J['root'].rotation_euler=(0,0,.10*(i%2)); key_person(J,f)
        L.data.energy=2600*max(0,math.sin(f*.42)); L.data.keyframe_insert('energy',frame=f); look(c,ez((3,-13.4,z+1.35),(7,-13.6,z+1.7),f/n)+shake(f,.022,1.1),ez((-2,4,z+3.6),(4,4,z+4.0),f/n)); key(c,f)
    return u
shot('F3',3.5)(room_cam(lambda t:(ez((-2.6,-1.4,1.75),(-1.6,-.7,1.7),t),ez((12,.2,3.4),(12,0,3.7),t)),28,'red','wallI',0,'hi'))
@shot('F4',4.)
def _(c,n):
    h,r=kash_base(3,2.6,(56,0,140)); H=[]
    for i in range(46): x,y=r.uniform(-250,900),r.uniform(-140,330); kashmir_house(x,y,float(h(x,y)[0]),r.uniform(0,3),r)
    T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-900,2200,1500),r.uniform(-900,900,1500))]; trees(T,'conifer',2); road([(x,-60+50*math.sin(x/190)) for x in range(-900,2000,20)],hf=h,z=1.); c.data.lens=30
    E=[(1500,500,900,14),(2100,-250,1150,30),(1750,150,1040,47),(1300,-420,820,62),(1900,420,1250,76)]
    for i,(x,y,z,f0) in enumerate(E): fx('air',(x,y,z),360,f0,1.4,8,flip=i%2==0)
    done((.05,.075,.14),6500,1500)
    def u(f): t=f/n; look(c,ez((-900,-210,250),(-820,-190,330),t),ez((700,40,420),(700,40,470),t)); key(c,f)
    return u
# ===== G. AIR DEFENCE ========================================================
def plains(seed=5,mrot=(58,0,205),s=1.9):
    night(s,mrot,1.5); strip(-6000,6000,-6000,6000,-.03,mat('pbgr',(.075,.085,.035),.95,noise=.5,nscale=.06,bump=.6)); strip(-60,60,-45,45,0,mat('dirt',(.07,.058,.042),.95,noise=.4,nscale=.2,bump=.5)); r=np.random.default_rng(seed); trees([(x,y) for x,y in zip(r.uniform(-420,420,240),r.uniform(-320,520,240)) if abs(x)>66 or abs(y)>50],'round',seed)
def s400_site(el=1.):
    m=INM(); L=[]
    for i,(x,y,yw) in enumerate(((0,0,-60),(17,11,-60),(-17,13,-60))): t,p=s400_launcher(m,f'S400_{i}'); place(t,(x,y,0),yw); p.rotation_euler=(0,-math.radians(88*el),0); L.append((t,p))
    R,tu=s400_radar(m); place(R,(-34,2,0),-70); return L,R,tu
@shot('G1',3.5)
def _(c,n):
    plains(); L,R,tu=s400_site(0); S=[soldier_in(f'j{i}') for i in range(3)]; [J['root'].__setattr__('location',p) for J,p in zip(S,((6.2,-5.6,0),(8.9,.6,0),(-3,-9,0)))]; [J['root'].__setattr__('rotation_euler',(0,0,a)) for J,a in zip(S,(1.9,1.2,2.6))]; light('AREA',(16,-20,8),5200,(1,.84,.62),5,(0,0,4)); c.data.lens=26; done(HZN,1500)
    def u(f):
        t=f/n; [ (p.__setattr__('rotation_euler',(0,-math.radians(88*smooth(-.15,.92,t)),0)),p.keyframe_insert('rotation_euler',frame=f)) for _,p in L]; look(c,ez((16,-6.5,.9),(14.5,-9.5,3.2),t)+shake(f,.008,.5),ez((-1,1,3.6),(-2,3,6.6),t)); key(c,f)
    return u
@shot('G2',2.5)
def _(c,n):
    plains(); L,R,tu=s400_site(1); light('AREA',(-22,-16,7),3600,(1,.84,.62),4,(-34,2,4)); J=soldier_in(); J['root'].location=(-29.6,-5.6,0); J['root'].rotation_euler=(0,0,1.7); c.data.lens=34; done(HZN,1500)
    def u(f): t=f/n; tu.rotation_euler=(0,0,-.35+.75*t); tu.keyframe_insert('rotation_euler',frame=f); look(c,ez((-21.5,-9,1.25),(-23,-11,2.2),t)+shake(f,.008,.5),ez((-34,0,4.6),(-33.5,1,5.4),t)); key(c,f)
    return u
def trail(n,name,size=7.,kind='air',st=4.5,idx=40):
    """Static smoke puffs revealed along a flight path."""
    out=[]; im=bpy.data.images.load(f'{TEX}/{kind}/{idx:03d}.png'); m=image_mat('fxtr_'+name,im,st,True); nt=m.node_tree; nt.nodes['FADE'].inputs[1].default_value=.75
    for i in range(n): o=card('tr',size*132/168,size,m); o.visible_shadow=False; q=o.constraints.new('TRACK_TO'); q.target=bpy.context.scene.camera; q.track_axis='TRACK_Z'; q.up_axis='UP_Y'; out.append(o)
    return out
def do_trail(T,path,f,f0,per=1.,grow=.05,s0=.35):
    """path(frame)->Vector; puff i born at frame f0+i/per"""
    for i,o in enumerate(T):
        b=f0+i/per; a=f-b
        if a<0: o.location=(0,0,-900); o.scale=(.001,)*3
        else: p=path(b); o.location=p+Vector((.012*a*math.sin(i*2.1),0,.006*a)); k=min(1.7,s0+grow*a)*(1+.25*math.sin(i*1.7)); o.scale=(k*(1 if i%2 else -1),k,k)
        o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f)
@shot('G3',3.5,True)
def _(c,n):
    plains(); L,R,tu=s400_site(1); light('AREA',(16,-20,8),4200,(1,.84,.62),5,(0,0,4)); c.data.lens=25; m=s400_missile(); SUBJ['m']=m; rocket_flame(m,-3.75,.34,7,'48'); FP=MATS['flame_48'].node_tree.nodes['POWER'].inputs[1]; G=light('POINT',(0,0,0),0,(1,.55,.22),1.2); bpy.context.view_layer.update(); mu=L[0][1].matrix_world@Vector((4,.55,.55)); base=Vector((mu.x,mu.y,4.6)); fx('launch',(base.x,base.y-2,9),9,8,1.6,3.); T=trail(135,'a',7.5); 
    def pth(f):
        t=max(0,f-8)/24; h=26*(1-math.exp(-t*2.4)) if t<.85 else 26*(1-math.exp(-.85*2.4))+22*(t-.85)+62*(t-.85)**2; return base+Vector((0,.0,h))+Vector((0,1,0))*(12*max(0,t-1.0)**2)
    ig=8+.85*24; done(HZN,1500)
    def u(f):
        p=pth(f); q=(pth(f+.5)-pth(f-.5)); q=q if q.length>1e-4 else Vector((0,0,1)); m.location=p; m.rotation_euler=q.to_track_quat('X','Z').to_euler(); key(m,f); k=smooth(ig,ig+3,f); FP.default_value=60*k; FP.keyframe_insert('default_value',frame=f); G.location=p-Vector((0,0,7)); G.data.energy=420000*k; key(G,f); G.data.keyframe_insert('energy',frame=f); do_trail(T,lambda b:pth(b)-Vector((0,0,5)),f,ig,2.3)
        look(c,Vector((13,-25,1.5))+shake(f,.01+.07*k,1.8),Vector((base.x*.6,base.y,9)).lerp(p,smooth(14,46,f)*.93)); key(c,f)
    return u
def akash_site(h,r):
    z=in_post(h,r); m=INM(); A=[]
    for i,(x,y,yw) in enumerate(((0,0,-55),(15,8,-55))): a=akash_launcher(m,f'Ak{i}'); place(a[0],(x,y,z),yw); a[2].rotation_euler=(0,-.12,0); A.append(a)
    return z,A
@shot('G4',3.)
def _(c,n):
    h,r=kash_base(3,2.1,(56,0,215)); z,A=akash_site(h,r); S=[soldier_in(f'j{i}') for i in range(3)]; [J['root'].__setattr__('location',(x,y,z)) for J,(x,y) in zip(S,((3.2,-5.2),(-9,2),(-6,-5)))]; [J['root'].__setattr__('rotation_euler',(0,0,a)) for J,a in zip(S,(2.0,.6,2.6))]; light('AREA',(12,-15,z+7),3400,(1,.84,.62),4,(0,0,z+2)); c.data.lens=28; done(HZN,4200)
    def u(f):
        t=f/n; 
        for a in A: a[1].rotation_euler=(0,0,-.5+.62*smooth(0,.8,t)); a[2].rotation_euler=(0,-.12-.62*smooth(.1,.95,t),0); a[1].keyframe_insert('rotation_euler',frame=f); a[2].keyframe_insert('rotation_euler',frame=f)
        look(c,ez((13.5,-5.5,z+.8),(12.2,-8,z+2.2),t)+shake(f,.008,.5),ez((-.5,0,z+3.0),(0,0,z+4.2),t)); key(c,f)
    return u
@shot('G5',2.5,True)
def _(c,n):
    h,r=kash_base(3,2.1,(56,0,215)); z,A=akash_site(h,r); a=A[0]; a[1].rotation_euler=(0,0,.12); a[2].rotation_euler=(0,-.74,0); bpy.context.view_layer.update(); M=a[3][1]; W=M.matrix_world.copy(); d=(W.to_3x3()@Vector((1,0,0))).normalized(); M.hide_render=True
    for q in group_children(M): q.hide_render=True
    m=akash_missile(None,'AkF'); SUBJ['m']=m; m.rotation_mode='QUATERNION'; m.rotation_quaternion=W.to_quaternion(); rocket_flame(m,-2.9,.26,6,'ak'); FP=MATS['flame_ak'].node_tree.nodes['POWER'].inputs[1]; G=light('POINT',(0,0,0),0,(1,.55,.22),.8); T=trail(110,'b',6.); p0=W.translation.copy(); fx('launch',p0-d*6+Vector((0,-1,-3.4)),11,10,1.7,3.2); light('AREA',(-12,-9,z+8),2400,(1,.84,.62),4,(0,0,z+2)); c.data.lens=24; done(HZN,4200)
    def pth(f): t=max(0,f-10)/24; return p0+d*(16*t+75*t*t)+Vector((0,0,-1.5*t*t))
    def u(f):
        p=pth(f); m.location=p; key(m,f); k=smooth(9,11,f); FP.default_value=60*k; FP.keyframe_insert('default_value',frame=f); G.location=p-d*5; G.data.energy=150000*k; key(G,f); G.data.keyframe_insert('energy',frame=f); do_trail(T,lambda b:pth(b)-d*4,f,11,2.3); look(c,Vector((-12,-13,z+1.5))+shake(f,.01+.09*k*math.exp(-(f-10)/20),2.),Vector((0,0,z+4.0)).lerp(p,smooth(12,40,f)*.85)); key(c,f)
    return u
@shot('G6',2.5)
def _(c,n):
    h,r=kash_base(7,2.4,(56,0,140)); c.data.lens=40; E=[(1500,260,1240,8),(1750,-160,1420,20),(1380,40,1050,33),(1850,300,1560,44)]; K=[]
    for i,(x,y,z,f0) in enumerate(E): fx('air',(x,y,z),330,f0,1.2,9,flip=i%2==0)
    for i,(x,y,z,f0) in enumerate(E[:4]): s=streak(f'It{i}'); s.scale=(1.6,)*3; K.append((s,Vector((x,y,z)),f0,Vector((-520,(-1)**i*120,-900))))
    done((.05,.075,.14),6500,1500)
    def u(f):
        for s,e,f0,d in K: a=(f0-f)/24; s.location=e+d*max(a,0)*1.1 if a>=0 else Vector((0,0,-900)); s.rotation_euler=(-d).to_track_quat('X','Z').to_euler(); key(s,f)
        look(c,ez((-500,-40,420),(-460,-40,440),f/n),(1000,60,1010)); key(c,f)
    return u
# ===== H. HQ-9 SITE ==========================================================
@shot('H1',3.)
def _(c,n):
    night(1.9,(58,0,215),1.3); pkfield(seed=6); T,P,R,tu=hq9_site(); [p.__setattr__('rotation_euler',(0,-math.radians(88),0)) for p in P]; mast(-30,20,11,26000,tgt=(-6,-4,0)); mast(36,22,11,20000,tgt=(12,4,0)); c.data.lens=26; done(HZN,1100)
    def u(f): t=f/n; tu.rotation_euler=(0,0,.3+.9*t); tu.keyframe_insert('rotation_euler',frame=f); look(c,ez((30,-42,7),(18,-45,15),t),ez((0,8,6),(0,8,6),t)); key(c,f)
    return u
def h_site():
    night(1.9,(58,0,215),1.3); pkfield(seed=6); T,P,R,tu=hq9_site(); [p.__setattr__('rotation_euler',(0,-math.radians(88),0)) for p in P]; tu.rotation_euler=(0,0,.8); return T,P,R,tu
@shot('H2',3.5,True)
def _(c,n):
    T,P,R,tu=h_site(); mast(-30,20,11,26000,tgt=(-6,-4,0)); c.data.lens=23; H=[(-6,-13,1,16),(12,10,1,34),(-14,4,1,46)]; M=[streak('Mi1'),streak('Mi2')]
    for i,(x,y,z,f0) in enumerate(H): fx('blast2' if i%2==0 else 'blast1',(x,y,z-1),36-4*i,f0,1.1,7.5,flip=i==1)
    fx('plume',(-6,-8,1),46,40,1.,4.5); db=[]; r=np.random.default_rng(5); d=mat('deb',(.03,.028,.025),.8)
    for i in range(90): o=box('db',(0,0,-50),tuple(r.uniform(.05,.42,3)*(1,1,.4)),d); v=Vector((r.normal(0,11),r.normal(-3,9),r.uniform(9,27))); db.append((o,v,H[i%3],r.uniform(-9,9,3)))
    done(HZN,1100)
    def u(f):
        for i,m in enumerate(M): x,y,z,f0=H[i]; a=(f0-f)/24; place(m,(x-300*a,y+40*a,z+150*a) if a>=0 else (0,0,-300),0,-27); key(m,f)
        for o,v,q,w in db:
            a=(f-q[3])/24
            if a>=0: hh=q[2]+v.z*a-4.9*a*a; o.location=(q[0]+v.x*a,q[1]+v.y*a,max(.1,hh)); o.rotation_euler=tuple(w*min(a,(v.z+math.sqrt(v.z**2+20))/9.8))
            else: o.location=(0,0,-50)
            key(o,f)
        for i,p in enumerate(P):
            f0=(46,34,999)[i]; k=smooth(f0+1,f0+16,f); p.rotation_euler=(.5*k,-math.radians(88-52*k),0); p.keyframe_insert('rotation_euler',frame=f)
        k=smooth(17,30,f); tu.rotation_euler=(.55*k,.35*k,.8); tu.keyframe_insert('rotation_euler',frame=f)
        s=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in H); look(c,ez((15,-45.5,3.2),(12,-44,3.6),f/n)+shake(f,.02+.32*s,2.2),ez((-1,0,12),(-1,0,14),f/n)); key(c,f)
    return u
@shot('H3',3.5)
def _(c,n):
    T,P,R,tu=h_site(); tu.rotation_euler=(.55,.35,.8); P[0].rotation_euler=(.5,-.63,0); P[1].rotation_euler=(.5,-.63,0); c.data.lens=30
    for m in('pksand','array9','cap9'):
        if m in MATS: MATS[m].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95
    for i,(x,y,s) in enumerate(((-6,-9,46),(11,13,52),(-15,7,40))): fx('plume',(x,y,1.5),s,-12-23*i,1.,4.8,True,i%2==1); light('POINT',(x,y-3,4),4200,(1,.42,.12),2)
    r=np.random.default_rng(5); d=mat('deb',(.03,.028,.025),.8); [box('db',(r.uniform(-30,30),r.uniform(-30,18),.15),tuple(r.uniform(.05,.5,3)*(1,1,.35)),d,None,0,tuple(r.uniform(0,3,3))) for _ in range(190)]; done((.06,.065,.10),900)
    def u(f): t=f/n; look(c,ez((15,-33,1.0),(8,-28,1.7),t)+shake(f,.01,.6),ez((-3,0,6.5),(-3,0,8),t)); key(c,f)
    return u
# ===== I. NUR KHAN ===========================================================
def nurkhan(dn=0.):
    world(zen=(.02,.04,.11),horizon=[(.30,.15,.08),(.16,.12,.14),(.06,.07,.13)],strength=1.); sun((82,0,70),1.1,(1,.55,.3)); sun((50,0,200),.8,(.6,.74,1)); airbase('pk'); pk_town(-100,700,62,22,3,.42,17); pk_town(900,-420,30,18,4,.4,17); pk_town(-500,-430,54,18,5,.4,17); road([(x,-155) for x in range(-1500,1501,30)],11); signboard('sg_rwp',-210,-146,0,math.pi/2,6,2.6,3.2)
    m=mat('c130',(.27,.28,.28),.6,noise=.1)
    for x in(-110,60,190):
        e=empty('tpt',None,(x,170,0)); e.rotation_euler=(0,0,-math.pi/2); loft('f',[(14,.2,2.6,3.2,2),(12,1.6,1.4,4.6,2.2),(8,2.1,1.0,5.2,2.3),(-3,2.1,1.0,5.2,2.3),(-13,.7,4.2,5.6,2)],m,e,24,30); wing('w',[(4,0,4.9,4.6,.12),(3.2,20,5.2,2.2,.1)],m,e); wing('t',[(-10,0,5.2,3,.1),(-11,7.5,5.4,1.6,.1)],m,e); wing('v',[(-7.5,0,4.8,5.4,.1),(-10.6,0,11.6,2.6,.1)],m,e,True,False)
        for y in(5,-5,10,-10): cyl('en',(6.4,y,4.7),(1.6,y,4.8),.6,.45,m,e)
@shot('I1',4.)
def _(c,n):
    nurkhan(); c.data.lens=26; done((.17,.11,.10),2600)
    def u(f): t=f/n; look(c,ez((-520,-330,290),(-330,-215,150),t),ez((-60,150,-40),(10,190,0),t)); key(c,f)
    return u
IH=[(-46,232,2,14),(46,226,2,30),(-4,178,1,44),(92,240,2,56)]
@shot('I2',3.5,True)
def _(c,n):
    nurkhan(); c.data.lens=30; M=[streak('Mi1'),streak('Mi2')]
    for i,(x,y,z,f0) in enumerate(IH): fx('blast1' if i%2 else 'blast2',(x,y-14,z-2),92-8*i,f0,1.,7.5,flip=i%2==1)
    fx('plume',(-72,228,2),110,46,1.,4.5); done((.17,.11,.10),2400)
    def u(f):
        for i,m in enumerate(M): x,y,z,f0=IH[i]; a=(f0-f)/24; place(m,(x+60*a,y-330*a,z+130*a) if a>=0 else (0,0,-400),100,-22); key(m,f)
        s=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in IH); look(c,ez((-34,-70,24),(-24,-60,27),f/n)+shake(f,.03+.6*s,2.2),ez((0,220,40),(6,220,46),f/n)); key(c,f)
    return u
@shot('I3',4.5)
def _(c,n):
    nurkhan(); c.data.lens=28
    for i,(x,y,z,_f) in enumerate(IH): fx('plume',(x,y-8,1),(150,122,96,110)[i],-14-19*i,.8,4.2,True,i%2==1); light('POINT',(x,y-22,10),150000,(1,.42,.12),5)
    done((.20,.13,.11),2400)
    def u(f): t=f/n; look(c,ez((-190,-60,46),(-270,-230,165),smooth(0,1,t)*.0+t),ez((0,215,48),(10,190,40),t)); key(c,f)
    return u

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('id'); ap.add_argument('--still',type=int,default=0); ap.add_argument('--frames',type=int,nargs=2); ap.add_argument('--out',required=True); ap.add_argument('--pct',type=int,default=100); ap.add_argument('--samples',type=int,default=5); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--edl'); a=ap.parse_args()
    if a.id=='list':
        t=0
        for i in ORDER: print(i,round(t,2),SH[i][0]); t+=SH[i][0]
        print('total',t); sys.exit()
    sc=reset(); dur,fn,mb=SH[a.id]; n=int(round(dur*24)); c=camera(35); T0=time.time(); up=fn(c,n)
    act=None
    if a.edl:
        import json,action_cams; act=action_cams.A.get(a.id)
        S_=next(x for x in json.load(open(a.edl))['shots'] if x['id']==a.id)['src']; s0,s1=min(S_),max(S_); up(0); z0=c.location.z
        if act: c.data.dof.use_dof=a.id=='A4'
    for f in range(-1,n+1):
        up(f)
        if act:
            t=(f-s0)/(s1-s0); t=f/n if a.id=='B5' else min(1.,max(0.,t)); ln,p,tg,ro=act(f,t,{'z0':z0,'m':SUBJ['m'].location.copy() if 'm' in SUBJ else None})
            if ln: c.data.lens=ln
            fw=c.matrix_basis.to_3x3()@Vector((0,0,-1)); p=c.location.copy() if p is None else p; look(c,p,tg if tg is not None else p+fw*50,roll=ro); key(c,f)
    render_setup(pct=a.pct,samples=a.samples,mblur=mb and not a.still)
    if a.edl:  # action cut: render each output frame at its own (fractional) source time
        import json; S_=next(x for x in json.load(open(a.edl))['shots'] if x['id']==a.id)['src']; sc.render.use_motion_blur=not(a.id[0]=='A' or a.id in('B2','B4','C1','C2','C5','C6','F3','F3b')); os.makedirs(a.out,exist_ok=True)
        if a.threads: sc.render.threads_mode='FIXED'; sc.render.threads=a.threads
        ks=range(0,len(S_),a.still) if a.still else range(len(S_))
        if os.environ.get('REV'): ks=list(ks)[::-1]
        for k in ks:
            p=f'{a.out}/{a.id}_{k:04d}.png'
            if os.path.exists(p): continue
            v=S_[min(k+1,len(S_)-1)]-S_[max(k-1,0)]; sc.render.motion_blur_shutter=max(.15,min(1.6,.5*v/2)); f=S_[k]; t=time.time(); sc.frame_set(int(f),subframe=f-int(f)); update_seq(f); sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FR',a.id,k,round(time.time()-t,2),flush=True)
        sys.exit()
    if a.threads: sc.render.threads_mode='FIXED'; sc.render.threads=a.threads
    fr=[int((k+.5)*n/a.still) for k in range(a.still)] if a.still else range((a.frames or (0,n))[0],min(n,(a.frames or (0,n))[1])); os.makedirs(a.out,exist_ok=True); print('BUILD',a.id,round(time.time()-T0,1),flush=True)
    for k,f in enumerate(fr):
        p=f'{a.out}/{a.id}_{(k if a.still else f):04d}.png'
        if not a.still and os.path.exists(p): continue
        t=time.time(); sc.frame_set(f); update_seq(f); sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FR',a.id,f,round(time.time()-t,2),flush=True)
if __name__=='__main__': main()
