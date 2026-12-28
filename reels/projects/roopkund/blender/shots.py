"""The Lake of Skeletons: shots. python shots.py SHOT --out DIR [--still T] [--pct 50] [--spp 16]"""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *; import heli as HE, crew as CR, bones as BO, land as LA
from land import *
import peaks
FPS=30
def cam(lens,dof=None,f=2.8): c=camera(lens,dof,f,90000); return c
def fly(H,pos,yaw=0,pitch=0,bank=0): r=H['root']; r.location=pos; r.rotation_euler=(math.radians(bank),math.radians(pitch),math.radians(yaw))
def board(H,look1=(0,0,0),look2=(0,0,0)):
    """pilot sits on the right (y<0), co-pilot on the left"""
    P=CR.crew('pilot'); K=CR.crew('copilot')
    for J,(x,y,z),l in((P,H['seats'][1],look1),(K,H['seats'][0],look2)): J['root'].parent=H['root']; J['root'].location=(x,y,z+.10-.93); J['root'].scale=(.96,)*3; J['root'].location.z=z+.09-.93*.96; CR.sit(J,l)
    return P,K
def anim(o,keys):
    """keys: (t, loc, rot deg)"""
    for t,l,r in keys: o.location=l; o.rotation_euler=[math.radians(a) for a in r]; o.keyframe_insert('location',frame=1+t*FPS); o.keyframe_insert('rotation_euler',frame=1+t*FPS)
def camkeys(c,keys):
    for t,p,q in keys: look(c,p,q); key(c,1+t*FPS)
SKYDAY=[(0,(.62,.78,.95)),(.10,(.36,.60,.92)),(.32,(.10,.32,.78)),(1,(.03,.13,.48))]
def terrain(name,x0,x1,y0,y1,nx,ny,fn,m):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); Z=fn(X,Y); return grid(name,X,Y,Z,m),(X,Y,Z)
# ================================================================ helicopter / crew sheets
def studio():
    world(zen=(.20,.38,.70),horizon=[(.80,.86,.93),(.62,.75,.90),(.40,.58,.84)],strength=.9); suncard((.5,.6,.75),4.6,(1,.93,.82)); g=mesh('g',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],mat('apron',(.46,.47,.47),.85,noise=.10,nscale=.8))
def HELI(t):
    studio(); H=HE.heli(spin=False); H['rotor'].rotation_euler=(0,0,.62); board(H); c=cam(92); look(c,(17.5,13.2,4.4),(-1.5,-.2,1.62)); c['res']=(1920,1080); return c
def CREW(t):
    studio(); P=CR.crew('pilot'); K=CR.crew('copilot'); P['root'].location=(0,-.33,0); K['root'].location=(-.05,.33,0); P['root'].rotation_euler=(0,0,.14); K['root'].rotation_euler=(0,0,-.16)
    CR.rot(P,shL=(9,4,0),elL=(0,-18,0),shR=(-9,4,0),elR=(0,-18,0),neck=(0,0,-3)); CR.rot(K,shL=(9,4,0),elL=(0,-18,0),shR=(-9,4,0),elR=(0,-18,0),neck=(0,0,4)); c=cam(76); look(c,(3.1,0,1.55),(0,0,1.40)); c['res']=(1920,1920); return c
# ================================================================ 1: base at dawn
def S1(t):
    sd=(.62,.78,.30); sky([(0,(1.,.62,.36)),(.05,(.98,.70,.50)),(.16,(.62,.68,.84)),(.40,(.22,.42,.80)),(1,(.07,.20,.55))],cloud=.8,ccol=(1.,.80,.66),seed=3.1,sundir=sd,strength=.95); suncard(sd,6.4,(1,.68,.42),1.)
    gm=ground_mat('padground',.55,(1.10,1.20),(.15,.115,.085),(.36,.29,.22),bump=.35)
    pm=ground_mat('peaks',60.,(.40,.62),(.075,.064,.062),(.235,.195,.175),snowline=(-60,1100),bump=.75)
    flat=lambda X,Y: fbm(X/9,Y/9,5,6)*.10*np.clip((np.hypot(X-3,Y+1)-6)/6,.15,1)+np.clip(np.hypot(X,Y)-55,0,None)**1.25*.05*(fbm(X/70,Y/70,8,6)+.35)-np.clip(np.hypot(X,Y)-70,0,None)*.10
    terrain('g',-260,260,-260,260,700,700,flat,gm)
    peak_mesh('base',pm)
    H=HE.heli(rpm=60); fly(H,(-9.2,1.5,.02),-62); board_k=CR.crew('copilot'); board_k['root'].parent=H['root']; x,y,z=H['seats'][0]; board_k['root'].location=(x,y,z+.09-.93); CR.sit(board_k,(0,4,-10))
    wl=mat('white_l',(.78,.77,.72),.8); [tube_ring((-9.2,1.5,.05),r,wl) for r in(7.6,)]
    # hut, crates, fuel drums, windsock
    hut=empty('hut',None,(-24,-12.,0)); hut.rotation_euler=(0,0,.5); W=mat('hutw',(.50,.16,.07),.7,noise=.15); R_=mat('hutr',(.20,.24,.27),.5,.5); box('w',(0,0,1.35),(6.5,4.2,2.7),W,hut,.02); mesh('r',[(-3.6,-2.5,2.6),(3.6,-2.5,2.6),(3.6,0,3.9),(-3.6,0,3.9),(3.6,2.5,2.6),(-3.6,2.5,2.6)],[(0,1,2,3),(3,2,4,5)],R_,hut,False); mesh('gb',[(3.26,-2.1,2.7),(3.26,2.1,2.7),(3.26,0,3.75)],[(0,1,2)],W,hut,False); box('d',(3.27,.7,1.05),(.06,.95,2.1),mat('door',(.10,.13,.12),.6),hut); box('win',(3.27,-1.0,1.55),(.06,1.0,.8),emis('winl',(1,.62,.25),2.2),hut)
    for i,(x,y) in enumerate(((-6.,-6.3),(-6.7,-6.1),(-6.3,-5.6))): cyl('drum',(x,y,0),(x,y,.88),.29,.29,mat('drum',(.05,.16,.30) if i else (.05,.16,.30),.45,.4,noise=.2),None,28)
    cyl('pole',(-15,7.5,0),(-15,7.5,5),.04,.03,wl); 
    for i in range(5): a=np.array((-15+.02,7.5-.02,4.85)); d=np.array((.30,-.62,-.10)); cyl('sock',a+d*i*.55,a+d*(i+1)*.55,.26-.028*i,.232-.028*i,mat('sockA',(.95,.22,.02),.8) if i%2==0 else wl,None,20,False)
    st=rocks(5,stone_mat('stoneA',(.16,.12,.09),(.42,.34,.26),False)); r=np.random.default_rng(2)
    for i in range(420):
        a=r.uniform(0,6.28); q=r.uniform(3,70)**1.0; x,y=q*math.cos(a)-4,q*math.sin(a); s=r.uniform(.03,.10)*(1+q/22)
        if np.hypot(x+9.2,y-1.5)<7 or (x>0 and abs(y)<1.5): continue
        put(st[i%5],(x,y,s*.12+float(flat(np.array([x]),np.array([y]))[0])),(r.uniform(-.4,.4),r.uniform(-.4,.4),a*3),s)
    # radio on a crate, close to camera
    cr=empty('crate',None,(1.35,-.60,-.58)); wd=mat('wood',(.27,.155,.075),.75,noise=.35,nscale=5,bump=.3); box('c',(0,0,.44),(.62,.86,.86),wd,cr,.008); [box('sl',(.315,0,z),(.02,.88,.10),mat('wood2',(.34,.20,.10),.75,noise=.3,nscale=6),cr,.004) for z in(.08,.44,.80)]; [box('sl2',(.318,s*.39,.44),(.022,.09,.86),mat('wood2'),cr,.004) for s in(1,-1)]
    rd=empty('radio',cr,(.02,.02,.87)); rd.rotation_euler=(0,0,-.10); body=mat('radb',(.055,.070,.045),.5,noise=.12,nscale=9); bk=mat('black',(.012,.012,.013),.6); box('b',(0,0,.13),(.26,.46,.25),body,rd,.014); box('f',(.128,0,.13),(.016,.43,.225),mat('radf',(.028,.031,.026),.5),rd,.006)
    [cyl('sp',(.137,-.115+.016*i,.055+.0155*j),(.139,-.115+.016*i,.055+.0155*j),.0048,.0048,bk,rd,8) for i in range(-4,5) for j in range(10) if (i/4.4)**2+((j-4.5)/5.0)**2<1]; box('disp',(.138,.115,.185),(.005,.15,.052),emis('disp',(.25,1.,.55),.9),rd,.002)
    for y in(.06,.115,.17): cyl('kn',(.136,y,.10),(.158,y,.10),.018,.016,mat('knob',(.02,.02,.02),.35),rd,24); box('kt',(.159,y,.108),(.002,.003,.012),wl,rd)
    bulb=emis('redbulb',(1.,.012,.006),3.2); 
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.017); o=bpy.context.object; o.parent=rd; o.location=(.02,.17,.268); o.data.materials.append(bulb); cyl('bb',(.02,.17,.25),(.02,.17,.262),.022,.021,mat('steel',(.42,.42,.40),.35,.9),rd,20); L_=light('POINT',(.02,.17,.32),1.6,(1,.05,.02),.02,None,rd); HE.tube('ant',[(-.08,-.19,.25),(-.09,-.20,.62),(-.12,-.22,1.0)],.0028,bk,rd,6); HE.tube('hnd',[(0,-.13,.25),(0,-.13,.295),(0,.10,.295),(0,.10,.25)],.009,bk,rd,8)
    HE.tube('cord',[(.12,-.19,.05),(.20,-.24,.02),(.22,-.34,.005),(.12,-.40,.004),(.02,-.38,.004)],.004,bk,rd,6)
    # pilot running to the helicopter, headset in his hand
    P=CR.crew('pilot'); P['root'].location=(-1.15,.62,.05); P['root'].rotation_euler=(0,.13,math.radians(176)); CR.rot(P,hpL=(0,-62,0),knL=(0,78,0),hpR=(0,26,0),knR=(0,46,0),anR=(0,30,0),shL=(4,48,0),elL=(0,-78,0),shR=(-16,-46,0),elR=(0,-70,-0),chest=(0,10,-9),neck=(0,-12,26),hip=(0,0,6))
    h=P['headset']; h.parent=P['wrR']; h.location=(.02,-.02,-.17); h.rotation_euler=(math.radians(100),.3,.4); h.scale=(1.,)*3
    haze((.80,.62,.60),900,9500,.50,.95,(-190,260,(1.,.80,.66),.70),skip=('redbulb',)); c=cam(21); look(c,(2.45,-.22,.44),(-3.,.36,1.62),5); c.data.dof.use_dof=True; c.data.dof.focus_distance=3.4; c.data.dof.aperture_fstop=5.6
    for i,(x,y,z,w,h_,op) in enumerate(((-420,-130,16,520,90,.75),(-520,190,22,560,110,.7),(-900,0,60,1300,210,.6))): mist((x,y,z),w,h_,c,(1.,.82,.70),op,i)
    c['view']=(.0,1.02); OB.update(locals()); return c
def tube_ring(p,r,m): n=26; [box('rs',(p[0]+r*math.cos(a),p[1]+r*math.sin(a),p[2]),(.34,.75,.13),m,None,.04,(0,0,a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
# ================================================================ 2: flight through the range
OB={}
VAL=lambda X:380*np.sin(np.asarray(X)/2000.)
def peak_mesh(name,m,ny=None): x,y,z=peaks.make(name); X,Y=np.meshgrid(x,y); return grid(name,X,Y,z,m)
def snowpeaks(): return ground_mat('himal',60.,(.40,.62),(.060,.056,.060),(.215,.185,.17),snowline=(150,1500),bump=.75)
def big_range(): peak_mesh('range',snowpeaks())
def S2(t):
    sd=(.50,-.66,.58); sky(SKYDAY,cloud=.95,seed=1.3,strength=.85,scale=(1.3,1.3,4.)); suncard(sd,5.6,(1,.93,.82)); big_range(); H=HE.heli(); P,K=board(H,(0,3,6),(0,8,-12)); y0=float(VAL(0)); fly(H,(0,y0,600),-16,6,17); c=cam(27); look(c,(8.6,y0-6.4,601.0),(-.3,y0+.5,602.3),9)
    haze((.46,.65,.93),900,9500,.62,.95,(120,620,(.90,.95,1.),.85)); 
    for i,(x,y,z,w,h_,op) in enumerate(((-160,y0+120,570,210,50,.5),(-700,y0+330,560,900,200,.75),(-1500,y0+900,640,1700,340,.7),(-2700,y0+1500,820,2600,480,.6))): mist((x,y,z),w,h_,c,(.95,.98,1.),op,i)
    OB.update(locals()); return c
# ================================================================ 3: cockpit
def S3(t):
    sd=(.62,-.62,.50); sky(SKYDAY,cloud=.95,seed=2.2,strength=.95); suncard(sd,5.0,(1,.93,.82)); big_range(); H=HE.heli(refl=.05); y0=float(VAL(0)); fly(H,(0,y0,900),0,3,4); P,K=board(H)
    CR.rot(P,chest=(2,7,8),neck=(-4,6,34)); CR.rot(K,chest=(4,10,6),neck=(4,12,10),shL=(38,-62,0),elL=(0,-16,0),wrL=(0,4,0)); KB=point_hand(K,'L')
    EX=[CR.expression(J,'look',e) for J,e in((P,dict(jaw=3,brow=.5,lids=.6,gaze=(16,8))),(K,dict(jaw=9,brow=.9,lids=.8,gaze=(24,14))))]; [CR.set_expr(x,1.) for x in EX]
    R=H['root']; light('AREA',(2.9,-.5,2.3),26,(1,.95,.88),1.4,(1.1,0,1.5),R); H['near'].hide_render=True; c=cam(22); c.parent=R; look(c,(2.05,-1.02,1.62),(1.10,.62,1.52),-6); c.data.clip_start=.10; c['ev']=.35
    haze((.46,.65,.93),900,9500,.62,.95,(120,620,(.90,.95,1.),.8)); OB.update(locals()); return c
def point_hand(J,s,grip=False):
    """index finger out, others curled: stretch the hand vertices of one side into a pointing shape through a shape key"""
    import humans as HU
    k,bo,ids,i=J['_i']; B=HU.Z('base'); X,Y,W,P,TR,dz,cx=HU.build(k); bones=[str(b) for b in B['bones']]; vi=np.repeat(np.arange(len(X)),np.diff(B['wOff'])); bw=B['wBone'][:len(vi)]; wv=B['wVal'][:len(vi)]; hd=dict(zip(bones,HU.ax(B['heads'][0 if k=='a' else 1].astype(float)))); R,t=TR['wr'+s]; V=Y.copy(); f=lambda p:R@p+t-np.array((cx,0,dz)); sg=1 if s=='L' else -1
    H={b:f(hd[b]) for b in bones if b.startswith(('finger','wrist')) and b.endswith(s)}; lat=H[f'finger5-1.{s}']-H[f'finger2-1.{s}']; lat/=np.linalg.norm(lat)
    def bend(fi,sj,ang):
        ids_=[j for j,b in enumerate(bones) if b.startswith(f'finger{fi}-') and b.endswith(s) and int(b[8])>=sj]; w=np.zeros(len(V)); m=np.isin(bw,ids_); np.add.at(w,vi[m],wv[m]); piv=V[np.argsort(np.linalg.norm(Y-H[f'finger{fi}-{sj}.{s}'],axis=1))[:14]].mean(0); Q=np.array(Matrix.Rotation(math.radians(ang),3,Vector(lat))); V[:]=V+np.clip(w,0,1)[:,None]*((V-piv)@Q.T+piv-V)
    for a in(1,2,3): bend(2,a,(44*sg if grip else -20*sg if a<3 else -10*sg))
    for fi in(3,4,5): [bend(fi,a,(46 if grip else 52)*sg) for a in(1,2,3)]
    if not bo.data.shape_keys: bo.shape_key_add(name='Basis')
    kb=bo.shape_key_add(name='grip' if grip else 'point'); kb.data.foreach_set('co',V[ids].ravel()); kb.value=1; return kb
# ================================================================ Roopkund
def lake(far=False,skel=300,full_share=.45,scale=1.):
    """the bowl, the half-frozen lake, scree, snow and the dead. far=True: light version for the high view"""
    sd=(-.62,-.50,.80); gm=ground_mat('scree',2.6,(1.02,1.10),(.085,.076,.068),(.235,.205,.172),bump=.5,snow_attr=True,snowcol=(.80,.84,.90)); r=np.random.default_rng(8)
    res=1000 if far else 1150; k=3.6 if far else 4.1; v=np.sinh(np.linspace(-1,1,res)*k)/math.sinh(k)*900; X,Y=np.meshgrid(v,v+(-6 if far else -13)); cf=f"{TEX}/bowl_{'far' if far else 'near'}.npz"
    if os.path.exists(cf): q_=np.load(cf); sn,Z=q_['sn'].astype(float),q_['Z'].astype(float)
    else: sn=snow_h(X,Y); Z=bowl_h(X,Y)+sn*.16; np.savez(cf,sn=sn.astype(np.float32),Z=Z.astype(np.float32))
    g=grid('bowl',X,Y,Z,gm); a=g.data.color_attributes.new('snow','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.stack([sn,sn,sn,np.ones_like(sn)],-1).astype(np.float32).ravel()); lake_surface()
    from scipy.interpolate import RegularGridInterpolator as RG
    hi=RG((v+(-6 if far else -13),v),Z,bounds_error=False,fill_value=0); si=RG((v+(-6 if far else -13),v),sn,bounds_error=False,fill_value=0); hz=lambda x,y:float(hi((y,x))); sz=lambda x,y:float(si((y,x)))
    def lay(me,x,y,sink=0.,s=1.,name='i',yaw=None,e=.4):
        gx=(hz(x+e,y)-hz(x-e,y))/(2*e); gy=(hz(x,y+e)-hz(x,y-e))/(2*e); q=Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized())@Euler((0,0,r.uniform(0,6.283) if yaw is None else yaw)).to_quaternion(); h=np.mean([hz(x+e,y),hz(x-e,y),hz(x,y+e),hz(x,y-e)]); o=put(me,(x,y,h-sink),(0,0,0),s,name); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; return math.hypot(gx,gy)
    sm=slate_mat(); T=scree_tiles(5 if far else 9,sm,3.4 if far else 2.4,420 if far else 430,big=.34 if far else .105); B=slabs(8,3,sm); n=1900 if far else 1900
    for i in range(n):
        near=(not far) and i<900
        if near: x,y=r.uniform(-9,9),r.uniform(-36,-13.5)
        else: a_=r.uniform(0,6.283) if r.random()<.6 else -math.pi/2+r.normal()*.8; d=-1.2+abs(r.normal())*(17 if far else 15); q=float(lake_r(np.array(a_)))+d; x,y=q*math.cos(a_),q*math.sin(a_)
        if sz(x,y)>.35: continue
        lay(T[i%len(T)],x,y,.012,r.uniform(.8,1.3),'scree')
    for i in range(1500):
        a_=r.uniform(0,6.283); d=-.8+abs(r.normal())**1.3*16; q=float(lake_r(np.array(a_)))+d; x,y=q*math.cos(a_),q*math.sin(a_); s_=r.uniform(.10,.26)*(1+d/26)+(r.random()*1.3 if r.random()<.05 and d>13 else 0)
        if y<-24 and abs(x)<5 and s_>.3 and not far: continue
        lay(B[i%8],x,y,s_*.18,s_,'slab')
    K=BO.parts(.13 if far else .30); m=BO.bone_mat('bonef' if far else 'bone',far); V_=[BO.skeleton(q,K,.93 if far else (.92 if q%2 else .70),m) for q in range(12)]+[BO.pile(60+q,K,16,m,.58) for q in range(9)]; [bpy.context.scene.collection.objects.unlink(o) for o in V_]; placed=[]; tries=0
    while len(placed)<skel and tries<60000:
        tries+=1; a_=-math.pi/2+r.normal()*1.05 if r.random()<.66 else r.uniform(0,6.283); near=math.sin(a_)<-.25; d=abs(r.normal())*(9. if near else 3.6)+.1-.5*(r.random()<.12); q=float(lake_r(np.array(a_)))+d; x,y=q*math.cos(a_),q*math.sin(a_)
        if any((x-u)**2+(y-w)**2<((.80 if not far else 1.05)*scale)**2 for u,w in placed): continue
        if not far and math.hypot(x-.6,y+20.3)<1.75: continue
        e=.5; gx=(hz(x+e,y)-hz(x-e,y)); gy=(hz(x,y+e)-hz(x,y-e))
        if math.hypot(gx,gy)>.65 or sz(x,y)>.75: continue
        placed.append((x,y)); lay(V_[r.integers(12) if r.random()<full_share else 12+r.integers(9)].data,x,y,-r.uniform(.035,.075) if not far else -.09,scale*r.uniform(.94,1.04),'sk')
    print('skeletons and bone groups:',len(placed)); suncard(sd,5.4,(1,.945,.86),.6); sky(SKYDAY,cloud=.9,seed=4.1,strength=.80); return hz,sz,lay,K,m,r
def S4(t):
    hz,sz,lay,K,m,r=lake(False,330); u=min(1,t/5.); u=u*u*(3-2*u); p0,q0=np.array((2.6,-40.,27.)),np.array((.4,2.,0.)); p1,q1=np.array((.75,-20.9,hz(.75,-20.9)+1.35)),np.array((.05,-12.6,-.75)); c=cam(23); p=p0+(p1-p0)*u; q=q0+(q1-q0)*u; look(c,p,q)
    rr=np.random.default_rng(21); K1=BO.parts(1.); S_=[mesh('tmp',*K1[k_],m) for k_ in('skull','cran')]
    for i in range(20):
        x,y=rr.uniform(-2.9,3.1),rr.uniform(-18.6,-15.0); put(S_[0 if i%3 else 1].data,(x,y,hz(x,y)+.085+.02*rr.random()),(rr.uniform(-.7,.7),rr.uniform(-.7,.35),-math.pi/2+rr.uniform(-1.3,1.3)),1.)
    for x,y,a_,b_ in((.30,-19.35,-1.25,.12),(1.22,-18.9,-1.95,-.15),(-.35,-18.3,-1.5,.1)): put(S_[0].data,(x,y,hz(x,y)+.10),(b_,-.12,a_),1.)
    [bpy.data.objects.remove(o) for o in S_]; haze((.55,.72,.94),60,1400,.5,.9); c['ev']=.05; OB.update(locals()); return c
def S5A(t):
    sd=(.70,.10,.62); sky(SKYDAY,cloud=.95,seed=2.2,strength=.85); suncard(sd,4.8,(1,.93,.82)); big_range(); H=HE.heli(refl=.0); y0=float(VAL(0)); fly(H,(0,y0,900),0,3,2); P,K=board(H,(0,14,-10),(0,20,10)); CR.rot(P,chest=(0,6,-4),neck=(-3,8,8)); SX=CR.expression(P,'shock',dict(jaw=11,brow=.75,lids=.28,gaze=(-9,8))); CR.set_expr(SX,1.)
    R=H['root']; light('AREA',(2.5,.2,2.05),13,(1,.95,.88),.8,(1.2,-.45,1.6),R); c=cam(38); c.parent=R; look(c,(1.76,-.22,1.52),(1.13,-.485,1.665),-7); c.data.clip_start=.05; c.data.dof.use_dof=True; c.data.dof.focus_distance=.56; c.data.dof.aperture_fstop=5.0; haze((.46,.65,.93),900,9500,.62,.95,(120,620,(.90,.95,1.),.8)); OB.update(locals()); return c
def S5B(t):
    lake(True,430,.80,1.18); H=HE.heli(rpm=130); board(H,(0,20,0),(0,20,0)); fly(H,(1.2,-6.,15.),118,4,-5); c=cam(36); look(c,(0,-17.,68.),(0,-9.6,0),11); haze((.55,.72,.94),90,1500,.45,.9); c['ev']=-.05
    for i,(x,y,z,w,h_,op) in enumerate(((-19,17,24,30,12,.40),(18,-30,20,24,9,.28))): mist((x,y,z),w,h_,c,(.96,.98,1.),op,i)
    OB.update(locals()); return c
SH=dict(HELI=HELI,CREW=CREW,S1=S1,S2=S2,S3=S3,S4=S4,S5A=S5A,S5B=S5B); STILL=dict(S4=5.)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--out',default='.'); ap.add_argument('--t',type=float); ap.add_argument('--pct',type=int,default=50); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--threads',type=int,default=0); a=ap.parse_args(); s=reset(); s.render.fps=FPS; t=a.t if a.t is not None else STILL.get(a.shot,0.); c=SH[a.shot](t)
    render_setup(tuple(int(q) for q in c.get('res',(1080,1920))),a.spp,True,a.pct); s.cycles.denoising_quality='HIGH'; s.cycles.denoising_prefilter='ACCURATE'; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2; s.cycles.transparent_max_bounces=40; s.cycles.min_transparent_bounces=0; s.frame_set(1); s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=float(c.get('ev',.25))
    if a.threads: s.render.threads_mode='FIXED'; s.render.threads=a.threads
    s.render.filepath=f'{a.out}/{a.shot}.png'; bpy.ops.render.render(write_still=True)
