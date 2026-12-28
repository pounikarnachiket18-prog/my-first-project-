"""remaining shots of the 140-crore jump film.  python scenes.py SHOT OUT f0 f1 step width samples
India outline: DataMeet India community, CC BY 4.0"""
import sys,os,math,time,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import jump as J
from jump import *
W_=lambda c=(0,0,0),s=0.:world(c,s)
def glow(n,c,p):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=p; nt.links.new(e.outputs[0],o.inputs[0]); m['hz']=1; return m
def rim(n,c,p,pw=3.):
    """glass-like shell: only the edge glows"""
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); w=N('ShaderNodeLayerWeight'); w.inputs[0].default_value=.5; q=N('ShaderNodeMath'); q.operation='POWER'; L(w.outputs['Facing'],q.inputs[0]); q.inputs[1].default_value=pw; k=N('ShaderNodeMath'); k.operation='MULTIPLY'; L(q.outputs[0],k.inputs[0]); k.inputs[1].default_value=p; L(k.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeAddShader'); L(e.outputs[0],a.inputs[0]); L(t.outputs[0],a.inputs[1]); L(a.outputs[0],o.inputs[0]); m['hz']=1; return m
def sph(n,c,r,m,seg=48,par=None): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=c); o=bpy.context.object; o.name=n; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=par; return o
def pts(name,P,child):
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.update(); e=link(bpy.data.objects.new(name,me)); e.instance_type='VERTS'; child.parent=e; e.show_instancer_for_render=False; return e
def setp(e,P): e.data.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); e.data.update()
def stars(R=400,n=1500,s=.45,seed=1):
    r=np.random.default_rng(seed); 
    for k in range(3): d=r.normal(size=(n//3,3)); d/=np.linalg.norm(d,axis=1)[:,None]; pts('stars',d*R,sph('st',(0,0,0),s*(.45+.4*k),glow('stg%d'%k,(.8,.88,1),(1.2,2.2,5.)[k]),6))
def tube(P,r,m,par=None):
    c=bpy.data.curves.new('tb','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co',np.c_[P,np.ones(len(P))].astype(np.float32).ravel()); c.materials.append(m); return link(bpy.data.objects.new('tb',c),par)
def text(s,size,m,loc,rot=(math.pi/2,0,0),par=None,ext=.01):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(FONT,check_existing=True); c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.materials.append(m); o=link(bpy.data.objects.new('t',c),par); o.location=loc; o.rotation_euler=rot; return o
def tag(s,size,loc,w=None):
    """red Just KnowIt style name tag that faces the camera"""
    e=empty('tag',None,loc); t=text(s,size,glow('tw',(1,1,1),1.),(0,0,.02*size),(0,0,0),e,0); bpy.context.view_layer.update(); hw,h=(w or t.dimensions.x/2)+.35*size,size*.62; R=.28*size; P=[]
    for cx,cy,a0 in((hw-R,h-R,0),(-hw+R,h-R,90),(-hw+R,-h+R,180),(hw-R,-h+R,270)): P+=[(cx+R*math.cos(math.radians(a0+q)),cy+R*math.sin(math.radians(a0+q)),0) for q in range(0,91,15)]
    r=glow('tr',(.78,.015,.015),.85); mesh('pill',P,[tuple(range(len(P)))],r,e,False); mesh('pt',[(-.35*size,-h+.02,0),(0,-h-.5*size,0),(.35*size,-h+.02,0)],[(0,1,2)],r,e,False); return e,t
def face(e,c): e.rotation_euler=c.matrix_world.to_euler() if False else (V(c.location)-V(e.location)).to_track_quat('Z','Y').to_euler()
IND=json.load(open(R+'/../india.json')) if (R:=os.path.dirname(os.path.abspath(__file__))) else None
def globe(r,par=None):
    n,k=192,96; lo=np.linspace(-180,180,n+1); la=np.linspace(-90,90,k+1); V_=[];U=[];F=[]
    for a in la:
        for o in lo: V_.append(ll(a,o,r)); U.append(((o+180)/360,(a+90)/180))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)]
    m=bpy.data.materials.new('earthm'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(R+'/../../moon/tex/earth.jpg'); uv=nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0],t.inputs[0]); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.15; hs.inputs['Value'].default_value=1.5; nt.links.new(t.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55; m['hz']=1
    o=mesh('globe',V_,F,m,par,True); l=o.data.uv_layers.new(name='UVMap'); idx=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(U,np.float32)[idx].ravel()); sph('atm',(0,0,0),r*1.022,rim('atm',(.18,.45,1.),1.3,3.2),64,par); return o
def ll(lat,lon,r): a,o=math.radians(lat),math.radians(lon); return (r*math.cos(a)*math.cos(o),r*math.cos(a)*math.sin(o),r*math.sin(a))
# ------------------------------------------------------------------ shots: each returns (camera, keyed(f), live(f))
def s_earth(n):
    W_(); stars(); g=empty('g'); globe(10,g); em=glow('ind',(1.,.42,.06),0.); [tube([ll(y,x,10.03) for x,y in p]+[ll(p[0][1],p[0][0],10.03)],.035,em,g) for p in IND[:1]]; d=V(ll(22,80,1)); s=sun((0,0,0),5.5,(1,.96,.9),.5); s.rotation_euler=V(ll(28,48,1)).to_track_quat('Z','Y').to_euler(); c=camera(40)
    def k(f):
        t=E(f/(n-14)); a=V(ll(mx(4,20,t),mx(28,79.5,t),1)); look(c,a*mx(62,25.5,t),(0,0,0) if t<.02 else V((0,0,0)).lerp(d*8,t),mx(-10,0,t)); q=max(0,f-84); sh=.10*math.exp(-q/12)*(f>=84); g.location=(sh*math.sin(q*2.4),sh*math.cos(q*3.1),sh*math.sin(q*1.9+1)); key(c,f); key(g,f)
    def live(f): em.node_tree.nodes['Emission'].inputs[1].default_value=2.2*E((f-34)/22)*(1+.9*math.exp(-max(0,f-84)/8)*(f>=84))
    return c,k,live
def s_map(n):
    J.CR=9999; k_=.927; W_((.20,.28,.42),.55); sun((48,0,-35),4.2,(1,.86,.68),2); sea=mat('sea',(.012,.075,.14),.35,.1); mesh('sea',[(-300,-300,-.6),(300,-300,-.6),(300,300,-.6),(-300,300,-.6)],[(0,1,2,3)],sea)
    P2=[[((x-80)*k_,y-22) for x,y in p] for p in IND]; top=mat('land',(.42,.30,.17),.85,0,noise=.12,nscale=.9) if 'noise' in mat.__code__.co_varnames else mat('land',(.42,.30,.17),.85); eg=glow('edge',(1.,.45,.08),1.6)
    for p in P2:
        c=bpy.data.curves.new('ind','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.3; s=c.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[p,np.zeros(len(p)),np.ones(len(p))].astype(np.float32).ravel()); s.use_cyclic_u=True; c.materials.append(top); link(bpy.data.objects.new('ind',c)).location=(0,0,-.3)
        if len(p)>50: tube([(x,y,.02) for x,y in p+p[:1]],.045,eg)
    import cv2; r=np.random.default_rng(3); poly=np.array(P2[0],np.float32).reshape(-1,1,2); Q=r.uniform((-14,-15),(17,16),(60000,2)); Q=Q[[cv2.pointPolygonTest(poly,(float(a),float(b)),True)>.18 for a,b in Q]][:9000]; M=np.array([(73.15-80)*k_,19.1-22]); N_=len(Q); a=r.uniform(0,6.28,N_); q=np.sqrt(r.uniform(0,1,N_))*1.25; T=np.stack([M[0]+q*np.cos(a),M[1]+q*np.sin(a),.10+.95*(1-(q/1.25)**2)*r.uniform(.2,1,N_)],1); D=np.linalg.norm(Q-M,axis=1); t0=26+D*1.5+r.uniform(0,26,N_); du=34+D*1.6; B=np.array([(1,.10,.08),(1,.50,.05),(1,.80,.12),(.10,.70,.35),(.10,.45,1),(.85,.15,.8),(.95,.95,.9),(.1,.75,.85)]); sw=r.uniform(-.28,.28,N_)
    es=[]; 
    for i,col in enumerate(B): b=sph('dot',(0,0,0),.082,mat('dt%d'%i,tuple(col*.8),.5),10); ix=np.arange(i,N_,len(B)); es.append((pts('d',np.c_[Q[ix],np.full(len(ix),.1)],b),ix))
    tg,_=tag('MUMBAI',1.15,(M[0],M[1],3.2)); c=camera(38)
    def k(f): t=E(f/(n-10)); look(c,V((mx(2.2,M[0]-1.5,t),mx(-41,M[1]-14.5,t),mx(48,10.5,t))),V((mx(1.6,M[0]+.35,t),mx(-.6,M[1]+.6,t),mx(0,1.1,t))),mx(3,-2,t)); key(c,f)
    def live(f):
        u=np.clip((f-t0)/du,0,1); u=u*u*(3-2*u); d=T[:,:2]-Q; P=np.c_[Q+d*u[:,None]+np.c_[-d[:,1],d[:,0]]*(sw*np.sin(np.pi*u))[:,None],.1+(T[:,2]-.1)*u**3+.55*np.sin(np.pi*u)]
        for e,ix in es: setp(e,P[ix])
        s=E((f-96)/9); tg.scale=(max(.001,s*(1+.2*math.sin(math.pi*s))),)*3; face(tg,c)
    return c,k,live
def s_air(n):
    ground_(); P=protos(); crowd(P); pose(P+J.stars()); city(); PB.sky2(15,68,5.2,.8,.14); c=camera(24); c.data.clip_start=.03
    def k(f): t=f/n; look(c,V((mx(-1.05,-.15,t),mx(1.2,1.5,t),mx(.16,.24,t))),V((mx(1.6,1.3,t),6.5,mx(1.75,1.55,t))),mx(-9,-4,t)); key(c,f)
    k.time=lambda f:mx(80,103.5,f/(n-1)); return c,k,None
def dustring(cx,cy):
    m,nt,b,N,L,tc=nodes('dust',1.,0.); b.inputs['Base Color'].default_value=(.80,.58,.38,1); b.inputs['Emission Color'].default_value=(1.,.62,.33,1); b.inputs['Emission Strength'].default_value=.30; g=N('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=N('ShaderNodeMapping'); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],g.inputs[0]); oi=N('ShaderNodeObjectInfo'); q=N('ShaderNodeTexNoise'); q.noise_dimensions='4D'; q.inputs['Scale'].default_value=2.; q.inputs['Detail'].default_value=5; L(tc.outputs['Object'],q.inputs['Vector']); L(math_(N,L,'MULTIPLY',oi.outputs['Random'],40.),q.inputs['W']); L(math_(N,L,'MULTIPLY',math_(N,L,'MULTIPLY',g.outputs[0],ramp(N,L,q.outputs[0],[(.34,(0,)*3),(.66,(1,)*3)])),oi.outputs['Alpha']),b.inputs['Alpha']); r=np.random.default_rng(6); O=[]
    for i in range(420): o=mesh('ds',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m,None,False); o.visible_shadow=False; O.append((o,r.uniform(0,2*math.pi),r.uniform(.82,1.06),r.uniform(.6,1.3)))
    def up(f,rad,al):
        for o,a,k,s in O: h=(5+.045*rad)*s; o.location=(cx+rad*k*math.cos(a),cy+rad*k*math.sin(a),h*.42); o.scale=(h*1.9,1,h); o.color=(1,1,1,al*min(1,(k-.74)*4)); o.hide_render=al<=.01 or o.location.y<-20; [o.keyframe_insert(p,frame=f) for p in('location','scale','color','hide_render')]
    return up
def s_ring(n):
    import drone as D; J.END=n; D.SP=[(0,-900)]; ground_(); D.far_ground(); P=protos(56); D.crowd2(P); pose_land(P,n); city(2900,1.9); PB.sky2(15,68,5.2,.8,.14); c=camera(20); up=dustring(0,330)
    def k(f): t=f/n; a=max(0,f-8); sh=1.1*math.exp(-a/16)*(f>=8); look(c,V((sh*math.sin(a*2.6),150+8*t,mx(62,74,E(t))+sh*math.cos(a*3.2))),V((0,520,mx(-18,6,E(t)))),sh*1.5*math.sin(a*2.2)); key(c,f); up(f,16+15.5*a**1.02,0 if f<8 else .95*math.exp(-a/85))
    return c,k,None
def pose_land(P,n):
    for o in P:
        K=o.data.shape_keys.key_blocks; d=o['d']
        for f in range(-1,n+2):
            g=f-d; u=max(0,1-((g+6)/14)**2)*.5 if g<8 else 0; v=.9*E((g-6)/3)*(1-E((g-12)/14)); a=1-E((g-1)/7)
            for nm,q in(('cr',v),('air',a),('up',u)): K[nm].value=q; K[nm].keyframe_insert('value',frame=f)
def s_atom(n):
    W_((.004,.010,.030),1.); light('AREA',(-6,-9,10),1600,(.7,.85,1),8,(0,0,0)); g=empty('g'); r=np.random.default_rng(4); sph('cloud',(0,0,0),10,rim('cl',(.10,.42,1.),.55,2.),64); sph('cloud2',(0,0,0),6.2,rim('cl2',(.25,.60,1.),.35,2.),64); sph('cloud3',(0,0,0),1.1,rim('cl3',(1.,.45,.12),.16,1.4),48); ring=glow('orb',(.22,.60,1.),1.8); el=glow('el',(.55,.90,1.),14.); E_=[]
    for i in range(6): e=empty('o',None); e.rotation_euler=(r.uniform(0,3.1),r.uniform(0,3.1),0); R0=10 if i<4 else 6.2; tube([(R0*math.cos(a),R0*math.sin(a),0) for a in np.linspace(0,2*math.pi,121)],.018,ring,e); E_.append((sph('e',(R0,0,0),.20,el,16,e),R0,r.uniform(0,6.28),r.uniform(.05,.09)))
    k_=.0105; nu=empty('nu'); red=mat('prot',(.85,.06,.03),.28,.1); blu=mat('neut',(.10,.22,.62),.28,.1); C=[]; 
    while len(C)<16:
        best=None
        for _ in range(5000):
            q=r.normal(size=3); q/=np.linalg.norm(q); q*=r.uniform(0,3.0)
            if all(np.linalg.norm(q-p)>1.82 for p in C) and (best is None or np.linalg.norm(q)<np.linalg.norm(best)): best=q
        if best is None: break
        C.append(best)
    for i,p in enumerate(C): sph('n',tuple(p*k_),k_,red if i%2==0 else blu,32,nu)
    lk=light('POINT',(-.09,-.12,.10),.28,(1,.92,.85),.02); lk2=light('POINT',(.12,-.05,-.06),.10,(.4,.6,1),.02); y=glow('bar',(1.,.75,.10),3.2); b=empty('bar',None,(0,-.036,.036)); L_=2.1*k_; tube([(-L_,0,0),(L_,0,0)],.0006,y,b); [tube([(s*L_,0,-.004),(s*L_,0,.004)],.0006,y,b) for s in(-1,1)]; c=camera(36); c.data.clip_start=.0005
    def k(f):
        t=E((f-14)/(n-52)); d=math.exp(mx(math.log(34),math.log(.17),t)); a=mx(-1.2,-1.5708,t); look(c,(d*math.cos(a),d*math.sin(a),d*mx(.35,.10,t)),(0,0,mx(0,.006,t)),mx(8,0,t)); key(c,f); nu.rotation_euler=(f*.010,f*.014,0); key(nu,f)
        for e,R0,p,w in E_: e.location=(R0*math.cos(p+f*w),R0*math.sin(p+f*w),0); key(e,f)
        s=E((f-(n-34))/9); b.scale=(max(.001,s),1,1); b.keyframe_insert('scale',frame=f); b.hide_render=s<=0; b.keyframe_insert('hide_render',frame=f)
    return c,k,None
def s_seesaw(n):
    W_((.10,.14,.25),.10); stars(); sun((52,0,-30),4.6,(1,.93,.84),1); light('AREA',(-30,-30,-10),9000,(.35,.5,1),30,(0,0,0)); pl=empty('pl'); wd=mat('plank',(.80,.42,.08),.5,.1); gm=mat('pivot',(.75,.03,.03),.4,.1); box('p',(0,0,0),(30,4.2,.55),wd,pl,.12); mesh('pv',[(-2.6,-2,-6),(2.6,-2,-6),(0,-2,-.28),(-2.6,2,-6),(2.6,2,-6),(0,2,-.28)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],gm,None,False); g=empty('g'); globe(4.6,g); g.rotation_euler=(.2,0,math.radians(-168)); P=protos(44); r=np.random.default_rng(8); H=[]
    for i in range(130):
        o=P[i%44] if i<44 else P[i%44].copy(); 
        if i>=44: o.data=P[i%44].data.copy(); link(o)
        o.scale=(1.75,)*3; H.append((o,r.uniform(6.4,14.2),r.uniform(-1.75,1.75),r.uniform(.55,1.25),r.uniform(-.35,.5),r.uniform(-.4,.4),r.uniform(-.16,.16,3)))
    HIT=44; A0,A1=math.radians(13),math.radians(-13); c=camera(33)
    def ang(f): u=E((f-HIT)/6); return mx(A0,A1,min(1,max(0,(f-HIT)/6))**1.5)+(.02*math.exp(-(f-HIT-6)/9)*math.sin((f-HIT-6)*.9) if f>HIT+6 else 0)
    def at(x,y,h,a): return V((x*math.cos(a)+h*math.sin(a),y,-x*math.sin(a)+h*math.cos(a)))
    def k(f):
        a=ang(f); pl.rotation_euler=(0,a,0); key(pl,f); zc=at(-9.2,0,4.88,a); g.location=V((-9.2,0,zc.z+max(0,(HIT-f))**2*.028)); g.rotation_euler.z=math.radians(-168+.25*f); key(g,f)
        for o,x,y,v,vx,vy,w in H:
            t=f-HIT-4
            if t<=0: o.location=at(x,y,.28,a); o.rotation_euler=(0,a,0)
            else: p=at(x,y,.28,ang(HIT+4)); o.location=(p.x+vx*t*.35,p.y+vy*t*.4,p.z+v*t*.92-.0042*t*t); o.rotation_euler=(w[0]*t,w[1]*t,w[2]*t)
            key(o,f); K=o.data.shape_keys.key_blocks; K['air'].value=E(t/6) if t>0 else 0; K['air'].keyframe_insert('value',frame=f)
        q=max(0,f-HIT); sh=.35*math.exp(-q/8)*(f>=HIT); t=E(f/n); look(c,V((mx(5,-1,t)+sh*math.sin(q*2.6),-mx(54,60,t),mx(5,9,t)+sh*math.cos(q*3))),V((0,0,mx(3.4,5.5,E((f-HIT)/50)))),mx(3,-2,t)); key(c,f)
    return c,k,None
XT=5.
def rail(n,days):
    import drone as D; J.END=n; ground_(); P=protos(48); D.END=n; J.END=n; r=np.random.default_rng(2); D.cheer(P); X=[]; 
    for y0,y1,g in((-60,150,1.15),(150,420,1.9),(420,1100,3.8)):
        w=(34 if y0<0 else 44)+.62*y1*.72; x,y=np.meshgrid(np.arange(-w,w,g),np.arange(y0,y1,g)); x=x.ravel()+r.uniform(-.34,.34,x.size)*g; y=y.ravel()+r.uniform(-.34,.34,y.size)*g; k=np.abs(x)<34+.60*np.maximum(y,0); X.append(np.stack([x[k],y[k]],1))
    X=np.concatenate(X); X=X[np.abs(X[:,0]-XT)>2.7]; pk=r.integers(0,48,len(X)); es=[]; ran=r.uniform(0,1,len(X))
    for i,o in enumerate(P): ix=np.where(pk==i)[0]; es.append((pts('ins',np.c_[X[ix],np.zeros(len(ix))],o),ix))
    q=MB(); [q.beam((XT+s*.75,-90,.12),(XT+s*.75,1400,.12),.10,.16) for s in(-1,1)]; q.done('rail',mat('rl',(.35,.30,.27),.35,.8)); q=MB(); [q.box((XT,y,.04),(2.5,.26,.12)) for y in np.arange(-80,420,.75)]; q.done('slp',mat('sl',(.24,.22,.20),.9)); city(1500,1.); print('people',len(X),flush=True); T=train(9,10.,0); T.rotation_euler=(0,0,math.pi/2); T.location=(XT,0,.15); return P,X,es,ran,T
def s_home(n):
    P,X,es,ran,T=rail(n,0); PB.sky2(13,68,5.2,.8,.14); r=np.random.default_rng(5); Q=protos(24); e0=None; top=[(-(u),r.uniform(-1.05,1.05),4.0) for u in np.arange(6,205,.42)]; pk=r.integers(0,24,len(top))
    for i,o in enumerate(Q): e=pts('roof',[top[j] for j in np.where(pk==i)[0]],o); e.name='roof'; e['roof']=1
    rf=[o for o in bpy.data.objects if o.get('roof')]; c=camera(24)
    for o in Q:
        K=o.data.shape_keys.key_blocks; a=r.uniform(0,6.28)
        for f in range(-1,n+2): K['air'].value=.55+.4*math.sin(f*.45+a); K['air'].keyframe_insert('value',frame=f)
    def k(f):
        t=E((f-10)/(n-20)); s=.011*max(0,f-46)**2; T.location=(XT,148+s,.15); key(T,f)
        for e in rf: e.rotation_euler=(0,0,math.pi/2); e.location=(XT,148+s,.15); key(e,f)
        look(c,V((mx(XT-5.4,XT-9,t),mx(-52,-74,t),mx(3.0,33,t))),V((mx(XT+.6,XT-2,t),mx(-18,60,t),mx(3.6,0,t))),mx(-5,0,t)); key(c,f)
    return c,k,None
def s_days(n):
    P,X,es,ran,T=rail(n,1); PB.sky2(16,68,5.2,.8,.14); c=camera(24); bg=bpy.context.scene.world.node_tree.nodes['Background']; s0=bg.inputs[1].default_value; su=[o for o in bpy.data.objects if o.type=='LIGHT']; e0=[o.data.energy for o in su]; tg,tx=tag('DAY 70',4.6,(XT-4,58,17)); order=.62*ran+.38*np.clip(X[:,1]/600,0,1); order=np.argsort(np.argsort(order))/len(order)
    def k(f): t=f/n; look(c,V((XT-9,-74+10*t,33-5*t)),V((XT-2,60,mx(0,2,t))),0); key(c,f); T.location=(XT,(f*17)%430-40,.15); key(T,f)
    def live(f):
        t=E((f-6)/(n-22)); g=1-t**.8; keep=order<max(.0,g); D=int(round(mx(1,70,t)))
        for e,ix in es: Z=np.where(keep[ix],0,-300.); setp(e,np.c_[X[ix],Z])
        tx.data.body=f'DAY {D}'; ph=.5+.5*math.cos(2*math.pi*5*t); ph=ph**.7; bg.inputs[1].default_value=s0*mx(.16,1,ph); [setattr(o.data,'energy',q*mx(.03,1,ph)) for o,q in zip(su,e0)]; face(tg,c)
    return c,k,live
def s_last(n):
    J.END=n; ground_(); PB.sky2(9,72,5.4,.8,.13); r=np.random.default_rng(6); v={p:person('kurta',p,((.36,.20,.115),(.72,.70,.66),(.20,.18,.16),(.012,.01,.01)),.7) for p in('st','cr')}; m=cloth(); o=mesh('last',v['st'][0],v['st'][1],m); a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',v['st'][2].astype(np.float32).ravel()); o.shape_key_add(name='st'); k_=o.shape_key_add(name='cr'); k_.data.foreach_set('co',v['cr'][0].astype(np.float32).ravel())
    bg=mat('bag',(.55,.05,.04),.6); box('bag',(.55,.05,.24),(.46,.20,.44),bg,None,.05); box('hd',(.55,.05,.49),(.16,.04,.05),mat('hdl',(.05,.04,.04),.6),None,.015); q=MB(); [q.beam((2.6+s*.75,-60,.10),(2.6+s*.75,900,.10),.10,.16) for s in(-1,1)]; q.done('rail',mat('rl',(.35,.30,.27),.35,.8)); q=MB(); [q.box((2.6,y,.04),(2.5,.26,.12)) for y in np.arange(-50,300,.75)]; q.done('slp',mat('sl',(.24,.22,.20),.9)); city(1500,1.)
    L=[mat('lt%d'%i,c_,.8) for i,c_ in enumerate(((.8,.8,.78),(.7,.1,.08),(.1,.3,.6),(.85,.6,.1)))]
    for i in range(420): y=r.uniform(-9,70)**1.; x=r.normal(0,6+.25*abs(y)); s=r.uniform(.05,.12); abs(x)+abs(y)<1.2 or setattr(box('l',(x,y,.02),(s*2,s,.03),L[i%4],None),'rotation_euler',(r.uniform(-.2,.2),0,r.uniform(0,6)))
    tg,_=tag('DAY 70',.24,(0,0,2.25)); c=camera(30)
    def k(f): t=E(f/n); look(c,V((mx(-.9,-3.0,t),mx(-3.1,-11.5,t),mx(1.25,3.1,t))),V((mx(.35,.9,t),0,mx(1.35,1.9,t)))); key(c,f); s=.5-.5*math.cos(max(0,f-20)*.10); k_.value=.28*s; k_.keyframe_insert('value',frame=f)
    def live(f): s=E((f-14)/9); tg.scale=(max(.001,s*(1+.2*math.sin(math.pi*s))),)*3; face(tg,c)
    return c,k,live
SHOTS=dict(earth=(120,s_earth,None),map=(170,s_map,None),air=(54,s_air,((.78,.56,.40),60,1900,.80)),ring=(140,s_ring,((.80,.55,.38),200,4300,.78)),atom=(140,s_atom,None),seesaw=(132,s_seesaw,None),home=(140,s_home,((.80,.55,.38),90,2300,.80)),days=(140,s_days,((.80,.55,.38),90,2300,.80)),last=(150,s_last,((.78,.56,.40),60,1900,.80)))
if __name__=='__main__':
    a=sys.argv; id_=a[1]; out=a[2]; f0,f1,st,w,sp=map(int,a[3:8]); t=time.time(); n,fn,hz_=SHOTS[id_]; reset(); c,k,live=fn(n)
    for f in range(-1,n+1): k(f)
    if hz_: haze(*hz_)
    render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.cycles.use_light_tree=False; s.cycles.transparent_max_bounces=80; s.render.motion_blur_shutter=.35 
    if hz_: s.view_settings.exposure=.45
    print('READY',id_,round(time.time()-t,1),flush=True)
    for f in range(f0,min(f1,n-1)+1,st):
        p=f'{out}/{id_}_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); tt=k.time(f) if hasattr(k,'time') else f
        if hasattr(k,'time'):   # slow motion: scene time runs slower than the camera
            c.animation_data_clear(); k(f); c.animation_data_clear(); s.frame_set(int(tt),subframe=tt-int(tt))
        else: s.frame_set(f)
        if live: live(f)
        s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',id_,f,round(time.time()-t,1),flush=True)
