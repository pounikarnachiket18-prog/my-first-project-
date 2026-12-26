"""props, weather and the Kashmir valley set"""
from world import *
import world as W
BR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','film','brand')
def flag(loc,h=3.2,w=1.5):
    x,y,z=loc; cyl('pole',(x,y,z),(x,y,z+h),.035,.022,mat('pole',(.7,.7,.7),.3,.8),None,12); n=28; k=w/1.5
    for i,c in enumerate(((.95,.24,.015),(.85,.85,.83),(.015,.24,.04))):
        X,Z=np.meshgrid(np.linspace(0,w,n),np.linspace(0,k/3,5),indexing='ij'); o=grid('flag',X,X*0,Z,mat(f'fl{i}',c,.7),None,True); o.location=(x+.03,y,z+h-.05-(i+1)*k/3); _wave(o)
    m=mat('chk',(.01,.02,.22),.7); V_=[];F=[]
    def ring(a,b,N=40):
        i=len(V_); V_.extend([(r*math.cos(t),0,r*math.sin(t)) for t in np.linspace(0,2*math.pi,N,endpoint=False) for r in(a,b)]); F.extend([(i+2*j,i+2*j+1,i+(2*j+3)%(2*N),i+(2*j+2)%(2*N)) for j in range(N)])
    ring(.125*k,.145*k); ring(0.001,.025*k)
    for q in range(24): a=q*math.pi/12; d=V((math.cos(a),0,math.sin(a))); u=V((-d.z,0,d.x))*.004*k; i=len(V_); V_.extend([tuple(d*.02*k-u),tuple(d*.125*k-u),tuple(d*.125*k+u),tuple(d*.02*k+u)]); F.append((i,i+1,i+2,i+3))
    for s in(-.008,.008): o=mesh('chakra',[(a+w/2,b+s,c) for a,b,c in V_],F,m,None,False); o.location=(x+.03,y,z+h-.05-k/2); _wave(o)
def _wave(o):
    v=o.data.vertices; b=o.shape_key_add(name='b'); K=[]
    for q in range(2):
        s=o.shape_key_add(name=f'w{q}')
        for i,p in enumerate(v): x=p.co.x; s.data[i].co=(p.co.x,p.co.y+.13*x**.8*math.sin(x*4.2+q*math.pi/2),p.co.z-.03*x)
        d=s.driver_add('value').driver; d.expression=f"{'cos' if q==0 else 'sin'}(-frame*0.42)"; s.slider_min=-1
def plate(loc,w=1.6,rz=0,legs=.5):
    e=empty('plate',None,loc); e.rotation_euler=(0,0,rz); import glob
    img=os.environ.get('JKI_PLATE'); im=bpy.data.images.load(img); a=im.size[1]/im.size[0]; h=w*a; m=bpy.data.materials.new('jki'); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45
    mesh('pl',[(-w/2,0,legs),(w/2,0,legs),(w/2,0,legs+h),(-w/2,0,legs+h)],[(0,1,2,3)],m,e,False,uv=[(0,0),(1,0),(1,1),(0,1)]); d=mat('frame',(.06,.065,.07),.5,.4); box('fr',(0,.04,legs+h/2),(w+.08,.07,h+.08),d,e,.01)
    for s in(-1,1): box('lg',(s*w*.38,.05,legs/2-.3),(.07,.07,legs+.6),d,e)
    return e
def banner(loc,w):
    """big Just KnowIt banner hung on ropes; origin at the hanging point"""
    e=plate(loc,w,0,0); h=w*429/900; k=.9
    for o in list(e.children): bpy.data.objects.remove(o) if o.name.startswith('lg') else o.__setattr__('location',(o.location.x,o.location.y,o.location.z-h-k))
    b=MB(); [b.beam((s*w*q,0,-k),(s*w*q,0,.7),.07) for s in(-1,1) for q in(.15,.45)]; b.done('rp',mat('cable',(.10,.10,.11),.4,.6),e); return e
def worker(loc,rz=0,arm=0.,vest=(.95,.30,.02),helm=(.95,.62,.03),k=.27):
    """miniature site worker, 1.7 m = .17"""
    e=empty('wk',None,loc); e.rotation_euler=(0,0,rz); e.scale=(k,)*3; sk=mat('skin',(.33,.17,.09),.6); pt=mat('pants',(.03,.045,.10),.8); v=mat('vest%d'%int(vest[0]*9+vest[1]*99),vest,.7); hm=mat('helm%d'%int(helm[1]*99),helm,.3); bt=mat('boot',(.02,.018,.015),.8); rf=mat('refl',(.8,.82,.6),.3)
    for s in(-1,1):
        cyl('l',(0,s*.055,.02),(0,s*.05,.48),.042,.058,pt,e,10); box('b',(.02,s*.055,.03),(.15,.07,.06),bt,e,.015); a=arm if s>0 else -.2; cyl('a',(0,s*.13,.80),(.24*math.sin(a),s*.17,.80-.24*math.cos(a)),.036,.032,v,e,10); cyl('f',(.24*math.sin(a),s*.17,.80-.24*math.cos(a)),(.24*math.sin(a)+.2*math.sin(a+.5),s*.16,.80-.24*math.cos(a)-.2*math.cos(a+.5)),.030,.026,sk,e,10)
    loft=[(.46,.085,.115),(.6,.08,.12),(.78,.085,.135),(.84,.06,.09),(.87,.035,.04)]; N=16; P=[(a*math.cos(t),b*math.sin(t),z) for z,a,b in loft for t in np.linspace(0,2*math.pi,N,endpoint=False)]; mesh('t',P,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(4) for j in range(N)],v,e)
    cyl('rf',(0,0,.60),(0,0,.625),.124,.124,rf,e,16).scale=(.7,1,1)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.068,location=(0,0,.94)); o=bpy.context.object; o.scale=(1,.88,1.15); o.data.materials.append(sk); o.parent=e; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,radius=.080,location=(0,0,.975)); o=bpy.context.object; o.scale=(1.05,.95,.82); o.data.materials.append(hm); o.parent=e; bpy.ops.object.shade_smooth(); cyl('br',(.012,0,.965),(.012,0,.975),.098,.095,hm,e,18); return e
def eiffel():
    """324 m tower as a glowing comparison model"""
    e=empty('eiffel'); m=bpy.data.materials.new('gold'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.75,.40,.08,1); b.inputs['Metallic'].default_value=.55; b.inputs['Roughness'].default_value=.35; b.inputs['Emission Color'].default_value=(1,.50,.10,1); b.inputs['Emission Strength'].default_value=.45
    H=[0,2,4,5.7,8,11.5,15,19,23,27.6,30,32.4]; Wd=[6.25,5.0,4.0,3.35,2.55,1.85,1.35,.98,.70,.46,.22,.04]; w=lambda z:float(np.interp(z,H,Wd)); q=MB(); Z=list(np.concatenate([np.linspace(0,5.7,7),np.linspace(5.7,11.5,7)[1:],np.linspace(11.5,27.6,20)[1:]]))
    for z0,z1 in zip(Z,Z[1:]):
        lw=lambda z:max(.10,1.25*max(0,(11.8-z)/11.8)**.8) if z<11.8 else 0
        for sx in(-1,1):
            for sy in(-1,1):
                C=lambda z,i,j:V((sx*(w(z)-i*2*lw(z)),sy*(w(z)-j*2*lw(z)),z)); I=((0,0),(1,0),(1,1),(0,1)) if z1<=11.9 else ((0,0),)
                for k,(i,j) in enumerate(I):
                    q.beam(C(z0,i,j),C(z1,i,j),.13 if z1<12 else .10)
                    if len(I)>1: i2,j2=I[(k+1)%4]; q.beam(C(z0,i,j),C(z1,i2,j2),.05); q.beam(C(z0,i2,j2),C(z1,i,j),.05); q.beam(C(z1,i,j),C(z1,i2,j2),.05)
        if z1>11.6:
            for a in range(4): r=Matrix.Rotation(a*math.pi/2,3,'Z'); p=lambda s,z:r@V((s*w(z),-w(z),z)); q.beam(p(-1,z0),p(1,z1),.045); q.beam(p(1,z0),p(-1,z1),.045); q.beam(p(-1,z1),p(1,z1),.045)
    for z,k in((5.7,.5),(11.5,.35),(27.6,.3)):
        W_=w(z)+.25
        for a in range(4): r=Matrix.Rotation(a*math.pi/2,3,'Z'); q.beam(r@V((-W_,-W_,z)),r@V((W_,-W_,z)),.22,k)
    for a in range(4):
        r=Matrix.Rotation(a*math.pi/2,3,'Z'); A=[r@V((3.7*math.cos(t),-w(1.2+2.9*math.sin(t))+.1,1.1+3.6*math.sin(t))) for t in np.linspace(0,math.pi,19)]; [q.beam(x,y,.16) for x,y in zip(A,A[1:])]
    q.beam((0,0,27.6),(0,0,32.4),.22); q.done('ef',m,e); return e
def mist(P,strength=.55,col=(.92,.95,1.)):
    """soft drifting cloud cards facing the camera"""
    m=bpy.data.materials.new('mist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); g=N('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; L(tc.outputs['Object'],g.inputs[0]); oi=N('ShaderNodeObjectInfo'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.4,1.15,1); L(tc.outputs['Object'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=7; L(mp.outputs[0],n.inputs['Vector'])
    w=N('ShaderNodeValue'); w.outputs[0].driver_add('default_value').driver.expression='frame*0.004'; L(math_(N,L,'ADD',w.outputs[0],math_(N,L,'MULTIPLY',oi.outputs['Random'],40.)),n.inputs['W']); f=N('ShaderNodeMapRange'); f.inputs[1].default_value=.40; f.inputs[2].default_value=.72; L(n.outputs[0],f.inputs[0]); a=math_(N,L,'MULTIPLY',math_(N,L,'MULTIPLY',f.outputs[0],math_(N,L,'POWER',g.outputs[0],.8)),strength*1.6)
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=.85; t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); a2=N('ShaderNodeClamp'); L(a,a2.inputs[0]); L(a2.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); m['hz']=1; O=[]
    for p,w_,h in P:
        o=mesh('mist',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],m,None,False); o.location=p; o.rotation_euler=(math.pi/2,0,0); o.scale=(w_/2,h/2,1); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; O.append(o)
    return O
def precip(kind,n=1500,R=9,seed=0):
    """rain or snow in a box that travels with the camera; returns object + fall height"""
    r=np.random.default_rng(seed); H=14; Vv=[];F=[]; L_=.55 if kind=='rain' else .035; w=.006 if kind=='rain' else .035
    for _ in range(n):
        x,y,z=r.uniform(-R,R),r.uniform(-R,R),r.uniform(-H/2,H/2); a=r.uniform(0,math.pi); dx,dy=math.cos(a)*w,math.sin(a)*w
        for q in(0,H): i=len(Vv); Vv+=[(x-dx,y-dy,z+q),(x+dx,y+dy,z+q),(x+dx+L_*.25,y+dy,z+q+L_),(x-dx+L_*.25,y-dy,z+q+L_)]; F.append((i,i+1,i+2,i+3))
    m=emis('pr_'+kind,(.75,.82,.92) if kind=='rain' else (.95,.97,1),.55 if kind=='rain' else 1.); m['hz']=1; o=mesh('precip',Vv,F,m,None,False); o.visible_shadow=False; return o,H
def storm(k=.16,col=(.16,.20,.26)):
    s=bpy.context.scene; s.world.node_tree.nodes['Background'].inputs[1].default_value=k
    nt=s.world.node_tree; bg=nt.nodes['Background']; src=bg.inputs[0].links[0].from_socket; m=nt.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[0].default_value=.72; m.inputs[7].default_value=(.34,.42,.54,1); nt.links.new(src,m.inputs[6]); nt.links.new(m.outputs[2],bg.inputs[0])
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.data.energy=.55; o.data.color=(.6,.75,1)
def dusk():
    s=bpy.context.scene; nt=s.world.node_tree; bg=nt.nodes['Background']; cr=[n for n in nt.nodes if n.type=='VALTORGB'][0].color_ramp.elements
    for e,c in zip(cr,((1.,.46,.18),(.95,.50,.30),(.52,.36,.42),(.16,.19,.38),(.05,.08,.22))): e.color=(*c,1)
    bg.inputs[1].default_value=.75
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.data.color=(1,.60,.28); o.data.energy=9.; o.rotation_euler=[math.radians(a) for a in(64,0,-40)]
def valley():
    """Kashmir valley: fields, poplars, houses, snow range, railway on an embankment along X at z=0"""
    reset(); X,Y=np.meshgrid(np.linspace(-260,260,420),np.concatenate([np.linspace(-60,60,160),60+np.cumsum(np.linspace(.8,4.6,200))]),indexing='ij')
    Z=-.9+.35*fbm(X/30,Y/30,3,4)+np.interp(Y,[70,150,300,430],[0,12,46,74])*(.30+.95*fbm(X/170,Y/170,8,3,True)+.30*fbm(X/48,Y/48,12,5,True))+np.interp(np.abs(Y),[.9,2.6],[.86,0])*1.
    m,nt,b,N,L,tc=nodes('fields',.95,.1); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.13,.30,1); mp.inputs['Rotation'].default_value=(0,0,.2); L(tc.outputs['Object'],mp.inputs[0]); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.; v.voronoi_dimensions='2D'; v.distance='CHEBYCHEV'; L(mp.outputs[0],v.inputs['Vector']); sp=N('ShaderNodeSeparateColor'); L(v.outputs['Color'],sp.inputs[0])
    c=ramp(N,L,sp.outputs[0],[(0,(.10,.20,.025)),(.25,(.62,.46,.02)),(.45,(.15,.27,.03)),(.6,(.72,.52,.02)),(.8,(.085,.17,.025)),(1,(.32,.33,.07))]); c.node.color_ramp.interpolation='CONSTANT'; f=noise(N,L,tc,1.4,8,None,.7); c=mix(N,L,.7,c,ramp(N,L,f,[(.3,(.6,.6,.55)),(.7,(1.3,1.28,1.2))]),'MULTIPLY')
    ps=N('ShaderNodeNewGeometry'); sq=N('ShaderNodeSeparateXYZ'); L(ps.outputs['Position'],sq.inputs[0]); up=N('ShaderNodeSeparateXYZ'); L(ps.outputs['Normal'],up.inputs[0]); big=noise(N,L,tc,.12,7); hl=ramp(N,L,big,[(.35,(.035,.07,.02)),(.55,(.09,.115,.04)),(.7,(.20,.185,.15))])
    q=N('ShaderNodeMapRange'); q.inputs[1].default_value=2; q.inputs[2].default_value=8; L(sq.outputs[2],q.inputs[0]); c=mix(N,L,q.outputs[0],c,hl); sn=N('ShaderNodeMapRange'); sn.inputs[1].default_value=62; sn.inputs[2].default_value=72; L(math_(N,L,'ADD',sq.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'ADD',up.outputs[2],big),22.)),sn.inputs[0]); L(mix(N,L,sn.outputs[0],c,(.42,.49,.62)),b.inputs['Base Color']); grid('val',X,Y,Z,m,None,True)
    T=trees_protos(); r=np.random.default_rng(3); e=empty('pop'); cyl('t',(0,0,-.2),(0,0,2.6),.05,.02,mat('trunk'),e,7); k=1500; z=r.uniform(.4,3.4,k); R=.26*np.sin(np.clip((z-.3)/3.2,0,1)*math.pi)**.6+.03; a=r.uniform(0,6.28,k); C=np.stack([np.cos(a)*R,np.sin(a)*R,z],1); n_=np.stack([np.cos(a),np.sin(a),np.ones(k)*.3],1); t=np.cross(n_,r.normal(size=(k,3))); t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(n_,t); s=.06; Q=np.stack([C-t*s,C+u*s*.6,C+t*s,C-u*s*.6],1).reshape(-1,3); mesh('lv',Q,np.arange(len(Q)).reshape(-1,4),leaf_mat('leafQ',(.08,.16,.02),(.20,.29,.04)),e,False); pop=to_collection(e,'pop')
    hz=lambda x,y:float(-.9+.35*fbm(np.array([[x/30]]),np.array([[y/30]]),3,4)[0,0])
    for row in(9,-7,24,41):
        for x in np.arange(-150,150,.85):
            if r.random()<.72 and not(row==-7 and False): instance(pop,'pop',(x,row+r.normal()*.12+1.5*math.sin(x/40),hz(x,row)),(0,0,r.uniform(0,6)),r.uniform(.62,.95))
    for _ in range(900): x,y=r.uniform(-170,170),r.uniform(12,110); instance(T[r.integers(4)],'t',(x,y,hz(x,y) if y<68 else float(np.interp(y,[70,150],[-1,4]))),(0,0,r.uniform(0,6)),r.uniform(.5,1.))
    H=[]
    for hi,(wc,rc_) in enumerate((((.62,.55,.45),(.34,.07,.035)),((.45,.25,.15),(.10,.17,.12)),((.70,.68,.63),(.07,.12,.23)))):
        e=empty(f'hs{hi}'); wl=mat(f'wl{hi}',wc,.9,noise=.15); rf=mat(f'rf{hi}',rc_,.45); box('w',(0,0,.35),(1.1,.75,.7),wl,e); mesh('rf',[(-.65,-.5,.66),(.65,-.5,.66),(.65,.5,.66),(-.65,.5,.66),(-.42,0,1.15),(.42,0,1.15)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],rf,e,False)
        for xx in(-.35,0,.35):
            for zz in(.2,.48): box('wi',(xx,-.38,zz),(.14,.02,.14),mat('wind',(.04,.05,.07),.15),e)
        H.append(to_collection(e,f'hs{hi}'))
    for cx,cy in((-60,30),(-12,20),(34,32),(75,22),(10,55)):
        for _ in range(26): x,y=cx+r.normal()*7,cy+r.normal()*3.4; instance(H[r.integers(3)],'h',(x,y,hz(x,y)-.05),(0,0,r.normal()*.35),r.uniform(.8,1.15))
    PT=[]
    for kind in range(3):   # crop patches: young wheat, mustard in flower, tall grass
        e=empty(f'cr{kind}'); k=5200; q=np.random.default_rng(kind+70); x,y=q.uniform(-1.5,1.5,k),q.uniform(-1.5,1.5,k); h=q.uniform(.10,.20,k)*(1,1.25,.8)[kind]; a=q.uniform(0,6.28,k); w=.011; dx,dy=np.cos(a)*w,np.sin(a)*w; lx,ly=q.normal(size=k)*.05,q.normal(size=k)*.05
        Q=np.stack([np.stack([x-dx,y-dy,0*x],1),np.stack([x+dx,y+dy,0*x],1),np.stack([x+lx+dx*.3,y+ly+dy*.3,h],1),np.stack([x+lx-dx*.3,y+ly-dy*.3,h],1)],1).reshape(-1,3); mesh('bl',Q,np.arange(len(Q)).reshape(-1,4),leaf_mat(f'crop{kind}',((.06,.14,.015),(.07,.13,.02),(.10,.15,.03))[kind],((.16,.28,.03),(.16,.23,.03),(.26,.27,.07))[kind]),e,False)
        if kind==1:
            C=np.stack([x+lx,y+ly,h],1); C=np.concatenate([C,C+q.normal(size=C.shape)*.02]); r_=q.uniform(.010,.018,len(C)); O=[np.stack([sx*r_,sy*r_,q.normal(size=len(C))*.006],1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; Q=np.stack([C+o for o in O],1).reshape(-1,3); mesh('fl',Q,np.arange(len(Q)).reshape(-1,4),leaf_mat('mustard',(.72,.46,.01),(.95,.68,.03)),e,False)
        PT.append(to_collection(e,f'cr{kind}'))
    for x in np.arange(-45,34,2.8):
        for y in(-14.6,-11.8,-9.0,-6.2,-3.4,3.6,6.4): j=(int(math.floor((x+y*.35)/11))+int(y>0)+int(y<-8))%3; instance(PT[j],'crop',(x+r.normal()*.05,y,hz(x,y)+(.0 if abs(y)>4 else .10)),(0,0,r.integers(4)*math.pi/2),r.uniform(.95,1.1))
    for x in np.arange(-60,45,1.45):
        for sd in(-1,1): j=2; instance(PT[j],'crop',(x+r.normal()*.05,sd*1.95,hz(x,2)+.33),(-sd*.468,0,0),.52)
    deck_segment(); M=mast_col(); seg=bpy.data.collections['deckseg']
    # plain ballasted track
    b=MB(); b.box((0,0,-.12),(520,1.25,.14)); b.done('bl',mat('ballast'))
    b=MB(); [b.box((x,y,-.05),(.026,.27,.02)) for x in np.arange(-70,70,.1) for y in(-.24,.24)]; b.done('sl',concrete()); b=MB(); [b.box((0,y+q,-.028),(520,.012,.022)) for y in(-.24,.24) for q in(-.0838,.0838)]; b.done('rl',mat('rail'))
    for x in np.arange(-120,120,5.6): instance(M,'mast',(x,0,0))
    b=MB(); [b.beam((-160,.24*s,z),(160,.24*s,z),.007) for s in(-1,1) for z in(.66,.735)]; b.done('wire',mat('wire',(.05,.05,.05),.5)); sky()
