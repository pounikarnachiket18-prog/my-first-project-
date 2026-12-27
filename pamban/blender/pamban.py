"""New Pamban Bridge. 1 unit = 1 m, X along the track, sea level z=0. Lift span 72.5 m, rises 17 m; towers 34 m; 18.3 m approach spans; 3 m rope wheels."""
import sys, os, math
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../../film/blender',R+'/../../chenab/blender']
from world import *
import world as W
LS=72.5; HL=LS/2; ZG=5.0; RAIL=6.55; LIFT=17.; T0=3.; TH=34.; BED=-9.5; SP=18.3; XT=HL+.9; TW=6.4
def paint_(name='steelp',c=(.30,.335,.37),ro=.36):
    if name in MATS: return MATS[name]
    m,nt,b,N,L,tc=nodes(name,ro,.5); a=noise(N,L,tc,.5,6,(1,1,.25),.6); f=noise(N,L,tc,5,5,None,.6); L(mix(N,L,.35,ramp(N,L,a,[(.3,tuple(q*.80 for q in c)),(.55,c),(.75,tuple(q*1.08 for q in c))]),ramp(N,L,f,[(.3,(.8,)*3),(.7,(1.1,)*3)]),'MULTIPLY'),b.inputs['Base Color']); MATS[name]=m; return m
def conc():
    if 'pconc' in MATS: return MATS['pconc']
    m,nt,b,N,L,tc=nodes('pconc',.85,.2); a=noise(N,L,tc,.35,8,(1,1,.3),.65); c=ramp(N,L,a,[(.3,(.33,.32,.30)),(.6,(.52,.51,.48)),(.8,(.62,.61,.58))]); g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=1.0; mr.inputs[2].default_value=.1; L(math_(N,L,'ADD',s.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',a,.5),1.6)),mr.inputs[0]); L(mix(N,L,mr.outputs[0],c,(.055,.065,.035)),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.3; bp.inputs['Distance'].default_value=.05; L(a,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS['pconc']=m; return m
# ------------------------------------------------------------------ bridge
def pilecap(x,nx,ny,cx,cy,top=2.6,dx=3.6,dy=3.2):
    m=conc(); box('cap',(x,0,top-.8),(cx,cy,1.6),m,None,.08)
    for i in range(nx):
        for j in range(ny): p=(x+(i-(nx-1)/2)*dx,(j-(ny-1)/2)*dy); cyl('pile',(*p,-34),(*p,top-1.5),.75,.75,m,None,28)
def track(q,s,x0,x1,z,y=0):
    """sleepers, rails, walkway and handrail"""
    for x in np.arange(x0+.3,x1,.65): q.box((x,y,z-.24),(.24,2.7,.16))
    for w in(-.838,.838): s.beam((x0,y+w,z-.08),(x1,y+w,z-.08),.07,.15)
    for w in(-1,1):
        q.beam((x0,y+w*2.75,z-.30),(x1,y+w*2.75,z-.30),.8,.06)
        for h in(.55,1.05): q.beam((x0,y+w*3.12,z-.27+h),(x1,y+w*3.12,z-.27+h),.045)
        for x in np.arange(x0+.6,x1,1.83): q.beam((x,y+w*3.12,z-.3),(x,y+w*3.12,z+.8),.05)
def approach(n0,n1,side):
    q=MB(); s=MB()
    for i in range(n0,n1):
        a=side*(XT+TW+.6+i*SP); b=a+side*SP; x0,x1=min(a,b)+.05,max(a,b)-.05
        for w in(-1,1):
            y=w*1.0; q.beam((x0,y,ZG+.55),(x1,y,ZG+.55),.03,1.35)
            for z in(ZG-.12,ZG+1.2): q.beam((x0,y,z),(x1,y,z),.50,.05)
            for x in np.arange(x0+.1,x1,1.5): q.beam((x,y+w*.02,ZG-.1),(x,y+w*.02,ZG+1.2),.03,.26)
        for x in np.arange(x0+.5,x1,3): q.beam((x,-1,ZG),(x,1,ZG+1.1),.09); q.beam((x,1,ZG),(x,-1,ZG+1.1),.09)
        track(q,s,x0,x1,RAIL); pilecap(b,1,3,3.4,8.6)
        for w in(-1,1): cyl('col',(b,w*1.35,2.5),(b,w*1.35,ZG-.7),.62,.62,conc(),None,24)
        box('ped',(b,0,ZG-.45),(1.7,5.2,.5),conc(),None,.05)
    q.done('appr',paint_()); s.done('rail',mat('rail',(.42,.36,.32),.28,1.))
def span():
    """through truss, gently arched top chord; parent moves up and down"""
    e=empty('span'); q=MB(); s=MB(); n=12; X=np.linspace(-HL,HL,n+1); top=lambda x:7.4+4.0*(1-(x/HL)**2); Y=3.75
    for w in(-1,1):
        y=w*Y; q.beam((-HL,y,ZG+.45),(HL,y,ZG+.45),.55,.85); P=[V((x,y,ZG+top(x))) for x in X[1:-1]]
        for a,b in zip(P,P[1:]): q.beam(a,b,.55,.60)
        for i,x in ((0,-HL),(-1,HL)): q.beam((x*.995,y,ZG+.5),P[i],.55,.60)
        for i,x in enumerate(X[1:-1]): q.beam((x,y,ZG+.5),P[i],.34,.42)
        for i in range(1,n-1):
            a,b=X[i],X[i+1]; (q.beam((b,y,ZG+.5),P[i-1],.30,.34) if i<n//2 else q.beam((a,y,ZG+.5),P[i],.30,.34))
        for i,x in enumerate(X): q.box((x,y+w*.29,ZG+.55),(1.7,.04,1.35)); 0<i<n and q.box((x,y+w*.29,ZG+top(x)-.1),(1.5,.04,1.1))
    for x in X: q.beam((x,-Y,ZG+.45),(x,Y,ZG+.45),.40,.95)
    for y in(-1,1): q.beam((-HL,y,ZG+.75),(HL,y,ZG+.75),.35,.65)
    for i in range(1,n): z=ZG+top(X[i]); q.beam((X[i],-Y,z),(X[i],Y,z),.30,.36); (i<n-1) and (q.beam((X[i],-Y,z),(X[i+1],Y,ZG+top(X[i+1])),.16),q.beam((X[i],Y,z),(X[i+1],-Y,ZG+top(X[i+1])),.16))
    track(q,s,-HL,HL,RAIL); q.done('truss',paint_('span',(.20,.31,.40)),e); s.done('rail',mat('rail',(.42,.36,.32),.28,1.),e)
    b=MB(); [b.box((sx*(HL-.1),sy*4.35,ZG+1.0),(1.1,.9,1.5)) for sx in(-1,1) for sy in(-1,1)]; b.done('lug',paint_('lug',(.62,.36,.05),.4),e); return e
def tower(side,ghost=False):
    """lattice tower, 3 m rope wheels, hanging counterweight, machine room"""
    r=empty('tower'); r.location.x=side*XT; r.scale.x=side; m=paint_(); q=MB(); zt=T0+TH; Y=4.9
    pilecap(side*(XT+TW/2),3,5,13,17,T0,4.0,3.3)
    for x in(.35,TW):
        for w in(-1,1): q.beam((x,w*Y,T0),(x,w*Y,zt),.95,.95); q.box((x,w*Y,T0+.1),(1.7,1.7,.2))
    Z=[T0+.6,ZG+8.2]+list(np.linspace(ZG+13.4,zt-.4,5))
    for a,b in zip(Z,Z[1:]):
        for w in(-1,1): y=w*Y; q.beam((.35,y,b),(TW,y,b),.40,.50); q.beam((.35,y,a),(TW,y,b),.26); q.beam((TW,y,a),(.35,y,b),.26)
    for z in Z[1:]: q.beam((TW,-Y,z),(TW,Y,z),.40,.55)
    for a,b in zip(Z[1:],Z[2:]): q.beam((TW,-Y,a),(TW,Y,b),.24); q.beam((TW,Y,a),(TW,-Y,b),.24)
    for x in(.35,TW): q.beam((x,-Y,zt),(x,Y,zt),.7,1.0)
    for w in(-1,1): q.beam((-.6,w*Y,zt),(TW+.5,w*Y,zt),.7,1.0)
    q.box((TW/2,0,zt+.55),(TW+2.6,2*Y+2.6,.12))
    for w in(-1,1): [q.beam((-1,w*(Y+1.2),zt+h),(TW+1.2,w*(Y+1.2),zt+h),.05) for h in(1.1,1.6)]; [q.beam((x,w*(Y+1.2),zt+.6),(x,w*(Y+1.2),zt+1.6),.05) for x in np.linspace(-1,TW+1.2,8)]
    o=q.done('twr',m,r)
    sh=[]; wm=paint_('wheel',(.60,.30,.03),.35); dk=mat('grease',(.03,.03,.033),.35,.8); yw=(-4.35,-3.55,3.55,4.35)
    for y in yw:
        e=empty('sheave',r,(1.35,y,zt+2.35)); w=MB(); [w.beam((0,0,0),(1.3*math.cos(a),0,1.3*math.sin(a)),.16,.10) for a in np.linspace(0,2*math.pi,8,endpoint=False)]; w.done('sp',wm,e); n=56
        P=[(1.28,-.14),(1.28,.14),(1.50,.19),(1.50,.13),(1.43,.09),(1.43,-.09),(1.50,-.13),(1.50,-.19)]; k=len(P); mesh('rim',[(a*math.cos(t),b,a*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False) for a,b in P],[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n) for j in range(k)],wm,e,False); cyl('hub',(0,-.32,0),(0,.32,0),.26,.26,dk,e,24); sh.append(e); box('brg',(1.35,y+(.42 if y in(-4.35,3.55) else -.42)*(1 if y!=3.55 else -1),zt+1.5),(.7,.12,1.8),m,r)
        t=np.linspace(0,math.pi,24)
        for d in(-.05,.05): tb=np.c_[1.47*np.cos(t)+1.35,t*0+y+d,1.47*np.sin(t)+zt+2.35]; cu=bpy.data.curves.new('ra','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.045; s_=cu.splines.new('POLY'); s_.points.add(23); s_.points.foreach_set('co',np.c_[tb,np.ones(24)].ravel()); oo=bpy.data.objects.new('ra',cu); cu.materials.append(dk); link(oo,r)
    # ropes: unit cylinders hanging from the wheel, stretched per frame
    ro=[]
    for y in yw:
        for d in(-.05,.05):
            for x,k in((-.12,'s'),(2.82,'c')): c=cyl('rope',(0,0,0),(0,0,-1),.045,.045,dk,r,8); c.location=(x,y+d,zt+2.35); c['k']=k; ro.append(c)
    cw=empty('cw',r,(2.82,0,0)); cm=mat('cwm',(.34,.33,.31),.8,0,bump=.25,nscale=2.); box('cwb',(0,0,0),(2.5,9.2,5.0),cm,cw,.06); fr=MB(); [fr.box((0,y,0),(2.62,.22,5.15)) for y in(-4.55,-2.3,0,2.3,4.55)]; [fr.box((0,0,z),(2.62,9.3,.22)) for z in(-2.5,2.5)]; fr.done('cwf',paint_('cwp',(.62,.36,.05),.4),cw)
    # machine room between the wheels
    box('room',(2.7,0,zt+2.2),(5.4,5.2,3.2),mat('room',(.40,.42,.44),.45),r,.05); box('roof',(2.7,0,zt+3.9),(6.0,5.9,.18),mat('roof',(.10,.13,.17),.4),r)
    gl=mat('glass',(.02,.05,.07),.05,.0,coat=1.); box('win',(2.7,-2.62,zt+2.5),(4.4,.05,1.2),gl,r); box('win',(5.42,0,zt+2.5),(.05,4.2,1.2),gl,r); r['zt']=zt; return r,sh,ro,cw
def set_lift(S_,TT,h):
    """h = metres raised; the counterweights go down by the same amount"""
    S_.location.z=h
    for r,sh,ro,cw in TT:
        zt=r['zt']; cw.location.z=zt-4.4-h
        for c in ro: c.scale.z=(zt+2.35-(ZG+1.7+h)) if c['k']=='s' else (zt+2.35-(cw.location.z+2.5))
        for e in sh: e.rotation_euler=(0,h/1.47,0)
def signal(x,y,go=True):
    m=paint_(); cyl('sg',(x,y,RAIL-.3),(x,y,RAIL+4.6),.07,.07,m,None,12); box('sb',(x,y,RAIL+5.1),(.25,.42,1.25),mat('blk',(.012,)*3,.5),None,.03); out=[]
    for i,(n,c) in enumerate((('red',(1,.02,.01)),('grn',(.02,1,.25)))): out.append(cyl(n,(x+.13,y,RAIL+5.42-.62*i),(x+.16,y,RAIL+5.42-.62*i),.13,.13,emis('sig'+n,c,18 if (n=='grn')==go else .15),None,20))
    return out
def ship():
    """45 m coastal vessel, bow towards +Y"""
    e=empty('ship'); n=40; m_=18; u=np.linspace(-1,1,n); v=np.linspace(0,1,m_); U,V_=np.meshgrid(u,v,indexing='ij'); hb=4.3*(1-np.clip((U-.25)/.75,0,1)**2.3)*(1-.12*np.clip(-U-.7,0,1)*3); dz=-2.2+(5.0+1.7*np.clip(U-.2,0,1)**1.6)*V_; fl=np.clip(V_*2.3,0,1)**.42; fl=fl*(1-.35*np.clip(U-.2,0,1)*(1-V_)); yy=U*22.5+np.clip(U-.55,0,1)*V_*6.0
    m,nt,b,N,L,tc=nodes('hull',.32,.5); s=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); r_=N('ShaderNodeValToRGB'); r_.color_ramp.interpolation='CONSTANT'; el=r_.color_ramp.elements; el[0].color=(.30,.025,.015,1); el[1].position=.30; el[1].color=(.50,.51,.51,1); q=el.new(.255); q.color=(.02,.02,.022,1); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-2.2; mr.inputs[2].default_value=5.; L(s.outputs[2],mr.inputs[0]); L(mr.outputs[0],r_.inputs[0]); ru=noise(N,L,tc,.8,8,(1,1,.18),.7); L(mix(N,L,ramp(N,L,ru,[(.56,(0,0,0)),(.75,(.7,)*3)]),r_.outputs[0],(.20,.085,.035)),b.inputs['Base Color'])
    for w in(-1,1): grid('hull',w*hb*fl,yy,dz,m,e)
    dk=mat('sdeck',(.10,.16,.12),.7); wh=mat('swhite',(.52,.53,.52),.4); D=[(hb[i,0]*.97*w,yy[i,-1],dz[i,-1]-.55) for i in range(n) for w in(-1,1)]; mesh('dk',D,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],dk,e,False); mesh('tr',[(hb[0,0]*fl[0,j]*w,yy[0,j],dz[0,j]) for j in range(m_) for w in(-1,1)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(m_-1)],m,e,False)
    gl=mat('glass',(.02,.05,.07),.05,.0,coat=1.)
    for c,s_ in(((0,-13,4.0),(7.0,9,3.2)),((0,-13.5,6.7),(6.2,7,2.4)),((0,-13.2,9.0),(5.4,5,2.3))): box('sup',c,s_,wh,e,.12)
    box('w1',(0,-10.68,9.3),(4.9,.06,.9),gl,e); [box('w2',(w*2.71,-13.2,9.3),(.06,4.2,.9),gl,e) for w in(-1,1)]; [box('w3',(w*3.11,-13.5+k*1.5,6.9),(.05,.8,.7),gl,e) for w in(-1,1) for k in(-1.5,-.5,.5,1.5)]
    cyl('fun',(0,-16.6,7.8),(0,-17,11.4),.95,.8,mat('fun',(.70,.20,.015),.45),e,28); cyl('mast',(0,-13,10.1),(0,-13,14.4),.12,.07,wh,e,12); box('rad',(0,-13,12.6),(2.6,.22,.24),wh,e); [box('hat',(0,y,3.35),(5.2,6.6,1.0),mat('hatch',(.42,.13,.03),.55),e,.08) for y in(-3.6,4.2,11.6)]; cyl('fm',(0,17.4,2.6),(0,17.4,9.6),.14,.09,wh,e,12)
    q=MB(); P=[V((hb[i,0]*.985*w,yy[i,-1],dz[i,-1])) for w in(-1,1) for i in range(0,n,2)]; [q.beam(p,p+V((0,0,.95)),.05) for p in P]; [q.beam(a+V((0,0,h)),b+V((0,0,h)),.045) for a,b in zip(P,P[1:]) if (a-b).length<6 for h in(.5,.95)]; q.done('rl',wh,e); return e
# ------------------------------------------------------------------ sea
def sea_tint(k=.13,cd=.0,shallow=(.03,.42,.40),deep=(.003,.055,.10),lit=1.):
    """everything below z=0 fades into turquoise with depth, plus dancing sunlight nets"""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get('st') or m.name.startswith(('water','side','sig','strata')): continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        N=nt.nodes.new; L=nt.links.new; s=o.inputs[0].links[0].from_socket; g=N('ShaderNodeNewGeometry'); z=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],z.inputs[0]); d=math_(N,L,'MAXIMUM',math_(N,L,'MULTIPLY',z.outputs[2],-1.),0.)
        f=math_(N,L,'SUBTRACT',1.,math_(N,L,'POWER',2.718,math_(N,L,'MULTIPLY',d,-k)))
        if cd: c=N('ShaderNodeCameraData'); u=math_(N,L,'GREATER_THAN',d,.001); f2=math_(N,L,'SUBTRACT',1.,math_(N,L,'POWER',2.718,math_(N,L,'MULTIPLY',c.outputs['View Distance'],-cd))); f=math_(N,L,'MAXIMUM',f,math_(N,L,'MULTIPLY',u,f2))
        col=mix(N,L,math_(N,L,'MINIMUM',math_(N,L,'DIVIDE',d,14.),1.),shallow,deep); e=N('ShaderNodeEmission'); L(col,e.inputs[0]); e.inputs[1].default_value=lit; v=N('ShaderNodeTexVoronoi'); v.voronoi_dimensions='4D'; v.feature='SMOOTH_F1'; v.inputs['Scale'].default_value=.62; v.name='caus'; w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=.5; L(g.outputs['Position'],w.inputs['Vector']); a=N('ShaderNodeVectorMath'); a.operation='ADD'; L(g.outputs['Position'],a.inputs[0]); L(w.outputs[1],a.inputs[1]); L(a.outputs[0],v.inputs['Vector']); ca=math_(N,L,'MULTIPLY',math_(N,L,'POWER',v.outputs['Distance'],4.),math_(N,L,'MULTIPLY',math_(N,L,'GREATER_THAN',d,.02),math_(N,L,'POWER',2.718,math_(N,L,'MULTIPLY',d,-.16)))); e2=N('ShaderNodeEmission'); e2.inputs[0].default_value=(.45,.95,.80,1); L(math_(N,L,'MULTIPLY',ca,1.5*lit),e2.inputs[1])
        x=N('ShaderNodeMixShader'); L(f,x.inputs[0]); ad=N('ShaderNodeAddShader'); L(s,ad.inputs[0]); L(e2.outputs[0],ad.inputs[1]); L(ad.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m['st']=1
def bed(ext=260,n=420,hole=None,k=2.2,y0=None):
    s=np.sinh(np.linspace(-1,1,n)*k)/math.sinh(k)*ext; X,Y=np.meshgrid(s,s,indexing='ij') if not hole else np.meshgrid(np.linspace(-hole[0],hole[0],n),np.linspace(-hole[1],hole[1],n//2),indexing='ij'); Y=np.maximum(Y,y0) if y0 is not None else Y; Z=BED+2.2*(fbm(X/38,Y/38,5,5)-.0)+.35*fbm(X/5,Y/5,8,5); m,nt,b,N,L,tc=nodes('sand',.95,.1); a=noise(N,L,tc,.12,7,None,.6); f=noise(N,L,tc,1.6,7,None,.65); L(mix(N,L,ramp(N,L,f,[(.45,(0,0,0)),(.62,(1,1,1))]),ramp(N,L,a,[(.35,(.52,.44,.28)),(.65,(.72,.63,.43))]),ramp(N,L,a,[(.42,(.60,.52,.34)),(.56,(.07,.10,.045))])),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.3; L(f,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return grid('bed',X,Y,Z,m,None,True),X,Y,Z
def reef(n=700,ex=60,ey=60,seed=3):
    r=np.random.default_rng(seed); m,nt,b,N,L,tc=nodes('reef',.9,.1); f=noise(N,L,tc,2.4,7,None,.7); L(ramp(N,L,f,[(.3,(.06,.05,.035)),(.5,(.20,.13,.06)),(.7,(.42,.20,.12))]),b.inputs['Base Color']); P=[]
    for k in range(6): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; v=np.array([p.co for p in o.data.vertices]); v*=1+.55*(fbm(v[:,0]*2.6+k*7,v[:,1]*2.6+v[:,2]*2.2,k,5)[:,None]); o.data.vertices.foreach_set('co',v.ravel()); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.hide_render=True; P.append(o.data)
    for _ in range(n): o=bpy.data.objects.new('rf',P[r.integers(6)]); link(o); x,y=r.uniform(-ex,ex),r.uniform(-ey,ey); s=.25*r.uniform(.05,1)**-.6; s=min(s,1.5); o.location=(x,y,BED+2.2*float(fbm(np.array([[x/38]]),np.array([[y/38]]),5,5)[0,0])+s*.1); o.scale=(s,s,s*.7); o.rotation_euler=(0,0,r.uniform(0,6))
def watermat(op=.18,tint=(.02,.33,.34)):
    m=bpy.data.materials.new('water'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; o=nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF']); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.045; tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.72,.95,.93,1); df=N('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(*tint,1); tc=N('ShaderNodeTexCoord'); n1=noise(N,L,tc,1.1,6,None,.6); n1.node.name='rip'; n1.node.noise_dimensions='4D'; bp=N('ShaderNodeBump'); cd=N('ShaderNodeCameraData'); st=N('ShaderNodeMapRange'); st.inputs[1].default_value=15; st.inputs[2].default_value=260; st.inputs[3].default_value=.38; st.inputs[4].default_value=.05; L(cd.outputs['View Distance'],st.inputs[0]); L(st.outputs[0],bp.inputs['Strength']); bp.inputs['Distance'].default_value=.12; L(n1,bp.inputs['Height']); rg=N('ShaderNodeMapRange'); rg.inputs[1].default_value=20; rg.inputs[2].default_value=300; rg.inputs[3].default_value=.05; rg.inputs[4].default_value=.24; L(cd.outputs['View Distance'],rg.inputs[0]); L(rg.outputs[0],g.inputs['Roughness']); [L(bp.outputs[0],q.inputs['Normal']) for q in(g,df)]
    fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.33; L(bp.outputs[0],fr.inputs['Normal']); a=N('ShaderNodeMixShader'); a.inputs[0].default_value=op; L(tr.outputs[0],a.inputs[1]); L(df.outputs[0],a.inputs[2]); at=N('ShaderNodeAttribute'); at.attribute_name='foam'; fo=N('ShaderNodeBsdfDiffuse'); fo.inputs[0].default_value=(.85,.9,.9,1); fn=noise(N,L,tc,2.2,8,None,.7); ff=N('ShaderNodeMapRange'); ff.inputs[1].default_value=.62; ff.inputs[2].default_value=.95; L(math_(N,L,'ADD',at.outputs[2],math_(N,L,'MULTIPLY',fn,.55)),ff.inputs[0])
    b=N('ShaderNodeMixShader'); L(fr.outputs[0],b.inputs[0]); L(a.outputs[0],b.inputs[1]); L(g.outputs[0],b.inputs[2]); c=N('ShaderNodeMixShader'); L(math_(N,L,'MULTIPLY',ff.outputs[0],.85),c.inputs[0]); L(b.outputs[0],c.inputs[1]); L(fo.outputs[0],c.inputs[2]); lp=N('ShaderNodeLightPath'); s=N('ShaderNodeMixShader'); L(lp.outputs['Is Shadow Ray'],s.inputs[0]); L(c.outputs[0],s.inputs[1]); t2=N('ShaderNodeBsdfTransparent'); t2.inputs[0].default_value=(.62,.88,.86,1); L(t2.outputs[0],s.inputs[2]); L(s.outputs[0],o.inputs[0]); return m
def ocean(size=70,rep=9,wave=.55,chop=1.0,seed=2,res=13,op=.35):
    me=bpy.data.meshes.new('water'); o=bpy.data.objects.new('water',me); link(o); d=o.modifiers.new('o','OCEAN'); d.geometry_mode='GENERATE'; d.repeat_x=d.repeat_y=rep; d.resolution=d.viewport_resolution=res; d.spatial_size=size; d.size=1; d.wave_scale=wave; d.choppiness=chop; d.wind_velocity=9; d.wave_scale_min=.02; d.wave_alignment=.3; d.wave_direction=.9; d.random_seed=seed; d.use_normals=False; d.use_foam=True; d.foam_layer_name='foam'; d.foam_coverage=.05; d.time=1.; o.location=(-size*(rep-1)/2,-size*(rep-1)/2,0); me.materials.append(watermat(op)); return o,d
def farsea(r0=290,r1=5200):
    disc('water',(0,0,-.35),(0,0,1),r1,watermat(1.,(.012,.20,.24)),None,r0,96)
def sky2(el=11,az=215,power=4.6,cloud=.8,strength=.115):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); D=V((math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))))
    dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(tc.outputs['Generated'],dt.inputs[0]); dt.inputs[1].default_value=D; k=math_(N,L,'POWER',math_(N,L,'MAXIMUM',dt.outputs['Value'],0.),2.6); k2=math_(N,L,'POWER',math_(N,L,'MAXIMUM',dt.outputs['Value'],0.),60.)
    cool=ramp(N,L,sp.outputs[2],[(0,(.50,.55,.62)),(.06,(.42,.55,.70)),(.25,(.17,.36,.64)),(.6,(.05,.17,.44)),(1,(.03,.10,.32))]); warm=ramp(N,L,sp.outputs[2],[(0,(1.15,.46,.14)),(.08,(1.15,.55,.22)),(.25,(.80,.48,.32)),(.6,(.16,.22,.40)),(1,(.03,.10,.32))]); c=mix(N,L,k,cool,warm); c=mix(N,L,math_(N,L,'MULTIPLY',k2,.8),c,(2.6,1.7,.9))
    # clouds projected on a flat layer
    z=math_(N,L,'ADD',math_(N,L,'MAXIMUM',sp.outputs[2],0.),.09); cx=N('ShaderNodeCombineXYZ'); L(math_(N,L,'DIVIDE',sp.outputs[0],z),cx.inputs[0]); L(math_(N,L,'DIVIDE',sp.outputs[1],z),cx.inputs[1]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.85; n.inputs['Detail'].default_value=11; n.inputs['Roughness'].default_value=.58; n.inputs['Distortion'].default_value=.35; L(cx.outputs[0],n.inputs['Vector']); f=ramp(N,L,n.outputs[0],[(.50,(0,0,0)),(.72,(1,1,1))]); f=math_(N,L,'MULTIPLY',f,cloud); L(mix(N,L,f,c,mix(N,L,k,(.78,.80,.86),(1.9,1.15,.66))),b.inputs[0]); b.inputs[1].default_value=1.
    s=sun((0,0,0),power,(1,.72,.44) if el<20 else (1,.93,.82),.7); s.rotation_mode='QUATERNION'; s.rotation_quaternion=D.to_track_quat('Z','Y'); return s
def slab(hx=54,hy=17,depth=-31,far=None,n=420):
    """the sea as a sliced block of glass standing in a dark studio: water, sand, rock layers and piles in section"""
    far=far or hy; (bed(hole=(hx,hy)) if far==hy else bed(max(hx,far)*1.05,n,y0=-hy)); reef(260 if far==hy else 900,min(hx,75)-1.5,hy-1.5); X=np.linspace(-hx,hx,n); hb=lambda x,y: BED+2.2*fbm(np.atleast_2d(x/38),np.atleast_2d(y/38),5,5)[0]+.35*fbm(np.atleast_2d(x/5),np.atleast_2d(y/5),8,5)[0]
    wave=lambda x,y: 1.5*(fbm(x/15,y/9,31,6)-.5)+.45*(fbm(x/3.2,y/2.4,33,5)-.5)+.08*np.sin(x*.5+y*.3)
    U,Vv=np.meshgrid(X,(np.linspace(-hy,hy,170) if far==hy else -hy+(far+hy)*np.linspace(0,1,520)**2.4),indexing='ij'); wm=watermat(.16 if far==hy else .45); grid('water',U,Vv,wave(U,Vv),wm,None,True)
    m,nt,b,N,L,tc=nodes('strata',.92,.12); s=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); w=noise(N,L,tc,.09,6,(1,1,.4)); f=noise(N,L,tc,1.3,8,None,.7); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=depth; mr.inputs[2].default_value=BED+2; L(math_(N,L,'ADD',s.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',w,.5),9.)),mr.inputs[0]); c=ramp(N,L,mr.outputs[0],[(0,(.045,.040,.045)),(.22,(.10,.085,.08)),(.26,(.20,.13,.085)),(.48,(.27,.17,.095)),(.52,(.42,.29,.15)),(.78,(.50,.37,.20)),(.82,(.66,.54,.33)),(1,(.74,.64,.42))]); L(mix(N,L,.6,c,ramp(N,L,f,[(.3,(.55,.55,.55)),(.7,(1.3,1.3,1.3))]),'MULTIPLY'),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.25; L(f,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    sm=bpy.data.materials.new('side'); sm.use_nodes=True; nt=sm.node_tree; N=nt.nodes.new; L=nt.links.new; o=nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF']); tr=N('ShaderNodeBsdfTransparent'); tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-10; mr.inputs[2].default_value=0; L(sp.outputs[2],mr.inputs[0]); L(ramp(N,L,mr.outputs[0],[(0,(.22,.55,.66)),(.6,(.45,.84,.86)),(.97,(.72,.97,.95)),(1,(1,1,1))]),tr.inputs[0]); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.25; x=N('ShaderNodeMixShader'); L(fr.outputs[0],x.inputs[0]); L(tr.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); em=N('ShaderNodeEmission'); em.inputs[0].default_value=(.25,.95,.88,1); L(ramp(N,L,mr.outputs[0],[(.93,(0,0,0)),(.985,(.55,.55,.55)),(1,(1.2,)*3)]),em.inputs[1]); a=N('ShaderNodeAddShader'); L(x.outputs[0],a.inputs[0]); L(em.outputs[0],a.inputs[1]); L(a.outputs[0],o.inputs[0])
    for y in((-hy,hy) if far==hy else (-hy,)): Z0=hb(X,X*0+y); Z1=wave(X,X*0+y); grid('st',np.stack([X,X],1),np.full((n,2),y),np.stack([np.full(n,depth),Z0],1),m); grid('sd',np.stack([X,X],1),np.full((n,2),y),np.stack([Z0,Z1],1),sm)
    Y=np.linspace(-hy,hy,160)
    for x in((-hx,hx) if far==hy else ()): Z0=hb(Y*0+x,Y); Z1=wave(Y*0+x,Y); grid('st',np.full((160,2),x),np.stack([Y,Y],1),np.stack([np.full(160,depth),Z0],1),m); grid('sd',np.full((160,2),x),np.stack([Y,Y],1),np.stack([Z0,Z1],1),sm)
def studio():
    """dark seamless studio with big soft lights"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'],sp.inputs[0]); c=ramp(N,L,sp.outputs[1],[(0,(.004,.010,.016)),(.45,(.012,.055,.075)),(.62,(.030,.105,.125)),(1,(.004,.014,.024))]); lp=N('ShaderNodeLightPath'); L(mix(N,L,lp.outputs[0],(.045,.13,.17),c),b.inputs[0])
    s=sun((0,0,0),4.4,(1,.80,.56),1.5); s.rotation_mode='QUATERNION'; s.rotation_quaternion=V((-.55,-.75,.62)).to_track_quat('Z','Y'); k=sun((0,0,0),2.6,(.35,.80,1.),3); k.rotation_mode='QUATERNION'; k.rotation_quaternion=V((.8,.75,.35)).to_track_quat('Z','Y')
def bridge(na=9,h=0.):
    S_=span(); TT=[tower(-1),tower(1)]; approach(0,na,-1); approach(0,na,1); set_lift(S_,TT,h); return S_,TT
def rake(x=0.):
    """the train from the Chenab film, scaled to metres"""
    T=train(6,1.,0); p=empty('trn'); T.parent=p; p.scale=(10,)*3; p.location=(x,0,RAIL-DECK*10); return p
if __name__=='__main__':
    import time; K=sys.argv[1]; out=sys.argv[2]; sp=int(sys.argv[3]); w=int(sys.argv[4]); t=time.time(); reset(); c=camera(28); c.data.clip_start=.2; ex=-.15
    hz_=None; GOLD=dict(col=(.80,.50,.30),d0=150,d1=1500,mx=.8)
    if K=='slab': slab(); studio(); bridge(1,17.); s=ship(); s.location=(2,-1,-.4); sea_tint(.055); look(c,(-104,-128,62),(-1,0,1)); c.data.lens=38
    if K=='sea': bridge(16,17.); bed(420); ocean(); farsea(); sky2(8,112,4.6); s=ship(); s.location=(1,-22,0); s.rotation_euler=(0,0,.15); sea_tint(.20); look(c,(-30,-92,6),(3,0,18)); c.data.lens=27; hz_=GOLD
    if K=='split': bridge(12,0.); slab(170,9.5,-85,560,900); farsea(420); sky2(9,112,4.6); T=rake(26); sea_tint(.05); look(c,(-30,-84,5),(9,0,3)); c.data.lens=27; hz_=GOLD
    if K=='top': bridge(10,8.); bed(420); ocean(); farsea(); sky2(9,128,4.6); sea_tint(.2); look(c,(HL-14,-19,50),(HL+3.0,0,33.5)); c.data.lens=30; hz_=GOLD
    if hz_: haze(**hz_)
    render_setup((w,w*16//9),sp,False); s=bpy.context.scene; s.cycles.max_bounces=6; s.cycles.use_light_tree=False; s.view_settings.exposure=ex; s.render.filepath=out; s.frame_set(1); print('READY',round(time.time()-t,1),flush=True); t=time.time(); bpy.ops.render.render(write_still=True); print('FR',K,round(time.time()-t,1))
