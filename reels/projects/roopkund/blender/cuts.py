"""The 16-scene edit. Every cut = a base scene, a time window inside it and its own camera. python cuts.py C04 --out DIR --pct 50 --spp 12 [--at .5]  (still)  |  --anim --step 2"""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import anim as AM, shots as SHT, real as RE, crew as CR, heli as HE
from shots import *; from anim import ease,shake
OBJ=SHT.OB; V_=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u
# name: (scene, start in scene, seconds, lens, f-stop or None, camera(u,t)->(eye, target, roll), in helicopter space?, exposure add)
def head(J,d=(0.02,0,.10)): return np.array(J['neck'].matrix_world@Vector(d))
def c02(u,t): h=head(OBJ['P']); a=math.radians(30+8*u); return h+np.array((1.15*math.cos(a),1.15*math.sin(a),-.16))*(1-.14*u),h+(0,0,.0),-2
def c04(u,t): h=head(OBJ['P'],(0,0,-.1)); return V_((-6.6,1.35,.52),(-6.5,1.2,.60),u),h-(0,0,.12),5
def c05(u,t): r=np.array(OBJ['H']['root'].location); return V_((-3.0,-5.6,.45),(-3.3,-5.2,.60),u),r+(0,0,1.7),-4
def c08(u,t): R=OBJ['H']['root'].matrix_world; return np.array(R@Vector((-15+1.5*u,3.4-1.6*u,4.6-.6*u))),np.array(R@Vector((9,-.6,.2))),-6
def c10(u,t): return V_((1.84,.02,1.55),(1.76,.08,1.56),u),(1.24,.46,1.645),5
def c13(u,t): z=OBJ['hz'](.30,-19.35); return V_((.95,-20.02,z+.24),(.62,-20.05,z+.20),u),V_((.36,-19.3,z+.16),(.30,-19.2,z+.17),u),3
def c15(u,t): z=OBJ['hz'](.6,-20.6); return V_((.75,-20.9,z+.34),(.55,-20.7,z+.40),u),V_((-.1,-8.,2.4),(-.1,-8.,2.7),u),-3
def c01(u,t): return V_((2.05,-.22,.60),(1.93,-.25,.60),u),V_((1.0,-.60,.60),(1.0,-.56,.61),u),-3
def c09(u,t): return V_((2.08,-.96,1.66),(2.02,-.92,1.66),u),(1.25,-.20,1.60),-4
CUT=dict(C01=('S1',.15,1.7,34,2.2,c01,0,0),C02=('S1',.35,1.4,58,2.8,c02,0,.15),C03=('S1',2.5,1.6,None,None,None,0,0),C04=('S1',3.75,1.2,30,4.,c04,0,0),C05=('S1T',0.,2.0,28,None,c05,0,0),
 C06=('S2',.6,2.0,None,None,None,0,0),C07=('S2',3.1,1.6,None,None,None,0,0),C08=('S2',3.6,1.4,30,None,c08,0,0),C09=('S3',.6,1.6,23,None,c09,1,.1),C10=('S3',2.2,1.7,36,4.,c10,1,.15),C11=('S4',0.,2.3,None,None,None,0,0),
 C12=('S4',2.4,2.6,None,None,None,0,0),C13=('S4',0.,1.5,42,8.,c13,0,0),C14=('S5A',.2,2.3,None,None,None,0,.2),C15=('S4H',0.,1.7,24,None,c15,0,0),C16=('S5B',.8,3.4,None,None,None,0,0))
def takeoff(n):
    O=OBJ; H,P=O['H'],O['P']; R=H['root']; x,y,z=H['seats'][1]; P['root'].parent=R; P['root'].location=(x,y,z+.09-.93); P['root'].rotation_euler=(0,0,0); [setattr(P[k],'rotation_euler',(0,0,0)) for k in('hip','chest','neck','shL','elL','wrL','shR','elR','wrR','hpL','knL','anL','hpR','knR','anR')]; CR.sit(P); h=O['h']; h.parent=P['neck']; h.location=(0,0,0); h.rotation_euler=(0,0,0)
    r0=R.location.copy(); f=lambda t:(setattr(R,'location',r0+Vector((-.9*t*t*.6,.5*t*t*.5,.25+1.5*t+.35*t*t))+Vector(shake(t,.03,3))),setattr(R,'rotation_euler',[math.radians(q) for q in(3*math.sin(t*1.7),7*ease(.2,1.6,t),-62-9*t)])); AM.bake(n,f,[R])
    g=mist
    for i,(x,y,w,q,op) in enumerate(((-6.2,-1.2,7,2.0,.55),(-11.,1.,9,2.6,.55),(-9.,4.5,14,3.4,.6))): mist((x,y,.8),w,q,O['cc'],(.86,.70,.54),op,i)
def lakeheli(n):
    H=HE.heli(rpm=130,refl=.4); R=H['root']; OBJ['H']=H; f=lambda t:(setattr(R,'location',Vector((-1.2+.5*t,-3.5-.3*t,5.0+.1*math.sin(t*2)))+Vector(shake(t,.03,3))),setattr(R,'rotation_euler',[math.radians(q) for q in(4+noise_(t),6,-70+5*t)])); AM.bake(n,f,[R])
noise_=lambda t:AM.noise(t,3,.6)
def build(name):
    base,t0,L,lens,fs,fn,loc,ev=CUT[name]; b=base.rstrip('HT') if base in('S4H','S1T') else base; s=reset(); s.render.fps=FPS; c=SH[b](SHT.STILL.get(b,0.)); O=OBJ; bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'; n=round((t0+L)*FPS)+2
    if b=='S1': x=CR.expression(O['P'],'alert',dict(jaw=2.5,brow=.45,lids=.35,gaze=(0,2))); CR.set_expr(x,1.); RE.realism(O['P'],'pilot',[x],name in('C02','C04'))
    if b=='S3': SHT.point_hand(O['P'],'R',True); SHT.point_hand(O['K'],'R',True)
    if b=='S5A': SHT.point_hand(O['P'],'R',True)
    if b=='S3': RE.realism(O['P'],'pilot',[O['EX'][0]]); RE.realism(O['K'],'copilot',[O['EX'][1]])
    if b=='S5A': RE.realism(O['P'],'pilot',[O['SX']]); RE.realism(O['K'],'copilot',(),False)
    if b=='S2': RE.realism(O['P'],'pilot',(),False); RE.realism(O['K'],'copilot',(),False)
    if name=='C04': light('AREA',(-8.5,2.2,2.2),130,(1,.86,.72),2.2,(-3.8,.9,1.3))
    RE.cloths()
    if fn: cc=cam(lens); cc.data.clip_start=.04; O['cc']=cc
    if base=='S1T': takeoff(n)
    if name in('C13','C15'):
        for o in list(bpy.data.objects):
            if o.name.startswith('slab') and (Vector((o.location.x-.36,o.location.y+19.5))).length<.55: bpy.data.objects.remove(o)
        for o in bpy.data.objects:
            if (Vector((o.location.x-.30,o.location.y+19.35))).length<.01: o.location.z+=.07
    if base=='S4H': lakeheli(n)
    elif base!='S1T' and not(base=='S4' and fn): AM.AN[b](n)
    if fn:
        if loc: cc.parent=O['H']['root']
        for f in range(1,n+3):
            t=(f-1)/FPS
            if t<t0-.05: continue
            s.frame_set(f); bpy.context.view_layer.update(); p,q,r=fn(min(1,max(0,(t-t0)/L)),t); look(cc,tuple(np.array(p)+shake(t,.004,1)),tuple(np.array(q)+shake(t,.005,5)),r); key(cc,f)
            if fs: cc.data.dof.use_dof=True; cc.data.dof.aperture_fstop=fs; cc.data.dof.focus_distance=float(np.linalg.norm(np.array(p)-np.array(q))) if name!='C01' else .62; cc.data.dof.keyframe_insert('focus_distance',frame=f)
        s.camera=cc
    s.view_settings.look='AgX - Medium High Contrast'; return s,c,t0,L,ev
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('cut'); ap.add_argument('--out',default='.'); ap.add_argument('--anim',action='store_true')
    for a,d in(('pct',50),('spp',12),('step',2),('threads',0)): ap.add_argument('--'+a,type=int,default=d)
    ap.add_argument('--at',type=float,default=.5); a=ap.parse_args(); s,c,t0,L,ev=build(a.cut); lo=a.pct<45; look_=s.view_settings.look; render_setup((1080,1920),a.spp,True,a.pct); s.view_settings.look=look_; s.view_settings.exposure=float(c.get('ev',.25))+ev; y=s.cycles; y.max_bounces=3 if lo else 5; y.diffuse_bounces=1 if lo else 2; y.transparent_max_bounces=40; y.min_transparent_bounces=0
    if not lo: y.denoising_quality='HIGH'; y.denoising_prefilter='ACCURATE'
    if a.threads: s.render.threads_mode='FIXED'; s.render.threads=a.threads
    os.makedirs(a.out,exist_ok=True); s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; f0=1+round(t0*FPS); N=round(L*FPS)
    for i in(range(0,N,a.step) if a.anim else [round(a.at*N)]):
        p=f'{a.out}/{a.cut}_{i:04d}.jpg' if a.anim else f'{a.out}/{a.cut}.jpg'
        if a.anim and os.path.exists(p): continue
        s.frame_set(f0+i); y.seed=i; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',a.cut,i,flush=True)
