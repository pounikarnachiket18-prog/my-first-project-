"""Part 1, shot by shot. usage: shots.py SHOT FIRST LAST STEP OUTDIR [scale%] [samples]; LAST=0 means the whole shot."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
from cast import *; from pose import *; from sets import *
shot,f0,f1,step,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; pc=int(sys.argv[6]) if len(sys.argv)>6 else 50; spp=int(sys.argv[7]) if len(sys.argv)>7 else 12
S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.samples=spp; C.use_denoising=True; C.denoising_quality='BALANCED'; C.seed=7; C.max_bounces=4; C.transparent_max_bounces=12; C.caustics_reflective=C.caustics_refractive=False; S.render.use_persistent_data=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=pc; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'
S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('TH','4'))
CH=[]; PH=[]
WARM=(1,.56,.26); MOON=(.34,.52,1)
def phone_call(c,ph,s):
    """Phone on the ear, lying in the palm: fingers wrap the front edge, thumb runs up the back one."""
    sg=1 if s=='L' else -1; k=c['k']; M0=Matrix.Translation((sg*.09,k['eye'].y+.07,k['eye'].z-.052))@Matrix.Rotation(math.radians(-sg*10),4,'Y')@Matrix.Rotation(math.radians(-36),4,'X')@Matrix.Rotation(math.radians(sg*90+180),4,'Z')
    attach(c,'head',ph,M0); q=c['rig'].matrix_world.inverted()@ph.matrix_world; R=q.to_3x3().normalized(); up=R.col[2].copy(); inn=-R.col[1]; fw=R.col[0].copy()
    if fw.y>0: fw=-fw
    rot(c,'clavicle.'+s,0,-sg*4,0); f=(up*.98+fw*.2).normalized(); wr=q.translation-up*.04-inn*.0225-f*.07-fw*.008
    arm(c,s,wr,elbow(c,s,wr),fingers=f,palm=inn+f*.12); grip(c,s,sdf_box(q,(.036,.00425,.075)))
def sA():
    wada_room(); palang(.25,0,l=2.3,h=.62); chappals(-.43,-.16,14); lota((-.36,.62,0)); trunk((.1,.95,0)); c=intruder(); CH.append(c); r=c['rig']; X=head(c).z-.3; r.matrix_world=Matrix.Translation((X,.4,.235))@Matrix.Rotation(math.radians(-90),4,'Y'); world((.01,.016,.03),.6); inv=r.matrix_world.inverted()
    tc=torch(); cam=camera(33,3.2); beam=spot((0,0,0),(0,0,0),11,(1,.84,.6),80,.7); glow=point((0,0,0),.5,(1,.84,.6),.03); area((-1.6,-1.7,1.6),(0,0,.1),16,MOON,.8); area((-.95,.95,.45),(-.4,.3,.25),5,(.4,.6,1),.3); area((1.5,-1.5,1.9),(0,0,.5),14,WARM,.3)
    def f(t):
        reset(c); g=ease(t,.6,2.5); up=ease(t,2.7,3.05); turn(c,spine01=(3,0,0),neck01=(-3,0,0),head=(-3+5*ease(t,2.6,3.6),-4,-6+6*up)); express(c,frown=.35+.4*up,wide=.25+.35*up,smile=0,blinkv=blink(t,(1.3,)))
        eyes(c,yaw=(1-up)*-14,pitch=0)
        tip=Vector((-.13+.02*g,-.02-.3*g,.021)); a=math.radians(112+9*g); d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0))
        tc.matrix_world=Matrix.Translation(tip)@Matrix((side,Vector((0,0,1)),d)).transposed().to_4x4()@Matrix.Rotation(.9*g,4,'Z'); ln=tip+d*.2+Vector((0,0,.004)); aim(beam,ln,Vector((-.33,.3,.25))); glow.location=ln+Vector((0,0,.05))
        m=inv.to_3x3(); fd=(side-d*.12).normalized(); w=tip+d*.046-fd*.088+Vector((0,0,.047)); arm(c,'R',inv@w,m@Vector((.5,-.5,.5)),fingers=m@(fd+Vector((0,0,-.03))),palm=m@(Vector((0,0,-1))+fd*.1)); grip(c,'R',union(sdf_rod(inv@tip,inv@(tip+d*.135),.018),sdf_plane(inv@Vector((0,0,0)),m@Vector((0,0,1)))),opp=8,thumb=(14,22,20))
        arm(c,'L',inv@Vector((.25,.2,.33)),m@Vector((.3,-1,0)),fingers=m@Vector((-1,-.1,-.5)),palm=m@Vector((0,0,-1)))
        p=ease(t,0,4); aim(cam,(-.17,-1.0+.16*p,.18+.02*p),(-.19,.3,.235)); cam.data.dof.focus_distance=1.25-.16*p
    return f
def sB():
    wada_room(); c=ananya(); c['k']=marks(c); ph=phone(); world((.012,.02,.035),.7); z=c['k']['eye'].z
    wd=wood('fw'); frame((-.34,1.99,z+.2),.34,.44,picture('warli'),wd); fl,lp=niche((.36,1.99,z+.02),3); toran(-.75,.75,1.93,z+.66)
    key=area((.75,-.8,z-.12),(0,0,z-.03),11,WARM,.3); area((-1.1,-.65,z+.45),(0,0,z-.05),9,MOON,.55); area((-.7,.9,z+.55),(0,0,z),13,MOON,.35); area((-1.9,-.5,2.3),(.2,2,1.4),30,MOON,.25); cam=camera(62,4)
    W=voice('v02',.35)
    def f(t):
        reset(c); lk=ease(t,1.45,2.05); br=math.sin(t*3.6); w=W(t)
        turn(c,spine02=(1.1*br,0,0),spine01=(.5*br,0,1.5*math.sin(t*.9)),neck01=(3-2*lk,1,-3),head=(5-5*lk+1.6*w+.6*math.sin(t*2.3),-3+math.sin(t*1.3),-7+13*lk+1.2*math.sin(t*1.7)))
        eyes(c,yaw=8-20*ease(t,1.45,1.65)+2*math.sin(t*5)*(t<1.4),pitch=6*(1-lk)); express(c,mouth=w,blinkv=blink(t,(.2,1.45,3.55)),fear=.55+.35*lk,wide=.15+.5*lk,part=.22+.25*lk)
        phone_call(c,ph,'R'); arm(c,'L',(.2,-.1,z-.62),(.5,.6,-.4)); lp.data.energy=3+.5*math.sin(t*17)+.3*math.sin(t*29); key.data.energy=11+.7*math.sin(t*17)+.5*math.sin(t*31)
        p=ease(t,0,4); aim(cam,(.06,-1.28+.16*p,z+.0),(.0,0,z-.04)); cam.data.dof.focus_distance=1.16-.16*p
    return f
def sC():
    c=aaji(); CH.append(c); c['k']=marks(c); ph=phone('ph2',(.18,.03,.03)); PH.append(ph); z=c['k']['eye'].z; world((.05,.04,.03),.5)
    box('wall',(0,1.25,1.5),(6,.1,3),plaster('buff',(.3,.235,.15),(.4,.32,.21)),0); wd=wood('fw'); clock((.2,1.19,z+.27),.15)
    frame((-.27,1.2,z+.24),.22,.29,picture('ajoba'),wd,True); samai((.33,1.06,z-.33)); toran(-.7,.7,1.17,z+.62)
    key=area((.8,-.75,z+.25),(0,0,z-.04),14,(1,.66,.38),.35); area((-1.1,-.8,z+.2),(0,0,z-.05),5,(.55,.68,1),.6); area((.7,.8,z+.5),(0,0,z),9,(1,.62,.32),.3); area((0,.1,2.6),(0,1.2,1.5),22,(1,.72,.45),.6); cam=camera(62,4)
    W=voice('v03',.45)
    def f(t):
        reset(c); w=W(t); br=math.sin(t*3); ls=ease(t,2.4,2.9)
        turn(c,spine02=(.9*br,0,0),spine01=(.4*br,0,-1),neck01=(2,0,2),head=(2+1.8*w-2*ls,3+1.2*math.sin(t*1.4),5-7*ls+1.5*math.sin(t*1.9)))
        eyes(c,yaw=-6+4*math.sin(t*2.2)*(1-ls)+6*ls,pitch=-1); express(c,mouth=w,blinkv=blink(t,(.95,2.6)),fear=.7,wide=.35+.45*ls,part=.1+.2*ls)
        phone_call(c,ph,'R'); arm(c,'L',(.21,-.12,z-.58),(.5,.6,-.4))
        p=ease(t,0,4); aim(cam,(-.05,-1.45+.15*p,z-.01),(.0,0,z-.05)); cam.data.dof.focus_distance=1.32-.15*p
    return f

def bed_view(z):
    """The bedroom as it looks behind Ananya."""
    wada_room(); wd=wood('fw'); frame((-.34,1.99,z+.2),.34,.44,picture('warli'),wd); r=niche((.36,1.99,z+.02),3); toran(-.75,.75,1.93,z+.66); return r
def s04():
    """His fingers let go of the torch and crawl back into the dark."""
    f0=sA(); c=next(iter(CH)); r=c['rig']; inv=r.matrix_world.inverted(); cam=S.camera; cam.data.lens=40
    def f(t):
        f0(3.8); ch=c; m=inv.to_3x3(); g=ease(t,.5,2.7); tip=Vector((-.11,-.32,.021)); a=math.radians(121); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); fd=(sd-d*.12).normalized(); w0=tip+d*.046-fd*.088+Vector((0,0,.047))
        w=w0+Vector((.12*g,.62*g,.016*math.sin(math.pi*min(1,g*3)))); arm(c,'R',inv@w,m@Vector((.5,-.5,.5)),fingers=m@(fd+Vector((0,.5*g,-.05-.12*g))),palm=m@(Vector((0,0,-1))+fd*.1)); k=ease(t,.2,.7)
        if k>0: q=[18+16*math.sin(t*7.5-i*1.1)*(t<2.7)+10*g for i in range(4)]; curl(c,'R',[30+(x-12)*k for x in q],12)
        face(c,eye_left_closure=0); p=ease(t,0,3); aim(cam,(-.14,-.98+.06*p,.14),(-.12,-.1+.08*p,.07)); cam.data.dof.focus_distance=.8+.25*g
    return f
def aaji_shot(W,body,cam0,cam1,lens=62):
    """Aaji in her Nashik room; body(c,t,w) adds the acting."""
    f0=sC(); c=next(iter(CH)); cam=S.camera; cam.data.lens=lens; z=c['k']['eye'].z
    def f(t,T):
        reset(c); body(c,t,W(t)); p=ease(t,0,T); a=Vector(cam0).lerp(Vector(cam1),p); aim(cam,(a.x,a.y,z+a.z),(0,0,z-.05)); cam.data.dof.focus_distance=-a.y-.12
    return f,c,z
def s05():
    W=voice('v05',.5)
    def body(c,t,w):
        d=ease(t,3.2,3.8); turn(c,spine02=(.9*math.sin(t*2.6),0,0),neck01=(3+3*d,0,2),head=(3+2*w+2*d,2+1.2*math.sin(t*1.1),4-5*ease(t,.2,1.0)+1.5*math.sin(t*1.6))); eyes(c,yaw=-5+6*ease(t,.9,1.1)+2.5*math.sin(t*1.9),pitch=1-2*d)
        express(c,mouth=w,blinkv=blink(t,(.4,1.95,3.3,5.5)),fear=.6-.25*d,wide=.3+.1*d,frown=.3*d,part=.08); phone_call(c,PH[0],'R'); arm(c,'L',(.21,-.12,1.1),(.5,.6,-.4))
    f,_,_=aaji_shot(W,body,(.04,-1.5,-.02),(.02,-1.02,0)); return lambda t:f(t,6.2)
def s06():
    """Forced smile, diya burning low in front of her, eyes flicking to the bed."""
    c=ananya(); c['k']=marks(c); ph=phone(); world((.01,.016,.03),.6); z=c['k']['eye'].z; bed_view(z); wb=wood('ledge'); box('ledge',(.1,-.42,z-.4),(.9,.16,.04),wb); fl,lp=diya((.17,-.43,z-.38),9)
    key=area((.35,-.6,z-.35),(0,0,z-.05),9,WARM,.16); area((-1.1,-.6,z+.4),(0,0,z-.05),8,MOON,.5); area((-.7,.9,z+.55),(0,0,z),12,MOON,.35); cam=camera(62,3.2); W=voice('v06',.6)
    def f(t):
        reset(c); w=W(t); sm=ease(t,1.5,2.3)*(1-.5*ease(t,3.8,4.3)); dn=ease(t,.05,.35)*(1-ease(t,.7,1.0))+ease(t,3.75,4.0); turn(c,spine02=(1.3*math.sin(t*4.2),0,0),spine01=(0,0,2),neck01=(2,1,-2),head=(1+1.5*w+3*dn,-2+math.sin(t*1.3),3+1.5*math.sin(t*1.9)))
        eyes(c,yaw=-4+14*dn,pitch=17*dn); express(c,mouth=w*.9,blinkv=blink(t,(1.05,2.2,3.7)),fear=.85-.15*sm,wide=.45-.15*sm,smile=.62*sm,part=.1+.12*(1-sm)); phone_call(c,ph,'R'); arm(c,'L',(.2,-.1,z-.62),(.5,.6,-.4))
        k=.5*math.sin(t*19)+.35*math.sin(t*31); lp.data.energy=9+1.5*k; key.data.energy=9+1.2*k; fl.scale=(1,1,1+.12*k); p=ease(t,0,4.4); aim(cam,(-.1+.04*p,-1.34+.12*p,z-.1),(.01,0,z-.085)); cam.data.dof.focus_distance=1.2-.12*p
    return f
def s07():
    """Second phone in her other hand: she is already dialling."""
    W=voice('v07',.35); k2=phone('ph3',(.02,.02,.022))
    def body(c,t,w):
        z=c['k']['eye'].z; up=ease(t,2.2,2.6)*(1-ease(t,3.9,4.2)); lo=1-up; turn(c,spine02=(1+.9*math.sin(t*3.2),0,0),neck01=(4+5*lo,0,3),head=(3+9*lo+1.8*w,2,7*lo-3*up+1.2*math.sin(t*1.9))); eyes(c,yaw=4*lo-5*up,pitch=13*lo); express(c,mouth=w,blinkv=blink(t,(.3,2.25,3.9)),fear=.35,frown=.5,wide=.2+.3*up,part=.06); phone_call(c,PH[0],'R')
        M=Matrix.Translation((.095,-.31,z-.27+.012*math.sin(t*2)))@Matrix.Rotation(math.radians(14),4,'Z')@Matrix.Rotation(math.radians(48),4,'X')@Matrix.Rotation(math.pi,4,'Z'); k2.matrix_world=M; R=M.to_3x3(); u=R.col[2].copy(); n=R.col[1].copy(); sd=Vector((-1,0,0)); fg=(u*.75+sd*.66).normalized()
        arm(c,'L',M.translation-n*.024-fg*.07-u*.012,(.55,.1,-1),fingers=fg,palm=n); grip(c,'L',sdf_box(M,(.036,.00425,.075)))
    f,_,_=aaji_shot(W,body,(.1,-1.62,-.1),(.06,-1.45,-.09),58); return lambda t:f(t,4.3)
def s08():
    """Close: her hand throws the iron bolt across the bedroom door."""
    c=ananya(); P,iron=corridor(); c['k']=marks(c); c['rig'].matrix_world=Matrix.Translation((.17,-.38,0))@Matrix.Rotation(math.pi,4,'Z'); inv=c['rig'].matrix_world.inverted(); zb=1.16; world((.012,.016,.03),.6)
    rod=mesh_obj('rod',*tube([(-.19,0,0),(.15,0,0)],.0105,14),iron); kn=mesh_obj('kn',*tube([(.13,0,0),(.13,0,-.05)],.008,10),iron); kn.parent=rod
    for x in (-.24,-.07,.07): box('brk',(x,-.045,zb),(.03,.05,.045),iron,.004); 
    for x in (-.155,.0): box('plt',(x,-.026,zb),(.12 if x<-.1 else .25,.006,.075),iron,.003)
    key=area((-.25,-.95,1.75),(0,0,zb),13,WARM,.25); area((-1.1,-.7,1.3),(0,0,zb),12,MOON,.5); area((.1,-.5,2.3),(0,0,zb),6,WARM,.2); cam=camera(44,3.2)
    def f(t):
        reset(c); g=ease(t,.35,.72)-.12*ease(t,.72,.8)*0; x=.17*(1-g); rod.location=(x,-.052,zb); sh=.004*math.exp(-9*max(0,t-.72))*math.sin(80*(t-.72))*(t>.72)
        m=inv.to_3x3(); turn(c,spine01=(5,0,-6*g),neck01=(6,0,0)); w=Vector((x+.075,-.083,zb-.072)); fg=Vector((-.28,.12,1)); arm(c,'R',inv@w,m@Vector((.7,-.35,-.9)),fingers=m@fg,palm=m@Vector((-.15,1,0))); grip(c,'R',union(sdf_rod(inv@Vector((-.2,-.052,zb)),inv@Vector((.4,-.052,zb)),.0105),sdf_plane(inv@Vector((0,-.02,0)),m@Vector((0,-1,0)))),opp=10); arm(c,'L',(.2,-.05,.75),(.5,.6,-.4))
        aim(cam,(-.3+.03*t,-.78+sh,zb+.1),(.03,-.02,zb+sh*2)); cam.data.dof.focus_distance=.74
    return f
def s09():
    """Back to the door, breathing. Something hits it from the inside."""
    c=ananya(); P,iron=corridor(); c['k']=marks(c); z=c['k']['eye'].z; c['rig'].matrix_world=Matrix.Translation((0,-.19,0)); tc=torch(); ph=phone(); world((.012,.018,.035),.7); rest=[(o,o.location.copy()) for o in P]; H=1.15
    key=area((.9,-1.15,z-.2),(0,-.2,z-.05),12,WARM,.3); area((-1.2,-1.0,z+.5),(0,-.2,z-.05),10,MOON,.5); crack=area((0,.25,z),(0,-.6,z),0,(1,.85,.6),.3); cam=camera(50,3.5); import random; rn=random.Random(2); dust=simple_mat('dust',(.5,.42,.3),.9); D=[]
    for i in range(70): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rn.uniform(.0008,.0022)); o=bpy.context.object; o.data.materials.append(dust); D.append((o,rn.uniform(-.5,.5),rn.uniform(-.14,-.04),rn.uniform(.05,.3),rn.uniform(-.15,.15)))
    def f(t):
        reset(c); k=0
        for h in (H,H+.62): k+=(t>=h)*math.exp(-7*max(0,t-h))*math.cos(46*(t-h))
        j=(t>=H)*math.exp(-2.2*max(0,t-H)); hit=ease(t,H,H+.07)
        for o,l in rest: o.location=l+Vector((0,-.016*k,0))
        turn(c,spine01=(1-9*hit*j+2*math.sin(t*6),0,0),spine02=(2*math.sin(t*6),0,0),neck01=(2+5*j*hit,0,0),head=(-4+8*hit*j,2,-3+20*ease(t,1.3,1.6)*(1-.3*ease(t,2.2,2.5)))); eyes(c,yaw=-2+12*ease(t,1.22,1.34),pitch=-3*(1-hit)); express(c,blinkv=max(blink(t,(.45,)),.9*blink(t,(H+.07,),.22)),fear=.7+.25*hit,wide=.15+.65*hit,part=.35+.1*math.sin(t*6),mouth=.45*hit*j)
        M=Matrix.Translation((-.1,-.2,z-.37))@Matrix.Rotation(math.radians(-14),4,'X')@Matrix.Rotation(math.radians(8),4,'Y')@Matrix.Rotation(math.pi,4,'Z'); ph.matrix_world=c['rig'].matrix_world@M; R=M.to_3x3(); u,n=R.col[2].copy(),-R.col[1]; fg=(u*.7+Vector((1,0,0))*.72).normalized()
        arm(c,'R',M.translation+n*-.022*1-fg*.07,(-.7,.1,-1),fingers=fg,palm=n) ; grip(c,'R',sdf_box(M,(.036,.00425,.075))); arm(c,'L',(.3,.13,z-.42),(.8,.2,-.6),fingers=(.25,-.05,.9),palm=(0,1,0)); curl(c,'L',(8,5,7,11),4)
        for o,x,y,dz,vx in D: q=t-H; o.location=(x+vx*max(0,q),y-.25-.1*max(0,q),2.05 if q<0 else 2.1-dz-.9*q*q-.25*q)
        aim(cam,(.1,-1.62+.1*ease(t,0,2.6)+.012*k,z+.03-.008*k),(0,-.15,z-.07)); cam.data.dof.focus_distance=1.35
    return f
def s10():
    """Down the stairs, torch in hand, counting."""
    c=ananya(); c['k']=marks(c); z=c['k']['eye'].z; stairs(); sw=plaster('bk',(.08,.045,.018),(.17,.1,.04)); box('bw',(-1.1,0,1),(.1,6,6),sw,0); box('bw2',(1,-2.2,0),(6,.1,7),sw,0); wd=wood('fw'); frame((0,0,0),.34,.44,picture('warli'),wd) if 0 else None; point((-.7,-.55,1.9),9,(1,.5,.2),.06); ph=phone(); tc=torch(); world((.01,.015,.03),.6); A0=Matrix.Rotation(math.radians(90),4,'Z'); r=c['rig']; z0=.0
    beam=spot((0,0,0),(1,0,0),26,(1,.84,.6),58,.7); k1=area((3,-1.2,1.2),(1,0,1),22,WARM,.35); k2=area((.5,-1.3,2.3),(1.2,0,1),16,MOON,.6); rim=area((-.6,.2,2.4),(1,0,1.2),20,MOON,.4); cam=camera(46,3.2)
    def f(t):
        reset(c); n=t/.92; k=math.floor(n); q=n-k; s=k+ease(q,.0,.75); x=.14+.27*s; zz=-.2*s+.028*math.sin(math.pi*min(1,q/.75))-.02*math.sin(math.pi*max(0,(q-.75)/.25)); sw=1 if k%2 else -1
        r.matrix_world=Matrix.Translation((x,0,zz))@A0; turn(c,spine01=(4,1.5*sw*math.sin(math.pi*q),3*sw*math.sin(math.pi*q)),neck01=(5,0,-1),head=(9,-1,-5+2*math.sin(t*2))); eyes(c,yaw=-3+6*math.sin(t*2.7),pitch=8); express(c,fear=.75,wide=.35,part=.24+.08*math.sin(t*5),blinkv=blink(t,(.9,2.3)))
        phone_call(c,ph,'R'); w=Vector((.13,-.3,z-.36)); d=Vector((-.3,-1,-.75)).normalized(); M=Matrix.Translation(w)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); tc.matrix_world=r.matrix_world@M@Matrix.Translation((0,0,-.03)); fg=Vector((-1,-.25,-.1)).normalized(); arm(c,'L',w-fg*.075+Vector((0,0,.0))+d*.02+Vector((0,0,.03)),(.6,.2,-1),fingers=fg,palm=(0,-.1,-1)); a,b=w-d*.03,w+d*.1; grip(c,'L',sdf_rod(a,b,.018),opp=8,thumb=(14,22,20))
        g=r.matrix_world@(w+d*.17); aim(beam,g,g+(r.matrix_world.to_3x3()@d)); h=r.matrix_world@Vector((0,0,z)); k1.location=h+Vector((1.1,-.9,-.35)); aim(k1,k1.location,h); aim(k2,h+Vector((.5,1.1,.5))*1+Vector((0,-.0,0)),h); aim(rim,h+Vector((-.9,-.35,.6)),h)
        aim(cam,h+Vector((1.34,.26,-.05)),h+Vector((0,0,-.14)),1.2*math.sin(t*3.4)); cam.data.dof.focus_distance=1.22
    return f
def s11():
    """Her feet know the house: seven, then straight over the broken eighth."""
    c=ananya(); stairs(); r=c['rig']; A0=Matrix.Rotation(math.radians(90),4,'Z'); world((.012,.018,.035),.8); B=8; x8=(B+.5)*.27; z8=-B*.2; gd=simple_mat('payal',(.75,.72,.68),.2,1)
    for s in 'LR':
        a=r.data.bones['lowerleg02.'+s].tail_local; fa=ankle_rest(c,s); bvh=surf(c); pts=[]
        for i in range(25): q=2*math.pi*i/24; o=fa+Vector((0,.0,.03)); d=Vector((math.cos(q),math.sin(q),.12*math.sin(q))); h,n,_,_=bvh.ray_cast(o+d*.14,-d); pts.append((h if h else o+d*.04)+d*.0035-Vector((0,0,.008)))
        bind(mesh_obj('payal',*tube(pts,.0019,6),gd),c['body'],r,'lowerleg02.'+s)
        V=[tube([p-Vector((0,0,.002)),p-Vector((0,0,.006)),p-Vector((0,0,.01))],[.0008,.0032,.0012],6) for p in pts[:-1:2]]; bind(mesh_obj('ghungroo',*merge(V),gd),c['body'],r,'lowerleg02.'+s)
    area((x8+.9,-1.3,z8+.7),(x8,0,z8+.1),24,WARM,.3); area((x8-.9,-1.0,z8+1.4),(x8,0,z8),22,MOON,.6); under=area((x8,.1,z8-.9),(x8,0,z8),4,(.35,.5,1),.4); cam=camera(44,3.5); hip=None; aL,aR=ankle_rest(c,'L'),ankle_rest(c,'R')
    def foot(k): return Vector((((k+.5)*.27)-.05,0,-k*.2))
    def f(t):
        reset(c); st=lambda a,b,k0,k1,up:(lambda g:(foot(k0).lerp(foot(k1),g)+Vector((0,0,up*math.sin(math.pi*g)**.8)),g))(ease(t,a,b))
        pL,gL=st(.0,.55,5,7,.1); pR,gR=st(1.35,2.3,6,9,.17); pL2,gL2=st(2.75,3.5,7,10,.16)
        if t>2.75: pL,gL=pL2,gL2
        bx=(pL.x+pR.x)/2+.0; bz=min(pL.z,pR.z)+.055+.0*t; 
        if t<1.35: bz=-1.4+.03+.2*.5*(1-ease(t,.2,.6))*.9
        elif t<2.75: bz=-1.37-.36*ease(t,1.7,2.35)
        else: bz=-1.73-.16*ease(t,3.0,3.5)
        r.matrix_world=Matrix.Translation((bx,0,bz))@A0; I=r.matrix_world.inverted()
        for s,p,g,rest in (('L',pL,gL,aL),('R',pR,gR,aR)):
            y=.075 if s=='L' else -.075; air=math.sin(math.pi*g) if 0<g<1 else 0; leg(c,s,I@Vector((p.x-.02,y,p.z+rest.z+.005)),pitch=26*air)
        q=ease(t,.9,2.4); aim(cam,(x8-.2+.24*q,-1.5,z8+.45),(x8-.24+.28*q,0,z8+.12)); cam.data.dof.focus_distance=1.52
    return f
def doorway(lens,fst=3.2):
    rn,li=threshold(); tl,tp=tulsi((-.42,3.9,-.13),1.15); c=vinayak(); c['k']=marks(c); z=c['k']['eye'].z; c['rig'].matrix_world=Matrix.Translation((0,.34,0)); world((.02,.03,.055),.8); key=area((.75,-.75,z+.1),(0,.3,z-.05),13,WARM,.35); area((-1.0,-.5,z+.3),(0,.3,z-.05),5,MOON,.5); rim=area((-.8,1.25,z+.6),(0,.3,z),16,(.45,.62,1),.35); area((.9,1.2,z+.5),(0,.3,z),9,(.45,.62,1),.3); cam=camera(lens,fst)
    for s in (-1,1): pass
    return rn,li,c,z,key,cam
def keys(c):
    br=simple_mat('key',(.6,.4,.15),.25,1); st=simple_mat('keys',(.5,.48,.45),.3,1); R=12; P=[tube([Vector((.021*math.cos(2*math.pi*i/20),0,.021*math.sin(2*math.pi*i/20))) for i in range(21)],.0017,6)]; o=mesh_obj('kring',*merge(P),st); Q=[]
    for i,a in enumerate((-.5,-.15,.2,.55)):
        d=Vector((math.sin(a),0,-math.cos(a))); e=Vector((math.cos(a),0,math.sin(a))); b=Vector((0,-.004*i,0))+d*.021; L=.055+.008*(i%2); q=[tube([b,b+d*L],.0022,6),tube([b+d*.004+e*.008*math.cos(x)+d*.008*math.sin(x) for x in (k*math.pi/6 for k in range(13))],.0016,5)]
        for j in (0,.008,.016): q.append(tube([b+d*(L-j),b+d*(L-j)+e*.009],.0018,4))
        Q+=q
    k=mesh_obj('kkeys',*merge(Q),br); k.parent=o; return o
def s12():
    """Lightning draws his outline first, then the warm light finds his face."""
    rn,li,c,z,key,cam=doorway(54); W=voice('v10',1.35); kr=keys(c)
    def f(t):
        reset(c); c['rig'].pose.bones['head'].scale=(1.1,1.1,1.1); rn.at(t); w=W(t); fl=flash(t,(.12,3.75)); li[0].data.energy=900*fl; key.data.energy=13*ease(t,.45,1.25)+.4; sm=ease(t,2.2,3.0); turn(c,spine02=(.8*math.sin(t*2),0,0),neck01=(3,0,0),head=(4+1.4*w,-4*sm,2+1.2*math.sin(t*1.2))); eyes(c,yaw=2,pitch=2); express(c,mouth=w*.9,blinkv=blink(t,(1.2,3.1)),smile=.45*sm,wide=.04)
        wr=Vector((-.2,-.27,z-.42+.006*math.sin(t*2))); arm(c,'R',wr,(-.7,.1,-1),fingers=(.45,-.75,.3),palm=(.3,.2,-1)); curl(c,'R',(42,48,54,60),30); upd(); h=c['rig'].matrix_world@c['rig'].pose.bones['finger2-2.R'].tail; kr.matrix_world=Matrix.Translation(h+Vector((0,-.004,-.022)))@Matrix.Rotation(math.radians(20+9*math.sin(t*5)*math.exp(-t*.5)),4,'Y'); arm(c,'L',(.25,-.03,z-.68),(.5,.6,-.4))
        p=ease(t,0,4.4); aim(cam,(.03,-1.56+.28*p,z-.04),(0,.3,z-.13+.04*p)); cam.data.dof.focus_distance=1.8-.28*p
    return f
def ananya_hall(lens=62):
    c=ananya(); c['k']=marks(c); z=c['k']['eye'].z; hall(z); ph=phone(); world((.014,.018,.03),.7); key=area((.8,-.85,z+.05),(0,0,z-.04),10,(.5,.66,1),.45); warm=area((-.95,-.3,z+.1),(0,0,z-.05),9,WARM,.3); area((.6,.95,z+.5),(0,0,z),12,WARM,.3); cam=camera(lens,3.5); return c,z,ph,key,warm,cam
def s13():
    """Relief: shoulders drop, eyes close, then open."""
    c,z,ph,key,warm,cam=ananya_hall()
    def f(t):
        reset(c); g=ease(t,.3,1.3); key.data.energy=10+70*flash(t,(1.9,)); turn(c,spine02=(-2+4*g,0,0),spine01=(0,0,1),neck01=(2+3*g,0,0),head=(-1+5*g-3*ease(t,1.5,2.2),-2-3*g,2)); eyes(c,yaw=0,pitch=-2); express(c,fear=.75-.3*g,wide=.3*(1-g),blinkv=.97*ease(t,.45,.8)*(1-ease(t,1.35,1.65)),smile=.28*g,part=.32*(1-.5*g)+.12*math.sin(t*3))
        phone_low(c,ph,z); arm(c,'L',(.2,-.1,z-.62),(.5,.6,-.4)); p=ease(t,0,2.6); aim(cam,(.05,-1.36+.06*p,z),(0,0,z-.06)); cam.data.dof.focus_distance=1.22-.06*p
    return f
def phone_low(c,ph,z):
    M=Matrix.Translation((-.1,-.24,z-.36))@Matrix.Rotation(math.radians(-20),4,'X')@Matrix.Rotation(math.pi,4,'Z'); ph.matrix_world=c['rig'].matrix_world@M; R=M.to_3x3(); u,n=R.col[2].copy(),-R.col[1]; fg=(u*.7+Vector((1,0,0))*.72).normalized(); arm(c,'R',M.translation-n*.022-fg*.07,(-.7,.1,-1),fingers=fg,palm=n); grip(c,'R',sdf_box(M,(.036,.00425,.075)))
def s14():
    """Her eyes travel: dry hair, dry shoulders, dry cloth."""
    rn,li,c,z,key,cam=doorway(85,4)
    def f(t):
        reset(c); c['rig'].pose.bones['head'].scale=(1.1,1.1,1.1); rn.at(t); li[0].data.energy=900*flash(t,(.35,)); turn(c,spine02=(.6*math.sin(t*2),0,0),neck01=(3,0,0),head=(3,0,3)); eyes(c,pitch=2); express(c,smile=.25,blinkv=blink(t,(1.0,))); arm(c,'L',(.25,-.03,z-.68),(.5,.6,-.4)); arm(c,'R',(-.25,-.03,z-.68),(-.5,.6,-.4)); g=ease(t,.5,2.3); aim(cam,(.34,-1.15,z+.1-.16*g),(.045+.03*g,.3,z+.055-.3*g)); cam.data.dof.focus_distance=1.44
    return f
def s15():
    """Dry chappals on a dry floor; the rain is right behind them."""
    rn,li,c,z,key,cam=doorway(35,4.5); r=c['rig']; area((.7,-.9,.6),(0,.25,.05),6,WARM,.3); area((-.9,1.5,.9),(0,.3,0),12,(.45,.62,1),.4); le=simple_mat('kl',(.2,.075,.025),.5); dk=simple_mat('kd',(.07,.02,.008),.45); rd=simple_mat('kp',(.45,.02,.02),.8); bvh=surf(c); LIFT=.014
    for s in 'LR':
        co=keys_np(c['body'].data.shape_keys.key_blocks[0])[:13380]; q=co[(co[:,2]<.05)&((co[:,0]>0)==(s=='L'))&(np.abs(co[:,0])<.35)&(np.abs(co[:,1])<.3)]; q=q[q[:,2]>-.01]; ys=np.linspace(q[:,1].min()-.012,q[:,1].max()+.01,22); ol=[];orr=[]
        for y in ys:
            k=q[np.abs(q[:,1]-y)<.018]; 
            if len(k)<2: k=q[np.argsort(np.abs(q[:,1]-y))[:4]]
            e=.007; ol.append((k[:,0].min()-e,y)); orr.append((k[:,0].max()+e,y))
        poly=ol+orr[::-1]; n=len(poly); cx=sum(p[0] for p in poly)/n; V=[(cx+(x-cx)*1.0,y,h) for h in (-LIFT,-.001) for x,y in poly]; so=mesh_obj('sole',V,[list(range(n)),list(range(n,2*n))[::-1]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],le,False); so.parent=r; st=[]
        y0=ys[0]; L=ys[-1]-ys[0]
        for u in (.36,.43,.5):
            y=y0+L*u; i=int(u*21); xa,xb=ol[i][0],orr[i][0]; P=[]
            for a in range(15): x=xa+(xb-xa)*a/14; h,nn,_,_=bvh.ray_cast(Vector((x,y,.3)),Vector((0,0,-1))); P.append(Vector((x,y,(h.z+.0035) if h and .0<h.z<.14 else .0)))
            P=[P[0]]+[(P[a-1]+P[a]*2+P[a+1])/4+Vector((0,0,.002)) for a in range(1,14)]+[P[-1]]; st.append(tube(P,.0062,6))
        o=mesh_obj('strap',*merge(st),dk); o.parent=r
    def f(t):
        reset(c); c['rig'].pose.bones['head'].scale=(1.1,1.1,1.1); rn.at(t+3); r.matrix_world=Matrix.Translation((0,.34,LIFT)); li[0].data.energy=700*flash(t,(1.5,)); p=ease(t,0,2.6); aim(cam,(.16-.1*p,-.66+.1*p,.26),(0,.3,.1)); cam.data.dof.focus_distance=.9
    return f
def s16():
    """The code word, one last time."""
    c,z,ph,key,warm,cam=ananya_hall(); W=voice('v13',.55)
    def f(t):
        reset(c); w=W(t); k=ease(t,.1,.6); key.data.energy=10+60*flash(t,(3.75,)); s=.5*math.sin(t*41)+.5*math.sin(t*57); turn(c,spine02=(1.5*math.sin(t*5),0,0),neck01=(2+.15*s,0,-2),head=(3+1.4*w+.15*s,-3,2+1.2*math.sin(t*1.3))); eyes(c,yaw=1.5*math.sin(t*3)*(1-k),pitch=0); express(c,mouth=w*.85,blinkv=blink(t,(.3,2.0)),fear=1.,wide=.5,part=.16,smile=.15*ease(t,1.6,2.2))
        phone_call(c,ph,'R'); arm(c,'L',(.2,-.1,z-.62),(.5,.6,-.4)); p=ease(t,0,4.2); aim(cam,(.05,-1.3+.3*p,z),(0,0,z-.045)); cam.data.dof.focus_distance=1.17-.3*p
    return f
def s17():
    """He smiles. The flame sits in his spectacles."""
    rn,li,c,z,key,cam=doorway(70,3.2); W=voice('v14',.55); ey=c['k']['eye']; fm=simple_mat('refl',(1,.45,.1),.5,emit=9); lens_y=min(v.co.y for v in c['eyes'].data.vertices)-.021; FL=[]
    for s in (1,-1):
        V=[Vector((s*ey.x-.006+r*math.cos(a),lens_y,ey.z-.004+zz)) for zz,r in ((0,.0),(.002,.0016),(.005,.0021),(.009,.0012),(.0135,.0)) for a in (0,math.pi)]; F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)]; o=mesh_obj('refl',V,F,fm); bind(o,c['body'],c['rig'],'head'); FL.append(o)
        bpy.ops.mesh.primitive_circle_add(vertices=40,radius=1,fill_type='NGON',rotation=(math.pi/2,0,0)); g=bpy.context.object; bpy.ops.object.transform_apply(rotation=True); g.data.transform(Matrix.Translation((s*ey.x,lens_y+.003,ey.z+.001))@Matrix.Diagonal((.0245,1,.0172,1))); m,nt,b=node_mat('lens'); b.inputs['Alpha'].default_value=.1; b.inputs['Roughness'].default_value=.02; b.inputs['Base Color'].default_value=(.5,.6,.7,1); g.data.materials.append(m); bind(g,c['body'],c['rig'],'head')
    key.data.size=.2
    def f(t):
        reset(c); c['rig'].pose.bones['head'].scale=(1.1,1.1,1.1); rn.at(t+1); w=W(t); li[0].data.energy=900*flash(t,(4.05,)); g=ease(t,2.6,4.2); k=.5*math.sin(t*19)+.35*math.sin(t*31); key.data.energy=13+.9*k-2*g; fm.node_tree.nodes; turn(c,spine02=(.5*math.sin(t*2),0,0),neck01=(4,0,0),head=(5+1.2*w+3*g,-5*ease(t,.9,1.7),1)); eyes(c,yaw=0,pitch=-5*g); express(c,mouth=w*.85,blinkv=blink(t,(.4,)),smile=.25+.85*g,wide=.05+.1*g,frown=.2*g)
        for o in FL: o.scale=(1,1,1)
        arm(c,'L',(.25,-.03,z-.68),(.5,.6,-.4)); arm(c,'R',(-.25,-.03,z-.68),(-.5,.6,-.4)); p=ease(t,0,4.6); aim(cam,(.0,-1.2+.36*p,z-.08),(0,.3,z-.035)); cam.data.dof.focus_distance=1.38-.36*p
    return f
# name: (builder, frames)
SHOTS=dict(s01=(sA,92),s02=(sB,94),s03=(sC,72),s04=(s04,72),s05=(s05,148),s06=(s06,106),s07=(s07,103),s08=(s08,34),s09=(s09,62),s10=(s10,68),s11=(s11,84),s12=(s12,106),s13=(s13,62),s14=(s14,60),s15=(s15,60),s16=(s16,100),s17=(s17,112))
if __name__=='__main__':
    import time
    b,n=SHOTS[shot]; fn=b(); os.makedirs(out,exist_ok=True); print('READY',shot,flush=True)
    for i in range(f0,f1 or n,step):
        p=f'{out}/{shot}_{i:04d}.png'
        if os.path.exists(p): continue
        fn(i/24); S.frame_set(i); S.render.filepath=p; q=time.time(); bpy.ops.render.render(write_still=True); print('T',p,round(time.time()-q,1),flush=True)
