"""new scenes for the corrected 45 s reel.  python fix45.py SHOT OUT step width samples [f0 f1]   (also writes OUT/SHOT.json: label anchors in screen space)"""
import sys,time,json,os; from film import *; from film import W as WO
from bpy_extras.object_utils import world_to_camera_view as wcv
TR,TL=None,None; PX=31.
def span_z(x):   # right pylon stands for the 127 m one, left for the ~105 m one; both drawn 1.3x so they read on a phone
    u=(x+PX)/(2*PX); return TL+(TR-TL)*u-3.0*(1-(x/PX)**2)
def pylon(s,h):
    g=float(height(s*PX,0)); y=mat('craneY',(.80,.36,.03),.45,.1); b=MB(); n=round(h/1.25)
    P=lambda k,a,c,sy:V((s*PX+a*.42*(1-.3*k),sy*(2.3-1.3*k)+c*.36,g-.6+(h+.6)*k))
    for sy in(-1,1):
        for a in(-1,1):
            for c in(-1,1): b.beam(P(0,a,c,sy),P(1,a,c,sy),.15)
        for j in range(n):
            k,q=j/n,(j+1)/n; z=1 if j%2 else -1
            for c in(-1,1): b.beam(P(k,-z,c,sy),P(q,z,c,sy),.07); b.beam(P(k,c,-z,sy),P(q,c,z,sy),.07); b.beam(P(q,-1,c,sy),P(q,1,c,sy),.07)
    for k in(.35,.7,1.): 
        for a in(-1,1): b.beam(P(k,a,0,-1),P(k,a,0,1),.13)
    b.box((s*PX,0,g+h+.15),(1.1,2.9,.35)); o=b.done('pyl',y); f=box('pf',(s*PX,0,g-.1),(2.6,6.6,.9),mat('conc',(.42,.41,.39),.9),None,.05); return o,g,g+h
def C1(n):
    """one pylon on each bank, the cable spans the gorge, the crane carries an arch piece across"""
    global TR,TL
    ground(); R,gr,TR=pylon(1,16.5); L,gl,TL=pylon(-1,13.7); cb=mat('cable',(.10,.10,.11),.4,.6); CB=[]
    for yy in(-.55,.55): CB.append(tube([(x,yy,span_z(x)) for x in np.linspace(PX,-PX,81)],.10,cb))
    BK=[]
    for s,t_ in((1,TR),(-1,TL)):
        for yy in(-.9,.9): x=s*(PX+20); BK.append((tube([(s*PX,yy,t_),(x,yy*4,float(height(x,yy*4)))],.05,cb),s))
    y=mat('craneY'); e=empty('tr'); b=MB(); b.box((0,0,-.05),(2.4,1.8,.6)); b.done('tb',y,e); G=arch_segment(12,1); G.scale=(3.2,)*3; G.data=G.data.copy(); G.data.materials.clear(); G.data.materials.append(mat('seg45',(.86,.87,.88),.45,.1)); ro=[tube([(dx,w,-.1),(dx*.8,w*.7,-5.0)],.06,cb,'rp',e) for dx in(-.9,.9) for w in(-.5,.5)]; gorge_mist(.35); c=camera(17)
    def fn(f,t):
        for o,g_,f0 in((R,gr,2),(L,gl,20)): k=1-(1-min(1,max(0,(f-f0)/34)))**3; o.scale.z=max(.001,k); o.location.z=(g_-.6)*(1-max(.001,k)); key(o,f,True); vis(o,f,k>0)
        k=E(min(1,max(0,(f-52)/30))); [reveal(o,f,0,k) for o in CB]; [reveal(o,f,0,E(min(1,max(0,(f-(38 if s>0 else 54))/14)))) for o,s in BK]
        x=mx(PX-3,3,E(min(1,max(0,(f-84)/104)))); on=f>=82; z=span_z(x); e.location=(x,0,z-.15); key(e,f); G.location=(x,0,z-6.6); G.rotation_euler=(0,.05*math.sin(f*.10),.25+.04*math.sin(f*.07)); key(G,f); [vis(o,f,on) for o in [G]+list(e.children)]
        look(c,path([(19,-24,31),(16,-32,34),(6,-52,41),(0,-61,43)],E(min(1,max(0,(f-20)/84)))),path([(30,0,33),(27,0,33),(6,0,30),(0,0,28)],E(min(1,max(0,(f-20)/84)))),mx(-3,1,t))
    fn.anchors=lambda f:dict(pylon=(PX,-1.2,gr+16.5),pylonmid=(PX,-1.6,gr+9),left=(-PX,0,gl+13.7)); return c,fn
def rock():
    """grey-brown rock with visible strata instead of the old brown noise"""
    o=bpy.data.objects['section']; m,nt,b,N,L,tc=nodes('strata',.95,.1); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,math.radians(11),0); L(tc.outputs['Object'],mp.inputs[0]); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=.055; w.inputs['Detail'].default_value=4; L(mp.outputs[0],w.inputs['Vector']); sp=N('ShaderNodeSeparateXYZ'); L(mp.outputs[0],sp.inputs[0]); z=math_(N,L,'ADD',sp.outputs[2],math_(N,L,'MULTIPLY',w.outputs[0],9.)); nz=N('ShaderNodeTexNoise'); nz.noise_dimensions='1D'; nz.inputs['Scale'].default_value=.34; nz.inputs['Detail'].default_value=4.; nz.inputs['Roughness'].default_value=.55; L(z,nz.inputs['W'])
    c=ramp(N,L,nz.outputs[0],[(.30,(.055,.052,.050)),(.41,(.19,.178,.165)),(.43,(.075,.071,.068)),(.49,(.255,.240,.222)),(.505,(.12,.108,.097)),(.56,(.165,.150,.136)),(.575,(.27,.258,.243)),(.63,(.21,.20,.19)),(.645,(.07,.066,.063))]); g=N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=2.2; g.inputs['Detail'].default_value=8; g.inputs['Roughness'].default_value=.7; L(tc.outputs['Object'],g.inputs['Vector']); v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=.33; L(tc.outputs['Object'],v.inputs['Vector']); cr=ramp(N,L,v.outputs['Distance'],[(0.,(.45,)*3),(.035,(1.,)*3)])
    c=mix(N,L,.8,c,ramp(N,L,g.outputs[0],[(.3,(.62,.62,.62)),(.7,(1.3,1.28,1.25))]),'MULTIPLY'); c=mix(N,L,.75,c,cr,'MULTIPLY'); L(c,b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.3; L(math_(N,L,'ADD',nz.outputs[0],math_(N,L,'MULTIPLY',g.outputs[0],.5)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m)
def L1(n):
    c,g=A4(n); rock()
    def fn(f,t): g(f,t)
    fn.anchors=lambda f:dict(train=(min(12,max(-14,-26+34*f/(n-1)+3)),-1.2,DECK+.8),arch=(9.5,-1.8,32.95-12.9*(9.5/SPAN)**2+.6),rock=(SPAN+9,-1.8,12.)); return c,fn
def W1(n):
    """storm: the bridge stands empty; half the old number of wind streaks, thinner"""
    ground(); piers(); deck(); arch(); storm(.42); WO.haze_=dict(col=(.16,.21,.28),d0=26,d1=330,mx=.86); gorge_mist(.3); P,H=precip('rain',1100,7); c=camera(23); r=np.random.default_rng(9); g=glow('wind',(.42,.70,.95),.55); B=[]
    for i in range(26):
        x0=r.uniform(-20,24); z0=r.uniform(24,41); y=np.linspace(-13 if x0<4 else -22,26,90); near=np.exp(-(y/5.)**2); ph=r.uniform(0,6); B.append((tube(np.c_[x0+1.1*np.sin(y*.22+ph)*(.4+near)+y*.12,y,z0+.7*np.sin(y*.30+ph*1.7)+near*(1.3 if z0>36 else -.9 if z0<30 else .2)],r.uniform(.010,.022),g,'wind'),r.uniform(0,1),r.uniform(.024,.036)))
    def fn(f,t):
        for o,p,v in B: u=(p+f*v)%1.35; reveal(o,f,u-.28,u)
        p=path([(-23,-17,39),(-19,-22,37.5),(-12,-27,36)],E(t))+shake(f,.05); look(c,p,path([(-2,1,32),(1,1,31.5),(3,1,31)],E(t)),mx(-6,4,t)); P.location=p+V((0,0,-((f*1.9)%H))); P.rotation_euler=(0,.35,0); key(P,f)
    fn.anchors=lambda f:{}; return c,fn
N45=dict(C1=192,L1=148,W1=120)
if __name__=='__main__':
    a=sys.argv; id=a[1]; out=a[2]; step,w,sp=map(int,a[3:6]); n=N45[id]; f0,f1=(int(a[6]),int(a[7])) if len(a)>7 else (0,n-1); WO.haze_={}; t0=time.time(); c,fn=globals()[id](n); c.data.clip_start=.05
    for f in range(-1,n+1): fn(f,f/(n-1)); key(c,f)
    haze(**WO.haze_); render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.view_settings.exposure=.08+dict(W1=.6).get(id,0); s.cycles.sample_clamp_indirect=2; s.cycles.use_light_tree=False; s.render.motion_blur_shutter=.5; os.makedirs(out,exist_ok=True)
    J=[]
    for f in range(n): s.frame_set(f); J.append({k:[round(q,4) for q in wcv(s,c,V(p))[:2]] for k,p in fn.anchors(f).items()})
    json.dump(J,open(f'{out}/{id}.json','w')); print('READY',id,round(time.time()-t0,1),flush=True)
    for f in range(f0,f1+1,step):
        p=f'{out}/{id}_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',id,f,round(time.time()-t,2),flush=True)
