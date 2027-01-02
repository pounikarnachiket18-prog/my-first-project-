"""Look-test shots. usage: sample.py SHOT FIRST LAST STEP OUTDIR [scale%] [samples]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
from cast import *; from pose import *; from sets import *
shot,f0,f1,step,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; pc=int(sys.argv[6]) if len(sys.argv)>6 else 50; spp=int(sys.argv[7]) if len(sys.argv)>7 else 12
S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.samples=spp; C.use_denoising=True; C.denoising_quality='BALANCED'; C.seed=7; C.max_bounces=4; C.transparent_max_bounces=12; C.caustics_reflective=C.caustics_refractive=False; S.render.use_persistent_data=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=pc; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'
S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('TH','4'))
WARM=(1,.56,.26); MOON=(.34,.52,1)
def phone_call(c,ph,s):
    """Phone on the ear, lying in the palm: fingers wrap the front edge, thumb runs up the back one."""
    sg=1 if s=='L' else -1; k=c['k']; M0=Matrix.Translation((sg*.09,k['eye'].y+.07,k['eye'].z-.052))@Matrix.Rotation(math.radians(-sg*10),4,'Y')@Matrix.Rotation(math.radians(-36),4,'X')@Matrix.Rotation(math.radians(sg*90+180),4,'Z')
    attach(c,'head',ph,M0); q=c['rig'].matrix_world.inverted()@ph.matrix_world; R=q.to_3x3().normalized(); up=R.col[2].copy(); inn=-R.col[1]; fw=R.col[0].copy()
    if fw.y>0: fw=-fw
    rot(c,'clavicle.'+s,0,-sg*4,0); f=(up*.98+fw*.2).normalized(); wr=q.translation-up*.04-inn*.0225-f*.07-fw*.008
    arm(c,s,wr,elbow(c,s,wr),fingers=f,palm=inn+f*.12); grip(c,s,sdf_box(q,(.036,.00425,.075)))
def sA():
    wada_room(); palang(.25,0,l=2.3,h=.62); chappals(-.43,-.16,14); lota((-.36,.62,0)); trunk((.1,.95,0)); c=intruder(); r=c['rig']; X=head(c).z-.3; r.matrix_world=Matrix.Translation((X,.4,.235))@Matrix.Rotation(math.radians(-90),4,'Y'); world((.01,.016,.03),.6); inv=r.matrix_world.inverted()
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
    W=voice('b',.35)
    def f(t):
        reset(c); lk=ease(t,1.45,2.05); br=math.sin(t*3.6); w=W(t)
        turn(c,spine02=(1.1*br,0,0),spine01=(.5*br,0,1.5*math.sin(t*.9)),neck01=(3-2*lk,1,-3),head=(5-5*lk+1.6*w+.6*math.sin(t*2.3),-3+math.sin(t*1.3),-7+13*lk+1.2*math.sin(t*1.7)))
        eyes(c,yaw=8-20*ease(t,1.45,1.65)+2*math.sin(t*5)*(t<1.4),pitch=6*(1-lk)); express(c,mouth=w,blinkv=blink(t,(.2,1.45,3.55)),fear=.55+.35*lk,wide=.15+.5*lk,part=.22+.25*lk)
        phone_call(c,ph,'R'); arm(c,'L',(.2,-.1,z-.62),(.5,.6,-.4)); lp.data.energy=3+.5*math.sin(t*17)+.3*math.sin(t*29); key.data.energy=11+.7*math.sin(t*17)+.5*math.sin(t*31)
        p=ease(t,0,4); aim(cam,(.06,-1.28+.16*p,z+.0),(.0,0,z-.04)); cam.data.dof.focus_distance=1.16-.16*p
    return f
def sC():
    c=aaji(); c['k']=marks(c); ph=phone('ph2',(.18,.03,.03)); z=c['k']['eye'].z; world((.05,.04,.03),.5)
    box('wall',(0,1.25,1.5),(6,.1,3),plaster('buff',(.3,.235,.15),(.4,.32,.21)),0); wd=wood('fw'); clock((.2,1.19,z+.27),.15)
    frame((-.27,1.2,z+.24),.22,.29,picture('ajoba'),wd,True); samai((.33,1.06,z-.33)); toran(-.7,.7,1.17,z+.62)
    key=area((.8,-.75,z+.25),(0,0,z-.04),14,(1,.66,.38),.35); area((-1.1,-.8,z+.2),(0,0,z-.05),5,(.55,.68,1),.6); area((.7,.8,z+.5),(0,0,z),9,(1,.62,.32),.3); area((0,.1,2.6),(0,1.2,1.5),22,(1,.72,.45),.6); cam=camera(62,4)
    W=voice('c',.45)
    def f(t):
        reset(c); w=W(t); br=math.sin(t*3); ls=ease(t,2.55,3.1)
        turn(c,spine02=(.9*br,0,0),spine01=(.4*br,0,-1),neck01=(2,0,2),head=(2+1.8*w-2*ls,3+1.2*math.sin(t*1.4),5-7*ls+1.5*math.sin(t*1.9)))
        eyes(c,yaw=-6+4*math.sin(t*2.2)*(1-ls)+6*ls,pitch=-1); express(c,mouth=w,blinkv=blink(t,(.95,2.6)),fear=.7,wide=.35+.45*ls,part=.1+.2*ls)
        phone_call(c,ph,'R'); arm(c,'L',(.21,-.12,z-.58),(.5,.6,-.4))
        p=ease(t,0,4); aim(cam,(-.05,-1.45+.15*p,z-.01),(.0,0,z-.05)); cam.data.dof.focus_distance=1.32-.15*p
    return f
fn=dict(A=sA,B=sB,C=sC)[shot](); os.makedirs(out,exist_ok=True)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys: pass
import time
for i in range(f0,f1,step):
    p=f'{out}/{shot}{i:04d}.png'
    if os.path.exists(p): continue
    fn(i/24); S.frame_set(i); S.render.filepath=p; q=time.time(); bpy.ops.render.render(write_still=True); print('T',p,round(time.time()-q,1),flush=True)
