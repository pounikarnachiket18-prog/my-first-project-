"""20 shots, 80 s @ 24 fps.  python film.py SHOT OUTDIR [step] [width] [samples] [f0 f1]"""
import sys, time; from extras import *; from explain import *
SH=[('S01',96),('S02',96),('S03',96),('S04',108),('S05',72),('S06',72),('S07',124),('S08',66),('S09',78),('S10',44),('S11',108),('S12',36),('S13',60),('S14',72),('S15',112),('S16',78),('S17',62),('S18',72),('S19',124),('S20',144)]
XS=[('A1',104),('A2',66),('A3',124),('A4',168),('A5',96),('A6',200),('T1',204),('T0',60)]   # explaining scenes + title
SRC=dict(S05=60,S06=84,S07=96,S12=60)   # shots animated at another length, retimed with sub-frames
EX=dict(S20=.35,T1=.35,S15=.25,S12=.05); E=lambda t:t*t*(3-2*t); mx=lambda a,b,t:a+(b-a)*t
def path(P,t):
    """Catmull-Rom through points"""
    n=len(P)-1; u=min(max(t,0),1)*n; i=min(int(u),n-1); u-=i; p=[V(P[min(max(i+k,0),n)]) for k in(-1,0,1,2)]
    return .5*((2*p[1])+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(-p[0]+3*p[1]-3*p[2]+p[3])*u**3)
def shake(f,a): return V((a*math.sin(f*.9)+a*.5*math.sin(f*2.1+1),a*.6*math.sin(f*1.1+2),a*math.sin(f*.8+4)))
def vis(o,f,on): o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
def drop(o,f,f0,d=10,h=2.2):
    """piece pops in from above, with a small settle"""
    z=o.get('z0'); 
    if z is None: z=o['z0']=o.location.z
    k=min(1,max(0,(f-f0)/d)); vis(o,f,f>=f0); o.location.z=z+h*(1-k)**3; o.keyframe_insert('location',frame=f)
def ground(tree=9000,rock=3600): reset(); terrain(); water(); scatter(tree,rock); sky()
def hide(L): [o.__setattr__('hide_render',True) for o in L]
def spand(P): return [o for o in P if abs(o['x'])<SPAN-.1]
def arch(): return {(s,i):arch_segment(i,s) for s in(-1,1) for i in range(NS)}
gorge_mist=lambda k=.5:mist([((-3,26,9),46,13),((8,60,16),80,22),((-14,95,22),110,26),((4,-2,4),20,5)],k)
def setup(id,n):
    c=camera(26); c.data.clip_start=.05; ob=[c]; ex=.08; fn=None; hz=dict()
    return c
def S01(n):
    ground(); piers(); deck(); arch(); portal(-66,-1); T=train(); M=gorge_mist(.35); c=camera(20)
    def fn(f,t):
        T.location.x=-7+34*t; key(T,f); q=E(min(1,max(0,(t-.18)/.82))); look(c,path([(2,-2.2,36.9),(3.5,-4.2,37.6),(4.5,-9.5,30),(1.5,-16,13),(-1.5,-22,2.6)],t),path([(-8,0,36.1),(0,0,35.8),(4,0,30),(1,2,22),(1,4,23)],t),mx(-7,5,q))
    return c,fn
def S02(n):
    ground(); piers(); deck(); arch(); portal(-66,-1); portal(123,1); T=train(); gorge_mist(.45); flag((-39.5,-2.4,DECK-.4),5,2.4); c=camera(24)
    def fn(f,t): T.location.x=-26+34*t; key(T,f); look(c,path([(-31,-33,31),(-22,-42,38),(-6,-47,43)],t),(2.5,3,27.5),mx(-3,2,t))
    return c,fn
def S03(n):
    ground(); piers(); deck(); arch(); gorge_mist(.25); e=eiffel(); T=train(); c=camera(22)
    def fn(f,t):
        k=1-(1-min(1,max(0,(t-.06)/.60)))**3; e.location=(0,-8.8,-33+33.0*k); key(e,f); T.location.x=-4+30*t; key(T,f); look(c,path([(-6.5,-43,8),(-8.5,-46,21),(-10,-44,34)],E(t)),path([(1,0,14),(1,0,19),(1,-2,27)],E(t)),mx(4,-2,t))
    return c,fn
def S04(n):
    ground(); gorge_mist(.6); c=camera(20)
    def fn(f,t): look(c,path([(-2,-44,30),(-1.5,-30,17),(0,-17,6.5),(1.0,-6,3.2)],E(t)*.5+t*.5),path([(0,0,17),(0,6,14),(1,14,11),(4,30,14)],t),6*math.sin(t*3.1))
    return c,fn
def S05(n):
    """a support tower raised from the river bed cannot stand: it is pushed over"""
    ground(); gorge_mist(.35); TW=[]
    for x,h in((-1.6,17),(2.2,21)):
        e=empty('tw',None,(x,1.5,-.6)); o=pier(0,0,1.0,'tw',steel('scaf',(.62,.30,.05)),h,.8); o.parent=e; TW.append((e,o))
    c=camera(19)
    def fn(f,t):
        for i,(e,o) in enumerate(TW):
            k=1-(1-min(1,max(0,(f-1-i*4)/19)))**3; o.scale.z=max(.001,k); vis(o,f,k>0); key(o,f,True); q=max(0,(f-30-i*4)/24); e.rotation_euler=((.02*math.sin(f*.8)*(f>20)),(1 if i else -1)*min(1.62,1.62*q**2.2),0); e.location.z=-.6-1.5*min(1,q)**3; key(e,f)
        look(c,(mx(-3.6,-2.4,t),mx(-22,-19.5,t),mx(2.0,3.2,t)),path([(.3,2,7),(.3,2,10.5),(.3,2,9)],E(t)),mx(-5,5,t))
    return c,fn
def S06(n):
    ground(); A_=piers(); hide(spand(A_)); P=sorted([o for o in A_ if abs(o['x'])>SPAN-.1],key=lambda o:abs(o['x'])); F=[o for o in bpy.data.objects if o.name.startswith(('foot','found'))]; c=camera(23)
    for x,rz in((21.5,.6),(26.4,2.2)): worker((x,-3.6,float(height(x,-3.6))),rz,1.4)
    def fn(f,t):
        for o in F: drop(o,f,2+abs(abs(np.mean([v.co.x for v in o.data.vertices]) if o.data.vertices else 0)-SPAN)*.25,9,5)
        for i,o in enumerate(P):
            f0=18+i*4.2; k=min(1,max(0,(f-f0)/24)); k=1-(1-k)**3; vis(o,f,k>0); zb=min(v.co.z for v in o.data.vertices) if 'zb' not in o else o['zb']; o['zb']=zb; o.scale.z=max(.001,k); o.location.z=zb*(1-max(.001,k)); key(o,f,True)
        look(c,path([(7,-21,18),(9,-27,24),(12,-34,33)],E(t)),path([(24,0,22),(30,0,26),(36,0,27)],E(t)),mx(4,-2,t))
    return c,fn
def S07(n):
    ground(); P=piers(); hide(spand(P)); O=crane(); T=trolley(); c=camera(21); py=O[:2]; cb=O[2]
    def fn(f,t):
        for i,o in enumerate(py):
            f0=2+i*8; k=1-(1-min(1,max(0,(f-f0)/40)))**3; zb=o.get('zb') or min(v.co.z for v in o.data.vertices); o['zb']=zb; o.scale.z=max(.001,k); o.location.z=zb*(1-max(.001,k)); vis(o,f,k>0); key(o,f,True)
        k=E(min(1,max(0,(f-46)/22))); vis(cb,f,k>0); cb.scale=(max(.001,k),1,1); cb.location.x=-PYL*(1-k); key(cb,f,True)
        for o in T: vis(o,f,f>=64)
        for h in T[0].children_recursive: vis(h,f,f>=64)
        x=mx(-40,6,E(min(1,max(0,(f-64)/40)))); set_trolley(T,x,44); [key(o,f,True) for o in T]
        look(c,path([(-52,-15,47),(-54,-20,51),(-44,-33,57)],E(t)),path([(-45,0,48),(-38,0,49),(-6,2,40)],E(t)),mx(-5,2,t))
    return c,fn
def halves(A,f,nL,nR):
    for (s,i),o in A.items(): vis(o,f,i<(nL if s<0 else nR))
def staysets(ns):
    S={(s,k):stays(k,s) for s in(-1,1) for k in ns}; return S
def S08(n):
    ground(); P=piers(); hide(spand(P)); crane(); T=trolley(); A=arch(); stays(12,1); stays(12,-1); L=arch_segment(12,1); H=V(L['home']); c=camera(24); g_=plate((0,-.46,.24),1.15,0,0); g_.parent=T[1]; [bpy.data.objects.remove(o) for o in list(g_.children) if o.name.startswith('lg')]
    for (s,i),o in A.items(): o.hide_render=i>=12
    a=arch_pt(1-12/NS,True,0); q=arch_pt((a.x+.5)/SPAN,True,-1); worker((q.x,q.y,q.z+.1),2.8,1.9); q=arch_pt((a.x+1.4)/SPAN,True,1); worker((q.x,q.y,q.z+.1),3.3,.5)
    def fn(f,t):
        k=E(min(1,t/.72)); q=E(min(1,max(0,(t-.60)/.36))); x=mx(38,H.x,k); z=mx(45,H.z,q)-.6*math.sin(k*math.pi)*0; sw=math.sin(f*.11)*.12*(1-q); L.location=(x,0,z); L.rotation_euler=(0,sw*.5,mx(.7,0,k)+sw); key(L,f); set_trolley(T,x,z+.75); [key(o,f,True) for o in T]
        look(c,path([(x+4.5,-6.5,z+3.2),(x-1.5,-8.5,z+1.0),(x-5.0,-7.0,z-.4)],t)+shake(f,.015),V((x-.3,0,z+.2)),mx(-6,5,t))
    return c,fn
def S09(n):
    ground(); P=piers(); hide(spand(P)); crane(); T=trolley(); A=arch(); K=[4,8,12,16,20]; S=staysets(K); gorge_mist(.35); c=camera(23)
    def fn(f,t):
        g=1+20*min(1,max(0,t)/.93)**.92; m=int(g)
        for (s,i),o in A.items():
            f_=((i-1+(.5 if s>0 else 0))/20)**(1/.92)*.93*n if i>=1 else -20; k=min(1,max(0,(f-f_)/7)); o_=(1-k)**2; vis(o,f,k>0 and i<=20); h=o['home']; o.location=(h[0],0,h[2]+4.5*o_); o.rotation_euler=(0,.5*o_*s,.4*o_); key(o,f)
        for (s,k),o in S.items(): j=K.index(k); vis(o,f,k<=g and (j==len(K)-1 or g<K[j+1]))
        i=min(20,m); s=1 if (g%1)>.5 else -1; hx=arch_pt(s*(1-(i+.5)/NS),True,0); x=mx(-9,9,.5+.5*math.sin(f*.13)); set_trolley(T,x*(1-t),mx(40,38,t)); [key(o,f,True) for o in T]
        look(c,path([(-9,-43,15),(-4,-44,22),(5,-42,31),(15,-33,40)],E(t)*.5+t*.5),path([(2,0,28),(1,0,29),(0,0,31)],t),mx(-3,3,t))
    return c,fn
def S10(n):
    ground(); P=piers(); hide(spand(P)); crane(); T=trolley(); A=arch(); stays(20,-1); stays(20,1); c=camera(26)
    for (s,i),o in A.items(): o.hide_render=i>=21
    a=arch_pt(-(1-20/NS),True,1); Pz=lambda dx,s:(lambda p:(p.x,p.y,p.z+.10))(arch_pt((a.x+dx)/SPAN,True,s)); W=[worker(Pz(-.35,-1),.2,2.3),worker(Pz(-1.3,1),-.5,.3,(.9,.75,.03),(.8,.8,.8)),worker(Pz(-1.5,-1),.4,.8)]; set_trolley(T,0,36.5)
    def fn(f,t):
        for i,w in enumerate(W): w.rotation_euler.z=[.2,-.5,.4][i]+.12*math.sin(f*.12+i); key(w,f)
        look(c,path([(a.x-2.7,-2.7,a.z+1.5),(a.x-1.7,-2.8,a.z+1.0),(a.x-.5,-2.8,a.z+.75)],t)+shake(f,.006),path([(a.x-.7,-.2,a.z+.12),(a.x-.2,-.1,a.z+.12),(a.x+.9,0,a.z+.1)],t),mx(-4,3,t))
    return c,fn
def S11(n):
    ground(); P=piers(); hide(spand(P)); crane(); T=trolley(); A=arch(); S=[stays(20,-1),stays(20,1)]; c=camera(25); key_=[A[(-1,21)],A[(1,21)]]
    def fn(f,t):
        q=min(1,t/.70); d=5.5*(1-E(q)); 
        for o in key_: h=o['home']; o.location=(h[0],0,h[2]+d); o.rotation_euler=(0,0,.35*(1-E(q))); key(o,f)
        # closing piece spins as one: rotate about x=0
        set_trolley(T,0,33.95+d+.75); [key(o,f,True) for o in T]
        z=33.6; look(c,path([(-4.2,-7.5,z+4.2),(0,-8.8,z+1.6),(3.4,-9.2,z+.5),(8.0,-13.5,z+2.5)],E(t))+shake(f,.03*max(0,1-abs(f-.71*n)/9)),path([(0,0,z+3.0),(0,0,z+1.2),(0,0,z),(0,0,z)],E(t)),mx(-7,2,t))
    return c,fn
def S12(n):
    ground(); P=piers(); A=arch(); SP=sorted(spand(P),key=lambda o:-abs(o['x'])); c=camera(22)
    def fn(f,t):
        for i,o in enumerate(SP): drop(o,f,4+i*3.6,10,3.5)
        look(c,path([(-13,-15,45),(-3,-19,48),(8,-20,47)],t),(1.5,1,28),mx(8,-6,t))
    return c,fn
def S13(n):
    ground(); P=piers(); arch(); L,R,w=deck(); w.hide_render=True; c=camera(23); hide([o for o in bpy.data.objects if o.name.startswith('gseg')])
    def fn(f,t):
        k=1-(1-min(1,t/.93))**1.7; L.location.x=-37*(1-k); R.location.x=94.5*(1-k)*.62 if k<1 else 0; key(L,f); key(R,f)
        look(c,path([(-34,-14,41.5),(-22,-20,42),(-8,-24,41),(3,-20,39.5)],E(t)),path([(-22,0,34.5),(-10,0,34),(0,0,33.5),(0,0,34.5)],E(t)),mx(-6,2,t))
    return c,fn
def S14(n):
    ground(); P=piers(); arch(); L,R,w=deck(); w.hide_render=True; c=camera(28); W=[worker((-.8,-.55,DECK-.03),.3,2.6),worker((-1.7,.42,DECK-.03),-.2,1.6,(.9,.75,.03),(.8,.8,.8)),worker((1.6,-.5,DECK-.03),2.9,2.7),worker((2.3,.45,DECK-.03),3.4,.6)]; flag((-2.6,.62,DECK),2.2,1.25)
    M=[o for o in bpy.data.objects if o.name.startswith('mast')]; hide(M)
    def fn(f,t):
        g=1.15*(1-E(min(1,t/.52))); L.location.x=-g; R.location.x=g; key(L,f); key(R,f)
        for i,x in enumerate(W): b=[-.8,-1.7,1.6,2.3][i]; x.location.x=b+(-g if b<0 else g); x.location.z=DECK-.03+(.05*abs(math.sin(f*.45+i)) if t>.55 else 0); key(x,f)
        look(c,path([(-1.0,-3.4,DECK+2.7),(.3,-3.9,DECK+2.1),(1.8,-4.8,DECK+1.7)],t),path([(-.2,0,DECK),(-.2,0,DECK+.25),(-.5,0,DECK+.6)],t),mx(-3,2,t))
    return c,fn
def S15(n):
    ground(); piers(); deck(); arch(); portal(-66,-1); storm(); W.haze_=dict(col=(.10,.14,.20),d0=22,d1=300,mx=.88); mist([((-3,16,22),60,20),((10,40,30),90,30),((0,-4,8),40,12)],.75,(.40,.47,.56)); P,H=precip('rain',1300,7); T=train(); fl=light('SUN',(0,0,60),0,(.72,.82,1)); fl.rotation_euler=(.6,.5,0); c=camera(21)
    nt=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]
    def fn(f,t):
        T.location.x=-14+30*t; key(T,f); s=shake(f,.07)+shake(f*1.7+3,.03); p=path([(-18,-21,31),(-9,-19,33.5),(0,-14,34.6)],t)+s; look(c,p,path([(3,0,31),(5,0,32),(6,0,34)],t)+s*.6,5*math.sin(f*.09)); P.location=p+V((0,0,-((f*1.9)%H)+H*.0)); P.rotation_euler=(0,.22,0); key(P,f)
        e=sum(math.exp(-max(0,f-a)/2.6)*(f>=a) for a in(26,30,74)); fl.data.energy=9*e; fl.data.keyframe_insert('energy',frame=f); nt.default_value=.16+.9*e; nt.keyframe_insert('default_value',frame=f)
    return c,fn
def S16(n):
    W.CUT[:]=[4.6,9.5]; ground(); portal(-64.4,-1); [o.__setattr__('rotation_euler',(math.radians(50),0,math.radians(52))) for o in bpy.data.objects if o.type=='LIGHT']; piers(); deck(); arch(); T=train(); plate((-60.8,2.7,DECK-.45),2.4,.95,.35); flag((-63.0,-3.0,DECK-.4),3.4,1.5); c=camera(26); mesh('yard',[(-66.5,-2.6,DECK-.36),(-34,-2.0,DECK-.36),(-34,2.0,DECK-.36),(-66.5,2.6,DECK-.36)],[(0,1,2,3)],mat('ballast'),None,False)
    r=np.random.default_rng(8); tc_=[bpy.data.collections[f'tr{i}'] for i in range(4)]; rk=[bpy.data.collections[f'rk{i}'] for i in range(6)]
    for _ in range(46): s_=r.choice([-1,1]); instance(rk[r.integers(6)],'r',(r.uniform(-65.5,-46),s_*r.uniform(2.9,4.6),DECK-.45),(0,0,r.uniform(0,6)),r.uniform(.12,.55))
    for _ in range(26): s_=r.choice([-1,1]); instance(tc_[r.integers(4)],'t',(r.uniform(-64.5,-44),s_*r.uniform(4.0,6.5),DECK-.5),(0,0,r.uniform(0,6)),r.uniform(.5,.95))
    A_=np.linspace(0,math.pi,24); mesh('dark',[(-64.75,math.cos(q)*.97,DECK-.10+math.sin(q)*1.27) for q in A_]+[(-64.75,-.97,DECK-.5),(-64.75,.97,DECK-.5)],[tuple(range(26))],mat('void2',(.004,.004,.005),1.),None,False)
    l=light('POINT',(-68,0,DECK+.8),3,(1,.85,.6),.3)
    def fn(f,t):
        x=-68+34*max(0,t-.06)**1.25; T.location.x=x; key(T,f); l.location.x=max(-69,min(-65,x)); key(l,f); look(c,path([(-58.2,-1.15,DECK+.45),(-57.0,-1.45,DECK+.55),(-53.0,-2.5,DECK+1.1)],t)+shake(f,.05*math.exp(-((t-.45)/.2)**2)),path([(-64.4,.1,DECK+.75),(-63.5,.1,DECK+.6),(-57.5,.1,DECK+.4)],E(t)),mx(-5,3,t))
    return c,fn
def S17(n):
    ground(); piers(); deck(); arch(); T=train(); gorge_mist(.35); c=camera(27)
    def fn(f,t): x=-20+44*t; T.location.x=x; key(T,f); look(c,V((x,0,0))+path([(3.8,-2.6,37.2),(1.5,-4.4,38.6),(-5,-6.5,40.6),(-9,-3.0,41.4)],E(t))+shake(f,.012),V((x,0,0))+path([(-1.6,0,36),(-2.5,0,35.9),(-1,0,35.6),(5,1.5,35)],E(t)),mx(-6,6,t))
    return c,fn
def S18(n):
    ground(); piers(); deck(); arch(); storm(); s=bpy.context.scene; s.world.node_tree.nodes['Background'].inputs[1].default_value=.55; W.haze_=dict(col=(.55,.62,.72),d0=6,d1=120,mx=.93); P,H=precip('snow',5200,5); T=train(); c=camera(30); T.location.x=0
    sm=mat('snowd',(.62,.68,.78),.9); b=MB(); b.box((8,-.64,DECK+.0),(80,.09,.03)); b.box((8,.64,DECK),(80,.09,.03)); b.box((8,0,DECK-.043),(80,.13,.02)); b.done('sn',sm)
    def fn(f,t): x=-1+24*t; T.location.x=x; key(T,f); p=V((x,0,0))+path([(2.6,-1.7,36.3),(2.2,-1.5,36.35),(1.3,-1.75,36.5)],t)+shake(f,.01); look(c,p,V((x,0,0))+path([(-.9,-.1,36.15),(-1,-.1,36.18),(-1.4,-.1,36.2)],t),mx(-4,3,t)); P.location=p+V((-(f*.45)%3-1.5,0,-((f*.16)%H))); key(P,f)
    return c,fn
def S19(n):
    valley(); T=train(); T.location.z=-.017; c=camera(24)
    def fn(f,t): x=-26+44*t; T.location.x=x; key(T,f); look(c,path([(-13,-2.6,.75),(-8,-5.6,2.3),(-3,-11,6.2)],E(t)),path([(-22,1.2,.9),(-11,4,1.9),(3,14,4.5)],E(t)),mx(-3,2,t))
    return c,fn
def S20(n):
    ground(); piers(); deck(); arch(); portal(-66,-1); portal(123,1); dusk(); W.haze_=dict(col=(.86,.50,.32),d0=60,d1=760,mx=.66); T=train(); flag((-39.5,-2.4,DECK-.4),5,2.4); mist([((-3,26,8),46,12),((8,60,16),80,20),((-14,95,24),110,26),((3,-8,5),26,6)],.6,(1,.72,.52)); c=camera(24)
    def fn(f,t): T.location.x=-18+48*t; key(T,f); look(c,path([(5,-16,38.5),(-4,-30,41),(-13,-45,46),(-17,-56,51)],E(t)),path([(-2,0,35),(0,0,32),(2,3,30),(3,4,31)],E(t)),mx(-3,0,t))
    return c,fn
def A1(n):
    """why it stands: steel bolts drilled deep into both mountains"""
    ground(); P=piers(); hide(spand(P)); cutaway(); A=anchors(); W_=arch(); hide([o for (s,i),o in W_.items() if i>=5]); c=camera(24); B=[(bead(.26,glow('tip',(1,.45,.10),9.)),a) for a in A]
    def fn(f,t):
        for b_,(o,p,d,L,s,i) in B: k=min(1,max(0,(f-8-i*5)/20)); k=1-(1-k)**2; reveal(o,f,0,k); b_.location=p+d*L*k; vis(b_,f,0<k<1); key(b_,f)
        look(c,path([(10,-19,22),(15,-23,20),(17,-29,21)],E(t)),path([(24,0,21),(26.5,0,18),(25,0,19)],E(t)),mx(-3,2,t))
    return c,fn
def A2(n):
    """one steel piece put together from its parts"""
    ground(); P=piers(); hide(spand(P)); o=arch_segment(17,1); o.location=(0,0,30); o.scale=(1.5,)*3; q=explode(o); r=np.random.default_rng(6); c=camera(28); D=[]
    for i,p in enumerate(q): h=V(p['h']); d=V((h.x*2.2+r.normal()*.5,h.y*3.0+r.normal()*.5,(h.z)*2.4+r.normal()*.5)); D.append((p,h,d,r.uniform(-1.6,1.6,3),i*1.9))
    K=[bead(.055,glow('weld',(1.,.72,.35),40.)) for _ in q]; l=light('POINT',(0,-1,30),0,(1,.7,.35),.2)
    def fn(f,t):
        e=0
        for (p,h,d,ro,f0),k_ in zip(D,K):
            k=min(1,max(0,(f-3-f0)/17)); k=1-(1-k)**3; p.location=h+d*(1-k); p.rotation_euler=tuple(ro*(1-k)); key(p,f); a=f-3-f0-13; on=0<=a<7; vis(k_,f,on); k_.location=V((0,0,30))+h*1.5+V((0,-.16,.16)); s_=.055*(1+.8*math.sin(f*2.6)); k_.scale=(s_,)*3; key(k_,f,True); e+=on
        l.data.energy=60*min(2,e)*(.6+.4*math.sin(f*2.3)); l.data.keyframe_insert('energy',frame=f); look(c,path([(-3.6,-5.6,31.6),(-.8,-6.4,30.9),(2.6,-5.6,30.5)],E(t)),(0,0,30),mx(-5,4,t))
    return c,fn
def A3(n):
    """the half arch hangs from cables: the pull runs up to the tower and down into the mountain"""
    ground(); P=piers(); hide(spand(P)); crane(); A=arch(); stays(20,1); stays(20,-1); c=camera(23); g=glow('pull',(1.,.50,.08),9.); B=[]
    for (s,i),o in A.items(): o.hide_render=i>=20
    for i in range(2,20,4):
        for yy in(-.6,.6):
            p=arch_pt(1-(i+1)/NS,True,1 if yy>0 else -1); x=SPAN+17-i*.3; T_=(SPAN,yy*.8,DECK+6.5-.12*(i/4)); ln=Line([tuple(p),T_,(x,yy*2.5,float(height(x,yy*2.5)))]); o=tube(ln.P,.055,glow('pullc',(1.,.13,.01),2.6)); B.append((o,ln,i,[bead(.17,g) for _ in range(5)]))
    def fn(f,t):
        for o,ln,i,K in B:
            k=min(1,max(0,(f-6-i*.8)/26)); reveal(o,f,0,k)
            for j,b_ in enumerate(K): u=((f-6-i*.8)/52+j/5)%1 if f>30 else -1; vis(b_,f,0<u<k); b_.location=ln.at(u); key(b_,f)
        look(c,path([(-2,-24,31),(3,-29,38),(9,-33,42)],E(t)),path([(15,0,33),(20,0,33),(22,0,32)],E(t)),mx(-4,3,t))
    return c,fn
def A4(n):
    """load path: train -> deck -> columns -> arch -> both mountains"""
    ground(); piers(); deck(); arch(); cutaway(); T=train(); c=camera(18); g=glow('load',(1.,.14,.01),3.4); R=[]; ya=CUTY-.55
    ap=lambda u:(SPAN*u,ya,32.95-12.9*u*u+.5)
    for s in(-1,1):
        for k in range(1,5):
            u0=s*(k-.5)/5 if False else s*k/5; P_=[(SPAN*u0,ya,DECK-.2),(SPAN*u0,ya,arch_pt(u0,True,0).z)]+[ap(u) for u in np.linspace(u0,s*1.0,16)[1:]]+[(s*(SPAN+2.5),ya,18.6),(s*(SPAN+7),ya,14.0),(s*(SPAN+12.0),ya,9.0)]; R.append((Line(P_),s,k,[cone(g,.62,1.75) for _ in range(9)]))
    def fn(f,t):
        T.location.x=-18+34*t; key(T,f)
        for ln,s,k,K in R:
            for j,o in enumerate(K):
                d=(f-14)*.62-j*4.2-(k-1)*1.0; u=d/ln.L; on=d>0
                if on: u=((d)%(9*4.2))/ln.L
                on=on and 0<u<.985; vis(o,f,on)
                if on: p=ln.at(u); q=ln.at(min(1,u+.012)); o.location=p; aim(o,(q-p) if (q-p).length>1e-4 else V((0,0,-1))); z=min(1,u*12,(1-u)*9); o.scale=(z,)*3; key(o,f,True)
        look(c,path([(-15,-38,34),(-4,-54,30),(1,-63,28)],E(t)),path([(-3,0,31),(0,0,27),(0,0,24.5)],E(t)),mx(-3,2,t))
    return c,fn
def A5(n):
    """wind slips through the open lattice"""
    ground(); piers(); deck(); arch(); T=train(); gorge_mist(.25); c=camera(24); r=np.random.default_rng(9); g=glow('wind',(.42,.80,1.),1.5); B=[]
    for i in range(64):
        x0=r.uniform(-20,24); z0=r.uniform(24,41); y=np.linspace(-26,26,90); near=np.exp(-(y/5.)**2)
        if x0<-2 or True: y=np.linspace(-13 if x0<4 else -22,26,90); near=np.exp(-(y/5.)**2)
        ph=r.uniform(0,6); x=x0+1.1*np.sin(y*.22+ph)*(.4+near)+y*.12; z=z0+.7*np.sin(y*.30+ph*1.7)+near*(1.3 if z0>36 else -.9 if z0<30 else .2); B.append((tube(np.c_[x,y,z],r.uniform(.014,.032),g,'wind'),r.uniform(0,1),r.uniform(.022,.034)))
    def fn(f,t):
        T.location.x=-22+30*t; key(T,f)
        for o,p,v in B: u=(p+f*v)%1.35; reveal(o,f,u-.35,u)
        look(c,path([(-23,-15,39),(-19,-20,37.5),(-12,-24,36)],E(t))+shake(f,.03),path([(-2,1,32),(1,1,31.5),(3,1,31)],E(t)),mx(-6,4,t))
    return c,fn
def A6(n):
    """road winds for hours, the railway goes almost straight through the mountains"""
    rail,road,h=relief(); c=camera(26); W.haze_=dict(col=(.50,.64,.84),d0=45,d1=170,mx=.6); a=tube(rail.P,.11,glow('rl',(1.,.15,.01),4.)); b=tube(road.P,.07,glow('rd',(.70,.82,1.),1.0)); hd=bead(.30,glow('hd',(1.,.55,.18),12.)); cr=bead(.17,glow('cr',(.9,.95,1.),7.)); top=glow('pa',(1.,.03,.02),1.6); q0=rail.at(0); q1=rail.at(1); pin((q0.x+.8,q0.y,h(q0.x+.8,q0.y)),top); pin((q1.x+.8,q1.y,float(h(q1.x+.8,q1.y))),top)
    def fn(f,t):
        tt=max(0,t)**1.6; k=E(min(1,max(0,(f-98)/90))); reveal(a,f,0,k); hd.location=rail.at(k); key(hd,f); r_=.50*min(1,max(0,(f-4)/190))**.9; reveal(b,f,0,r_); cr.location=road.at(r_); key(cr,f); y=mx(-20,38,k)
        look(c,path([(2,-30,9),(3,-24,17),(3,-10,27),(2,-2,33)],E(tt)),path([(-.5,-15,1),(-1,-7,1),(-1,8,0),(-1,17,0)],E(tt)),mx(-4,3,t))
    return c,fn
def T0(n):
    """opening: the train shoots over the bridge, a Just KnowIt banner hangs from the arch"""
    ground(); piers(); deck(); arch(); portal(-66,-1); portal(123,1); T=train(); gorge_mist(.35); H=banner((0,-1.05,32.9),13.5); c=camera(24)
    def fn(f,t):
        T.location.x=-14+44*t; key(T,f); H.rotation_euler=(.05*math.sin(f*.12),0,.012*math.sin(f*.09)); key(H,f)
        look(c,path([(-13,-50,37),(-8,-42,34.5),(-4,-35,32.5)],1-(1-t)**2),path([(1,2,32),(.5,1,31),(0,0,30.6)],t),mx(-4,2,t))
    return c,fn
def T1(n):
    """sunset; the name of the bridge rises behind it"""
    c,g=S20(n); O=title((4.5,9,DECK+1.8),-math.atan2(21.5,65),1.0,.10,(.80,.20,.015))
    def fn(f,t):
        g(f,min(1,f/150)+max(0,f-150)*0)
        for i,o in enumerate(O): k=min(1,max(0,(f-50-i*2.2)/26)); k=1-(1-k)**3; o.location.z=o['z']-30*(1-k); vis(o,f,k>0); key(o,f)
        p=path([(5,-16,38.5),(-4,-30,41),(-13,-45,46),(-17,-56,49)],E(min(1,f/165))); p+=V((-.5,-2.5,.3))*max(0,(f-120)/84); look(c,p,path([(-2,0,35),(0,0,33),(2,3,35),(3,4,38.5)],E(min(1,f/165))),mx(-3,0,min(1,t*1.2)))
    return c,fn
if __name__=='__main__':
    a=sys.argv; id=a[1]; out=a[2]; step=int(a[3]) if len(a)>3 else 1; w=int(a[4]) if len(a)>4 else 720; sp=int(a[5]) if len(a)>5 else 8; N=dict(SH+XS)[id]; n=SRC.get(id,N); f0,f1=(int(a[6]),int(a[7])) if len(a)>7 else (0,N-1)
    W.haze_={}; t0=time.time(); c,fn=globals()[id](n); c.data.clip_start=.05
    for f in (range(-1,n+1) if id in SRC else range(max(0,f0)-1,f1+2)): fn(f,f/(n-1)); key(c,f)
    haze(**W.haze_); render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.view_settings.exposure=.08+EX.get(id,0); s.cycles.sample_clamp_indirect=2; s.cycles.use_light_tree=False; s.render.motion_blur_shutter=dict(S17=.12,T0=.3).get(id,.5); print('READY',id,round(time.time()-t0,1),flush=True)
    for f in range(f0,f1+1,step):
        p=f'{out}/{id}_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); q=f*(n-1)/(N-1); s.frame_set(int(q),subframe=q-int(q)); s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',id,f,round(time.time()-t,2),flush=True)
