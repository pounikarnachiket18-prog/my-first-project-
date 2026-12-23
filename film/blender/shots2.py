"""Premium cut. Same command line as shots.py; every shot id below replaces the original (originals stay in shots.py)."""
import sets2
from sets2 import *
def decoy2(name='Decoy'):
    """Plain target decoy: weathered brand-red paint, worn metal, fasteners, access panels, Just Know It livery (decoy only; fighters stay unbranded)."""
    MATS.pop('p_dec',None); paint('p_dec',(.52,.012,.014),(.46,.010,.012),1.6,rough=.40,camo_sharp=.2); r=decoy(name); dk=mat('decd',(.03,.03,.032),.6); mt=mat('decm',(.30,.31,.32),.32,.8,noise=.15); w=mat('decw',(.62,.62,.58),.45,noise=.1)
    for x in(2.35,1.42,.35,-.75,-1.75,-2.3): R=.276 if abs(x)<1.6 else(.20 if x>0 else .236 if x>-2 else .195); loft('ring',[(x+.012,R,-R,R,2),(x-.012,R,-R,R,2)],dk,r,40,2)
    for s in(1,-1):
        for x0,l,h in((1.0,.5,.17),(.0,.62,.20),(-1.3,.36,.15)):
            fus=[];n=8
            for j in range(n+1): a=-.62+(h*(j/n-.5))/.272; fus+=[(x0-l/2,s*.2745*math.cos(a),.2745*math.sin(a)),(x0+l/2,s*.2745*math.cos(a),.2745*math.sin(a))]
            mesh('acc',fus,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)],mt if x0>.5 else MATS['p_dec'],r)
            for q in np.linspace(-l/2+.03,l/2-.03,6):
                for v in(-1,1): a=-.62+v*(h*.42)/.272; disc('rv',(x0+q,s*.2765*math.cos(a),.2765*math.sin(a)),(0,s*math.cos(a),math.sin(a)),.009,dk,r,0,8)
        fus_decal(r,BRAND+'/wordmark.png',1.36,1.62,.19,.279,s,.03); fus_decal(r,BRAND+'/brain.png',-1.32,.36,.38,.279,s,.03)
        x0,x1=(-2.10,-2.62) if s>0 else(-2.62,-2.10); flat_decal(r,BRAND+'/brain.png',[(x0-.06,s*.062,.42),(x1-.06,s*.062,.42),(x1-.06,s*.05,1.0),(x0-.06,s*.05,1.0)]); flat_decal(r,BRAND+'/wordmark.png',[(-.62,s*1.35+.85,.085),(-.62,s*1.35-.85,.085),(-.42,s*1.35-.85,.098),(-.42,s*1.35+.85,.098)])
        cyl('wt',(.12,s*2.52,0),(-.62,s*2.52,0),.035,.03,dk,r,10); box('fl',(-.42,s*1.35,.03),(.02,1.7,.03),dk,r)
    cyl('ant',(1.7,0,.26),(1.62,0,.42),.012,.006,dk,r,8); cyl('pit',(3.0,0,0),(3.42,0,0),.012,.006,mt,r,8); loft('exh',[(-1.55,.155,-.605,-.275,2),(-1.78,.13,-.57,-.31,2)],mt,r,24,4); [box('lug',(x,0,.285),(.12,.05,.05),mt,r,.01) for x in(.75,-.35)]; return r
def paint2(m):
    '''Second pass on aircraft paint: fine panel grid, fastener rows, leading grime, subtle orange-peel normal.'''
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; src=b.inputs['Base Color'].links[0].from_socket; tc=N('ShaderNodeTexCoord')
    def grid(scale,off,w,axis):   # thin lines from a wrapped coordinate
        sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=scale; a.inputs[2].default_value=off; L(sp.outputs[axis],a.inputs[0]); p=N('ShaderNodeMath'); p.operation='PINGPONG'; p.inputs[1].default_value=.5; L(a.outputs[0],p.inputs[0]); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=w; L(p.outputs[0],r.inputs[0]); return r.outputs[0]
    ls=[grid(.93,.13,.010,0),grid(1.37,.31,.010,1),grid(2.1,.22,.016,2)]; mn=ls[0]
    for q in ls[1:]: k=N('ShaderNodeMath'); k.operation='MINIMUM'; L(mn,k.inputs[0]); L(q,k.inputs[1]); mn=k.outputs[0]
    v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=2.6; L(tc.outputs['Object'],v.inputs['Vector']); vr=N('ShaderNodeMapRange'); vr.inputs[3].default_value=.86; vr.inputs[4].default_value=1.10; L(v.outputs[1],vr.inputs[0]) if False else None
    no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5.; no.inputs['Detail'].default_value=8; L(tc.outputs['Object'],no.inputs[0]); nr=N('ShaderNodeMapRange'); nr.inputs[1].default_value=.32; nr.inputs[2].default_value=.68; nr.inputs[3].default_value=.80; nr.inputs[4].default_value=1.12; L(no.outputs[0],nr.inputs[0])
    lr=N('ShaderNodeMapRange'); lr.inputs[3].default_value=.58; lr.inputs[4].default_value=1.; L(mn,lr.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(lr.outputs[0],mu.inputs[0]); L(nr.outputs[0],mu.inputs[1]); sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; L(src,sc.inputs[0]); L(mu.outputs[0],sc.inputs['Scale']); L(sc.outputs[0],b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.012; L(mn,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value=.45
def stencil(a,pts,col,w=.012): m=mat('sten%.2f'%col[0],col,.55); [cyl('sten',p,q,w*.5,w*.5,m,a,5) for p,q in zip(pts,pts[1:]+pts[:1])]
RAF0,SU0=rafale,su30
def rafale(name='Rafale',*a,**k):
    r,W=RAF0(name,*a,**k); paint2(bpy.data.materials[r['paint']]); X=7.65; S=lambda s:X-s; dk=mat('decd',(.03,.03,.032),.6); gl=mat('osf',(.03,.02,.015),.04,.1,coat=1)
    for y,rr in((-.13,.10),(.16,.075)): loft('osf',[(S(2.62)+rr,.02,.52-.02,.52+.02,2,y),(S(2.62),rr,.52-rr,.52+rr,2,y),(S(2.95),rr*.9,.44,.60,2,y)],gl,r,18,10)
    for s in(1,-1):
        for x0,y0,z0 in((S(3.0),.565,-.05),(S(5.1),.80,.40)): stencil(r,[(x0,s*y0,z0),(x0-.16,s*(y0+.008),z0),(x0-.08,s*(y0-.0),z0+.14)],(.55,.03,.02))
        cyl('aoa',(S(1.9),s*.41,-.05),(S(1.85),s*.52,-.05),.012,.006,dk,r,6); box('ant',(S(7.6),0,1.20),(.34,.03,.26),dk,r,.01) if s>0 else None; box('ant',(S(6.8),0,-.98),(.30,.03,.24),dk,r,.01) if s>0 else None
        for x0 in(5.9,8.4,10.7): box('acc',(S(x0),s*(1.335 if x0>8 else 1.20),-.30),(.44,.012,.30),mat('accp',(.18,.20,.22),.5),r,.004)
    return r,W
def su30(name='Su30',*a,**k):
    r,W=SU0(name,*a,**k); paint2(bpy.data.materials[r['paint']]); X=10.5; S=lambda s:X-s; dk=mat('decd',(.03,.03,.032),.6); gl=mat('osf',(.03,.02,.015),.04,.1,coat=1); loft('irst',[(S(3.05)+.13,.02,.58,.62,2,.16),(S(3.05),.13,.47,.73,2,.16),(S(3.3),.10,.48,.66,2,.16)],gl,r,18,10); box('ant',(S(9.4),0,1.24),(.4,.03,.26),dk,r,.01)
    for s in(1,-1): cyl('pit',(S(1.6),s*.36,-.25),(S(1.1),s*.50,-.25),.014,.008,dk,r,6); stencil(r,[(S(4.2),s*.715,.05),(S(4.36),s*.725,.05),(S(4.28),s*.715,.19)],(.55,.03,.02))
    return r,W
BM0=brahmos
def brahmos(*a,**k):
    r=BM0(*a,**k); w=bpy.data.materials.get('bm_white'); dk=mat('decd',(.03,.03,.032),.6)
    if w and not w.get('p2'): paint2(w); w['p2']=1
    for s in(1,-1):
        box('rw',(-.6,0,s*.35),(4.6,.10,.05),w,r,.02)
        for x in np.arange(-3.6,2.3,.42): [disc('rv',(x,.337*math.cos(q),.337*math.sin(q)),(0,math.cos(q),math.sin(q)),.011,dk,r,0,8) for q in(s*.45,math.pi-s*.45)]
        for x in(.7,-1.9): box('hatch',(x,s*.329,.05),(.36,.02,.20),mat('bmh',(.45,.46,.45),.4),r,.005)
    return r
sets.rafale,sets.su30=rafale,su30; sets2.rafale,sets2.su30=rafale,su30
sets.decoy_jki=decoy2; sets.command_room=room2; sets.soldier_in=soldier2
import shots as S1; sets2.place=S1.place
_r,_s,_b=rafale,su30,brahmos
from shots import *
rafale,su30,brahmos=_r,_s,_b; S1.rafale,S1.su30=_r,_s
def room_cam(path,lens,state='amber',seq='wallA',off=0,lang='ur',dof=None,wsp=1.,extra=None):
    def b(c,n):
        P=room2(state,seq,lang,off,wsp); world((.0,.0,.0)); c.data.lens=lens
        if dof: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=dof[1]; c.data.dof.focus_distance=dof[0]
        ops=[J for J in P if 'op' in J['root'].name[:3]]
        def u(f):
            p,t=path(f/n); look(c,p+shake(f,.004,.5),t); key(c,f)
            for i,J in enumerate(ops):
                J['neck'].rotation_euler=(0,.02+.05*math.sin(f*.03+i),.20*math.sin(f*.045+i*1.9)); J['chest'].rotation_euler=(0,.10+.02*math.sin(f*.05+i),.03*math.sin(f*.04+i*2))
                for s,g in(('L',1),('R',-1)): J['sh'+s].rotation_euler=(0,-.62,0); J['el'+s].rotation_euler=(0,-1.02+.035*math.sin(f*.8+i*2+g),-g*.30); J['wr'+s].rotation_euler=(0,.18+.05*math.sin(f*1.1+i+g),0); [J[q+s].keyframe_insert('rotation_euler',frame=f) for q in('sh','el','wr')]
                [J[q].keyframe_insert('rotation_euler',frame=f) for q in('neck','chest')]
        return u
    return b
sil=S1.sil; formation=S1.formation
def re_(id,dur,mb=False):
    def d(fn): SH[id]=(dur,fn,mb); return fn
    return d
E3=lambda a,b,u,t0=0.,t1=1.: Vector(a).lerp(Vector(b),smooth(t0,t1,u))
# ===== A / C  command centre: closer, more varied lenses =====================
def room3(path,lens,**k): return room_cam(path,lens,**k)
re_('A2',3.5)(room3(lambda t:(ez((-6.6,2.6,1.75),(-3.9,1.9,1.85),t),ez((9,-.6,2.9),(10,-.2,3.2),t)),25,off=0))
re_('A3',3.)(room3(lambda t:(ez((-.25,-.62,1.58),(.05,-.95,1.50),t),ez((3,-2.0,1.30),(3,-1.85,1.36),t)),40,off=80,dof=(2.0,1.4)))
re_('A4',2.)(room3(lambda t:(ez((.62,3.35,1.42),(.80,3.2,1.40),t),Vector((.80,1.5,1.19))),58,off=150,dof=(1.8,1.6)))
re_('A5',3.)(room3(lambda t:(ez((-1.9,-5.6,1.0),(-6.4,-3.4,6.1),t),ez((7,-.4,1.9),(8.5,0,2.2),t)),23,off=190))
re_('B4',2.5)(room3(lambda t:(ez((.45,.25,1.45),(.66,.10,1.40),t),Vector((.84,-1.6,1.17))),50,seq='wallB',off=10,dof=(1.8,1.3)))
re_('C1',3.5)(room3(lambda t:(ez((-3.9,-1.3,1.7),(-2.2,-.75,1.62),t),ez((12,.2,3.1),(12,0,3.6),t)),28,state='red',seq='wallR',off=10))
re_('C6',4.)(room3(lambda t:(ez((-1.9,1.3,1.5),(-7.2,2.2,5.6),t),ez((8,.1,2.3),(8.5,0,2.2),t)),24,state='red',seq='wallR',off=110,wsp=.5))
re_('F3',3.5)(room3(lambda t:(ez((-3.0,-1.9,1.6),(-1.9,-1.2,1.62),t),ez((12,.2,3.0),(12,0,3.4),t)),28,state='red',seq='wallI',off=0,lang='hi'))
# ===== B  illusion ===========================================================
@re_('B1',4.)
def _(c,n):
    s=Sky2('night',2,-420,42,rot=(74,0,180),md=(.03,1,.20),msize=3000,near=16,nspan=(-190,420),ny=(290,560),nz=(-125,-55),nw=(130,280),k=1.2,clear=2200); D=sil(); c.data.lens=85; fin(9000)
    s2=[cu((x,90,z),w,k,.55,None,9000,False,20) for x,z,w,k in((-60,-76,120,3),(20,-84,150,7),(70,-62,90,5))]
    def u(f):
        t=f/n; s.upd(f); formation(D,f,(-34+54*t,230,24),0,1.2); look(c,(0,0,-14),(4*t-4,230,20-3*t)); key(c,f)
        for i,o in enumerate(s2): o.location.x=(-60,20,70)[i]-20*t; o.keyframe_insert('location',frame=f)
    return u
@re_('B3',4.5)
def _(c,n):
    sky('night',(40,0,180),1.1,st=True); moon((0,.52,.85),20000,4300,3.6); D=sil(5,2.2); W=[]; r=np.random.default_rng(4); MATS.pop('x',None)
    for i in range(17): p=Vector((r.uniform(-300,420),r.uniform(160,560),r.uniform(270,640))); W.append((cu(p,r.uniform(190,420),i%8,.92 if i%3 else .6,None,9000,i%2==0),p))
    c.data.lens=58; dr=Vector((0,.52,.85)).normalized(); fin(9000)
    def u(f):
        t=f/n; formation(D,f,Vector(dr*430)+Vector((-105+200*t,0,0)),0,1.); look(c,(0,0,2),dr*430+Vector((0,-8+16*t,0)),1.5*math.sin(t*2)); key(c,f)
        for o,p in W: o.location=p+Vector((-f*.55,0,0)); o.keyframe_insert('location',frame=f)
    return u
@re_('B5',4.)
def _(c,n):
    s=Sky2('night',5,-300,200,rot=(68,0,20),md=(-1,.10,.26),msize=2700,axis=(-1,0,0),near=20,nspan=(-500,320),ny=(-200,200),nz=(-95,-30),nw=(110,300),k=1.2); D=sil(5,2.1); c.data.lens=62; fin(9000)
    for d in D:
        for y,cl,nm in((2.55,(1,.03,.02),'bcnR'),(-2.55,(.03,1,.12),'bcnG')): b=beacon((0,0,0),cl,.05,nm); b.parent=d; b.location=(-.4,y,0); glow((-.3,y,0),.75,cl,2.2,d)
    def u(f): t=f/n; s.upd(f); formation(D,f,(-260+215*t,0,0),0,1.3); look(c,(0,-6+7*t,-8+5*t),(-200,0,3),-3+6*t); key(c,f)
    return u
@re_('B7',4.,True)
def _(c,n):
    s=Sky2('night',8,-330,210,rot=(56,0,150),md=(1,.25,.24),msize=2500,near=22,nspan=(-100,1000),ny=(-150,150),nz=(-90,-24),nw=(90,240),k=1.25); D=sil(5,2.1); c.data.lens=36; fin(9000)
    def u(f): t=f/n; s.upd(f); formation(D,f,(10*t,0,0),0,1.2); look(c,E3((-108,-24,30),(-84,20,16),t)+shake(f,.03,.8),(40,0,-6+6*t),-5+9*t); key(c,f)
    return u
def pkfield2(p='night',k=1.2,rot=None,seed=6,town=True):
    sky(p,rot,k,st=p=='night'); soil('pkdirt',(.23,.19,.125),(.155,.125,.08)); tarmac('concpk',(.17,.158,.135),-.4); S1.pkfield(town,seed); tufts(-60,60,-60,-24,2600,0,.26,3,(.19,.165,.085),lambda x,y:abs(x)<34 and y>-26); rocks(-60,60,-60,40,900,0,(.04,.22),4,(.24,.20,.14))
    fence(-64,64,-46); [lamp_post(x,-45.5,0,p!='morning',math.pi/2,900) for x in(-52,-20,20,52)]; strip(-64,64,-40,-33,.005,rw_mat('road',(.05,.05,.052)))
    c=(.46,.39,.28); block(-46,34,20,11,2,c,.5,3); block(46,36,22,11,2,c,.5,4); block(8,40,26,9,1,(.40,.34,.25),.5,5)
def hq9_site2(up=1.):
    m=camo3('pksand',((.40,.335,.205),(.29,.215,.12),(.22,.21,.125))); T=[];P=[]
    for i,(x,y,yw) in enumerate(((-14,8,25),(10,14,-15),(18,-9,200))): t,p=s400_launcher(m,f'HQ9_{i}',True); place(t,(x,y,0),yw); p.rotation_euler=(0,-math.radians(88*up),0); T.append(t); P.append(p); dress_tel(t)
    R,tu=s400_radar(m,'HT233',True); place(R,(-6,-10,0),160)
    for x,y in((-26,-10),(-26,-15)): box('ctl',(x,y,1.75),(6.4,2.6,2.3),m,None,.05); box('dr',(x+1,y-1.32,1.6),(.9,.04,1.8),chas()); [box('vn',(x-1.4,y-1.32,1.5+.14*k),(1.3,.05,.05),chas()) for k in range(6)]; [cyl('wl',(x+q,y-1.2,.45),(x+q,y+1.2,.45),.45,.45,mat('tyreV',(.018,.017,.015),.9),None,18) for q in(-2.2,-1.1,2)]; cyl('ant',(x+2.6,y,2.9),(x+2.6,y,7.4),.03,.015,chas())
    cable([(-23,-10,.05),(-18,-12.5,.04),(-13,-9,.05),(-9,-10,.6)],.05); cable([(-23,-14.6,.05),(-17,-15.5,.04),(-12,-11.5,.05),(-8.5,-10.6,.6)],.05); g=gpu_cart(); at(g,-19,-6,40)
    signboard('sg_pk',29,-20,0,math.pi/2+math.pi,4.2,1.8,1.3); jp=jeep((.34,.29,.18),True); at(jp,24,-29,170)
    for x,y,a in((-1.5,-14.5,2.2),(4,3,.4),(-20,-3,-1),(22,-19,1.9)): J=HU.person(camo='camo_pk',head='helmet',vest=mat('vest_pk',(.26,.22,.13),.9)); rifle(J); J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,a)
    return T,P,R,tu
def dress_tel(t,hub=True):
    """Extra launcher detail: side tool boxes, rails, hoses, tail lamps, lit marker lamps."""
    d=chas(); 
    for s in(1,-1):
        for x in(-3.4,-2.2,.2): box('tb',(x,s*1.52,1.62),(1.0,.05,.22),d,t)
        cyl('hs',(-5.2,s*.9,1.5),(-1.,s*1.1,1.62),.035,.035,mat('cbl0.02',(.02,.02,.02),.6),t,8); disc('tl',(-6.05,s*1.2,1.2),(-1,0,0),.07,emis('nohaze_tl',(1,.03,.02),18),t); disc('mk',(2.2,s*1.53,1.3),(0,s,0),.045,emis('mkl',(1,.45,.05),14),t)
        [cyl('st',(4.0,s*(1.5),.55+.28*k),(4.5,s*1.5,.55+.28*k),.02,.02,d,t,6) for k in range(3)]
@re_('B6',3.)
def _(c,n):
    pkfield2('night',1.5,(58,0,215)); T,P,R,tu=hq9_site2(0); light('AREA',(14,-34,9),7000,(1,.82,.58),6,(2,0,4)); light('AREA',(-30,-30,9),4000,(1,.82,.58),5,(-10,-6,2)); c.data.lens=24; b=beacon((-26,-10,3.2)); L=light('POINT',(-26,-10,3.8),0,(1,.05,.02),.2); fin(1500)
    def u(f):
        t=f/n; tu.rotation_euler=(0,0,-.5+1.3*t); tu.keyframe_insert('rotation_euler',frame=f)
        for p in P: p.rotation_euler=(0,-math.radians(88*smooth(.0,1.25,t)),0); p.keyframe_insert('rotation_euler',frame=f)
        L.data.energy=900*max(0,math.sin(f*.5)); L.data.keyframe_insert('energy',frame=f); look(c,ez((5,-26,1.0),(1.5,-28.0,1.7),t)+shake(f,.01,.5),ez((12,0,4.6),(11.5,0,6.0),t)); key(c,f)
    return u
# ===== C  reveal =============================================================
@re_('C3',7.)
def _(c,n):
    s=Sky2('blue',2,-430,150,rot=(80,0,262),md=None,near=26,nspan=(-60,1300),ny=(-330,-40),nz=(-110,-30),nw=(110,280),towers=12,k=1.15); d=decoy2(); c.data.lens=42; fin(9000)
    k=light('AREA',(9,-13,8),0,(.86,.92,1.),7,(0,0,0)); k2=light('AREA',(-9,-6,5),0,(1,.66,.42),4,(0,0,0)); k3=light('AREA',(-6,9,4),500,(1,.6,.36),5,(0,0,0))
    def u(f):
        t=f/n; s.upd(f); place(d,(0,.06*math.sin(f*.05),.10*math.sin(f*.04)),0,1.5*math.sin(f*.03),4*math.sin(f*.035)); key(d,f)
        q=smooth(.05,.80,t); a=math.radians(-4-80*q); R=21-11.2*smooth(0,.78,t)-.5*t; p=Vector((R*math.cos(a),R*math.sin(a),-1.6+2.9*q)); look(c,p+shake(f,.006,.4),Vector((.25*q,0,.12)),4-4*q); key(c,f)
        g=smooth(.26,.60,t); k.data.energy=2700*g; k2.data.energy=1500*g; k.data.keyframe_insert('energy',frame=f); k2.data.keyframe_insert('energy',frame=f)
    return u
@re_('C4',4.)
def _(c,n):
    s=Sky2('blue',6,-430,150,rot=(78,0,120),near=16,nspan=(-60,1000),ny=(30,360),nz=(-90,-20),nw=(120,260),towers=12,k=1.15); d=decoy2(); c.data.lens=50; light('AREA',(6,-9,6),1700,(.86,.92,1),5,(1,0,0)); light('AREA',(-4,-6,-3),420,(1,.66,.42),3,(0,0,0)); c.data.dof.use_dof=True; c.data.dof.aperture_fstop=2.; fin(9000)
    def u(f): t=f/n; s.upd(f); place(d,(0,0,.08*math.sin(f*.05)),0,1.0*math.sin(f*.03),-5+3*math.sin(f*.03)); key(d,f); p=ez((5.4,-3.2,1.0),(-2.4,-4.2,1.35),t)+shake(f,.005,.4); g=ez((1.9,0,.05),(-1.35,0,.12),t); look(c,p,g); c.data.dof.focus_distance=(p-g).length; c.data.dof.keyframe_insert('focus_distance',frame=f); key(c,f)
    return u
# ===== D  Indian Air Force: preparation to take-off ===========================
def iaf2(p='blue',k=1.15,fl=1.,sign=True):
    sky(p,None,k); base2('in',floods=fl); sign and signboard('sg_iaf',-30,240,0,math.pi/2,9,2.6,13.2)
FD=5200
@re_('D1',2.75)
def _(c,n):
    iaf2(k=1.6,fl=1.5); c.data.lens=27
    for i in range(10): x=-171+38*i; ac_park('r' if i%2 else 's',x,186); i%3 or at(gpu_cart(),x+6,181,30)
    for x in(-150,24,140): ac_park('s' if x>0 else 'r',x,264)
    for v,x,y,a in((bowser(),-120,157,10),(bowser(),60,158,175),(fire_truck(),-196,150,60),(tug2(),-60,165,200),(jeep(),-20,152,0),(bus(),-215,205,90),(jeep(),110,154,190),(pickup((.10,.17,.30)),-250,190,80)): at(v,x,y,a)
    b,_=su30('Tx'); place(b,(-120,95,2.55),0); set_burn(b,.08); mist(-900,900,-300,-120,2,9,260,.35,3); mist(-600,1200,420,900,4,12,420,.5,5); fin(4200)
    def u(f): t=f/n; look(c,E3((-350,128,44),(-276,158,15),t),E3((-60,186,0),(10,192,8),t),-2+2*t); key(c,f)
    return u
def stand(x,kind='r',name=None):
    a,W=ac_park(kind,x,187,-90,name); 
    for y in(-3,3): cone(x+y*1.6,176.5)
    return a,W
@re_('D2',2.)
def _(c,n):
    iaf2(fl=1.1); a,_=stand(24,'r','Rafale'); stand(-14,'s','Sx'); stand(62,'s','Sy'); at(gpu_cart(),29.5,181,115); cable([(28.6,182,.4),(27.6,183.4,.05),(26,184.4,.05),(24.6,185,.9)],.035); at(bowser(),36,205,200); at(cart_missiles(),16,180,70); J=crew2(25.9,180.3,150); point(J,1.75,'R'); K=crew2(22.0,182.2,40); K['chest'].rotation_euler=(0,.35,0); J2=crew2(27.9,189,190); light('AREA',(30,174,6),900,(1,.84,.62),3,(24,182,2)); light('AREA',(16,172,5),500,(.6,.75,1),3,(24,182,2)); c.data.lens=36; fin(FD)
    def u(f): t=f/n; look(c,E3((26.9,174.2,1.05),(26.2,175.9,1.75),t)+shake(f,.005,.5),E3((24.3,183,2.1),(24.3,184,2.5),t)); key(c,f); J['neck'].rotation_euler=(0,-.25,.25*math.sin(f*.06)); J['neck'].keyframe_insert('rotation_euler',frame=f)
    return u
@re_('D3',2.)
def _(c,n):
    iaf2(fl=1.1); stand(12.5,'s','Su30'); stand(35.5,'s','Sy'); P=[crew2(23.2,206,-90,'pilot'),crew2(24.9,205.2,-90,'pilot')]; crew2(17.5,200,-60); crew2(30.4,196,-130); at(tug2(),28,222,-70); at(bowser(),13,226,-20); b,_=ac_park('r',24,263); light('AREA',(24,194,5.5),700,(1,.84,.62),3,(24,203,1.4)); light('AREA',(29,214,6),1600,(1,.74,.46),2,(24,204,1.2)); c.data.lens=34; fin(FD)
    def u(f):
        t=f/24
        for i,p in enumerate(P): walk(p,t*5.6+i*.5); p['root'].location.y=(206-i*.8)-1.45*t; key_person(p,f)
        look(c,E3((24.0,197.9,.62),(24.0,196.6,.95),f/n)+shake(f,.008,.6),(24.1,206,1.55)); key(c,f)
    return u
def canopy_hinge(a,side=True):
    """Re-hang the canopy glass and frames on a hinge: Rafale opens sideways to starboard, Su-30 lifts from the rear."""
    h=empty('hinge',a,(3.0,-.40,.42) if side else (1.9,0,1.1)); bpy.context.view_layer.update()
    for o in list(a.children):
        if o.name.startswith(('canopy','frame')): o.parent=h; o.location=Vector(o.location)-Vector(h.location)
        elif o.name.startswith(('torso','helmet','visor')): o.hide_render=True
    return h
@re_('D3b',2.)
def _(c,n):
    iaf2(fl=1.1); a,_=stand(24,'r','Rafale'); stand(62,'s','Sy'); stand(-14,'s','Sx'); h=canopy_hinge(a); J=HU.person(color=(.10,.13,.07),head='pilot',vest=mat('gvest',(.05,.065,.04),.85),name='pilot'); J['root'].parent=a; J['root'].location=(3.42,0,-.36); sit(J,True,-.18); [setattr(J['sh'+s],'rotation_euler',(0,-.55,0)) for s in'LR']
    L=ladder(26.6,183.5,2.7,math.pi); K=crew2(27.0,184.0,205); K['root'].location.z=1.05; point(K,1.5,'R'); light('AREA',(29,179,6),420,(1,.84,.62),2.5,(24,184,3)); light('AREA',(18,180,5),260,(.6,.75,1),3,(24,184,3)); c.data.lens=48; fin(FD)
    def u(f): t=f/n; h.rotation_euler=(math.radians(62)*(1-smooth(.12,.86,t)),0,0); h.keyframe_insert('rotation_euler',frame=f); look(c,E3((27.6,179.0,3.5),(26.5,178.4,3.3),t)+shake(f,.004,.5),E3((24.5,184.0,2.75),(24.3,183.6,2.75),t)); J['neck'].rotation_euler=(0,-.05,.5*(1-smooth(.2,.7,t))); J['neck'].keyframe_insert('rotation_euler',frame=f); key(c,f)
    return u
@re_('D4',1.75)
def _(c,n):
    iaf2(fl=1.); b,_=stand(24,'s','Su30'); stand(62,'r','Ry'); stand(-14,'r','Rx'); crew2(31,196,170); at(gpu_cart(),30.5,190,80); L=light('POINT',(24,202,2.4),0,(1,.42,.14),.6); light('AREA',(30,206,5),900,(1,.84,.62),3,(24,197,2.4)); c.data.lens=46; fin(FD)
    def u(f):
        t=f/n; p=smooth(.10,.8,t); nt=MATS['core_Su30'].node_tree.nodes['Emission'].inputs[1]; nt.default_value=1+60*p*(1+.05*math.sin(f*2.1)); nt.keyframe_insert('default_value',frame=f); L.data.energy=2400*p+60; L.data.keyframe_insert('energy',frame=f); look(c,E3((28.6,207.0,1.35),(27.2,205.4,1.85),t)+shake(f,.003+.010*p,1.2),(24.1,197.2,2.45)); key(c,f)
    return u
def taxi_bg():
    for i in range(8): ac_park('r' if i%2 else 's',-133+38*i,187)
    at(fire_truck(),18,150,0); at(bowser(),-36,152,180); at(jeep(),44,128,180)
@re_('D5',2.5)
def _(c,n):
    iaf2(fl=1.2); taxi_bg(); b,W=su30('Su30',brahmos_on=True); set_burn(b,.10); c.data.lens=40; r,W2=rafale('Rafale'); set_burn(r,.1); L=light('SPOT',(0,0,0),12000,(1,.92,.78),.15,spot=38); L.parent=b; L.location=(3.8,0,-1.5); L.rotation_euler=(0,math.radians(-84),0); disc('ll',(3.95,0,-1.5),(1,0,0),.12,emis('nohaze_ll',(1,.95,.85),220),b); glow((4.1,0,-1.5),1.5,(1,.90,.70),1.6,b); J=crew2(9,89.5,120); point(J,2.6,'L'); only(light('AREA',(8,82,7),2200,(.75,.85,1),6,(0,95,2)),b,r); fin(FD)
    def u(f): t=f/24; x=-26+9*t; place(b,(x,95,2.55+.015*math.sin(f*.7))); key(b,f); place(r,(x-38,95,2.05+.012*math.sin(f*.8+1))); key(r,f); spin(W,9*t,f,(.34,.52,.52)); spin(W2,9*t,f,(.29,.4,.4)); look(c,E3((8,84.0,.62),(12,83.2,.95),f/n)+shake(f,.008,.8),(x+3.5,95,2.9)); key(c,f)
    return u
@re_('D5b',1.25)
def _(c,n):
    iaf2(fl=1.2); taxi_bg(); r,W2=rafale('Rafale'); set_burn(r,.1); b,W=su30('Su30'); set_burn(b,.1); c.data.lens=120
    for a,z in((r,-1.35),(b,-1.5)): disc('ll',(3.95,0,z),(1,0,0),.12,emis('nohaze_ll',(1,.95,.85),220),a); glow((4.2,0,z),1.8,(1,.90,.70),2.,a); l=light('SPOT',(4.1,0,z),9000,(1,.92,.78),.15,spot=40); l.parent=a; l.rotation_euler=(0,math.radians(-86),0)
    light('AREA',(20,80,8),2600,(.75,.85,1),6,(-10,95,2)); fin(FD)
    def u(f): t=f/24; x=-14+9*t; place(r,(x,95,2.05+.02*math.sin(f*.9))); key(r,f); place(b,(x-40,95,2.55+.02*math.sin(f*.8+1))); key(b,f); spin(W2,9*t,f,(.29,.4,.4)); look(c,(60,91.5+1.2*f/n,.95)+shake(f,.01,1.) if False else Vector((60,91.5+1.2*f/n,.95))+shake(f,.01,1.),(x+6,95,2.35)); key(c,f)
    return u
def rwy_bg():
    for i in range(6): ac_park('r' if i%2 else 's',-133+38*i,187)
@re_('D6',1.25,True)
def _(c,n):
    iaf2(k=1.35,fl=1.1); a,W=rafale('Rafale'); set_burn(a,.8); c.data.lens=30; K=light('AREA',(3,-7,1.5),520,(.75,.85,1),4,parent=a); K.rotation_euler=(math.radians(82),0,0); only(K,a); fin(FD)
    def u(f): t=f/24; x=-620+46*t+9*t*t; place(a,(x,0,2.05+.01*math.sin(f*2.3)),0,.0); key(a,f); spin(W,46*t+9*t*t,f,(.29,.4,.4)); look(c,Vector((x+6.6-3.2*f/n,-4.4,.50))+shake(f,.015,1.8),(x+1.2,0,1.5)); key(c,f)
    return u
@re_('D7',2.75,True)
def _(c,n):
    iaf2('blue',1.45,1.); rwy_bg(); a,W=rafale('Rafale'); set_burn(a,1.,7); c.data.lens=28; L=light('POINT',(-9.8,0,0),7000,(1,.42,.14),.7,parent=a); glow((-9.2,0,0),4.5,(1,.5,.18),2.2,a); K=light('AREA',(6,-14,3),1300,(.75,.85,1),6,parent=a); K.rotation_euler=(math.radians(80),0,0); only(K,a); fin(FD)
    def u(f):
        t=f/24+.65; x=-330+62*t+5.5*t*t; rot=11.5*smooth(1.0,2.0,t); h=0 if t<1.75 else 3.6*(t-1.75)**2.0; piv=2.0*math.sin(math.radians(rot)); place(a,(x,0,2.05+piv*.95+h),0,rot,0); key(a,f); spin(W,62*t,f,(.29,.4,.4))
        p=Vector((x+15-8*smooth(.6,3.4,t),-21+5*smooth(.5,3.4,t),1.3+.5*t)); look(c,p+shake(f,.02,1.6),(x+.6,0,2.7+piv+h*.96),-2*smooth(1.6,3.2,t)); key(c,f)
    return u
@re_('D8',2.25,True)
def _(c,n):
    iaf2('dawn',1.,.8); b,W=su30('Su30',brahmos_on=True); set_burn(b,.62,8); K=light('AREA',(-2,0,-9),1500,(.75,.85,1),9,parent=b); K.rotation_euler=(math.pi,0,0); only(K,b); c.data.lens=27; L=light('POINT',(-12.5,0,0),26000,(1,.42,.14),.8,parent=b); [cu((x,y,z),w,k,.9,None,9000) for x,y,z,w,k in((900,500,330,900,1),(1400,-300,420,1100,4),(700,1100,300,800,2),(-900,600,380,900,5),(-1200,-200,300,900,6),(300,-1000,420,900,0))]; fin(FD)
    def u(f):
        t=f/24+.62; x=-150+84*t+4*t*t; h=1.5+5.5*t+4.2*t*t; pi=9+9*smooth(0,2.4,t); place(b,(x,0,2.55+h),0,pi,2*math.sin(t*2)); key(b,f); retract(W,smooth(.5,2.0,t),f); tg=Vector((x,0,2.55+h)); look(c,Vector((0,-9.5,1.3))+shake(f,.03+.10*math.exp(-((t-1.7)/.35)**2),2.),tg); key(c,f)
    return u
# ===== E  climb, BrahMos, strike ==============================================
@re_('E1',3.5)
def _(c,n):
    s=Sky2('dawn',9,-330,230,rot=(70,0,150),near=26,nspan=(-60,1100),ny=(-40,360),nz=(-120,20),nw=(120,320),towers=14,k=1.); b,_=su30('Su30',False,brahmos_on=True); r,_=rafale('Rafale',False); set_burn(b,.35,4); set_burn(r,.35,3); light('AREA',(20,-45,10),16000,(.85,.9,1),18,(0,0,0)); c.data.lens=30; W=[cu((x,y,z),w,k,.95,None,9000,False,14) for x,y,z,w,k in((14,-6,-22,60,1),(16,-3,-14,46,3),(20,-12,-30,70,5),(9,-14,-18,44,2))]; fin(9000)
    def u(f):
        t=f/n; s.upd(f); up=-26*(1-smooth(0,.42,t)); place(b,(.6*math.sin(f*.03),0,up+.5*math.sin(f*.04)),0,12-9*smooth(.2,.7,t),3*math.sin(f*.03)-3); key(b,f); place(r,(-13+2*t,17,up*1.15+5+.5*math.sin(f*.05+1)),0,12-9*smooth(.2,.7,t),4*math.sin(f*.028+1)-3); key(r,f)
        for i,o in enumerate(W): o.location.x=(14,16,20,9)[i]-34*t*2.2; o.location.z=(-22,-14,-30,-18)[i]-20*t; o.keyframe_insert('location',frame=f)
        look(c,E3((25,-20,-4),(13,-27,4.5),t),E3((0,3,-9),(-3,6,1.6),t,0,.6)); key(c,f)
    return u
@re_('E2',3.5,True)
def _(c,n):
    s=Sky2('dawn',9,-420,230,rot=(68,0,150),near=20,nspan=(-60,1100),ny=(60,380),nz=(-120,-20),nw=(120,300),towers=14); b,_=su30('Su30',False); set_burn(b,.35,4); m=brahmos(); bm_burn(0); light('AREA',(12,-26,-14),9000,(.85,.9,1),12,(0,0,-2)); light('AREA',(16,-30,12),7000,(1,.92,.8),12,(0,0,0)); FL=light('POINT',(0,0,0),0,(1,.5,.18),.6); g=glow((-5.4,0,0),7,(1,.62,.28),2.6,m); K=g.data.materials[0].node_tree.nodes['K'].inputs[1]; c.data.lens=37; fin(9000); C=[MATS['core_bm'].node_tree.nodes['Emission'].inputs[1],MATS['flame_bm'].node_tree.nodes['POWER'].inputs[1]]
    def u(f):
        t=f/24; s.upd(f); place(b,(0,0,1.8*smooth(1.0,3.2,t)),0,2,-2); key(b,f); td=max(0,t-.7); drop=1.05+ .5*7.5*min(td,.95)**2+ (7.1*(td-.95)*math.exp(-(td-.95)*1.2) if td>.95 else 0); ig=max(0,t-1.75); x=-2.1+(-.9*td*td if ig==0 else -.9*1.05**2+26*ig*ig); place(m,(x,0,-drop),0,2-5*smooth(.7,1.6,t)+7*smooth(1.8,2.8,t)); key(m,f); p=smooth(0,.25,ig)
        C[0].default_value=70*p; C[1].default_value=34*p*(1+.1*math.sin(f*3)); K.default_value=2.6*p; [q.keyframe_insert('default_value',frame=f) for q in C+[K]]; FL.location=(x-6,0,-drop); FL.data.energy=9000*p; key(FL,f); FL.data.keyframe_insert('energy',frame=f)
        mp=Vector((min(x,60),0,-drop)); look(c,E3((13,-15,-6.2),(12,-17.5,-5.4),f/n)+shake(f,.012,1.),E3((-1,0,-1.6),(1,0,-2.4),f/n).lerp(mp,.72*smooth(.8,1.9,t)),-3+5*f/n); key(c,f)
    return u
@re_('E3',3.,True)
def _(c,n):
    s=Sky2('dawn',12,-240,560,rot=(72,0,120),near=26,nspan=(-60,1900),ny=(-90,240),nz=(-60,-14),nw=(80,230),towers=14); m=brahmos(); bm_burn(1.3); light('AREA',(6,-16,4),2600,(.9,.93,1),8,(0,0,0)); light('POINT',(-7,0,0),2600,(1,.5,.18),.5); glow((-5.4,0,0),6,(1,.62,.28),2.4,m); c.data.lens=30; fin(9000)
    def u(f): t=f/n; s.upd(f); place(m,(0,.1*math.sin(f*.2),.12*math.sin(f*.17)),0,.4*math.sin(f*.1),6*math.sin(f*.05)); key(m,f); look(c,E3((9.5,-5.2,.3),(-14,-6.5,2.4),t)+shake(f,.014,1.9),E3((1.6,0,0),(-2.4,0,.1),t),6-10*t); key(c,f)
    return u
@re_('E4',1.75,True)
def _(c,n):
    h=pok2('night',1.7,33); mist(-500,900,-260,260,60,16,260,.45,4); m=brahmos(); SUBJ['m']=m; bm_burn(1.3); L=light('POINT',(0,0,0),5200,(1,.5,.18),.5); glow((-6.4,0,0),3.4,(1,.62,.28),1.1,m); K=light('AREA',(0,0,0),5200,(.75,.86,1),8); c.data.lens=30; fin(3600)
    def u(f): t=f/24; x=-420+300*t; z=float(max(h(x+40,0)[0],h(x,0)[0],h(x+90,0)[0]))+44; z=66-3*t if z<66 else z; place(m,(x,0,z),0,-1.5,5*math.sin(t*3)); key(m,f); L.location=(x-7,0,z); key(L,f); K.location=(x-4,-13,z+8); K.rotation_euler=(math.radians(58),0,0); key(K,f); look(c,Vector((x-15+3*t,-5.0,z+3.4))+shake(f,.03,1.9),(x+7,1.2,z+.2),4*math.sin(t*3)); key(c,f)
    return u
def comp(lit=1.,k=1.5,vehicles=True):
    h=pok2('night',k,21,(56,0,325)); z=float(h(0,0)[0])+.35; compound2(z,lit=lit); strip(-75,75,-56,-44,z+.11,mat('cdirt',(.20,.165,.115),.95,noise=.35,nscale=.25,bump=.5)); rocks(-74,74,-55.5,-41,900,z+.12,(.02,.14),4); tufts(-74,74,-56,-41,3000,z+.12,.22,4,(.10,.105,.05)); tracks_([[(-75,-50),(-20,-49),(0,-42),(0,-20)],[(75,-51),(14,-49),(2,-42),(1,0)]],z+.123,.26,1.5,(.10,.08,.055)); tufts(-60,60,-36,36,500,z+.12,.2,6,(.12,.11,.055)); return h,z
def person_run(J,p,yaw,t,ph): walk(J,t*9.4+ph,True); J['root'].location=p; J['root'].rotation_euler=(0,0,yaw)
@re_('E4b',2.25,True)
def _(c,n):
    """Evacuation: fictional people run for the gate as vehicles pull out. No casualties shown."""
    h,z=comp(1.,1.6); V=[pickup((.42,.41,.38),True,True,2600),jeep((.16,.17,.12),True,2200),pickup((.10,.13,.17),True,False,2600)]; P=[civ(i) for i in range(11)]; r=np.random.default_rng(6); Q_=[]; A=[((-6.5,-4.6,-3.2,-1.6,-.2,1.0,5.2,6.6,-5.4,-2.4,.4)[len(Q_)]+r.uniform(-.5,.5),Q_.append(1) or (-39,-33,-41,-30,-36,-26,-37,-30,-22,-18,-16)[len(Q_)-1],r.uniform(3.4,4.6),r.uniform(-.25,.25)) for _ in P]; F=light('POINT',(60,300,z+60),0,(1,.6,.3),20); c.data.lens=30; b=beacon((0,0,0)); b.location=(-6.2,-40,z+5.1); B=light('POINT',(-6.2,-41,z+5.5),0,(1,.06,.02),.2); [fx('plume',(x,y,z+10),s,-40-20*i,1.,4.,True,i==1) for i,(x,y,s) in enumerate(((-120,230,120),(90,300,150)))]; fx('air',(40,330,z+80),130,20,1.,7); fin(1700,None,(.10,.125,.19))
    for i in range(7): o=cu((r.uniform(-16,16),r.uniform(-34,-4),z+r.uniform(0,.6)),r.uniform(5,11),(3,7)[i%2],.30,None,9000,i%2==0,3)
    def u(f):
        t=f/24
        for i,J in enumerate(P): x,y,v,yw=A[i]; q=y-v*t; person_run(J,Vector((x*(1-.35*smooth(0,3,t)),q,z+.12)),-math.pi/2+yw,t*v/4.,i*1.1); key_person(J,f)
        for v,(x,y,s,yw) in zip(V,((-2.2,-14,8.5,-90),(-1.0,2,7.5,-88),(-2.4,15,7.5,-92))): at(v,x,y-s*t-1.2*t*t,yw,z+.12); key(v,f)
        F.data.energy=9e6*(math.exp(-max(0,f-20)/7)*(f>=20)); F.data.keyframe_insert('energy',frame=f); B.data.energy=1500*max(0,math.sin(f*.55)); B.data.keyframe_insert('energy',frame=f)
        look(c,E3((3.6,-49.5,z+1.0),(2.9,-51.5,z+1.7),f/n)+shake(f,.02+.05*math.exp(-max(0,f-20)/8)*(f>=20),1.3),E3((-.6,-24,z+3.4),(-.8,-26,z+3.8),f/n)); key(c,f)
    return u
HE=[(14,24,4,14),(-34,20,3,29),(30,-14,2,41)]
@re_('E5',2.75,True)
def _(c,n):
    h,z=comp(.9,1.5); c.data.lens=32; M=[streak('Mi1'),streak('Mi2')]
    for i,(x,y,q,f0) in enumerate(HE): fx('blast1' if i%2 else 'blast2',(x,y-9,z+q-4),66-8*i,f0,1.05,7.5,flip=i==1)
    fx('plume',(14,28,z+6),80,38,1.,4.5); at(pickup(),-54,-52.5,180,z); fin(2600)
    def u(f):
        for i,m in enumerate(M): x,y,q,f0=HE[i]; dt=(f0-f)/24; place(m,(x-330*max(dt,0) if dt>=0 else 0,y+30*max(dt,0),z+q+95*dt if dt>=0 else -400),0,-16); key(m,f)
        k=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in HE); look(c,E3((-34,-182,z+44),(-24,-166,z+38),f/n)+shake(f,.03+.55*k,2.2),E3((0,0,z+20),(0,0,z+27),f/n)); key(c,f)
    return u
@re_('E6',2.)
def _(c,n):
    h,z=comp(0.,1.5); c.data.lens=30
    for i,(x,y,s) in enumerate(((14,24,90),(-34,20,70),(30,-14,60),(-38,-14,40))): fx('plume',(x,y,z+2),s,-20-17*i,1.,4.5,True,i%2==1); light('POINT',(x,y-8,z+9),70000,(1,.42,.12),4); fx('launch',(x,y-10,z-1),s*.5,-30-9*i,.0,1.5)
    rocks(-60,60,-38,36,900,z+.12,(.1,.9),9,(.16,.14,.12)); fin(2800)
    def u(f): t=f/n; look(c,E3((-100,-128,z+28),(-128,-166,z+62),t),E3((0,0,z+30),(0,10,z+36),t)); key(c,f)
    return u
# ===== F  retaliation: Kashmir ================================================
@re_('F1',3.)
def _(c,n):
    sky('dawn',(76,0,20),.8); o,h=mountains(seed=7,hmax=1700,valley=800,snow=1050); D=[drone(f'd{i}') for i in range(17)]; r=np.random.default_rng(8); P=[Vector((r.uniform(50,230),r.uniform(-26,26),r.uniform(-20,32))) for _ in D]; P[0]=Vector((34,-5,3)); P[1]=Vector((52,9,-4)); light('AREA',(-10,-20,470),30000,(.8,.88,1),16,(45,0,430)); c.data.lens=44; mist(600,5200,-1500,1500,190,18,1000,.55,3,9000); [cu((r.uniform(2500,6500),r.uniform(-3000,3000),r.uniform(900,1700)),r.uniform(900,1900),i%8,.95,None,9000,i%2==0) for i in range(16)]; fin(5200)
    def u(f):
        t=f/24
        for i,d in enumerate(D):
            q=P[i]; place(d,(q.x-13*t,q.y+.8*math.sin(f*.05+i),430+q.z+.7*math.sin(f*.06+i*2)),180,-2,5*math.sin(f*.05+i)); d.scale=(1.6,)*3; key(d,f)
        look(c,(-10,0,427+shake(f,.05,.7).z),(60,0,433),2*math.sin(t)); key(c,f)
    return u
def kash2(seed=3,p='day',rot=(50,0,322),k=1.,clouds=14):
    sky(p,rot,k); sets2.DAY[0]=1; soil('kgr',(.095,.12,.042),(.075,.075,.035)); soil('dirt',(.10,.12,.046),(.125,.10,.065)); o,h=mountains(seed=seed,hmax=2100,valley=950,snow=1650,green=(.060,.085,.034)); r=np.random.default_rng(1)
    for i in range(clouds): a=r.uniform(0,6.28); d=r.uniform(3000,6500); cu((d*math.cos(a),d*math.sin(a),r.uniform(1300,2300)),r.uniform(1100,2400),i%8,.95,None,12000,i%2==0,200)
    return h,r
def in_post2(h,r,houses=True):
    sets.trees=lambda *a,**q:None; z=S1.in_post(h,r,0,0,False); sets.trees=trees2
    T=[(x,y,z-.1) for x,y in zip(r.uniform(-235,235,520),r.uniform(26,195,520)) if abs(x)>10 or y>36]+[(x,y,z-.1) for x,y in zip(r.uniform(-120,120,60),r.uniform(-120,-60,60))]; trees2(T,'conifer',3,smin=.8,smax=1.6)
    T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-1500,1500,1500),r.uniform(200,1300,1500))]; trees2(T,'conifer',4,smin=1.,smax=1.8)
    tufts(-34,34,-24,26,15000,z,.17,3,(.115,.145,.050),lambda x,y:abs(y+15)<.6); rocks(-34,34,-24,26,900,z,(.02,.13),5,(.16,.15,.13)); mist(-220,220,60,190,z+1,10,90,.42,6)
    if houses:
        for i in range(12): x,y=r.uniform(-120,120),r.uniform(60,150); kashmir_house(x,y,z,r.uniform(-.4,.4),r)
    net(-14,12,z,12,9,3.6); [box('cr',(-20+1.3*i,7.5,z+.35),(1.1,.6,.6),mat('ingreen',(.075,.085,.04),.75,noise=.45,nscale=.6),None,.02) for i in range(3)]; return z
def net(x,y,z,w,d,h,seed=2):
    """Camouflage net on poles with garnish."""
    r=np.random.default_rng(seed); V=[];F=[]; n=34; st=mat('steel',(.25,.26,.27),.5,.6)
    hh=lambda u,v:h*(1-.32*(math.sin(u*math.pi*3)**2*math.sin(v*math.pi*2)**2)-.55*max(0,abs(2*u-1)-.8)*5*.6-.55*max(0,abs(2*v-1)-.8)*5*.6)
    for i in range(1700): u,v=r.random(2); a=r.uniform(0,3.14); s=r.uniform(.12,.34); X=x+(u-.5)*w; Y=y+(v-.5)*d; Z=z+hh(u,v)+r.normal(0,.03); k=len(V); V+=[(X-s*math.cos(a),Y-s*math.sin(a),Z),(X+s*.4*math.sin(a),Y-s*.4*math.cos(a),Z-.05),(X+s*math.cos(a),Y+s*math.sin(a),Z),(X-s*.4*math.sin(a),Y+s*.4*math.cos(a),Z-.07)]; F.append((k,k+1,k+2,k+3))
    mesh('net',V,F,mat('net',(.12,.14,.06),.95,noise=.6,nscale=1.2),None,False); [cyl('np',(x+a*w,y+b*d,z),(x+a*w,y+b*d,z+h),.04,.04,st,None,6) for a in(-.33,0,.33) for b in(-.3,.3)]
@re_('F2',3.5)
def _(c,n):
    h,r=kash2(); z=in_post2(h,r); m=S1.INM(); t,_=s400_radar(m); place(t,(16,10,z),200); box('bk',(-13,12,z+1.7),(11,5,3.0),mat('bk',(.20,.21,.13),.85,noise=.3),None,.1); signboard('sg_in',-9,8.6,z,math.pi/2,3.0,1.4,1.0); signboard('sg_road',12,-9,z,math.pi/2,2.8,2.8,1.4); at(jeep(),3,13,200,z); S=[soldier2(f'j{i}') for i in range(6)]; beacon((0,0,0)).location=(-13,9.2,z+3.5); c.data.lens=30; fin(9000)
    def u(f):
        t=f/24
        for i,J in enumerate(S): walk(J,t*9.2+i*1.3,True); J['root'].location=(-12+i*2.3+3.9*t,-3+1.9*(i%3),z); J['root'].rotation_euler=(0,0,.10*(i%2)); key_person(J,f)
        look(c,E3((3,-12.6,z+1.1),(7,-12.9,z+1.45),f/n)+shake(f,.022,1.1),E3((-2,4,z+3.0),(4,4,z+3.4),f/n)); key(c,f)
    return u
@re_('F4',4.)
def _(c,n):
    h,r=kash2(3,'day',(50,0,335)); 
    G=[]; cl=[(.10,.155,.045),(.17,.185,.06),(.30,.27,.08),(.075,.12,.04),(.21,.17,.10)]
    for i in range(420):
        x,y=r.uniform(-900,1900),r.uniform(-420,460); w,l=r.uniform(24,60),r.uniform(30,95); a=.25*math.sin(x/300)+r.normal(0,.08); q=[]
        for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): X=x+u*w/2*math.cos(a)-v*l/2*math.sin(a); Y=y+u*w/2*math.sin(a)+v*l/2*math.cos(a); q.append((X,Y,float(h(X,Y)[0])+1.0))
        G.append((i%5,q))
    for k in range(5): merged('fld',[q for j,q in G if j==k],mat(f'fld{k}',cl[k],.95,noise=.35,nscale=.12))
    riv=mat('river',(.05,.10,.11),.10,0,coat=1); road([(x,60+75*math.sin(x/260+.6)) for x in range(-1000,2400,20)],26,1.6,False,h); [setattr(o.data.materials,'__len__',None) if False else o.data.materials.__setitem__(0,riv) for o in bpy.data.objects if o.name.startswith('road')]
    for i in range(230):
        cx,cy,sd=((60,-40,95),(520,150,130),(980,-60,150),(-330,120,80))[i%4]; x,y=r.normal(cx,sd),r.normal(cy,sd*.7); kashmir_house(x,y,float(h(x,y)[0]),.25*math.sin(x/300)+r.choice([0,1.57])+r.normal(0,.12),r,r.uniform(1.0,1.8))
    T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-1000,2600,3400),r.uniform(-1100,1100,3400)) if not(-520<x<1320 and -120<y<330 and r.random()<.8)]; trees2(T,'conifer',2,smin=1.,smax=2.); T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-500,1400,420),r.uniform(-260,430,420))]; trees2(T,'round',5,smin=.8,smax=1.5)
    road([(x,-60+50*math.sin(x/190)) for x in range(-900,2000,20)],hf=h,z=1.); road([(x,170+40*math.sin(x/160+1)) for x in range(-500,1400,20)],6,hf=h,z=1.); c.data.lens=30; mist(300,2600,-700,700,90,14,560,.42,4,9000); mist(1600,4600,-1500,1500,380,12,1100,.62,8,9000)
    E=[(1250,330,900,10),(1700,-250,1080,24),(1450,60,1010,40),(1100,-300,800,55),(1500,360,1100,70)]
    for i,(x,y,z,f0) in enumerate(E): fx('air',(x,y,z),300,f0,1.4,6,flip=i%2==0)
    fin(12000)
    def u(f): t=f/n; look(c,E3((-820,-210,300),(-700,-180,350),t),E3((700,40,330),(700,40,400),t),2-3*t); key(c,f)
    return u
# ===== G  air defence =========================================================
def plains2(p='morning',rot=(62,0,325),k=1.):
    sky(p,rot,k); sets2.DAY[0]=1; strip(-6000,6000,-6000,6000,-.03,soil('pbgr2',(.13,.145,.055),(.16,.135,.075))); strip(-60,60,-45,45,0,soil('dirt2',(.20,.165,.112),(.125,.115,.06))); r=np.random.default_rng(5); trees2([(x,y) for x,y in zip(r.uniform(-420,420,300),r.uniform(-320,520,300)) if abs(x)>66 or abs(y)>50],'round',5,smin=.9,smax=1.7)
    tufts(-60,60,-45,45,5200,0,.22,3,(.15,.15,.06),None); rocks(-50,50,-40,40,1500,0,(.02,.10),5,(.22,.18,.13)); tracks_([[(-60,-14),(-20,-13),(4,-9),(22,-12),(60,-16)],[(-30,-40),(-6,-16),(2,-4)],[(24,-40),(20,-18),(17,4)],[(60,-24),(12,-20),(-40,-26)]]); [cu((r.uniform(-4500,4500),r.uniform(1800,5200)*(1 if i%2 else -1),r.uniform(500,1400)),r.uniform(1000,2300),i%8,.95,None,12000,i%3==0,200) for i in range(22)]; mist(-400,400,90,420,2,12,200,.4,3)
    for i in range(9): x=r.uniform(-300,300); block(x,r.uniform(160,300),r.uniform(10,20),9,int(r.integers(1,3)),(.50,.44,.36),.2,i)
def s400_site2(el=1.):
    m=camo3('incamo',((.115,.135,.062),(.20,.165,.095),(.045,.052,.030))); L=[]
    for i,(x,y,yw) in enumerate(((0,0,-60),(17,11,-60),(-17,13,-60))): t,p=s400_launcher(m,f'S400_{i}'); place(t,(x,y,0),yw); p.rotation_euler=(0,-math.radians(88*el),0); dress_tel(t); L.append((t,p))
    R,tu=s400_radar(m); place(R,(-34,2,0),-70); dress_tel(R); net(34,20,0,14,10,4.4); at(jeep(),33,18,120); T=truck8('cmd',m,10.5); place(T,(-22,24,0),-40); box('sh',(-1.2,0,2.7),(6.2,2.8,2.3),m,T,.06); cyl('ma',(-4,0,3.8),(-4,0,11),.08,.04,chas(),T,8)
    cable([(-30,0,.05),(-22,-3,.04),(-14,4,.05),(-8,3,.04),(-2,3,.5)],.05); cable([(-31,4,.05),(-26,12,.05),(-22,20,.05)],.05); [box('cr',(x,y,.35),(1.6,.7,.6),m,None,.02,(0,0,a)) for x,y,a in((-6,-8,.4),(-7.6,-7.4,.5),(-8,-4,1.2))]; return L,R,tu
@re_('G1',3.5)
def _(c,n):
    plains2(); L,R,tu=s400_site2(0); S=[patrol(6.2,-5.6,0,1.9),patrol(8.9,.6,0,1.2),patrol(-3,-9,0,2.6)]; point(S[1],2.2,'R'); c.data.lens=26; K=light('AREA',(16,-16,7),2600,(1,.95,.86),9,(0,0,4)); only(K,L[0][0]); fin(3200)
    def u(f):
        t=f/n; [ (p.__setattr__('rotation_euler',(0,-math.radians(88*smooth(-.15,.92,t)),0)),p.keyframe_insert('rotation_euler',frame=f)) for _,p in L]; look(c,E3((14.5,-7.0,.62),(13.0,-9.6,2.2),t)+shake(f,.008,.5),E3((-1,1,3.0),(-2,3,6.0),t)); key(c,f)
    return u
@re_('G2',2.5)
def _(c,n):
    plains2(); L,R,tu=s400_site2(1); patrol(-29.6,-5.6,0,1.7); patrol(-31.2,-6.4,0,1.2); c.data.lens=34; fin(3200)
    def u(f): t=f/n; tu.rotation_euler=(0,0,-.35+.75*t); tu.keyframe_insert('rotation_euler',frame=f); look(c,E3((-22.5,-10,.95),(-24,-12,1.8),t)+shake(f,.008,.5),E3((-34,0,4.4),(-33.5,1,5.2),t)); key(c,f)
    return u
@re_('G3',3.5,True)
def _(c,n):
    plains2(); L,R,tu=s400_site2(1); c.data.lens=25; m=s400_missile(); SUBJ['m']=m; rocket_flame(m,-3.75,.34,7,'48'); FP=MATS['flame_48'].node_tree.nodes['POWER'].inputs[1]; g=glow((-5,0,0),9,(1,.62,.28),3.2,m); K=g.data.materials[0].node_tree.nodes['K'].inputs[1]; G=light('POINT',(0,0,0),0,(1,.55,.22),1.2); bpy.context.view_layer.update(); mu=L[0][1].matrix_world@Vector((4,.55,.55)); base=Vector((mu.x,mu.y,4.6)); fx('launch',(base.x,base.y-4.5,-.4),19,8,1.6,7.5); T=trail(135,'a',7.5,st=11.)
    def pth(f):
        t=max(0,f-8)/24; h=26*(1-math.exp(-t*2.4)) if t<.85 else 26*(1-math.exp(-.85*2.4))+22*(t-.85)+62*(t-.85)**2; return base+Vector((0,.0,h))+Vector((0,1,0))*(12*max(0,t-1.0)**2)
    ig=8+.85*24; fin(3200)
    def u(f):
        p=pth(f); q=(pth(f+.5)-pth(f-.5)); q=q if q.length>1e-4 else Vector((0,0,1)); m.location=p; m.rotation_euler=q.to_track_quat('X','Z').to_euler(); key(m,f); k=smooth(ig,ig+3,f); FP.default_value=60*k; K.default_value=3.2*k; [w.keyframe_insert('default_value',frame=f) for w in(FP,K)]; G.location=p-Vector((0,0,7)); G.data.energy=120000*k; key(G,f); G.data.keyframe_insert('energy',frame=f); do_trail(T,lambda b:pth(b)-Vector((0,0,5)),f,ig,2.3)
        look(c,Vector((13,-25,1.3))+shake(f,.01+.07*k,1.8),Vector((base.x*.6,base.y,8)).lerp(p,smooth(14,46,f)*.93)); key(c,f)
    return u
def akash2(h,r):
    z=in_post2(h,r); m=camo3('incamo',((.115,.135,.062),(.20,.165,.095),(.045,.052,.030))); A=[]
    for i,(x,y,yw) in enumerate(((0,0,-55),(15,8,-55))): a=akash_launcher(m,f'Ak{i}'); place(a[0],(x,y,z),yw); a[2].rotation_euler=(0,-.12,0); A.append(a)
    R,tu=s400_radar(m,'Rajendra'); place(R,(-21,18,z),-60); R.scale=(.82,)*3; at(jeep(),10,17,190,z); return z,A
@re_('G4',3.)
def _(c,n):
    h,r=kash2(3,'day',(50,0,28)); z,A=akash2(h,r); S=[patrol(3.2,-5.2,z,2.0),patrol(-9,2,z,.6),patrol(-6,-5,z,2.6)]; point(S[0],1.9,'L'); c.data.lens=28; K=light('AREA',(12,-14,z+6),1000,(1,.95,.86),8,(0,0,z+2)); only(K,A[0][0]); fin(9000)
    def u(f):
        t=f/n
        for a in A: a[1].rotation_euler=(0,0,-.5+.62*smooth(0,.8,t)); a[2].rotation_euler=(0,-.12-.62*smooth(.1,.95,t),0); a[1].keyframe_insert('rotation_euler',frame=f); a[2].keyframe_insert('rotation_euler',frame=f)
        look(c,E3((12.4,-6.2,z+.6),(11.0,-8.4,z+1.7),t)+shake(f,.008,.5),E3((-.5,0,z+2.7),(0,0,z+3.6),t)); key(c,f)
    return u
@re_('G5',2.5,True)
def _(c,n):
    h,r=kash2(3,'day',(50,0,330)); z,A=akash2(h,r); a=A[0]; a[1].rotation_euler=(0,0,.12); a[2].rotation_euler=(0,-.74,0); bpy.context.view_layer.update(); M=a[3][1]; W=M.matrix_world.copy(); d=(W.to_3x3()@Vector((1,0,0))).normalized(); M.hide_render=True
    for q in group_children(M): q.hide_render=True
    m=akash_missile(None,'AkF'); SUBJ['m']=m; m.rotation_mode='QUATERNION'; m.rotation_quaternion=W.to_quaternion(); rocket_flame(m,-2.9,.26,6,'ak'); FP=MATS['flame_ak'].node_tree.nodes['POWER'].inputs[1]; g=glow((-4,0,0),7,(1,.62,.28),3.,m); K=g.data.materials[0].node_tree.nodes['K'].inputs[1]; G=light('POINT',(0,0,0),0,(1,.55,.22),.8); T=trail(110,'b',6.,st=11.); p0=W.translation.copy(); fx('launch',p0-d*6+Vector((0,-1,-3.4)),13,10,1.7,5.); c.data.lens=24; fin(5200)
    def pth(f): t=max(0,f-10)/24; return p0+d*(16*t+75*t*t)+Vector((0,0,-1.5*t*t))
    def u(f):
        p=pth(f); m.location=p; key(m,f); k=smooth(9,11,f); FP.default_value=60*k; K.default_value=3*k; [w.keyframe_insert('default_value',frame=f) for w in(FP,K)]; G.location=p-d*5; G.data.energy=150000*k; key(G,f); G.data.keyframe_insert('energy',frame=f); do_trail(T,lambda b:pth(b)-d*4,f,11,2.3); look(c,Vector((-11.5,-12.4,z+1.2))+shake(f,.01+.09*k*math.exp(-(f-10)/20),2.),Vector((0,0,z+3.6)).lerp(p,smooth(12,40,f)*.85)); key(c,f)
    return u
@re_('G6',2.5)
def _(c,n):
    h,r=kash2(7,'day',(52,0,335),1.,22); T=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-600,1800,2600),r.uniform(-900,900,2600))]; trees2(T,'conifer',2,smin=1.,smax=2.); mist(0,2600,-900,900,160,18,700,.65,4,8000); c.data.lens=40; E=[(1500,260,1240,8),(1750,-160,1420,20),(1380,40,1050,33),(1850,300,1560,44)]; K=[]
    for i,(x,y,z,f0) in enumerate(E): fx('air',(x,y,z),400,f0,1.5,6,flip=i%2==0)
    for i,(x,y,z,f0) in enumerate(E): s=streak(f'It{i}'); s.scale=(1.6,)*3; K.append((s,Vector((x,y,z)),f0,Vector((-520,(-1)**i*120,-900))))
    fin(14000)
    def u(f):
        for s,e,f0,d in K: a=(f0-f)/24; s.location=e+d*max(a,0)*1.1 if a>=0 else Vector((0,0,-900)); s.rotation_euler=(-d).to_track_quat('X','Z').to_euler(); key(s,f)
        look(c,E3((-500,-40,420),(-460,-40,440),f/n),(1000,60,930)); key(c,f)
    return u
# ===== H  Chinese-origin system operated by Pakistan ==========================
@re_('H1',3.)
def _(c,n):
    pkfield2('dawn',.95,(72,0,300)); T,P,R,tu=hq9_site2(1); c.data.lens=27; fin(1900,None,(.60,.47,.36))
    def u(f): t=f/n; tu.rotation_euler=(0,0,.3+.9*t); tu.keyframe_insert('rotation_euler',frame=f); look(c,E3((9,-25,1.7),(3,-28,6.5),t),E3((-3,2,4.6),(-2,6,4.8),t)); key(c,f)
    return u
def h_site2(): pkfield2('dawn',.95,(72,0,300)); T,P,R,tu=hq9_site2(1); tu.rotation_euler=(0,0,.8); return T,P,R,tu
@re_('H2',3.5,True)
def _(c,n):
    T,P,R,tu=h_site2()
    for o in list(bpy.data.objects):
        if o.name.startswith('P') and o.type=='EMPTY' and o.parent is None and o.location.length<40 and 'rig' in [x.name[:3] for x in o.children]: [setattr(x,'hide_render',True) for x in group_children(o)]
    c.data.lens=24; H=[(-6,-13,1,16),(12,10,1,34),(-14,4,1,46)]; M=[streak('Mi1'),streak('Mi2')]
    for i,(x,y,z,f0) in enumerate(H): fx('blast2' if i%2==0 else 'blast1',(x,y,z-1),40-4*i,f0,1.1,4.6,flip=i==1)
    fx('plume',(-6,-8,1),46,40,1.,4.5); db=[]; r=np.random.default_rng(5); d=mat('deb',(.03,.028,.025),.8)
    for i in range(110): o=box('db',(0,0,-50),tuple(r.uniform(.05,.42,3)*(1,1,.4)),d); v=Vector((r.normal(0,11),r.normal(-3,9),r.uniform(9,27))); db.append((o,v,H[i%3],r.uniform(-9,9,3)))
    fin(1900,None,(.60,.47,.36))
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
        s=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in H); look(c,E3((15,-43.5,3.2),(12,-42,3.6),f/n)+shake(f,.02+.32*s,2.2),E3((-1,0,11),(-1,0,13),f/n)); key(c,f)
    return u
@re_('H3',3.5)
def _(c,n):
    pkfield2('dawn',.8,(72,0,300)); q=HU.person; T,P,R,tu=hq9_site2(1); tu.rotation_euler=(.55,.35,.8); P[0].rotation_euler=(.5,-.63,0); P[1].rotation_euler=(.5,-.63,0); c.data.lens=30
    for o in list(bpy.data.objects):
        if o.name.startswith('rig'): [setattr(x,'hide_render',True) for x in group_children(o.parent)]
    for i,(x,y,s) in enumerate(((-6,-9,46),(11,13,52),(-15,7,40))): fx('plume',(x,y,1.5),s,-12-23*i,1.,4.8,True,i%2==1); light('POINT',(x,y-3,4),4200,(1,.42,.12),2); glow((x,y-1.5,2.5),7,(1,.45,.15),1.4)
    r=np.random.default_rng(5); d=mat('deb',(.03,.028,.025),.8); rocks(-30,30,-28,18,900,.012,(.02,.16),8,(.06,.05,.042)); [box('db',(x,y,.05),tuple(r.uniform(.04,.22,3)*(1.6,1,.3)),d,None,0,tuple(r.uniform(-.35,.35,2))+(r.uniform(0,6),)) for x,y in zip(r.uniform(-26,26,140),r.uniform(-20,18,140))]; merged('sct',[rect(x,y,s,s*.8,.012) for x,y,s in((-6,-9,16),(11,13,14),(-15,7,12))],mat('scorch',(.035,.031,.028),.95,noise=.5,nscale=.6)); fin(1300,None,(.45,.37,.31))
    def u(f): t=f/n; look(c,E3((15,-33,.8),(9,-28.5,1.5),t)+shake(f,.01,.6),E3((-3,0,6.0),(-3,0,7.5),t)); key(c,f)
    return u
# ===== I  Nur Khan (dramatised layout) ========================================
def nk2(p='blue',k=1.35,fl=.9):
    sky(p,(78,0,70),k); base2('pk',floods=fl); q=dict(CUR); pk_town(-100,700,62,22,3,.42,17); pk_town(900,-420,30,18,4,.4,17); pk_town(-500,-430,54,18,5,.4,17); road([(x,-155) for x in range(-1500,1501,30)],11); road([(x,430) for x in range(-1500,1501,30)],11); signboard('sg_rwp',-210,-146,0,math.pi/2,6,2.6,3.2); [lamp_post(x,-148,0,True,-math.pi/2,500) for x in range(-600,601,60)]
    m=mat('c130',(.30,.32,.32),.5,noise=.1)
    for x in(-110,-50,60,120,190):
        e=empty('tpt',None,(x,182,0)); e.rotation_euler=(0,0,-math.pi/2); loft('f',[(14,.2,2.6,3.2,2),(12,1.6,1.4,4.6,2.2),(8,2.1,1.0,5.2,2.3),(-3,2.1,1.0,5.2,2.3),(-13,.7,4.2,5.6,2)],m,e,24,30); wing('w',[(4,0,4.9,4.6,.12),(3.2,20,5.2,2.2,.1)],m,e); wing('t',[(-10,0,5.2,3,.1),(-11,7.5,5.4,1.6,.1)],m,e); wing('v',[(-7.5,0,4.8,5.4,.1),(-10.6,0,11.6,2.6,.1)],m,e,True,False); box('ck',(12.2,0,4.0),(1.6,2.4,.7),gls(),e,.1)
        for y in(5,-5,10,-10): cyl('en',(6.4,y,4.7),(1.6,y,4.8),.6,.45,m,e); disc('pr',(6.55,y,4.7),(1,0,0),2.0,mat('prop',(.08,.08,.08),.5,alpha=.18),e); box('bl',(6.5,y,4.7),(.05,.22,3.9),chas(),e)
        for wx,wy in((9.5,.4),(9.5,-.4),(1,1.9),(-1,1.9),(1,-1.9),(-1,-1.9)): cyl('wh',(wx,wy-.2,.55),(wx,wy+.2,.55),.55,.55,mat('tyreV',(.018,.017,.015),.9),e,16)
    for v,x,y,a in((bowser(True,(.42,.37,.25)),-80,160,10),(fire_truck(),20,152,0),(tug2(),90,163,180),(bus((.32,.36,.30)),-215,205,90),(jeep((.34,.29,.18)),0,158,180),(pickup(),-330,-155,0),(bus((.40,.10,.05)),-120,-152,0),(pickup((.10,.12,.16)),60,-158,180),(pickup((.5,.5,.5)),180,-152,0)): at(v,x,y,a)
    mist(-900,900,320,900,6,14,360,.45,5); mist(-900,900,-420,-190,4,10,280,.4,7)
@re_('I1',4.)
def _(c,n):
    nk2(); c.data.lens=28; fin(3600)
    def u(f): t=f/n; look(c,E3((-500,-300,230),(-330,-200,120),t),E3((-60,150,-30),(0,190,0),t),2-2*t); key(c,f)
    return u
@re_('I2',3.5,True)
def _(c,n):
    nk2(); c.data.lens=30; M=[streak('Mi1'),streak('Mi2')]
    for i,(x,y,z,f0) in enumerate(IH): fx('blast1' if i%2 else 'blast2',(x,y-14,z-2),92-8*i,f0,1.,7.5,flip=i%2==1)
    fx('plume',(-72,228,2),110,46,1.,4.5); fin(3200)
    def u(f):
        for i,m in enumerate(M): x,y,z,f0=IH[i]; a=(f0-f)/24; place(m,(x+60*a,y-330*a,z+130*a) if a>=0 else (0,0,-400),100,-22); key(m,f)
        s=sum(math.exp(-max(0,f-a[3])/8.)*(f>=a[3]) for a in IH); look(c,E3((-34,-70,24),(-24,-60,27),f/n)+shake(f,.03+.6*s,2.2),E3((0,220,36),(6,220,42),f/n)); key(c,f)
    return u
@re_('I3',4.5)
def _(c,n):
    nk2('dawn',.85,.5); c.data.lens=28
    for i,(x,y,z,_f) in enumerate(IH): fx('plume',(x,y-8,1),(150,122,96,110)[i],-14-19*i,.8,4.2,True,i%2==1); light('POINT',(x,y-22,10),50000,(1,.42,.12),5); glow((x,y-20,8),26,(1,.45,.15),1.)
    fin(3000)
    def u(f): t=f/n; look(c,E3((-190,-60,46),(-270,-230,150),t),E3((0,215,44),(10,190,36),t)); key(c,f)
    return u
SH['F3b']=SH['F3']   # second view of the Indian control room, for the action cut
if __name__=='__main__': S1.main()
