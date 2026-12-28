"""Animated shots. python anim.py SHOT --out DIR [--pct 40] [--spp 6] [--step 2] [--f0 1 --f1 180] [--threads N]
Each shot is a pose function of time (seconds); it is baked to a key on every frame."""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as SHT; from shots import *
from scipy.interpolate import PchipInterpolator,CubicSpline
LEN=dict(S1=6.,S2=7.,S3=5.,S4=5.,S5A=2.6,S5B=4.4)
def cur(ts,vs,kind=PchipInterpolator): f=kind(ts,np.array(vs,float)); return lambda t:f(min(max(t,ts[0]),ts[-1]))
def ease(a,b,t): return smooth(a,b,t)
def noise(t,seed,f=1.): return sum(math.sin(2*math.pi*f*k*t+seed*7.3*k+k*k)/k for k in(1.,1.7,2.9))/2.2
def loc_m(o): return Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4()@Matrix.Diagonal((*o.scale,1))
def fk(o,top=None):
    m=loc_m(o); p=o.parent
    while p and p!=top: m=loc_m(p)@o.matrix_parent_inverse@m if False else loc_m(p)@m; p=p.parent
    return m
def reach(J,s,target,top,x0,tip=(0,0,-.09)):
    """arm angles that bring the palm of hand s to target (space of `top`)"""
    from scipy.optimize import minimize
    x0=np.array(x0,float)
    def f(x): CR.rot(J,**{'sh'+s:(x[0],x[1],0),'el'+s:(0,x[2],x[3])}); return (fk(J['wr'+s],top)@Vector(tip)-Vector(target)).length_squared*1e4+.0012*((x-x0)**2).sum()+(max(0,x[2])*.5)**2
    r=minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=600,xatol=.05,fatol=1e-4)); f(r.x); return r.x
def apose(J,s,x): CR.rot(J,**{'sh'+s:(x[0],x[1],0),'el'+s:(0,x[2],x[3])})
GX,GZ=1.60,1.245
def bake(n,fn,objs,step=1):
    for f in range(1,n+3):
        fn((f-1)/FPS)
        for o in objs: key(o,f)
def joints(J): return [o for k,o in J.items() if k in('root','hip','chest','neck','shL','shR','elL','elR','wrL','wrR','hpL','hpR','knL','knR','anL','anR')]
def lens_focus(c,f,d): c.data.dof.focus_distance=d; c.data.dof.keyframe_insert('focus_distance',frame=f)
def shake(t,a,s=0): return np.array((noise(t,s,1.3),noise(t,s+1,1.1),noise(t,s+2,1.5)))*a
# ---------------------------------------------------------------- 1
def A1(n):
    P,H,c,h,rd,L_=[OB[k] for k in('P','H','c','h','rd','L_')]; drum=cyl('drum',(-.34,1.02,0),(-.34,1.02,.90),.29,.29,mat('drum'),None,28); h.parent=None; h.rotation_mode='QUATERNION'
    rest=Matrix.Translation((-.36,.93,1.02))@Euler((math.radians(4),math.radians(90),math.radians(70))).to_matrix().to_4x4(); hr=Euler((math.radians(172),.25,.5)).to_matrix().to_4x4(); hbo=next(o for o in h.children if o.name.startswith('hband') and not o.name.startswith('hband2')); tp=max((v.co for v in hbo.data.vertices),key=lambda q:q.z); hold=Matrix.Translation(Vector((.012,0,-.085))-hr.to_3x3()@tp)@hr
    px=cur((0,2.1,2.5,3.2,4.4,6.),(-.42,-.42,-.55,-1.7,-4.4,-7.3)); py=cur((0,2.1,3.0,6.),(.42,.42,.55,1.35)); yaw=cur((0,1.0,1.95,2.55,6.),(38,78,84,178,175)); run=cur((0,2.15,2.75,5.6,6.),(0,0,1,1,.8))
    P['root'].location=(px(1.6),py(1.6),0); P['root'].rotation_euler=(0,0,math.radians(82)); CR.rot(P,chest=(0,16,0),hip=(0,0,0)); g=reach(P,'R',(-.32,.80,1.02),None,(-6,-42,-30,0)); rest0=(-6,6,-14,0); print('grab',g)
    ph=[0.]
    def f(t):
        r=float(run(t)); w=2*math.pi*1.42; a=w*max(0,t-2.2); s_=math.sin; kn=lambda q:16+84*max(0,math.cos(q+.25))**1.2; hp=lambda q:-14-44*s_(q)
        rg=ease(.95,1.55,t)*(1-ease(1.85,2.4,t)); P['root'].location=(px(t),py(t),0); P['root'].rotation_euler=(0,math.radians(7)*r,math.radians(float(yaw(t))))
        L,R=a,a+math.pi; idle=1.2*math.sin(t*2.1); mx=lambda q0,q1:q0+(q1-q0)*r
        arm=lambda q:(4,-6+44*s_(q),-78,0)
        x=np.array(rest0)*(1-rg)+np.array(g)*rg; x=x*(1-r)+np.array((-8,*arm(R)[1:]))*r; apose(P,'R',x); y=np.array((6,6+idle,-16,0))*(1-r)+np.array((8,*arm(L)[1:]))*r; apose(P,'L',y)
        CR.rot(P,hpL=(0,mx(0,hp(L)),0),knL=(0,mx(3,kn(L)),0),anL=(0,mx(0,-4+22*max(0,math.cos(L+.4))),0),hpR=(0,mx(0,hp(R)),0),knR=(0,mx(3,kn(R)),0),anR=(0,mx(0,-4+22*max(0,math.cos(R+.4))),0),chest=(0,14*rg+8*r,-8*r*s_(L)),hip=(0,0,6*r*s_(L)),neck=(0,16*(1-ease(1.6,2.2,t))*(1-r)-8*r,(-34*(1-ease(.75,1.2,t)))*(1-r)))
        z=min((fk(P['an'+s])@Vector((dx,0,-.075))).z for s in'LR' for dx in(-.05,.14)); P['root'].location.z=-z+.045*r*max(0,math.cos(2*a+.9))+.01
        k=ease(1.52,1.62,t); M=fk(P['wrR'])@hold; q=rest.to_quaternion().slerp(M.to_quaternion(),k); h.location=rest.translation.lerp(M.translation,k); h.rotation_quaternion=q
        u=ease(.55,2.3,t); v=ease(2.6,6.2,t); p=np.array((2.02,-.36,.50))*(1-u)+np.array((2.42,-.20,.46))*u; p=p*(1-v)+np.array((-1.5,.06,.86))*v; q=np.array((1.2,-.30,.62))*(1-u)+np.array((-3.,.36,1.60))*u; q=q*(1-v)+np.array((-8.5,1.2,1.62))*v; look(c,p+shake(t,.010+.012*r,1),q+shake(t,.02,5),2+3*u-4*v)
        lens_focus(c,1+round(t*FPS),.75*(1-u)+(3.2+4*v)*u)
    bake(n,f,joints(P)+[h,c]); e=MATS['redbulb'].node_tree.nodes; e=next(x for x in e if x.type=='EMISSION').inputs[1]; L_.data.energy=1.6
    for i in range(1,n+3): on=1. if ((i-1)/FPS)%.5<.27 else .04; e.default_value=5*on; e.keyframe_insert('default_value',frame=i); L_.data.energy=1.8*on; L_.data.keyframe_insert('energy',frame=i)
# ---------------------------------------------------------------- 2
def A2(n):
    H,P,K,c=[OB[k] for k in('H','P','K','c')]; R=H['root']; y0=float(VAL(0)); v=42.; hd=math.radians(-16); T0=3.7
    rel=cur((0,1.5,2.9,3.7,4.5,5.6,7.),[(78,-9,-5),(37,-9.5,-2.2),(14,-8.2,.2),(6.5,-6.6,1.1),(-3.5,-7.2,2.2),(-15,-8,4.),(-31,-6.,7.5)]); bank=cur((0,1.4,3.2,4.6,5.6,7.),(-12,-4,17,20,4,-14)); yw=cur((0,2.5,4.2,7.),(-11,-14,-19,-16)); roll=cur((0,2.4,3.7,5.,7.),(-6,4,9,2,-5)); ln=cur((0,2.4,3.7,7.),(40,32,27,29))
    def f(t):
        s=(t-T0)*v; p=np.array((s*math.cos(hd),y0+s*math.sin(hd),600+5*math.sin(t*.8-1)+.0)); R.location=p+shake(t,.12,3); R.rotation_euler=[math.radians(q) for q in(float(bank(t))+noise(t,2),6+1.5*noise(t,4,.4),float(yw(t)))]
        look(c,p+rel(t)+shake(t,.10,8),p+np.array((-.3,.5,2.3))*(1-ease(4.2,6.,t))+np.array((8,1.5,2.4))*ease(4.2,6.,t)+shake(t,.10,11),float(roll(t))); c.data.lens=float(ln(t)); c.data.keyframe_insert('lens',frame=1+round(t*FPS)); CR.rot(P,neck=(0,8,-6+26*math.sin(t*1.1))); CR.rot(K,neck=(0,12,-14+24*math.sin(t*.9+2)))
    bake(n,f,[R,c,P['neck'],K['neck']])
# ---------------------------------------------------------------- 3
def hands(P,R,both=True):
    """pilot: right hand on the cyclic, left hand low beside the seat"""
    x=reach(P,'R',GRIP(P),R,(-2,-30,-48,6)); print('stick',x.round(1)); return x
def GRIP(P): y=P['root'].location.y; return (GX+.125,y+.120,GZ-.135)
def A3(n):
    H,P,K,c,KB,EX=[OB[k] for k in('H','P','K','c','KB','EX')]; R=H['root']; y0=float(VAL(0)); gp=hands(P,R); gk=reach(K,'R',GRIP(K),R,(-2,-30,-48,6)); TP=1.75; KBs=[KB]
    a0,a1=np.array((6,-30,-46,-8.)),np.array((38,-62,-14,0.))
    def f(t):
        fr=1+round(t*FPS); s=(t-2.5)*34; R.location=(s,y0+s*.10,900); R.location+=Vector(shake(t,.03,2)); R.rotation_euler=[math.radians(q) for q in(4+3*math.sin(t*.9)+6*ease(TP+.8,TP+2.6,t),3+.6*noise(t,6),6*ease(TP+.6,5,t))]
        k=ease(TP,TP+.30,t); ov=1+.10*math.sin(min(1,max(0,(t-TP-.25)/.5))*math.pi); apose(K,'L',a0+(a1-a0)*k*ov); CR.rot(K,wrL=(0,4*k,0)); KB.value=k; KB.keyframe_insert('value',frame=fr)
        kt=ease(TP+.35,TP+.85,t); sK=-10+30*math.sin(t*1.9+.3); sP=-14+24*math.sin(t*1.6+2.2); k2=ease(TP-.35,TP+.05,t)
        CR.rot(K,chest=(4*k,3+9*k,6*k),neck=(4*k,16-3*k2,sK*(1-k2)+16*k2)); CR.rot(P,chest=(2*kt,2+6*kt,8*kt),neck=(-4*kt,12-5*kt,sP*(1-kt)+34*kt)); apose(P,'R',gp); apose(K,'R',gk); j=.8*math.sin(t*19); P['elR'].rotation_euler.y+=math.radians(j)*.4
        CR.set_expr(EX[1],.15+.85*k2,fr); CR.set_expr(EX[0],.15+.85*kt,fr)
        z=ease(TP+.1,4.8,t); p=np.array((2.03,-.97,1.61))*(1-z)+np.array((1.93,-.90,1.62))*z; q=np.array((1.02,.40,1.50))*(1-z)+np.array((1.12,.56,1.50))*z; look(c,p+shake(t,.006+.010*(k*(1-ease(TP+.3,TP+.9,t))),3),q+shake(t,.008,9),-6+3*z)
    bake(n,f,[R,c]+joints(P)+joints(K))
# ---------------------------------------------------------------- 4
def A4(n):
    c=OB['c']; hz=OB['hz']; zz=hz(.75,-20.9)
    pos=cur((0,1.6,3.4,5.),[(5.5,-47,34),(4.1,-37.5,20.5),(1.9,-26.8,6.2),(.75,-21.0,zz+1.30)]); tg=cur((0,1.6,3.4,5.),[(.5,-1.,0),(.3,-4.,0),(.1,-10.5,-.4),(.05,-12.6,-.75)])
    def f(t): u=5*(t/5.03); look(c,pos(u)+shake(t,.05*(1-t/6),2),tg(u)+shake(t,.05,4),-4*(1-ease(0,4,t)))
    bake(n,f,[c])
# ---------------------------------------------------------------- 5
def A5A(n):
    H,P,K,c,SX=[OB[k] for k in('H','P','K','c','SX')]; R=H['root']; y0=float(VAL(0)); gp=hands(P,R)
    def f(t):
        fr=1+round(t*FPS); s=(t-1)*12; R.location=Vector((s,y0,900))+Vector(shake(t,.02,2)); R.rotation_euler=[math.radians(q) for q in(2+noise(t,3),3+.5*noise(t,6),0)]
        k=ease(.30,.72,t); CR.set_expr(SX,.12+.88*k+.03*math.sin(t*9)*k,fr); CR.rot(P,chest=(0,6-6*ease(.35,.8,t)+4*ease(1.2,2.6,t),-4),neck=(-3*k,12-6*ease(.3,.7,t)+3*ease(1.,2.6,t),2+6*k)); apose(P,'R',gp)
        z=ease(0,2.6,t); p=np.array((1.90,-.17,1.53))*(1-z)+np.array((1.71,-.24,1.545))*z; look(c,p+shake(t,.003,1),np.array((1.13,-.485,1.655))+shake(t,.003,5),-7+3*z); lens_focus(c,fr,float((Vector(p)-Vector((1.21,-.485,1.66))).length))
    bake(n,f,[R,c]+joints(P))
def A5B(n):
    H,c=[OB[k] for k in('H','c')]; R=H['root']
    def f(t):
        z=ease(-.9,5.0,t); u=t/4.4; R.location=Vector((1.2+.5*math.sin(t*.6),-6.+.7*t-1.2,15+.2*math.sin(t*1.3)))+Vector(shake(t,.05,2)); R.rotation_euler=[math.radians(q) for q in(-5+2*noise(t,3,.4),4+noise(t,5,.4),112+9*u)]
        look(c,np.array((1.1,-9.,37.))*(1-z)+np.array((0,-17.,73.))*z,np.array((1.,-6.,0))*(1-z)+np.array((0,-9.8,0))*z,4+11*u)
    bake(n,f,[R,c])
AN=dict(S1=A1,S2=A2,S3=A3,S4=A4,S5A=A5A,S5B=A5B)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--out',default='.')
    for a,d in(('pct',40),('spp',6),('step',2),('f0',1),('f1',0),('threads',0)): ap.add_argument('--'+a,type=int,default=d)
    ap.add_argument('--frames',default=''); a=ap.parse_args(); s=reset(); s.render.fps=FPS; n=round(LEN[a.shot]*FPS); c=SH[a.shot](SHT.STILL.get(a.shot,0.)); bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'; AN[a.shot](n)
    lo=a.pct<60; render_setup((1080,1920),a.spp,True,a.pct); y=s.cycles; y.max_bounces=3 if lo else 5; y.diffuse_bounces=1 if lo else 2; y.transparent_max_bounces=40; y.min_transparent_bounces=0
    if not lo: y.denoising_quality='HIGH'; y.denoising_prefilter='ACCURATE'
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=float(c.get('ev',.25))
    if a.threads: s.render.threads_mode='FIXED'; s.render.threads=a.threads
    os.makedirs(a.out,exist_ok=True); import time; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    for f in([int(q) for q in a.frames.split(',')] if a.frames else range(a.f0,(a.f1 or n)+1,a.step)):
        p=f'{a.out}/{a.shot}_{f:04d}.jpg'
        if os.path.exists(p) and not a.frames: continue
        t=time.time(); s.frame_set(f); y.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',a.shot,f,round(time.time()-t,1),flush=True)
