"""MASTER AIRCRAFT MODELS (locked). Real dimensions: Rafale 15.3x10.9 m, Su-30MKI 21.9x14.7 m."""
from core import *

def roundel(parent,c,n,r):
    c=Vector(c);n=Vector(n).normalized()
    for i,(q,col,nm) in enumerate(((r,SAFFRON,'rSaf'),(r*.68,WHITE,'rWhi'),(r*.36,GREEN,'rGrn'))):
        disc('roundel',c+n*(.004*(i+1)),n,q,mat(nm,col,.5),parent)
def finflash(parent,x,y,z,w,h,side):
    for i,(col,nm) in enumerate(((SAFFRON,'rSaf'),(WHITE,'rWhi'),(GREEN,'rGrn'))):
        x0=x-i*w/3; mesh('flash',[(x0,y,z),(x0-w/3,y,z),(x0-w/3,y,z+h),(x0,y,z+h)],[(0,1,2,3)],mat(nm,col,.5),parent,False)
def gear(root,name,x,y,top,ground,wr,ww,twin=False,fwd=.25):
    g=empty(name,root,(x,y,top)); st=mat('gearsteel',(.6,.6,.58),.35,.6); ty=mat('tyre',(.015,.015,.015),.85); hub=mat('hub',(.55,.55,.55),.4,.5)
    h=top-ground; w=empty(name+'_w',g,(fwd,0,-h+wr))
    cyl('leg',(0,0,.1),(0,0,-h*.55),.09,.08,st,g); cyl('oleo',(0,0,-h*.5),(fwd*.4,0,-h+wr*1.25),.055,.055,mat('chrome',(.8,.8,.8),.12,1),g)
    cyl('drag',(-.7,0,.05),(0,0,-h*.5),.045,.045,st,g); cyl('fork',(fwd*.4,0,-h+wr*1.4),(fwd,0,-h+wr),.06,.06,st,g)
    cyl('hose',(.09,.05,0),(.09,.05,-h*.6),.015,.015,ty,g,8)
    for s in ((-1,1) if twin else (0,)):
        yy=s*(ww*.75); cyl('ax',(0,-ww*.8,0),(0,ww*.8,0),.05,.05,st,w)
        V=[];N=36;prof=[(-ww/2,wr*.6),(-ww/2,wr*.9),(-ww*.32,wr),(ww*.32,wr),(ww/2,wr*.9),(ww/2,wr*.6)]
        for i in range(N):
            t=2*math.pi*i/N
            for (a,r) in prof: V.append((r*math.cos(t),yy+a,r*math.sin(t)))
        P=len(prof); F=[(i*P+k,((i+1)%N)*P+k,((i+1)%N)*P+k+1,i*P+k+1) for i in range(N) for k in range(P-1)]
        fixn(mesh('tyre',V,F,ty,w)); cyl('hub',(0,yy-ww*.4,0),(0,yy+ww*.4,0),wr*.62,wr*.62,hub,w,24)
        for k in range(6):
            t=k*math.pi/3; cyl('bolt',(wr*.4*math.cos(t),yy-ww*.43,wr*.4*math.sin(t)),(wr*.4*math.cos(t),yy+ww*.43,wr*.4*math.sin(t)),.035,.035,ty,w,8)
    d=box('door',(.0,(-1 if y<=0 else 1)*(.28 if y==0 else .32),-h*.22),(1.1,.03,h*.42),root['paint'] and bpy.data.materials[root['paint']],g)
    if name!='gearN': light_o=None
    return g,w
def nozzle(root,x,y,z,r,L):
    dk=mat('nozzle',(.10,.09,.085),.38,.85,noise=.3,nscale=8); V=[];N=48;P=6
    prof=[(0,r),(L*.35,r*1.0),(L,r*.80),(L*.97,r*.72),(L*.3,r*.62),(-L*.6,r*.66)]
    for i in range(N):
        t=2*math.pi*i/N; k=1-.03*(i%2)
        for(a,q) in prof: V.append((x-a,y+q*k*math.cos(t),z+q*k*math.sin(t)))
    F=[(i*P+k,((i+1)%N)*P+k,((i+1)%N)*P+k+1,i*P+k+1) for i in range(N) for k in range(P-1)]
    fixn(mesh('nozzle',V,F,dk,root))
    disc('core',(x+L*.55,y,z),(-1,0,0),r*.66,burn_mat('core_'+root.name,1),root)
    f=mesh('flame',*flame_geo(r*.62),burn_flame('flame_'+root.name),root); f.location=(x-L*.9,y,z); return f
def burn_mat(n,s):
    m=emis(n,(1,.35,.08),s); return m
def flame_geo(r,L=1.,N=20,K=14):
    V=[];F=[]
    for k in range(K):
        u=k/(K-1); q=r*(1-u)**.6*(1+.12*math.sin(u*22)*(1-u))+.002
        for i in range(N): t=2*math.pi*i/N; V.append((-u*L,q*math.cos(t),q*math.sin(t)))
    for k in range(K-1):
        for i in range(N): F.append((k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i))
    return V,F
def burn_flame(n):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new;L=nt.links.new
    tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=0; L(sp.outputs[0],mr.inputs[0])
    cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(0,0,0,1); e[1].color=(.75,.75,1,1); q=e.new(.35); q.color=(.35,.06,.01,1); q=e.new(.72); q.color=(1,.32,.07,1); L(mr.outputs[0],cr.inputs[0])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; inv=N('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L(lw.outputs[1],inv.inputs[1])
    st=N('ShaderNodeMath'); st.operation='MULTIPLY'; st.name='POWER'; st.inputs[1].default_value=0; L(inv.outputs[0],st.inputs[0])
    em=N('ShaderNodeEmission'); L(cr.outputs[0],em.inputs[0]); L(st.outputs[0],em.inputs[1]); tr=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(em.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1])
    o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0]); MATS[n]=m; return m
def set_burn(ac,p,L=None):
    """Engine power 0..1 -> glow and afterburner length."""
    MATS['core_'+ac.name].node_tree.nodes['Emission'].inputs[1].default_value=1.5+30*p
    MATS['flame_'+ac.name].node_tree.nodes['POWER'].inputs[1].default_value=22*p
    for o in group_children(ac):
        if o.name.startswith('flame'): o.scale=((L or 5.5)*max(p,.01),1,1)
def canopy(root,rows,frames,seats):
    gl=mat('canopy',(.10,.085,.05),.03,0,trans=0,coat=1,alpha=.42); fr=bpy.data.materials[root['paint']]
    c=loft('canopy',rows,gl,root,N=40,M=60)[0]
    f=PchipInterpolator(*(lambda r:(r[:,0],r[:,1:]))(np.array(sorted(rows))[:,:5]),axis=0)
    for x in frames:
        hw,zl,zh,n=f(x); pts=[]
        for t in np.linspace(-.1,math.pi+.1,26):
            cc,s=math.cos(t),math.sin(t); pts.append((x,1.012*hw*math.copysign(abs(cc)**(2/n),cc),(zl+zh)/2+1.012*(zh-zl)/2*math.copysign(abs(s)**(2/n),s)))
        for a,b in zip(pts,pts[1:]): cyl('frame',a,b,.03,.03,fr,root,6)
    for (x,z) in seats:
        box('seat',(x-.25,0,z+.15),(.22,.46,1.0),mat('seat',(.03,.035,.03),.8),root,.04,(0,-.25,0)); box('panel',(x+.75,0,z+.22),(.25,.66,.3),mat('cockpit',(.02,.02,.02),.7),root,.03)
        cyl('torso',(x,0,z-.1),(x-.05,0,z+.38),.2,.22,mat('gsuit',(.10,.13,.07),.9),root)
        o=loft('helmet',[(x-.2,.03,z+.5,z+.6,2),(x-.12,.13,z+.42,z+.73,2),(x,.16,z+.4,z+.78,2),(x+.11,.12,z+.42,z+.72,2),(x+.17,.04,z+.48,z+.62,2)],mat('helmet',(.55,.57,.58),.3),root,16,12)
        loft('visor',[(x+.0,.165,z+.5,z+.70,2),(x+.13,.12,z+.5,z+.69,2),(x+.185,.03,z+.55,z+.64,2)],mat('visor',(.01,.01,.012),.05,.3),root,16,10)

def rafale(name='Rafale',gear_down=True,stores=True):
    root=empty(name); p=paint('p_'+name,(.235,.26,.285),(.215,.24,.265),1.05); root['paint']=p.name
    X=7.65
    S=lambda s:X-s
    dk=mat('radome',(.17,.185,.2),.5); blk=mat('intake',(.004,.004,.005),.9)
    loft('fus',[(S(.0),.015,-.10,-.07,2),(S(.5),.16,-.27,.08,2),(S(1.3),.33,-.44,.27,2),(S(2.3),.48,-.58,.47,2.05),(S(3.2),.57,-.66,.60,2.1),(S(4.4),.66,-.72,.68,2.2),(S(5.6),.82,-.78,.74,2.4),(S(7),1.12,-.84,.80,2.7),(S(9),1.32,-.86,.84,2.8),(S(11),1.32,-.80,.80,2.7),(S(12.8),1.18,-.66,.64,2.6),(S(14.1),1.02,-.52,.50,2.5)],p,root,48,90)
    # semi-ventral kidney intakes, characteristic Rafale shoulders
    loft('intk',[(S(5.35),.36,-.62,.20,2.5,.92),(S(6.2),.42,-.72,.30,2.6,.94),(S(7.6),.46,-.80,.40,2.7,.92),(S(10),.44,-.78,.45,2.6,.88),(S(13),.40,-.55,.40,2.5,.70)],p,root,30,40,mirror=True)
    for s in(1,-1):
        loft('mouth',[(S(5.33),.31,-.56,.13,2.5,s*.92),(S(5.36),.31,-.56,.13,2.5,s*.92)],blk,root,30,2)
        cyl('gun',(S(6.3),s*1.36,.18),(S(5.9),s*1.33,.18),.04,.04,blk,root,8)
    loft('spine',[(S(5.4),.36,.5,1.13,2.1),(S(6.6),.38,.5,1.14,2.1),(S(8.5),.36,.5,1.08,2.1),(S(11),.28,.5,.98,2.1),(S(13.6),.14,.45,.78,2),(S(14.6),.05,.42,.6,2)],p,root,24,40)
    canopy(root,[(S(2.75),.08,.36,.44,2),(S(3.25),.34,.34,.82,2.05),(S(3.9),.43,.36,1.12,2.1),(S(4.6),.44,.4,1.24,2.1),(S(5.3),.40,.45,1.2,2.1),(S(5.9),.33,.5,1.08,2.1)],[S(3.45),S(5.45)],[(S(4.35),.32)])
    # refuelling probe
    cyl('probe',(S(3.3),.42,.42),(S(2.35),.46,.78),.05,.045,p,root,12); cyl('probe2',(S(2.35),.46,.78),(S(1.75),.46,.84),.045,.045,p,root,12); cyl('ptip',(S(1.75),.46,.84),(S(1.6),.46,.85),.06,.03,dk,root,12)
    cyl('pitot',(S(0.02),0,-.085),(S(-.35),0,-.085),.018,.008,dk,root,8)
    wing('delta',[(S(5.75),.95,-.02,7.9,.045),(S(6.9),1.45,-.02,6.7,.045),(S(11.05),5.2,-.06,1.75,.04)],p,root)
    for s in(1,-1):
        cyl('rail',(S(10.6),s*5.32,-.06),(S(13.2),s*5.32,-.06),.07,.07,p,root,12)
        # elevon lines
        for y0,y1,xx in((1.5,3.2,.55),(3.3,5.0,.45)):
            box('elev',(S(12.25),s*(y0+y1)/2,.05),(.03,y1-y0,.012),dk,root)
        if stores: missile(root,(S(11.9),s*5.32,-.06),3.1,.08); missile(root,(S(10.6),s*3.4,-.62),3.7,.095); cyl('pylon',(S(9.4),s*3.4,-.3),(S(11),s*3.4,-.3),.12,.05,p,root,8); tank(root,(S(9.6),s*2.15,-.95),5.0,.33,p); box('pyl2',(S(9.6),s*2.15,-.45),(2.2,.12,.6),p,root,.02)
    wing('canard',[(S(4.55),.80,.52,1.75,.05),(S(6.05),2.25,.50,.62,.04)],p,root)
    wing('fin',[(S(9.6),.75,0,4.3,.05),(S(10.6),1.45,0,3.45,.05),(S(12.75),3.45,0,1.35,.045)],p,root,True,False)
    loft('ecm',[(S(12.5),.05,3.38,3.5,2),(S(12.9),.11,3.33,3.58,2),(S(14.3),.10,3.34,3.56,2),(S(14.6),.02,3.42,3.48,2)],dk,root,16,14)
    fl=[nozzle(root,S(14.05),s*.5,-.02,.52,1.15) for s in(1,-1)]
    for s in(1,-1):
        roundel(root,(S(10.6),s*3.6,.085),(0.0,0,1),.42); roundel(root,(S(10.3),s*3.7,-.19),(0,0,-1),.42); roundel(root,(S(4.75),s*.735,.05),(.12,s,-.02),.24)
        finflash(root,S(12.4),s*.085,1.9,.66,.42,s)
    navl(root,[(S(12.0),5.4,-.06,(1,.02,.02)),(S(12.0),-5.4,-.06,(.02,1,.1))])
    W=[]
    if gear_down: W=[gear(root,'gearN',S(4.9),0,-.6,-2.05,.29,.2,True,.1),gear(root,'gearL',S(9.7),1.35,-.55,-2.05,.40,.28),gear(root,'gearR',S(9.7),-1.35,-.55,-2.05,.40,.28)]
    root['ground']=2.05; set_burn(root,0); return root,W
def missile(root,c,L,r,col=(.55,.56,.57)):
    c=Vector(c); m=mat('aam',col,.4); cyl('mis',c+Vector((-L/2,0,0)),c+Vector((L/2-.35,0,0)),r,r,m,root,14); cyl('misn',c+Vector((L/2-.35,0,0)),c+Vector((L/2,0,0)),r,.01,m,root,14)
    for k in range(4):
        t=math.pi/4+k*math.pi/2; d=Vector((0,math.cos(t),math.sin(t)))
        for x,sz in((-L/2+.2,.22),(L*.12,.16)): mesh('mf',[c+Vector((x+.2,0,0))+d*r,c+Vector((x-.15,0,0))+d*r,c+Vector((x-.15,0,0))+d*(r+sz),c+Vector((x,0,0))+d*(r+sz)],[(0,1,2,3)],m,root,False)
def tank(root,c,L,r,p):
    x,y,z=c; loft('tank',[(x+L/2,.01,z-.01,z+.01,2,y),(x+L*.38,r*.7,z-r*.7,z+r*.7,2,y),(x+L*.2,r,z-r,z+r,2,y),(x-L*.2,r,z-r,z+r,2,y),(x-L*.5,.05,z-.05,z+.05,2,y)],p,root,20,24)
def navl(root,ls):
    for x,y,z,c in ls:
        o=loft('nav',[(x-.12,.01,z-.01,z+.01,2,y),(x,.05,z-.05,z+.05,2,y),(x+.12,.01,z-.01,z+.01,2,y)],emis('nav%d'%(c[0]>.5),c,25),root,8,6)

def su30(name='Su30',gear_down=True,stores=True,brahmos_on=False):
    root=empty(name); p=paint('p_'+name,(.20,.235,.265),(.135,.165,.195),.85,camo_scale=.16,camo_sharp=.025); root['paint']=p.name
    X=10.5; S=lambda s:X-s
    dk=mat('radomeS',(.30,.32,.33),.5); blk=mat('intake',(.004,.004,.005),.9)
    # drooped nose, tandem cockpit, blended humped centre body
    loft('fus',[(S(0),.02,-.36,-.32,2),(S(.8),.25,-.58,-.03,2),(S(2.0),.48,-.76,.28,2),(S(3.4),.66,-.85,.56,2.05),(S(5),.76,-.88,.72,2.1),(S(7),.84,-.84,.92,2.1),(S(9),1.0,-.66,1.12,2.1),(S(11.5),1.25,-.42,1.10,2.0),(S(14),1.2,-.32,.88,2.0),(S(17),.85,-.28,.55,2),(S(19.5),.42,-.24,.28,2),(S(21.4),.22,-.18,.18,2),(S(21.9),.05,-.04,.05,2)],p,root,48,100)
    loft('radome',[(S(-.01),.021,-.361,-.319,2),(S(.8),.255,-.585,-.025,2),(S(2.0),.486,-.766,.286,2)],dk,root,48,20)
    cyl('pitot',(S(0),0,-.34),(S(-.75),0,-.36),.03,.01,dk,root,8)
    # wide flat centre section + engine nacelles
    loft('body',[(S(8.2),.5,-.05,.22,3),(S(9.8),2.0,-.18,.42,3.2),(S(12),2.25,-.22,.52,3.2),(S(16),2.25,-.2,.42,3.2),(S(18.3),2.1,-.12,.22,3)],p,root,40,40)
    loft('nac',[(S(9.2),.50,-1.42,-.18,5,1.22),(S(10.5),.54,-1.40,-.05,4.5,1.22),(S(13),.60,-1.22,.12,3.2,1.24),(S(16),.68,-.98,.36,2.3,1.26),(S(19.2),.64,-.80,.50,2,1.26)],p,root,40,50,mirror=True)
    for s in(1,-1):
        loft('mouth',[(S(9.18),.44,-1.35,-.26,6,s*1.22),(S(9.21),.44,-1.35,-.26,6,s*1.22)],blk,root,40,2)
        loft('boom',[(S(14.5),.10,-.12,.12,2.5,s*2.2),(S(16.5),.22,-.18,.22,2.5,s*2.3),(S(20.3),.14,-.12,.12,2.5,s*2.3),(S(20.8),.03,-.03,.03,2,s*2.3)],p,root,16,20)
    canopy(root,[(S(3.35),.08,.42,.55,2),(S(4.0),.38,.40,1.02,2.05),(S(4.9),.49,.48,1.42,2.1),(S(5.9),.51,.55,1.55,2.1),(S(7.0),.49,.62,1.56,2.1),(S(7.9),.42,.72,1.42,2.1),(S(8.7),.28,.85,1.22,2)],[S(4.35),S(6.15),S(7.75)],[(S(5.2),.50),(S(6.9),.66)])
    loft('irst',[(S(3.3),.02,.62,.66,2,.18),(S(3.5),.12,.55,.80,2,.18),(S(3.7),.12,.55,.80,2,.18),(S(3.8),.02,.6,.7,2,.18)],mat('glassb',(.01,.01,.02),.05),root,14,8)
    cyl('probe',(S(4.0),.62,.55),(S(2.9),.62,.72),.055,.05,p,root,12); cyl('ptip',(S(2.9),.62,.72),(S(2.6),.62,.76),.06,.03,dk,root,12)
    # LERX + 42deg swept wing, square-cut tips with rails
    wing('lerx',[(S(6.6),.7,.18,7,.03),(S(9.2),1.75,.16,5.5,.035),(S(9.9),2.2,.15,5.2,.05)],p,root)
    wing('wing',[(S(9.75),2.1,.15,6.0,.05),(S(14.45),7.15,.06,2.0,.04)],p,root)
    wing('canard',[(S(7.55),1.05,.30,1.7,.05),(S(9.35),3.15,.30,.75,.04)],p,root)
    wing('stab',[(S(16.7),2.35,-.05,3.0,.045),(S(19.3),4.95,-.05,1.35,.04)],p,root)
    f=wing('fin',[(S(15.0),.1,2.3,3.9,.045),(S(17.3),3.35,2.3,1.9,.04),(S(17.5),3.55,2.3,1.6,.04)],p,root,True,True)
    wing('vfin',[(S(17.2),-.95,2.35,1.5,.04),(S(16.6),0,2.3,2.3,.04)],p,root,True,True)
    for s in(1,-1):
        cyl('rail',(S(14.1),s*7.25,.06),(S(17.2),s*7.25,.06),.08,.08,p,root,12)
        box('flap',(S(15.3),s*3.6,.16),(.03,2.7,.012),dk,root); box('ail',(S(15.75),s*5.7,.13),(.03,2.3,.012),dk,root)
        if stores: missile(root,(S(15.4),s*7.25,.0),2.9,.085); missile(root,(S(13.6),s*5.4,-.62),3.6,.10); box('pyl',(S(13.7),s*5.4,-.25),(1.6,.1,.5),p,root,.02)
        if stores: missile(root,(S(12.6),s*3.7,-.72),4.0,.12); box('pyl',(S(12.9),s*3.7,-.25),(1.9,.12,.6),p,root,.02)
        roundel(root,(S(14.4),s*4.6,.235),(0,0,1),.55); roundel(root,(S(14.2),s*4.7,-.10),(0,0,-1),.55); roundel(root,(S(4.6),s*.765,-.12),(.05,s,-.03),.30)
        for q in(1,-1): finflash(root,S(17.0),s*2.3+q*.075,2.0,.9,.55,s)
        nozzle(root,S(19.1),s*1.26,-.15,.62,1.5)
    if brahmos_on:
        b=brahmos(root,'BrahMosA'); bm_burn(0); b.location=(S(12.6),0,-1.05); box('pylB',(S(12.4),0,-.62),(3.5,.35,.5),p,root,.04)
    navl(root,[(S(15.6),7.36,.06,(1,.02,.02)),(S(15.6),-7.36,.06,(.02,1,.1))])
    W=[]
    if gear_down: W=[gear(root,'gearN',S(6.9),0,-.8,-2.55,.34,.22,True,.3),gear(root,'gearL',S(12.9),2.15,-.35,-2.55,.52,.36),gear(root,'gearR',S(12.9),-2.15,-.35,-2.55,.52,.36)]
    root['ground']=2.55; set_burn(root,0); return root,W

def bm_burn(p):
    MATS['core_bm'].node_tree.nodes['Emission'].inputs[1].default_value=40*p; MATS['flame_bm'].node_tree.nodes['POWER'].inputs[1].default_value=25*p
def brahmos(parent=None,name='BrahMos'):
    """BrahMos-A: ramjet cruise missile, 8.4 m x 0.67 m, annular nose intake, mid cropped-delta wings + tail fins."""
    root=empty(name,parent); w=mat('bm_white',(.72,.72,.70),.35,noise=.05); g=mat('bm_grey',(.10,.11,.12),.45); r=.335
    prof=[(4.2,.01),(3.75,.13),(3.45,.21)]
    loft('spike',[(4.2,.01,-.01,.01,2),(3.7,.12,-.12,.12,2),(3.3,.21,-.21,.21,2)],g,root,28,14)
    loft('cowl',[(3.5,.27,-.27,.27,2),(3.1,.325,-.325,.325,2),(2.4,r,-r,r,2),(-3.7,r,-r,r,2),(-4.2,.27,-.27,.27,2)],w,root,40,30)
    disc('mouth',(3.505,0,0),(1,0,0),.262,mat('intake',(.004,.004,.005),.9),root)
    for x in(2.2,-.4,-3.0): loft('band',[(x,r*1.004,-r*1.004,r*1.004,2),(x-.09,r*1.004,-r*1.004,r*1.004,2)],g,root,40,2,caps=False)
    for i,c in enumerate((SAFFRON,WHITE,GREEN)): loft('tri',[(1.7-i*.12,r*1.006,-r*1.006,r*1.006,2),(1.58-i*.12,r*1.006,-r*1.006,r*1.006,2)],mat(('rSaf','rWhi','rGrn')[i],c,.5),root,40,2,caps=False)
    for k in range(4):
        t=math.pi/4+k*math.pi/2; e=empty('fe',root); e.rotation_euler=(t,0,0)
        wing('bw',[(.1,.3,0,2.2,.03),(-1.2,.86,0,.85,.03)],w,e,mirror=False); wing('bt',[(-3.1,.28,0,.95,.04),(-3.6,.74,0,.42,.04)],w,e,mirror=False)
    disc('core',(-4.21,0,0),(-1,0,0),.22,emis('core_bm',(1,.5,.15),40),root); f=mesh('flame',*flame_geo(.24),burn_flame('flame_bm'),root); f.location=(-4.2,0,0); f.scale=(4,1,1)
    MATS['flame_bm'].node_tree.nodes['POWER'].inputs[1].default_value=25
    return root

def decoy(name='Decoy'):
    """Jet-powered pilotless target/decoy (generic). Deliberately NOT a named system: reports do not identify the type with certainty."""
    root=empty(name); p=paint('p_dec',(.30,.08,.03),(.27,.07,.03),1.6); root['paint']=p.name; g=mat('decg',(.09,.10,.11),.45)
    loft('b',[(3.0,.01,-.01,.01,2),(2.4,.17,-.17,.17,2),(1.5,.27,-.27,.27,2),(-1.8,.27,-.27,.27,2),(-2.9,.14,-.12,.16,2)],p,root,32,40)
    loft('nose',[(3.01,.012,-.012,.012,2),(2.4,.175,-.175,.175,2),(1.9,.25,-.25,.25,2)],g,root,32,12)
    loft('eng',[(.6,.17,-.62,-.28,2),(-.2,.19,-.66,-.27,2),(-1.6,.15,-.60,-.28,2)],g,root,24,14); disc('em',(.61,0,-.45),(1,0,0),.14,mat('intake',(.004,.004,.005),.9),root); disc('core',(-1.61,0,-.44),(-1,0,0),.12,emis('core_dec',(1,.4,.1),12),root)
    wing('w',[(.5,.2,0,1.3,.07),(-.35,2.5,0,.65,.06)],p,root); wing('t',[(-2.1,.1,.1,.8,.06),(-2.5,1.05,.1,.45,.06)],p,root); wing('f',[(-1.9,.1,0,.95,.06),(-2.5,1.05,0,.45,.06)],p,root,True,False)
    lens=loft('luneberg',[(-.45,.02,.28,.32,2),(-.7,.17,.26,.58,2),(-1.0,.17,.26,.58,2),(-1.25,.02,.28,.32,2)],mat('lens',(.7,.7,.66),.3),root,20,12)
    return root
