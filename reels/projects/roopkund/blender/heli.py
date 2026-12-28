"""Rescue helicopter inspired by the HAL Cheetah. Metres, nose +X, up +Z, skid soles at z=0, mast at x=0. No military markings."""
import os
from core import *
from scipy.interpolate import PchipInterpolator
A=os.path.dirname(os.path.abspath(__file__))+'/../assets/'
OL=(.085,.098,.040); OL2=(.062,.072,.030)
# cabin sections: x, half width, z low, z high, exponent
CAB=np.array([(.70,.93,.66,2.22,3.0),(1.0,1.0,.57,2.33,2.8),(1.5,1.04,.51,2.37,2.6),(2.0,1.01,.51,2.29,2.45),(2.45,.88,.58,2.06,2.3),(2.78,.64,.75,1.77,2.15),(2.96,.36,.95,1.50,2.05),(3.03,.05,1.17,1.27,2.)])
_f=PchipInterpolator(CAB[:,0],CAB[:,1:],axis=0)
def S(x,th,off=0.):
    hw,zl,zh,n=_f(x); c,s=math.cos(th),math.sin(th)
    return np.array([x,(hw+off)*np.sign(c)*abs(c)**(2/n),(zl+zh)/2+((zh-zl)/2+off)*np.sign(s)*abs(s)**(2/n)])
def side_z(x,z,sg,off=0.):
    hw,zl,zh,n=_f(x); t=min(1,abs((z-(zl+zh)/2)/((zh-zl)/2))); return np.array([x,sg*((hw+off)*(1-t**n)**(1/n)),z])
def olive():
    if 'olive' in MATS: return MATS['olive']
    m=bpy.data.materials.new('olive'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord')
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=8; L(tc.outputs['Object'],n.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(*OL2,1); e[1].position=.62; e[1].color=(*OL,1); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.35
    f=N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=60; L(tc.outputs['Object'],f.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.06; bp.inputs['Distance'].default_value=.01; L(f.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS['olive']=m; return m
def glass():
    if 'bubble' in MATS: return MATS['bubble']
    m=bpy.data.materials.new('bubble'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.90,.955,.95,1); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.015; fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.42
    mm=N('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=.75; mm.name='REFL'; L(fr.outputs[0],mm.inputs[0]); lp=N('ShaderNodeLightPath'); s=N('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; L(lp.outputs['Is Shadow Ray'],s.inputs[1]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; L(mm.outputs[0],q.inputs[0]); L(s.outputs[0],q.inputs[1])
    x=N('ShaderNodeMixShader'); L(q.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); MATS['bubble']=m; return m
def tube(name,pts,r,m,par,N=8,closed=False):
    pts=[Vector(p) for p in pts]; n=len(pts); V=[];F=[]; up=None
    for i,p in enumerate(pts):
        d=((pts[(i+1)%n] if closed or i<n-1 else pts[i])-(pts[i-1] if closed or i>0 else pts[i])).normalized()
        a=(up-d*up.dot(d)).normalized() if up else d.orthogonal().normalized(); up=a; b=d.cross(a)
        for j in range(N): t=2*math.pi*j/N; V.append(p+(a*math.cos(t)+b*math.sin(t))*r)
    for i in range(n if closed else n-1):
        for j in range(N): k=(i+1)%n; F.append((i*N+j,i*N+(j+1)%N,k*N+(j+1)%N,k*N+j))
    if not closed: F+=[tuple(range(N))[::-1],tuple(range((n-1)*N,n*N))]
    return mesh(name,V,F,m,par)
def logo_png():
    from PIL import Image
    out=A+'door_logo.png'
    if not os.path.exists(out):
        im=Image.open(A+'logo_full.png').convert('RGBA'); a=im.crop((300,0,480,196)); w=im.crop((0,234,776,327)); H=300; W=1240; bg=Image.new('RGBA',(W,H),(196,18,34,255))
        a=a.resize((int(180*230/196),230),Image.LANCZOS); w=w.resize((930,int(93*930/776)),Image.LANCZOS); bg.alpha_composite(a,(40,35)); bg.alpha_composite(w,(270,(H-w.height)//2)); bg.convert('RGB').save(out)
    return out
def decal(par,sg):
    n='doorlogo'
    if n not in MATS:
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(logo_png()); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.4; MATS[n]=m
    x0,x1=1.02,1.90; h=(x1-x0)*300/1240; zc=.99; V=[];uv=[];F=[]; nx,nz=16,5
    for i in range(nx+1):
        for j in range(nz+1):
            u,v=i/nx,j/nz; V.append(side_z(x0+(x1-x0)*u,zc-h/2+h*v,sg,.012)); uv.append((1-u if sg>0 else u,v))
    for i in range(nx):
        for j in range(nz): a=i*(nz+1)+j; F.append((a,a+nz+1,a+nz+2,a+1))
    return mesh('logo',V,F,MATS[n],par,uv=uv)
def heli(rpm=350,spin=True,f0=1,fps=30,interior=True,refl=.75):
    """-> dict(root, rotor, tail, seats). Animate root. Rotor spins through a driver-free linear key."""
    root=empty('heli'); O=olive(); G=glass(); G.node_tree.nodes['REFL'].inputs[1].default_value=refl
    dk=mat('dkmetal',(.045,.046,.045),.45,.6); st=mat('steel',(.42,.42,.40),.35,.9,noise=.15,nscale=6); hot=mat('exh',(.20,.13,.085),.42,.9,noise=.35,nscale=5); bk=mat('black',(.012,.012,.013),.6); tr=mat('trim',(.035,.042,.018),.55)
    # ---- cabin skin split into glass and painted panels
    sill=lambda x:np.interp(x,[.7,1.9,2.15,2.6,2.9,3.03],[1.22,1.22,1.05,.90,.94,1.0]); RF=2.12
    def th(x,z): hw,zl,zh,n=_f(x); q=(z-(zl+zh)/2)/((zh-zl)/2); return math.asin(np.sign(q)*min(1,abs(q))**(n/2))
    def patch(nme,xs,a,b,m,K,solid):
        V=[S(x,a(x)+(b(x)-a(x))*j/K) for x in xs for j in range(K+1)]; F=[(i*(K+1)+j,(i+1)*(K+1)+j,(i+1)*(K+1)+j+1,i*(K+1)+j+1) for i in range(len(xs)-1) for j in range(K)]; o=mesh(nme,V,F,m,root)
        if solid: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.025; q.offset=1; q.use_rim=True
        else: o.visible_shadow=False
    X1=np.linspace(.86,1.35,14); X2=np.linspace(1.35,3.03,60); X3=np.linspace(.86,3.03,70); pi=math.pi
    patch('cabskin',np.linspace(.70,.86,5),lambda x:0.,lambda x:2*pi,O,96,True); patch('cabskin',X3,lambda x:pi-th(x,sill(x)),lambda x:2*pi+th(x,sill(x)),O,64,True); patch('cabskin',X1,lambda x:th(x,RF),lambda x:pi-th(x,RF),O,24,True)
    patch('cabglass',X1,lambda x:th(x,sill(x)),lambda x:th(x,RF),G,24,False); patch('cabglass',X1,lambda x:pi-th(x,RF),lambda x:pi-th(x,sill(x)),G,24,False); patch('cabglass',X2,lambda x:th(x,sill(x)),lambda x:pi-th(x,sill(x)),G,72,False)
    nose=[S(3.02,0)]; 
    # ---- window frames
    R=.019
    tube('hoop',[S(.88,t) for t in np.linspace(0,2*math.pi,72,endpoint=False)],R*1.25,tr,root,closed=True); tube('hoop',[S(1.98,t) for t in np.linspace(-math.pi/2,math.pi/2,40)],R*1.25,tr,root); near=tube('hoopn',[S(1.98,t) for t in np.linspace(math.pi/2,math.pi*1.5,40)],R*1.25,tr,root)
    top=[S(x,math.pi/2) for x in np.linspace(1.35,3.02,30)]+[S(x,-math.pi/2) for x in np.linspace(3.02,2.3,14)]; tube('keel',top,R,tr,root)
    tube('brow',[(x:=2.42) and S(2.42,t) for t in np.linspace(-.35,math.pi+.35,50)],R*.8,tr,root)
    for sg in(1,-1):
        tube('sill',[side_z(x,float(sill(x)),sg,.003) for x in np.linspace(.88,2.97,40)],R,tr,root)
        tube('rail',[side_z(x,2.12,sg,.003) for x in np.linspace(.88,1.35,8)]+[side_z(1.36,z,sg,.0) for z in np.linspace(2.12,2.25,4)],R*.8,tr,root)
        tube('doorsplit',[side_z(.98,z,sg,.006) for z in np.linspace(.68,2.1,24)],.008,bk,root); tube('doorlow',[side_z(x,.72,sg,.006) for x in np.linspace(.98,1.98,14)],.007,bk,root)
        box('handle',side_z(1.12,1.165,sg,.03),(.14,.03,.028),st,root,.008); decal(root,sg)
        for z in(.80,1.95): box('hinge',side_z(1.95,z,sg,.018),(.07,.022,.05),dk,root,.006)
    tube('rooflip',[S(1.35,t) for t in np.linspace(.62,math.pi-.62,20)],R*.8,tr,root)
    # ---- bulkhead, centre body, tank
    pts=[S(.72,t,-.01) for t in np.linspace(0,2*math.pi,60,endpoint=False)]; mesh('bulk',pts,[tuple(range(60))],O,root,False)
    loft('neck',[(-1.02,.60,.72,1.62,4),(-.3,.66,.66,1.72,4),(.4,.74,.64,1.86,3.6),(.74,.90,.66,2.18,3.1)],O,root,40,24)
    loft('tank',[(-1.12,.50,.80,1.56,3),(-1.0,.60,.70,1.66,3),(-.45,.64,.66,1.72,3.2)],O,root,32,12)
    for x,hw,zc,h in((-.98,.61,1.18,.49),(-.62,.637,1.18,.522)): tube('strap',[(x,hw*np.sign(math.cos(t))*abs(math.cos(t))**.64,zc+h*np.sign(math.sin(t))*abs(math.sin(t))**.64) for t in np.linspace(0,2*math.pi,60,endpoint=False)],.012,dk,root,6,True)
    box('deck',(-.55,0,1.80),(1.9,.98,.07),O,root,.02)
    for sg in(1,-1):
        box('vent',(.05,sg*.715,1.25),(.44,.03,.36),dk,root,.01); [box('slat',(.05,sg*.735,1.12+.065*k),(.40,.02,.018),bk,root) for k in range(5)]
        box('step',(1.5,sg*1.10,.42),(.62,.16,.035),dk,root,.01); [cyl('stepb',(x,sg*1.03,.42),(x,sg*.72,.60),.014,.014,dk,root,8) for x in(1.28,1.72)]
    # ---- exposed engine
    ez=2.10; prof=[(.02,.13),(-.10,.21),(-.32,.22),(-.40,.255),(-.72,.255),(-.80,.215),(-1.16,.215),(-1.24,.175),(-1.55,.165)]
    N=32; V=[(x-.30,r*math.cos(2*math.pi*j/N),ez+r*math.sin(2*math.pi*j/N)) for x,r in prof for j in range(N)]; mesh('engine',V,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(prof)-1) for j in range(N)]+[tuple(range(N))],st,root)
    for x in(-.66,-1.06,-1.50): tube('ering',[(x,.262*math.cos(t),ez+.262*math.sin(t)) for t in np.linspace(0,2*math.pi,32,endpoint=False)],.016,dk,root,6,True)
    tube('exh',[(-1.80,0,ez),(-2.02,0,ez+.03),(-2.20,0,ez+.13),(-2.32,0,ez+.28)],.165,hot,root,20); cyl('exin',(-2.32,0,ez+.281),(-2.325,0,ez+.287),.15,.15,bk,root,20)
    r=np.random.default_rng(3)
    for k in range(9):
        a=r.uniform(-2.6,2.6); x0=r.uniform(-.9,-.7); x1=r.uniform(-1.75,-1.3); q=.275; tube('pipe',[(x0,q*math.sin(a),ez+q*math.cos(a)),((x0+x1)/2,(q+.03)*math.sin(a+.25),ez+(q+.03)*math.cos(a+.25)),(x1,.21*math.sin(a+.4),ez+.21*math.cos(a+.4))],.011,(dk,st)[k%2],root,6)
    for x in(-.55,-1.25):
        for sg in(1,-1): cyl('mount',(x,sg*.42,1.82),(x,sg*.17,ez-.08),.018,.018,dk,root,8)
    # ---- gearbox, mast, rotor
    cyl('gbx',(0,0,1.72),(0,0,2.22),.30,.22,O,root,28); cyl('gb2',(0,0,2.22),(0,0,2.34),.20,.13,dk,root,28); cyl('mast',(0,0,2.3),(0,0,2.98),.062,.055,st,root,20); cyl('swash',(0,0,2.52),(0,0,2.58),.20,.20,dk,root,28)
    for k in range(4): a=k*math.pi/2+.6; cyl('strut',(math.cos(a)*.5,math.sin(a)*.42,1.80),(math.cos(a)*.12,math.sin(a)*.12,2.34),.017,.017,dk,root,8)
    rot=empty('rotor',root,(0,0,2.94)); cyl('hub',(0,0,-.07),(0,0,.09),.15,.12,dk,rot,24); cyl('cap',(0,0,.09),(0,0,.15),.09,.05,st,rot,20)
    bl=mat('blade',(.040,.044,.030),.55); ytip=mat('tip',(.75,.42,.03),.5)
    for k in range(3):
        h=empty('bl',rot); h.rotation_euler=(0,0,k*2*math.pi/3); box('grip',(.32,0,.02),(.46,.13,.075),dk,h,.02); cyl('damp',(.14,.12,.03),(.62,.13,.03),.022,.022,st,h,10); cyl('rod',(.27,-.13,.0),(.19,-.06,-.40),.013,.013,st,h,8)
        for a,b,m in((.52,5.30,bl),(5.30,5.51,ytip)):
            n=12; V=[];F=[]
            for i in range(n+1):
                x=a+(b-a)*i/n; z=.02+.0085*x*x*.55; c=.175; tw=.10-.012*x
                for u,t in((-1,0),(-.55,.020),(.2,.026),(1,.004),(1,-.002),(-.4,-.012)): y=-u*c; V.append((x,y,z+t+u*c*-tw*.6))
            for i in range(n):
                for j in range(6): F.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
            F+=[tuple(range(6)),tuple(n*6+j for j in range(6))]; q=mesh('blade',V,F,m,h); fixn(q)
    # ---- open lattice tail
    x0,x1=-.95,-6.55; n=9; lon=lambda t:[np.array((x0+(x1-x0)*t,s*(.46*(1-t)+.115*t),1.62*(1-t)+1.62*t)) for s in(1,-1)]+[np.array((x0+(x1-x0)*t,0,.86*(1-t)+1.36*t))]
    T=(1-np.power(1-np.linspace(0,1,n+1),1.18)); P=[lon(t) for t in T]
    for q in range(3): tube('long',[p[q] for p in P],.030 if q<2 else .033,O,root,10)
    for i in range(n+1):
        for a,b in((0,1),(1,2),(2,0)):
            cyl('web',P[i][a],P[i][b],.017,.017,O,root,8)
            if i<n: a2,b2=(a,b) if i%2 else (b,a); cyl('dia',P[i][a2],P[i+1][b2],.015,.015,O,root,8)
    cyl('shaft',(-1.0,0,1.76),(-6.5,0,1.80),.026,.026,st,root,12); [cyl('brg',(p[0][0],0,1.62),(p[0][0],0,1.80),.02,.02,dk,root,8) for p in P[1:]]
    # tail rotor, guard, stabiliser
    box('tgb',(-6.60,0,1.72),(.30,.17,.24),dk,root,.04); cyl('tsh',(-6.62,0,1.76),(-6.62,-.32,1.76),.03,.03,st,root,12)
    tail=empty('tail',root,(-6.62,-.33,1.76)); cyl('thub',(0,.04,0),(0,-.05,0),.07,.06,dk,tail,16)
    for k in range(3): h=empty('tb',tail); h.rotation_euler=(0,k*2*math.pi/3,0); box('tblade',(.50,0,0),(.86,.018,.135),bl,h,.006); box('ttip',(.895,0,0),(.07,.02,.137),ytip,h,.006)
    tube('guard',[(-6.35,0,1.36),(-6.75,0,.92),(-7.15,0,.80),(-7.55,0,.98),(-7.72,0,1.35),(-7.55,0,1.70)],.021,O,root,8); cyl('gst',(-6.5,0,1.60),(-7.55,0,1.70),.016,.016,O,root,8)
    wing('stab',[(-4.75,-.98,1.52,.52,.10),(-4.75,.98,1.52,.52,.10)],O,root,mirror=False)
    # ---- skids
    for sg in(1,-1):
        y=1.19*sg; tube('skid',[(-1.35,y,.075),(-1.2,y,.045),(1.95,y,.045),(2.35,y,.075),(2.65,y,.20),(2.82,y,.36)],.043,O,root,12)
        for x in(-.62,1.32): tube('leg',[(x,0,.62),(x,sg*.55,.60),(x,sg*.86,.46),(x,sg*1.08,.20),(x,y,.06)],.036,O,root,10); cyl('clamp',(x-.09,y,.05),(x+.09,y,.05),.056,.056,dk,root,12)
        cyl('brace',(-.62,sg*.95,.36),(.10,sg*.60,.68),.020,.020,O,root,8)
    # antenna, light
    cyl('ant',(-.2,.3,1.84),(-.45,.3,2.30),.008,.004,bk,root,6); ll=cyl('land',(2.25,0,.50),(2.32,0,.47),.09,.10,dk,root,20); disc('lens',(2.323,0,.468),(1,0,-.4),.088,emis('lland',(1,.95,.82),3.),root)
    disc('nav',(0,0,0),(0,0,1),.001,bk,root)
    seats=[]
    if interior:
        fl=mat('floor',(.05,.052,.05),.8); se=mat('seatc',(.115,.048,.022),.6,bump=.2,nscale=14); mesh('floor',[(.75,-.8,.70),(2.3,-.78,.70),(2.3,.78,.70),(.75,.8,.70)],[(0,1,2,3)],fl,root,False)
        for y in(.45,-.45):
            box('seat',(1.18,y,.93),(.50,.48,.13),se,root,.05); box('sback',(.93,y,1.28),(.12,.46,.62),se,root,.05,(0,-.14,0)); box('sbase',(1.15,y,.79),(.36,.34,.18),dk,root,.02); seats.append((1.12,y,1.00))
            tube('cyc',[(1.78,y,.70),(1.79,y,.88),(1.60,y,1.08),(1.605,y,1.20)],.014,bk,root,8); box('grip',(1.605,y,1.25),(.04,.036,.12),bk,root,.012,(0,.1,0))
            for s in(.13,-.13): box('pedal',(2.22,y+s,.83),(.03,.09,.13),st,root,.008,(0,-.4,0))
        # slim instrument pedestal between the pilots
        box('ped',(2.12,0,.84),(.24,.26,.34),dk,root,.03); pn=empty('pn',root,(2.20,0,1.10)); pn.rotation_euler=(0,-.22,0); box('panel',(0,0,0),(.10,.66,.28),mat('panel',(.028,.03,.03),.7),pn,.03); box('hood',(-.02,0,.155),(.20,.70,.025),mat('hood',(.02,.02,.02),.9),pn,.012)
        fc=mat('dial',(.006,.006,.007),.2,coat=.5); wh=emis('dialw',(.9,.95,.85),.7); rr=np.random.default_rng(1)
        for j,z in enumerate((.075,-.065)):
            for i in range(5):
                y=(i-2)*.124; cyl('dl',(-.050,y,z),(-.058,y,z),.052,.050,fc,pn,20); tube('dr',[(-.059,y+.050*math.cos(t),z+.050*math.sin(t)) for t in np.linspace(0,2*math.pi,20,endpoint=False)],.0035,st,pn,5,True)
                a=rr.uniform(-2,2); cyl('nd',(-.0595,y,z),(-.0595,y+.038*math.sin(a),z+.038*math.cos(a)),.0025,.0012,wh,pn,5)
                for q in range(9): a=-2.2+q*.55; cyl('tk',(-.0592,y+.036*math.sin(a),z+.036*math.cos(a)),(-.0592,y+.045*math.sin(a),z+.045*math.cos(a)),.0014,.0014,wh,pn,4)
        box('radio',(1.55,0,.86),(.42,.17,.30),dk,root,.02)
    if spin:
        for o,ax,sp in((rot,2,rpm),(tail,1,rpm*3.1)):
            e0=[0,0,0]; o.rotation_euler=e0; o.keyframe_insert('rotation_euler',frame=f0-10); e0[ax]=2*math.pi*sp/60/fps*2010; o.rotation_euler=e0; o.keyframe_insert('rotation_euler',frame=f0+2000)
        bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
        for o in(rot,tail): linear(o)
    return dict(near=near,root=root,rotor=rot,tail=tail,seats=seats)
def fcurves(o):
    a=o.animation_data.action
    if hasattr(a,'fcurves'): return list(a.fcurves)
    return [f for l in a.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
def linear(o):
    for f in fcurves(o):
        for k in f.keyframe_points: k.interpolation='LINEAR'
