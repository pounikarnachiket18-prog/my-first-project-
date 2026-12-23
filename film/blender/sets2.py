"""Premium layer over sets.py: light palettes, volumetric cloud cards, realistic people, dressed environments, support vehicles. Import AFTER sets; patch() swaps the old builders."""
import sets
from sets import *
import humans as HU
# ------------------------------------------------------------------ palettes
PAL=dict(
 night=dict(zen=(.010,.022,.060),hor=[(.085,.150,.27),(.035,.070,.155)],lo=(.030,.050,.105),hi=(.40,.53,.80),hz=(.070,.115,.205),key=((62,0,200),3.6,(.62,.76,1)),st=1.),
 blue=dict(zen=(.035,.085,.22),hor=[(.62,.34,.20),(.34,.27,.31),(.13,.19,.35)],lo=(.09,.12,.22),hi=(.72,.60,.62),hz=(.25,.23,.27),key=((78,0,70),2.2,(1,.62,.38)),st=1.),
 dawn=dict(zen=(.06,.16,.42),hor=[(1.35,.68,.27),(.80,.50,.38),(.26,.34,.56)],lo=(.20,.22,.38),hi=(1.75,1.10,.70),hz=(.52,.39,.34),key=((74,0,60),4.2,(1,.70,.42)),st=1.),
 day=dict(zen=(.085,.21,.52),hor=[(.66,.76,.88),(.40,.56,.82),(.20,.37,.70)],lo=(.34,.42,.54),hi=(1.35,1.32,1.26),hz=(.50,.60,.71),key=((52,0,140),4.6,(1,.93,.82)),st=.9),
 morning=dict(zen=(.09,.20,.46),hor=[(.98,.78,.56),(.62,.62,.66),(.28,.42,.66)],lo=(.30,.33,.42),hi=(1.4,1.15,.92),hz=(.62,.54,.47),key=((66,0,140),4.6,(1,.80,.56)),st=.95))
CUR={}
def sky(p,rot=None,k=1.,st=False):
    q=PAL[p]; CUR.clear(); CUR.update(q); world(zen=q['zen'],horizon=q['hor'],strength=q['st']*k); cirrus(q); r,e,c=q['key']; s=sun(rot or r,e*k,c,1.2); st and stars(); return s
def cirrus(q,amt=.62):
    """High wind-drawn cloud painted into the sky dome so no frame has an empty upper half."""
    nt=bpy.context.scene.world.node_tree; N=nt.nodes.new; L=nt.links.new; bg=nt.nodes['Background']; src=bg.inputs[0].links[0].from_socket; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0])
    def M(op,a,b): m=N('ShaderNodeMath'); m.operation=op; [L(v,m.inputs[i]) if hasattr(v,'links') else setattr(m.inputs[i],'default_value',v) for i,v in enumerate((a,b))]; return m.outputs[0]
    def mr(x,a,b,c,d): r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; [setattr(r.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; L(x,r.inputs[0]); return r.outputs[0]
    z=M('ADD',M('MAXIMUM',sp.outputs[2],0.),.10); cb=N('ShaderNodeCombineXYZ'); u=M('DIVIDE',sp.outputs[0],z); v=M('DIVIDE',sp.outputs[1],z); L(M('ADD',M('MULTIPLY',u,.8),M('MULTIPLY',v,.6)),cb.inputs[0]); L(M('MULTIPLY',M('SUBTRACT',M('MULTIPLY',v,.8),M('MULTIPLY',u,.6)),2.6),cb.inputs[1])
    def no(sc,d,ds,rg=.6): n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=rg; n.inputs['Distortion'].default_value=ds; L(cb.outputs[0],n.inputs['Vector']); return n.outputs[0]
    a=M('MULTIPLY',mr(no(.75,10,.9,.66),.46,.74,0,1),mr(no(.28,4,.3),.40,.62,.10,1)); a=M('MULTIPLY',a,mr(sp.outputs[2],.03,.20,0,amt)); x=N('ShaderNodeMix'); x.data_type='RGBA'; L(a,x.inputs[0]); L(src,x.inputs[6]); x.inputs[7].default_value=(*[.35*l+.75*h for l,h in zip(q['lo'],q['hi'])],1); L(x.outputs[2],bg.inputs[0])
def board(o):   # upright, mutually parallel cards: never cut through each other
    c=o.constraints.new('COPY_ROTATION'); c.target=bpy.context.scene.camera; c.use_y=False
def only(l,*roots):
    """Fill light that touches only the named models, not the ground."""
    c=bpy.data.collections.new('lk'); [c.objects.link(o) for r in roots for o in [r]+list(r.children_recursive) if o.type=='MESH']; l.light_linking.receiver_collection=c; return l
def camo3(name,cols,scale=.55,rough=.72):
    """Hand-sprayed three-tone vehicle camouflage with dust on lower panels."""
    MATS.pop(name,None); m=mat(name,cols[0],rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); src=None
    for i,(c,off,lo) in enumerate(((cols[1],0,.53),(cols[2],37,.60))):
        mp=N('ShaderNodeVectorMath'); mp.operation='ADD'; mp.inputs[1].default_value=(off,off*.7,off*.3); L(tc.outputs['Object'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3; n.inputs['Distortion'].default_value=.6; L(mp.outputs[0],n.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=lo; r.inputs[2].default_value=lo+.022; L(n.outputs[0],r.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*cols[0],1); x.inputs[7].default_value=(*c,1); L(r.outputs[0],x.inputs[0]); src and L(src,x.inputs[6]); src=x.outputs[2]
    L(src,b.inputs['Base Color']); return m
def fin(d,h=None,col=None): haze(col or CUR['hz'],d,h)
# ------------------------------------------------------------------ clouds and glow
def cu_mat(k,alpha=1.,hd=9000.,near=40.,fog=False):
    n=f"wisp{'fog' if fog else 'cu'}{k}_{alpha:.2f}_{hd:.0f}_{near:.0f}"
    if n in MATS: return MATS[n]
    m=image_mat(n,f'{TEX}/'+(f'fog{k%4}' if fog else f'cu{k}')+'.png',1.,True); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; bw=N('ShaderNodeRGBToBW'); L(nt.nodes['IMG'].outputs[0],bw.inputs[0]); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.16; r.inputs[2].default_value=.92; L(bw.outputs[0],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*CUR['lo'],1); x.inputs[7].default_value=(*CUR['hi'],1); L(r.outputs[0],x.inputs[0]); cd=N('ShaderNodeCameraData')
    a=N('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-hd; L(cd.outputs[2],a.inputs[0]); e=N('ShaderNodeMath'); e.operation='EXPONENT'; L(a.outputs[0],e.inputs[0]); y=N('ShaderNodeMix'); y.data_type='RGBA'; y.inputs[6].default_value=(*CUR['hz'],1); L(x.outputs[2],y.inputs[7]); L(e.outputs[0],y.inputs[0]); L(y.outputs[2],nt.nodes['EMIT'].inputs[0])
    nf=N('ShaderNodeMapRange'); nf.inputs[1].default_value=near*.3; nf.inputs[2].default_value=near*2.2; nf.inputs[4].default_value=alpha; L(cd.outputs[2],nf.inputs[0]); L(nf.outputs[0],nt.nodes['FADE'].inputs[1]); MATS[n]=m; return m
def cu(loc,w,k=0,alpha=1.,par=None,hd=9000.,flip=False,near=40.):
    h=w*232/384; f=(1,0) if flip else (0,1); o=mesh('cu',[(-w/2,-h*.2,0),(w/2,-h*.2,0),(w/2,h*.8,0),(-w/2,h*.8,0)],[(0,1,2,3)],cu_mat(k%8,alpha,hd,near),par,False,loc,uv=[(f[0],0),(f[1],0),(f[1],1),(f[0],1)])
    board(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def fog(loc,w,k=0,alpha=.5,hd=6000.,near=20.,flip=False):
    h=w*384/1024; f=(1,0) if flip else (0,1); o=mesh('fog',[(-w/2,-h*.38,0),(w/2,-h*.38,0),(w/2,h*.62,0),(-w/2,h*.62,0)],[(0,1,2,3)],cu_mat(k%4,alpha,hd,near,True),None,False,loc,uv=[(f[0],0),(f[1],0),(f[1],1),(f[0],1)])
    board(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def glow(loc,size,col=(1,.8,.5),k=1.,par=None):
    """Additive light bloom around a lamp in hazy air."""
    n='wispglow%.2f%.2f%.2f_%.2f'%(*col,k)
    if n not in MATS:
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); g=N('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; L(tc.outputs['Object'],g.inputs[0]); p=N('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3.2; L(g.outputs[1],p.inputs[0]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=k; q.name='K'; L(p.outputs[0],q.inputs[0]); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L(q.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeAddShader'); L(e.outputs[0],a.inputs[0]); L(t.outputs[0],a.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(a.outputs[0],o.inputs[0]); MATS[n]=m
    o=mesh('glow',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],MATS[n],par,False,loc); o.scale=(size,)*3; c=o.constraints.new('TRACK_TO'); c.target=bpy.context.scene.camera; c.track_axis='TRACK_Z'; c.up_axis='UP_Y'; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def mist(x0,x1,y0,y1,z,n,w,alpha=.35,seed=1,hd=6000.):
    r=np.random.default_rng(seed); return [fog((r.uniform(x0,x1),r.uniform(y0,y1),z+r.uniform(0,.12)*w),w*r.uniform(.8,1.7),i,alpha,hd,w*.2,i%2==0) for i in range(n)]
def deck_mat(m,q):
    nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); V=[]
    for sc,d in((.0011,9),(.006,8)): n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=.66; n.inputs['Distortion'].default_value=.5; L(tc.outputs['Object'],n.inputs['Vector']); V.append(n.outputs[0])
    a=N('ShaderNodeMath'); a.operation='ADD'; L(V[0],a.inputs[0]); L(V[1],a.inputs[1]); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.76; r.inputs[2].default_value=1.26; L(a.outputs[0],r.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; lo,hi=q['lo'],q['hi']; x.inputs[6].default_value=(*[l*1.05 for l in lo],1); x.inputs[7].default_value=(*[l*.45+h*.62 for l,h in zip(lo,hi)],1); L(r.outputs[0],x.inputs[0]); e=N('ShaderNodeEmission'); L(x.outputs[2],e.inputs[0]); o=N('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])
class Sky2:
    """Cloudscape moving past a formation held near the origin: soft deck + sun/moon-lit cumulus."""
    def __init__(s,p='night',seed=2,z=-520,speed=190,rot=None,md=None,msize=2300,axis=(1,0,0),near=10,nspan=(-60,900),ny=(-260,260),nz=(-140,-40),nw=(120,300),far=150,towers=8,k=1.,nalpha=.9,size=16000,wedge=None,clear=0):
        sky(p,rot,k,st=p=='night'); s.v=speed; s.ax=Vector(axis); r=np.random.default_rng(seed); s.w=[]
        q=PAL[p]; s.sea=cloud_sea(size=size,n=500,seed=seed,z=z-120,h=300,col=(.80,.84,.92) if p=='night' else (.9,.88,.88),emit=tuple(c*.55 for c in q['lo'])); s.sea.visible_shadow=False; deck_mat(s.sea.data.materials[0],q)
        if md is not None: moon(md,21000,msize,5.)
        sx=1 if axis[0]>=0 else -1
        ma=99 if md is None else math.atan2(md[1],sx*md[0])
        for i in range(far):   # cumulus standing out of the deck
            d=r.uniform(.04,1)**1.25*6200; a=r.uniform(-1.25,1.25) if i%4 else r.uniform(-3.1,3.1); c=(sx*d*math.cos(a),d*math.sin(a)); w=r.uniform(500,1150)*(1+.35*d/6200)*(.45 if abs(a-ma)<.45 else 1); q_=(r.uniform(-20,70),int(r.integers(0,8)),bool(r.random()<.5))
            if d<clear and abs(a-ma)<.8: continue   # no haze card between a long lens and the moon
            cu((c[0],c[1],q_[0]),w,q_[1],1.,s.sea,9000,q_[2],260)
        for i in range(towers):
            a=r.uniform(-1.4,1.4); d=r.uniform(3200,6800)
            if abs(a-ma)<.52: continue   # keep the moon clear
            cu((sx*d*math.cos(a),d*math.sin(a),240),r.uniform(1300,2300),(1,2,4,5,6)[i%5],1.,s.sea,9000,i%2==0,400)
        for i in range(near): p_=Vector((sx*r.uniform(*nspan),r.uniform(*ny),r.uniform(*nz))); s.w.append((cu(p_,r.uniform(*nw),int(r.integers(0,8)),nalpha,None,9000,i%2==0,45),p_))
    def upd(s,f):
        d=s.ax*(-s.v*f/24); s.sea.location=d; key(s.sea,f)
        for o,p in s.w: o.location=p+d; o.keyframe_insert('location',frame=f)
# ------------------------------------------------------------------ people
CIV=[(.42,.38,.30),(.22,.24,.27),(.33,.25,.18),(.52,.50,.46),(.16,.20,.17),(.27,.20,.17)]
def soldier2(name='jawan'):
    J=HU.person(camo='camo_in',head='helmet',vest=mat('vest_in',(.10,.115,.06),.9),name=name); rifle(J); return J
def crew2(x,y,yaw,kind='crew'):
    J=HU.person(color=(.075,.10,.17),head='defender',vest=mat('hiv',(.80,.34,.02),.7),name='crew') if kind=='crew' else HU.person(color=(.10,.13,.07),head='pilot',vest=mat('gvest',(.05,.065,.04),.85),name='pilot') if kind=='pilot' else HU.person(color=(.13,.17,.24),head='beret' if kind=='off' else 'cap',name='iaf')
    J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,math.radians(yaw)); J['shL'].rotation_euler=(.12,.08,0); J['shR'].rotation_euler=(-.12,.05,0); J['elL'].rotation_euler=(0,-.25,0); J['elR'].rotation_euler=(0,-.35,0); return J
def civ(i,name='civ'): return HU.person(color=CIV[i%6],head='none',outfit='outfit_male_casualsuit03' if i%3 else 'outfit_male_casualsuit04',name=name)
def point(J,up=1.35,side='R'): s=1 if side=='L' else -1; J['sh'+side].rotation_euler=(s*.15,-up,0); J['el'+side].rotation_euler=(0,-.12,0)
def patrol(x,y,z,yaw): J=soldier2(); J['root'].location=(x,y,z); J['root'].rotation_euler=(0,0,yaw); return J
# ------------------------------------------------------------------ foliage
def trees2(P,kind,seed=0,z=None,smin=.75,smax=1.35):
    r=np.random.default_rng(seed); K=[kind+str(i) for i in range(2)]
    for ki,kn in enumerate(K):
        if kn in TREE and TREE[kn].name in bpy.data.collections: continue
        q=np.random.default_rng(10+ki); root=empty('tree_'+kn); V=[];F=[]; tk=mat('trunk',(.085,.062,.042),.9,noise=.3,nscale=3)
        lf=mat('leaf_'+kind+'0',(.055,.095,.026) if kind=='round' else (.026,.058,.030),.75,noise=.55,nscale=1.1); lf.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15
        if kind=='round':
            cyl('tk',(0,0,0),(.1,0,3.4),.26,.17,tk,root,7); C=[(q.normal(0,1.35),q.normal(0,1.35),5.0+q.normal(0,1.05),q.uniform(1.0,1.75)) for _ in range(10)]
            for c in C[:6]: cyl('br',(.1,0,2.6),c[:3],.10,.03,tk,root,5)
            for i in range(1500):
                c=C[i%10]; d=q.standard_normal(3); d/=np.linalg.norm(d); p=np.array(c[:3])+d*c[3]*q.uniform(.72,1.1)*np.array([1,1,.8]); a=np.cross(d,q.standard_normal(3)); a/=np.linalg.norm(a); b=np.cross(d+.5*q.standard_normal(3),a); b/=np.linalg.norm(b); s=q.uniform(.12,.27); k=len(V); V+=[tuple(p-a*s),tuple(p+b*s*.7),tuple(p+a*s),tuple(p-b*s*.7)]; F.append((k,k+1,k+2,k+3))
        else:
            cyl('tk',(0,0,0),(0,0,12.6),.24,.03,tk,root,6)
            for i in range(26):
                u=i/25; R=(2.9*(1-u)**.8+.18)*q.uniform(.82,1.12); z0=1.5+u*11.2; nb=int(13-5*u); a0=q.uniform(0,6)
                for j in range(nb):
                    th=a0+2*math.pi*j/nb+q.normal(0,.12); L_=R*q.uniform(.75,1.12); e=np.array([math.cos(th),math.sin(th)]); w=np.array([-e[1],e[0]])
                    for s in range(3):
                        t0,t1=s/3,(s+1)/3; wd=(.34-.09*s)*(.45+.55*(1-u)); k=len(V); za=z0-.42*L_*t0**1.4; zb=z0-.42*L_*t1**1.4; pa=e*L_*t0; pb=e*L_*t1; V+=[(*(pa),za+.05),(*(pa*.4+pb*.6+w*wd),za*.4+zb*.6-.16),(*(pb),zb),(*(pa*.4+pb*.6-w*wd),za*.4+zb*.6-.16)]; F+=[(k,k+1,k+2),(k,k+2,k+3)]
        mesh('lv',V,F,lf,root,False); TREE[kn]=to_collection(root,'tree_'+kn)
    for i,p in enumerate(P): x,y=p[:2]; instance(TREE[K[i%2]],'t',(x,y,(p[2] if len(p)>2 else 0)-.1),(r.uniform(-.03,.03),r.uniform(-.03,.03),r.uniform(0,6.28)),r.uniform(smin,smax))
def tufts(x0,x1,y0,y1,n,z=0.,h=.28,seed=4,col=(.105,.115,.045),skip=None):
    """Grass clumps for the foreground."""
    r=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if skip and skip(x,y): continue
        for b in range(12): a=r.uniform(0,6.28); l=h*r.uniform(.35,1.15); dx,dy=math.cos(a),math.sin(a); o=r.normal(0,.10,2); k=len(V); w=.008; V+=[(x+o[0]-dy*w,y+o[1]+dx*w,z),(x+o[0]+dy*w,y+o[1]-dx*w,z),(x+o[0]+dx*l*.45,y+o[1]+dy*l*.45,z+l)]; F.append((k,k+1,k+2))
    if F: mesh('tuft',V,F,mat('tuft%.2f'%col[0],col,.9,noise=.4,nscale=.7),None,False)
def rocks(x0,x1,y0,y1,n,z=0.,s=(.05,.35),seed=5,col=(.20,.18,.15),skip=None):
    r=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if skip and skip(x,y): continue
        q=r.uniform(*s)*r.random()**1.5+s[0]; k=len(V); a0=r.uniform(0,6); V+=[(x+q*math.cos(a0+j*1.257)*r.uniform(.7,1.2),y+q*math.sin(a0+j*1.257)*r.uniform(.7,1.2),z-.02) for j in range(5)]+[(x+q*.5*math.cos(a0+j*1.257+.4),y+q*.5*math.sin(a0+j*1.257+.4),z+q*r.uniform(.25,.5)) for j in range(5)]; F+=[(k+j,k+(j+1)%5,k+5+(j+1)%5,k+5+j) for j in range(5)]+[(k+5,k+6,k+7,k+8,k+9)]
    if F: mesh('rk',V,F,mat('rock%.2f'%col[0],col,.92,noise=.35,nscale=2.,bump=.4),None,False)
def tracks_(paths,z=.015,w=.42,gap=2.3,col=(.085,.068,.048)):
    Q=[]
    for P in paths:
        P=[Vector((*p,0)) for p in P]
        for a,b in zip(P,P[1:]):
            t=(b-a).normalized(); s_=Vector((-t.y,t.x,0))
            for g in(-gap/2,gap/2): Q.append([(a+s_*(g-w/2)+Vector((0,0,z)))[:],(a+s_*(g+w/2)+Vector((0,0,z)))[:],(b+s_*(g+w/2)+Vector((0,0,z)))[:],(b+s_*(g-w/2)+Vector((0,0,z)))[:]])
    merged('trk',Q,mat('trkm',col,.95,noise=.5,nscale=1.5,bump=.5))
# ------------------------------------------------------------------ vehicles (front = +X)
gls=lambda:mat('vglass',(.01,.014,.018),.05,0,coat=1)
chas=lambda:mat('chas',(.02,.02,.018),.8)
DAY=[0]
def lampset(r,x,y,z,on=True,rear=None,spot=0):
    on=on and not DAY[0]
    for s in(1,-1):
        disc('hl',(x,s*y,z),(1,0,0),.10,emis('nohaze_hl',(1,.93,.80),60) if on else mat('hl',(.6,.6,.55),.1),r); 
        if on: glow((x+.1,s*y,z),1.5,(1,.86,.62),2.2,r)
        if rear: disc('tl',(rear,s*y,z),(-1,0,0),.07,emis('nohaze_tl',(1,.03,.02),18),r)
    if spot: l=light('SPOT',(x+.2,0,z),spot,(1,.9,.74),.12,spot=55); l.parent=r; l.rotation_euler=(0,math.radians(-86),0)
def at(r,x,y,yaw,z=0.): r.location=(x,y,z); r.rotation_euler=(0,0,math.radians(yaw)); return r
def cabin(r,m,x,W=2.4,h=2.6,L=1.9):
    loft('cab',[(x+L*.52,W*.44,.75,1.45,7),(x+L*.48,W*.48,.68,1.7,7),(x+L*.30,W*.485,.68,h*.95,7),(x-L*.42,W*.485,.68,h,7),(x-L*.5,W*.46,.7,h-.1,7)],m,r,30,18); g=gls()
    mesh('ws',[(x+L*.475,-W*.42,1.72),(x+L*.475,W*.42,1.72),(x+L*.325,W*.41,h*.90),(x+L*.325,-W*.41,h*.90)],[(0,1,2,3)],g,r,False)
    for s in(1,-1): box('sw',(x-.05,s*W*.487,h*.76),(L*.52,.02,h*.24),g,r); box('dh',(x-.32,s*W*.492,1.35),(.18,.02,.05),chas(),r); box('mr',(x+L*.45,s*(W*.5+.16),h*.78),(.06,.16,.34),chas(),r,.02); cyl('ma',(x+L*.42,s*W*.48,h*.86),(x+L*.45,s*(W*.5+.16),h*.86),.015,.015,chas(),r,6)
    box('gr',(x+L*.53,0,1.2),(.05,W*.55,.42),chas(),r,.01); box('bp',(x+L*.55,0,.68),(.16,W*.96,.26),chas(),r,.03)
def bowser(on=True,col=(.10,.155,.23)):
    r=empty('bowser'); m=mat('bow%.2f'%col[0],col,.38,noise=.08,coat=.3); w=mat('bowt',(.62,.62,.58),.32,noise=.07,coat=.3); box('fr',(0,0,.78),(8.2,.9,.22),chas(),r); cabin(r,m,3.2,2.45,2.65); loft('tk',[(2.0,.95,.98,2.55,3),(1.9,1.12,.92,2.66,3),(-3.9,1.12,.92,2.66,3),(-4.0,.95,.98,2.55,3)],w,r,34,20)
    for x in(1.1,-.4,-1.9,-3.3): loft('rb',[(x+.04,1.14,.90,2.68,3),(x-.04,1.14,.90,2.68,3)],m,r,34,2)
    box('wk',(-1,0,2.70),(5.4,.6,.04),chas(),r); [cyl('rl',(x,s*.42,2.7),(x,s*.42,3.15),.018,.018,chas(),r,6) for x in(1.4,-.2,-1.8,-3.4) for s in(1,-1)]; [cyl('rh',(1.4,s*.42,3.15),(-3.4,s*.42,3.15),.018,.018,chas(),r,6) for s in(1,-1)]
    box('pp',(-2.3,1.12,.75),(1.7,.35,.75),mat('steel',(.25,.26,.27),.5,.6),r,.03); [cyl('rv',(x,1.31,.8),(x,1.34,.8),.26,.26,mat('hose',(.03,.03,.032),.7),r,18) for x in(-1.9,-2.6)]; mesh('bnd',[(1.6,1.135,1.5),(-3.7,1.135,1.5),(-3.7,1.135,1.68),(1.6,1.135,1.68)],[(0,1,2,3)],mat('redst',(.6,.04,.02),.5),r,False)
    [wheel(r,x,s*1.0,.50,.36) for x in(3.1,-1.9,-3.1) for s in(1,-1)]; lampset(r,4.22,.85,.95,on,-4.05); b=beacon((0,0,0),(1,.5,.03),.10,'bcnA'); b.parent=r; b.location=(3.0,0,2.75); return r
def fire_truck(on=True):
    r=empty('fire'); m=mat('firer',(.52,.025,.015),.30,noise=.06,coat=.5); w=mat('wht',(.7,.7,.68),.4); box('fr',(0,0,.8),(8.4,1.,.25),chas(),r); cabin(r,m,3.1,2.5,2.9,2.3); box('bd',(-1.2,0,1.85),(5.6,2.5,1.75),m,r,.06); box('st',(-1.2,0,1.28),(5.62,2.52,.16),w,r)
    for x in(.6,-.7,-2.,-3.3):
        for s in(1,-1): box('sh',(x,s*1.255,2.05),(1.15,.02,1.05),mat('steel',(.25,.26,.27),.5,.6),r)
    cyl('mon',(2.2,0,2.95),(3.7,0,3.35),.09,.06,w,r,12); [wheel(r,x,s*1.05,.55,.40) for x in(3.0,-1.8,-3.1) for s in(1,-1)]; lampset(r,4.32,.9,1.0,on,-4.05)
    for s in(1,-1): b=beacon((0,0,0),(.05,.25,1),.10,'bcnB'); b.parent=r; b.location=(3.0,s*.7,3.0)
    return r
def jeep(col=(.10,.115,.055),on=True,spot=0):
    r=empty('jeep'); m=mat('jp%.2f'%col[0],col,.5,noise=.12); loft('b',[(1.95,.66,.55,.95,6),(1.85,.74,.48,1.02,6),(.75,.78,.45,1.10,6),(-1.8,.80,.45,1.08,6),(-1.9,.76,.5,1.05,6)],m,r,28,20); loft('c',[(.55,.66,1.0,1.12,5),(.22,.70,1.0,1.72,5),(-1.75,.72,1.0,1.76,5),(-1.85,.68,1.0,1.65,5)],mat('canv',tuple(c*.8 for c in col),.9,noise=.2,nscale=4),r,28,16)
    mesh('ws',[(.60,-.62,1.13),(.60,.62,1.13),(.30,.60,1.64),(.30,-.60,1.64)],[(0,1,2,3)],gls(),r,False); [box('sw',(-.25,s*.715,1.38),(.8,.02,.36),gls(),r) for s in(1,-1)]; box('gr',(1.96,0,.80),(.04,.8,.28),chas(),r); box('bp',(2.05,0,.50),(.12,1.5,.16),chas(),r,.02); cyl('sp',(-1.92,0,1.0),(-2.08,0,1.0),.34,.34,mat('tyreV',(.018,.017,.015),.9),r,18)
    [box('fd',(x,s*.80,.80),(.86,.20,.06),m,r,.02) for x in(1.2,-1.15) for s in(1,-1)]; [wheel(r,x,s*.70,.36,.22) for x in(1.2,-1.15) for s in(1,-1)]; lampset(r,1.99,.55,.82,on,-1.93,spot); return r
def pickup(col=(.45,.44,.42),on=True,load=True,spot=0):
    r=empty('pick'); m=mat('pk%.2f%.2f'%col[:2],col,.32,noise=.10,coat=.4); loft('b',[(2.55,.70,.50,.90,6),(2.4,.82,.42,1.0,6),(1.1,.86,.40,1.08,6),(-2.5,.86,.42,1.05,6),(-2.6,.82,.5,1.0,6)],m,r,28,24); loft('c',[(1.25,.66,1.0,1.10,5),(.65,.72,1.0,1.68,5),(-.55,.72,1.0,1.72,5),(-.85,.66,1.0,1.2,5)],m,r,28,18)
    mesh('ws',[(1.17,-.62,1.12),(1.17,.62,1.12),(.70,.60,1.62),(.70,-.60,1.62)],[(0,1,2,3)],gls(),r,False); [box('sw',(.02,s*.725,1.38),(1.05,.02,.34),gls(),r) for s in(1,-1)]; box('bed',(-1.65,0,1.06),(1.6,1.45,.04),chas(),r); [box('bs',(-1.65,s*.80,1.18),(1.75,.06,.26),m,r,.01) for s in(1,-1)]; box('gr',(2.56,0,.76),(.04,1.0,.22),chas(),r); box('bp',(2.62,0,.50),(.12,1.6,.18),chas(),r,.02)
    [wheel(r,x,s*.74,.36,.23) for x in(1.6,-1.55) for s in(1,-1)]
    if load: [box('ld',(-1.65+dx,dy,1.30),(.6,.5,.42),mat('crate',(.16,.12,.06),.9),r,.02) for dx,dy in((-.4,.3),(.35,-.3))]
    lampset(r,2.57,.62,.78,on,-2.62,spot); return r
def bus(col=(.10,.17,.30)):
    r=empty('bus'); m=mat('bus%.2f'%col[0],col,.35,coat=.4); loft('b',[(3.5,1.0,.5,2.2,7),(3.3,1.1,.42,2.7,7),(-3.4,1.1,.42,2.7,7),(-3.5,1.05,.5,2.6,7)],m,r,32,20); [box('w',(x,s*1.105,1.95),(1.0,.02,.62),gls(),r) for x in(-2.7,-1.5,-.3,.9,2.1) for s in(1,-1)]; mesh('ws',[(3.52,-.9,1.35),(3.52,.9,1.35),(3.33,.9,2.35),(3.33,-.9,2.35)],[(0,1,2,3)],gls(),r,False); [wheel(r,x,s*.95,.42,.26) for x in(2.2,-2.2) for s in(1,-1)]; lampset(r,3.53,.8,.85,True,-3.52); return r
def tug2(col=(.66,.42,.03)):
    r=empty('tug'); m=mat('tugy',col,.42,noise=.12,coat=.2); loft('b',[(2.0,.80,.42,.95,7),(1.9,.92,.36,1.06,7),(-1.9,.92,.36,1.12,7),(-2.0,.85,.42,1.05,7)],m,r,28,16); [box('ps',(-.7+dx,s*.75,1.65),(.08,.08,1.15),m,r) for dx in(-.6,.65) for s in(1,-1)]; box('rf',(-.68,0,2.24),(1.6,1.75,.09),m,r,.03); mesh('ws',[(-.02,-.7,1.15),(-.02,.7,1.15),(-.06,.7,2.18),(-.06,-.7,2.18)],[(0,1,2,3)],gls(),r,False); box('st',(-.95,0,1.25),(.5,1.2,.4),chas(),r,.04); cyl('hb',(-2.0,0,.5),(-4.6,0,.55),.05,.05,m,r,10); [box('hz',(2.01,y,.78),(.02,.12,.22),chas(),r,0,(.7,0,0)) for y in(-.6,-.3,0,.3,.6)]
    [wheel(r,x,s*.82,.40,.28) for x in(1.3,-1.3) for s in(1,-1)]; lampset(r,2.03,.62,.72,True,-2.02); b=beacon((0,0,0),(1,.5,.03),.10,'bcnA'); b.parent=r; b.location=(-.7,0,2.36); return r
def gpu_cart(tgt=None):
    r=empty('gpu'); m=mat('gpuy',(.70,.46,.05),.45,noise=.12); box('b',(0,0,.95),(2.4,1.3,1.05),m,r,.06); [box('lv',(-.5,s*.66,.7+.12*k),(.9,.02,.05),chas(),r) for k in range(5) for s in(1,-1)]; box('pn',(.7,.66,1.05),(.6,.03,.42),chas(),r); [disc('ld',(.5+.13*k,.685,1.15),(0,1,0),.02,emis('ledg',(.1,1,.3),20),r) for k in range(4)]; [wheel(r,x,s*.55,.24,.16) for x in(.8,-.8) for s in(1,-1)]; cyl('tb',(1.2,0,.5),(2.4,0,.35),.03,.03,m,r,8); return r
def cable(pts,r=.03,col=(.02,.02,.02)):
    P=[Vector(p) for p in pts]; Q=[]
    for i in range(len(P)-1):
        for t in np.linspace(0,1,6,endpoint=False): a=P[max(i-1,0)];b=P[i];c=P[i+1];d=P[min(i+2,len(P)-1)]; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(P[-1]); m=mat('cbl%.2f'%col[0],col,.6); [cyl('cbl',a,b,r,r,m,None,6,False) for a,b in zip(Q,Q[1:])]
def ladder(x,y,h,yaw,lean=.28):
    r=empty('lad',None,(x,y,0)); r.rotation_euler=(0,0,yaw); m=mat('ylw',(.68,.45,.04),.5); [cyl('ls',(0,s*.24,0),(h*lean,s*.24,h),.025,.025,m,r,8) for s in(1,-1)]; [cyl('lr',(z*lean,-.24,z),(z*lean,.24,z),.018,.018,m,r,6) for z in np.arange(.3,h,.3)]; [cyl('lb',(h*lean,s*.24,h),(h*lean+.7,s*.3,0),.02,.02,m,r,6) for s in(1,-1)]; return r
def cone(x,y,z=0.): m=mat('cone',(.75,.16,.02),.6); cyl('cn',(x,y,z),(x,y,z+.55),.15,.03,m,None,12); box('cb',(x,y,z+.02),(.40,.40,.04),chas()); cyl('cw',(x,y,z+.28),(x,y,z+.38),.095,.072,mat('wht',(.7,.7,.68),.4),None,12)
def cart_missiles():
    r=empty('cart'); m=mat('gpuy',(.70,.46,.05),.45,noise=.12); box('b',(0,0,.55),(3.4,1.2,.12),m,r,.02); [missile(r,(0,y,.82),3.2,.09) for y in(-.4,0,.4)]; [box('cr',(x,0,.68),(.12,1.15,.18),m,r) for x in(-1,1)]; [wheel(r,x,s*.5,.22,.14) for x in(1.2,-1.2) for s in(1,-1)]; return r
# ------------------------------------------------------------------ buildings
def corr(name,col): return mat(name,col,.45,.35,noise=.14,nscale=.6)
def tarmac(name,col,wet=.34,scale=1.):
    """Aged tarmac/concrete: aggregate, patches, cracks, damp reflective areas."""
    MATS.pop(name,None); m=mat(name,col,.7); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry')
    def no(s_,d=6): q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s_; q.inputs['Detail'].default_value=d; L(g.outputs['Position'],q.inputs['Vector']); return q.outputs[0]
    def mr(x,a,b_,c,d): q=N('ShaderNodeMapRange'); q.inputs[1].default_value=a; q.inputs[2].default_value=b_; q.inputs[3].default_value=c; q.inputs[4].default_value=d; L(x,q.inputs[0]); return q.outputs[0]
    def mu(x,y): q=N('ShaderNodeMath'); q.operation='MULTIPLY'; L(x,q.inputs[0]); L(y,q.inputs[1]); return q.outputs[0]
    big=mr(no(.09*scale),.35,.65,.72,1.22); mid=mr(no(1.3*scale,8),.3,.7,.78,1.18); fin_=mr(no(28.,4),.3,.7,.72,1.25); v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=.22; dn=N('ShaderNodeVectorMath'); dn.operation='ADD'; n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.8; L(g.outputs['Position'],n2.inputs['Vector']); L(g.outputs['Position'],dn.inputs[0]); L(n2.outputs[1],dn.inputs[1]); L(dn.outputs[0],v.inputs['Vector']); cr=mr(v.outputs[0],.0,.010,.45,1.)
    w=mr(no(.16,5),.5+.18*(.5-wet),.60+.18*(.5-wet),0.,1. if wet>-.5 else 0.); dk=mr(w,0,1,1,.62); k=mu(mu(mu(big,mid),mu(fin_,cr)),dk); sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs[0].default_value=col; L(k,sc.inputs['Scale']); L(sc.outputs[0],b.inputs['Base Color']); L(mr(w,0,1,.72,.16),b.inputs['Roughness']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.01; L(fin_,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def soil(name,col,col2=None,bump=.6):
    """Multi-scale earth/grass ground: patches, clods, fine grit."""
    MATS.pop(name,None); m=mat(name,col,.95); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.15; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); O=[]
    for s_,d in((.035,7),(.45,8),(7.,6)): q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s_; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=.62; L(g.outputs['Position'],q.inputs['Vector']); O.append(q.outputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*(col2 or tuple(c*.62 for c in col)),1); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.60; a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.5; L(O[1],a.inputs[0]); h=N('ShaderNodeMath'); h.operation='MULTIPLY'; h.inputs[1].default_value=.5; L(O[0],h.inputs[0]); L(h.outputs[0],a.inputs[2]); L(a.outputs[0],r.inputs[0]); L(r.outputs[0],x.inputs[0])
    f=N('ShaderNodeMapRange'); f.inputs[1].default_value=.3; f.inputs[2].default_value=.7; f.inputs[3].default_value=.62; f.inputs[4].default_value=1.35; L(O[2],f.inputs[0]); sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; L(x.outputs[2],sc.inputs[0]); L(f.outputs[0],sc.inputs['Scale']); L(sc.outputs[0],b.inputs['Base Color']); k=N('ShaderNodeMath'); k.operation='ADD'; L(O[1],k.inputs[0]); L(O[2],k.inputs[1]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.06; L(k.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def big_hangar(x,y,yaw,w=46,d=42,h=13,col=(.30,.34,.36),num=None,lit=3200):
    """Open maintenance hangar facing local +X: trusses, corrugated walls, pendant lights, polished floor, lockers."""
    e=empty('hgr',None,(x,y,0)); e.rotation_euler=(0,0,math.radians(yaw)); m=corr('hg%.2f'%col[0],col); st=mat('steel',(.25,.26,.27),.5,.6); inn=mat('hgin',(.42,.43,.42),.7,noise=.1); pk=4.2
    for s in(1,-1):
        box('wl',(-d/2,s*w/2,h/2),(d,.3,h),m,e); mesh('rf',[(0.6,s*(w/2+.5),h-.1),(-d-.4,s*(w/2+.5),h-.1),(-d-.4,0,h+pk),(.6,0,h+pk)],[(0,1,2,3)],m,e,False)
        merged_l('rb',[[(-i,s*(w/2+.16),0),(-i-.12,s*(w/2+.24),0),(-i-.12,s*(w/2+.24),h),(-i,s*(w/2+.16),h)] for i in np.arange(0,d,.6)],m,e)
        for k in range(3): box('dr',(.25+.18*k,s*(w/2-2.3+.5*k),h*.46),(.14,4.4,h*.92),m,e)
    mesh('bk',[(-d,-w/2,0),(-d,w/2,0),(-d,w/2,h),(-d,0,h+pk),(-d,-w/2,h)],[(0,1,2,3,4)],inn,e,False); mesh('ft',[(.1,-w/2,h*.93),(.1,w/2,h*.93),(.1,w/2,h),(.1,0,h+pk),(.1,-w/2,h)],[(0,1,2,3,4)],m,e,False); mesh('fl',rect(-d/2+.3,0,d+.6,w,.035),[(0,1,2,3)],mat('hfl',(.30,.31,.30),.16,noise=.14,nscale=.3),e,False)
    for X in np.arange(-3,-d,-7.5):
        cyl('t0',(X,-w/2,h-.6),(X,w/2,h-.6),.10,.10,st,e,8); [cyl('t1',(X,s*w/2,h-.4),(X,0,h+pk-.3),.10,.10,st,e,8) for s in(1,-1)]
        for k in range(-5,6): y0=k*w/12; z1=h+pk*(1-abs(y0)/(w/2))-.35; cyl('t2',(X,y0,h-.6),(X,y0,z1),.05,.05,st,e,6); (k<5) and cyl('t3',(X,y0,h-.6),(X,y0+w/12,h+pk*(1-abs(y0+w/12)/(w/2))-.35),.04,.04,st,e,6)
        for y0 in(-w*.33,0,w*.33): box('lp',(X-2.5,y0,h-1.0),(.35,2.6,.12),emis('hlamp2',(1,.90,.72),26),e)
        [cyl('co',(X,s*(w/2-.3),0),(X,s*(w/2-.3),h),.16,.16,st,e,8) for s in(1,-1)]
    for X in(-d*.25,-d*.7): a=light('AREA',(X,0,h-1.3),lit,(1,.88,.68),w*.45,parent=e)
    for y0 in np.arange(-w/2+3,w/2-2,2.6): box('lk',(-d+.8,y0,1.1),(.8,2.2,2.2),mat('lock',(.16,.24,.30),.5),e,.02)
    [box('bn',(-X,w/2-1.4,.5),(2.2,.9,1.0),mat('tool',(.42,.06,.03),.45),e,.03) for X in(9,14,22)]
    for y0 in(-w*.38,w*.38): box('wlp',(.35,y0,h*.97),(.4,.7,.25),emis('flood',(1,.86,.66),45),e); glow((.7,y0,h*.96),4.5,(1,.78,.5),1.2,e)
    return e
def merged_l(name,quads,m,par):
    V=[];F=[]
    for q in quads: k=len(V); V+=q; F.append(tuple(range(k,k+len(q))))
    return mesh(name,V,F,m,par,False)
def ctower(x,y,h=27,col=(.50,.48,.42)):
    m=mat('twr',col,.75,noise=.12,nscale=.4); g=mat('tglass',(.02,.035,.045),.06,0,coat=1,alpha=.55); st=mat('steel',(.25,.26,.27),.5,.6)
    box('b0',(x,y,2.2),(13,10,4.4),m,None,.1); box('sh',(x,y,h*.42),(4.6,4.6,h*.84),m,None,.3); [box('rd',(x+s*2.34,y,h*.42),(.06,1.2,h*.76),g) for s in(1,-1)]; [box('rd',(x,y-2.34,z),(1.6,.06,1.3),emis('winw2',(1,.78,.48),3.5)) for z in np.arange(3.4,h*.75,3.6)]
    cyl('fl',(x,y,h*.80),(x,y,h*.86),3.4,5.0,m,None,8); cyl('dk',(x,y,h*.86),(x,y,h*.872),5.9,5.9,m,None,24); cyl('gl',(x,y,h*.87),(x,y,h*.985),4.1,4.8,g,None,8,False); cyl('rf',(x,y,h*.985),(x,y,h*1.01),5.4,5.4,m,None,24); disc('fl2',(x,y,h*.875),(0,0,1),4.0,mat('concf',(.20,.20,.19),.6,noise=.2)); light('POINT',(x,y,h*.96),420,(.75,.9,.85),.6)
    for i in range(8): a=i*math.pi/4+math.pi/8; cyl('ml',(x+4.1*math.cos(a),y+4.1*math.sin(a),h*.87),(x+4.8*math.cos(a),y+4.8*math.sin(a),h*.985),.07,.07,st,None,6); q=(a+math.pi/8); cyl('dsk',(x+3.0*math.cos(q),y+3.0*math.sin(q),h*.875),(x+3.0*math.cos(q),y+3.0*math.sin(q),h*.905),.7,.7,chas(),None,8)
    for i in range(24): a=i*math.pi/12; b=(i+1)*math.pi/12; p=(x+5.7*math.cos(a),y+5.7*math.sin(a)); q=(x+5.7*math.cos(b),y+5.7*math.sin(b)); cyl('rl',(*p,h*.872),(*p,h*.91),.025,.025,st,None,5); cyl('rr',(*p,h*.91),(*q,h*.91),.025,.025,st,None,5)
    for dx,l in((0,8),(1.4,5),(-1.6,4)): cyl('an',(x+dx,y,h),(x+dx,y,h+l),.07,.03,st,None,6)
    b=beacon((0,0,0)); b.location=(x,y,h+8.1); glow((x,y,h+8.1),3.5,(1,.08,.04),1.6); [box('ac',(x+s*2,y+1.5,h*1.02+.4),(1.2,1.,.9),st,None,.04) for s in(1,-1)]
def block(x,y,w,d,fl,col=(.48,.44,.36),lit=.5,seed=0,yaw=0,sign=None):
    """Low concrete military building with parapet, chajja window shades, AC units, tank, door, pipes."""
    r=np.random.default_rng(seed); e=empty('blk',None,(x,y,0)); e.rotation_euler=(0,0,math.radians(yaw)); m=mat('blk%.2f'%col[0],col,.85,noise=.14,nscale=.5,bump=.15); h=3.4*fl; tr=mat('trim%.2f'%col[0],tuple(c*.62 for c in col),.8); box('b',(0,0,h/2),(w,d,h),m,e,.04); [box('pr',(0,s*d/2,h+.35),(w+.3,.22,.7),m,e) for s in(1,-1)]; [box('pr',(s*w/2,0,h+.35),(.22,d,.7),m,e) for s in(1,-1)]; W=[];D=[];C=[]
    for z in range(fl):
        box('bnd',(0,0,3.4*z+3.32),(w+.14,d+.14,.18),tr,e)
        for s in(1,-1):
            for q in np.arange(-w/2+1.8,w/2-1.2,3.1):
                (W if r.random()<lit else D).append([(q-.7,s*(d/2+.03),3.4*z+1.0),(q+.7,s*(d/2+.03),3.4*z+1.0),(q+.7,s*(d/2+.03),3.4*z+2.35),(q-.7,s*(d/2+.03),3.4*z+2.35)]); C.append((q,s))
                box('cj',(q,s*(d/2+.28),3.4*z+2.52),(1.8,.55,.07),tr,e)
                if r.random()<.22: box('ac',(q+1.2,s*(d/2+.22),3.4*z+1.2),(.8,.36,.55),mat('acw',(.55,.55,.52),.5),e,.02)
    W and merged_l('wl',W,emis('winw2',(1,.78,.48),3.5),e); D and merged_l('wd',D,gls(),e); cyl('tk',(w*.3,0,h+.6),(w*.3,0,h+2.2),.9,.9,mat('wtank',(.02,.02,.022),.5),e,16); [cyl('pp',(-w/2-.06,s*d*.3,0),(-w/2-.06,s*d*.3,h),.05,.05,tr,e,6) for s in(1,-1)]
    box('pch',(0,-d/2-1.2,2.75),(3.6,2.4,.16),tr,e); [cyl('pc',(s*1.6,-d/2-2.2,0),(s*1.6,-d/2-2.2,2.7),.10,.10,m,e,10) for s in(1,-1)]; box('dor',(0,-d/2-.04,1.1),(1.6,.06,2.2),mat('door',(.10,.07,.04),.6),e); a=box('dl',(0,-d/2-.6,2.62),(.5,.2,.06),emis('flood',(1,.86,.66),45),e)
    if sign: flat_decal(e,f'{TEX}/{sign}.png',[(-2.6,-d/2-.12,h*.62),(2.6,-d/2-.12,h*.62),(2.6,-d/2-.12,h*.62+1.3),(-2.6,-d/2-.12,h*.62+1.3)],.4)
    return e
def lamp_post(x,y,z=0.,on=True,yaw=0,E=700):
    st=mat('steel',(.25,.26,.27),.5,.6); e=empty('lpst',None,(x,y,z)); e.rotation_euler=(0,0,yaw); cyl('p',(0,0,0),(0,0,7),.09,.05,st,e,8); cyl('a',(0,0,7),(1.4,0,7.3),.04,.03,st,e,6); box('h',(1.5,0,7.28),(.6,.22,.10),st,e)
    if on: box('l',(1.5,0,7.22),(.45,.16,.03),emis('sod',(1,.62,.25),60),e); glow((1.5,0,7.1),2.6,(1,.60,.26),1.6,e); light('SPOT',(1.5,0,7.0),E,(1,.66,.34),.2,parent=e,spot=130)
def windsock(x,y):
    cyl('ws',(x,y,0),(x,y,7),.07,.05,mat('wht',(.7,.7,.68),.4)); [cyl('sk',(x+.6*k,y+.05*k*k,6.8-.04*k*k),(x+.6*k+.6,y+.05*(k+1)**2,6.8-.04*(k+1)**2),.42-.05*k,.37-.05*k,mat('cone',(.75,.16,.02),.6) if k%2==0 else mat('wht',(.7,.7,.68),.4),None,14,False) for k in range(5)]
# ------------------------------------------------------------------ air base
def base2(country='in',near=(0,196),floods=1.,wet=True,p='blue',rot=None,k=1.):
    """Fictional composite air base built over the old layout: runway y=0, taxiway y=95, apron y 140-235, hangar line facing -Y."""
    tarmac('asph',(.060,.061,.066),.34 if country=='in' and wet else -.6); soil('grass_'+country,(.10,.11,.045) if country=='in' else (.17,.145,.085),(.085,.075,.045) if country=='in' else (.115,.10,.06)); tarmac('apron',(.17,.168,.160),-.35,.8); IN=country=='in'; sets.hangar,h0=lambda *a,**q:None,sets.hangar; sets.tower,t0=lambda *a,**q:None,sets.tower; sets.mast,m0=lambda *a,**q:None,sets.mast
    airbase(country); sets.hangar,sets.tower,sets.mast=h0,t0,m0; asp=rw_mat(); wh=mat('mkw',(.62,.62,.60),.7,noise=.25,nscale=.8); ye=mat('mky',(.62,.42,.03),.7,noise=.2); rd=mat('mkr',(.5,.03,.02),.7,noise=.2)
    col=(.30,.34,.36) if IN else (.42,.37,.27); 
    for i,x in enumerate((-150,-92,-34,24,82,140,198)): big_hangar(x,246,-90,50,44,13,col if i%2 else tuple(c*.82 for c in col),lit=5200*floods)
    ctower(-222,236,29,(.52,.50,.45) if IN else (.55,.47,.34)); c2=(.50,.46,.38) if IN else (.52,.43,.30)
    for i,(x,y,w,d,f) in enumerate(((-262,250,26,14,2),(-300,238,30,14,1),(-345,250,34,16,3),(-395,236,26,14,2),(256,252,32,16,2),(300,240,28,14,1),(345,250,36,16,2),(-60,325,44,16,2),(20,330,36,16,3),(100,322,40,14,2),(180,330,30,16,3),(-150,330,34,14,2),(-300,310,38,16,2))): block(x,y,w,d,f,c2 if i%3 else tuple(q*.85 for q in c2),.45,i)
    # service road with kerbs, lamps, apron stands
    strip(-460,460,300,309,.0,rw_mat('road',(.05,.05,.052))); merged('rmk',[rect(x,304.5,3,.15,.02) for x in np.arange(-455,455,8)],wh); [lamp_post(x,298,0,True,math.pi/2,500) for x in range(-420,421,60)]
    merged('std',[rect(x,176,.25,30,.004) for x in range(-190,240,38)]+[rect(x,163,6,.25,.004) for x in range(-190,240,38)],ye); merged('stb',[rect(x+19,184,.3,34,.004) for x in range(-190,240,38)],wh); merged('red',[rect(0,214,840,.5,.005)],rd); merged('jnt',[rect(x,187,.06,94,.003) for x in np.arange(-418,419,7.5)]+[rect(0,y,838,.06,.003) for y in np.arange(142,235,7.5)],mat('jnt',(.06,.06,.058),.9))
    r=np.random.default_rng(9); merged('oil',[rect(r.uniform(-200,220),r.uniform(150,220),*(r.uniform(.4,3.2,2)),.0045) for _ in range(90)],mat('oil',(.10,.098,.09),.45,noise=.4,nscale=1.))
    for x in range(-228,260,76):   # apron flood masts with visible bloom
        st=mat('steel',(.25,.26,.27),.5,.6); cyl('mst',(x,221,0),(x,221,20),.24,.14,st,None,10); box('hd',(x,220.8,20),(3.2,.5,.9),st,None,.03)
        for q in(-1.1,-.4,.4,1.1): disc('lamp',(x+q,220.5,20),(0,-.8,-.6),.26,emis('flood',(1,.86,.66),45),None,0,12)
        glow((x,220.2,20),8,(1,.80,.52),1.5*floods); light('SPOT',(x,220,20),60000*floods,(1,.86,.66),.7,(x,176,0),spot=120)
    [glow((x_,s_*24.5,.6),2.6,(1,.80,.5),1.5) for x_ in range(-700,701,100) for s_ in(1,-1)]; [glow((x_,95+s_*12,.4),1.3,(.10,.28,1.),1.8) for x_ in range(-420,421,60) for s_ in(1,-1)]
    merged('mow',[rect(0,y_,2800,7,-.03) for y_ in np.arange(34,84,14)]+[rect(0,y_,2800,7,-.03) for y_ in np.arange(-110,-32,14)],soil('mow',(.125,.135,.055),(.095,.09,.05))); windsock(-262,140); fence(-460,460,360); return r
def ac_park(kind,x,y,yaw=-90,name=None,burn=0): a,W=(rafale if kind=='r' else su30)(name or f'P{kind}{x}'); place(a,(x,y,a['ground']),yaw); burn and set_burn(a,burn); return a,W
# ------------------------------------------------------------------ command centre
def room2(state='amber',wallseq='wallA',lang='ur',off=0,wspeed=1.,people=True):
    P=ROOM0(state,wallseq,lang,off,wspeed,people); red=state=='red'; fd=f'sm_{state}_{lang}'; rk=mat('rack',(.030,.033,.036),.45,.4); r=np.random.default_rng(8)
    for x in np.arange(-6,12,1.05):   # equipment racks down both walls
        for s in(1,-1):
            box('rk',(x,s*7.35,1.15),(1.0,.8,2.3),rk,None,.02); box('rkf',(x,s*6.94,1.15),(.86,.02,2.1),mat('rkf',(.012,.013,.014),.3))
            for z in np.arange(.3,2.15,.19): box('un',(x,s*6.925,z),(.80,.02,.15),mat('unit',(.05,.055,.06),.4,.5))
    L={k:([],[]) for k in range(4)}
    for x in np.arange(-6,12,1.05):
        for s in(1,-1):
            for z in np.arange(.3,2.15,.19):
                for q in range(6):
                    if r.random()<.55: V,F=L[int(r.integers(0,4))]; k=len(V); a=x-.34+.05*q; V+=[(a,s*6.912,z),(a+.022,s*6.912,z),(a+.022,s*6.912,z+.022),(a,s*6.912,z+.022)]; F.append((k,k+1,k+2,k+3))
    for k,c in enumerate(((.1,1,.3),(1,.5,.08),(.15,.5,1),(1,.08,.04)) if not red else ((1,.1,.05),(1,.35,.05),(1,.08,.04),(.1,1,.3))): mesh('led',*L[k],emis(f'led{k}{state}',c,14),None,False)
    # side-wall display banks
    for i,x in enumerate((-3.4,.2,3.8,7.4)):
        for s in(1,-1): box('sb',(x,s*7.55,3.55),(2.9,.12,1.75),mat('bezel',(.008,.008,.009),.35),None,.02); mesh('sd',[(x-s*1.35,s*7.47,2.75),(x+s*1.35,s*7.47,2.75),(x+s*1.35,s*7.47,4.35),(x-s*1.35,s*7.47,4.35)],[(0,1,2,3)],image_mat(f'sw{i}{s}',f'{TEX}/{fd}/{(i+(s>0)*2)%6}.png',1.9),None,False,uv=[(0,0),(1,0),(1,1),(0,1)])
    # cables across the raised floor, floor joints, stair strip lights
    for q in range(5): cable([(-2.5+.5*q,-6.9,.03),(-1.8+.4*q,-5.5,.03),(-.2+.15*q,-3.8-.2*q,.03),(1.6+.1*q,-3.4,.03),(1.75,-3.1,.4)],.018,(.02+.02*(q%3),.02,.02))
    for q in range(4): cable([(3+.4*q,6.9,.03),(2.6+.3*q,5.4,.03),(1.6+.2*q,3.4,.03),(1.6,2.9,.4)],.016,(.03,.02+.01*q,.02))
    merged('fj',[rect(x,0,.012,16,.004) for x in np.arange(-8,14,.6)]+[rect(3,y,22,.012,.004) for y in np.arange(-7.8,8,.6)],mat('fj',(.004,.004,.004),.9)); c=(.35,.65,1) if not red else (1,.12,.06); [box('fs',(x,s*2.95,.02),(2.6,.03,.02),emis('fst'+state,c,5)) for x in np.arange(-5,12,3.4) for s in(1,-1)]
    # situation table, back row
    tb=mat('rm_desk',(.055,.06,.062),.38); box('tb',(-3.6,-1.6,.45),(2.1,1.5,.9),tb,None,.05); mesh('tm',[(-4.5,-1.0,.905),(-2.7,-1.0,.905),(-2.7,-2.2,.905),(-4.5,-2.2,.905)][::-1],[(0,1,2,3)],image_mat('tabl',f'{TEX}/{fd}/2.png',1.6),None,False,uv=[(0,1),(1,1),(1,0),(0,0)]); light('AREA',(-3.6,-1.6,1.0),14,(.4,1,.75) if not red else (1,.3,.2),1.4,(-3.6,-1.6,2))
    for ri,x in enumerate((1.2,4.4,7.6)):   # phones, bottles, desk lamps, lower equipment bays
        for y in(-4.6,-1.55,1.55,4.6):
            box('ph',(x-.18,y+.62,.80),(.18,.14,.05),mat('hset',(.015,.015,.017),.35),None,.01); cyl('hs',(x-.25,y+.62,.85),(x-.11,y+.62,.85),.018,.018,mat('hset',(.015,.015,.017),.35),None,8); cyl('bt',(x-.05,y-1.05,.785),(x-.05,y-1.05,.98),.03,.028,mat('btl',(.25,.4,.5),.08,0,alpha=.5),None,10); [box('dw',(x+.02,y+q,.38),(.7,.5,.66),mat('drw',(.07,.075,.08),.45),None,.01) for q in(-.95,.95)]
    K_=[];K2=[]
    for x in(1.2,4.4,7.6):
        for y in(-4.6,-1.55,1.55,4.6):
            for i in range(5):
                for j in range(15): (K2 if (i*7+j*3)%11==0 else K_).append([(x-.2-.07+.029*i+a_*.024,y-.215+.0288*j+b_*.024,.8015) for a_,b_ in((0,0),(1,0),(1,1),(0,1))])
    merged('keys',K_,mat('keys',(.045,.047,.05),.5)); merged('keys2',K2,emis('keys2'+state,(.3,.8,.6) if not red else (1,.2,.1),1.2))
    light('AREA',(-6.5,0,5.6),420 if not red else 300,(.55,.75,1.) if not red else (1,.30,.2),6,(4,0,1.2)); [light('AREA',(x_,0,7.2),330 if not red else 240,(.45,.75,.85) if not red else (1,.16,.10),5) for x_ in(-2,3,8)]; [light('AREA',(x_,s_*6.2,3.4),60 if not red else 50,(.4,1,.72) if not red else (1,.25,.15),2.4,(x_,0,.8)) for x_ in(-2,2,6) for s_ in(1,-1)]; light('AREA',(5,0,7.0),200 if not red else 140,(.50,.72,1.) if not red else (1,.2,.12),9)
    if people:
        o=HU.person(camo='camo_pk',head='beret' if lang=='ur' else 'cap',name='off2') if lang=='ur' else HU.person(camo='camo_in',head='beret'); o['root'].location=(-2.6,-3.1,0); o['root'].rotation_euler=(0,0,.35); point(o,1.25,'L'); P.insert(-1,o)
        o=HU.person(camo='camo_pk' if lang=='ur' else 'camo_in',head='cap'); o['root'].location=(2.9,.35,0); o['root'].rotation_euler=(0,0,-.5); o['chest'].rotation_euler=(0,.25,0); P.insert(-1,o)
    return P
ROOM0=sets.command_room
def person_compat(uniform=None,skin=None,head='helmet',vest=None,name='P',boots=None):
    n=uniform.name if uniform else ''; q=dict(camo='camo_in') if 'camo_in' in n else dict(color=(.13,.17,.24)) if n.startswith('paf') else dict(camo='camo_pk')
    return HU.person(head=head,vest=vest,name=name,**q)
sets.person=person_compat; sets.trees=trees2
# ------------------------------------------------------------------ compound (fictional composite)
def compound2(z,x0=0,y0=0,lit=1.):
    """Walled hill compound: flat-roofed blocks, verandahs, courtyard, gate, watch posts, vehicles, generator, water tank."""
    r=np.random.default_rng(12); w=mat('cwall',(.40,.34,.26),.92,noise=.22,nscale=.5,bump=.3); d=(MATS.get('cdirt') or soil('cdirt',(.135,.108,.072),(.095,.078,.052))); st=mat('steel',(.25,.26,.27),.5,.6); R=empty('cmp',None,(x0,y0,z)); box('pad',(0,0,-1.0),(149,111,1.8),mat('cretain',(.24,.21,.17),.95,noise=.35,nscale=.3,bump=.5),R,.3); mesh('gd',rect(0,0,150,112,.12),[(0,1,2,3)],d,R,False)
    def bl(x,y,a,b,f,yaw=0,s=0): e=block(x,y,a,b,f,((.44,.37,.28),(.36,.31,.25),(.50,.46,.38))[s%3],.55*lit,20+s,yaw); e.parent=R; e.location.z=.1; return e
    B=[(-34,22,34,13,2),(14,26,42,14,3),(-38,-14,24,12,1),(30,-12,30,14,2),(48,24,16,20,1),(-2,-8,12,10,1)]
    for i,b in enumerate(B): bl(*b,0,i)
    # verandah of main block, perimeter wall, gate, watch posts
    box('vr',(14,16.6,3.3),(42,4.6,.18),w,R); [cyl('vp',(x,14.6,0),(x,14.6,3.3),.18,.18,w,R,10) for x in np.arange(-5,34,4.2)]
    for a,b,l,q in((0,40,136,.4),(68,0,.4,80),(-68,0,.4,80),(-37,-40,62,.4),(37,-40,62,.4)): box('bw',(a,b,1.7),(l,q,3.4),w,R); box('cp',(a,b,3.45),(l+.2,q+.2,.14),mat('trimw',(.25,.21,.16),.9),R)
    wire=[[(x,-40.05,z_),(x+4,-40.05,z_),(x+4,-40.05,z_+.02),(x,-40.05,z_+.02)] for x in np.arange(-68,68,4) if abs(x+2)>7 for z_ in(3.75,4.0,4.25)]; merged_l('wr',wire,st,R); [cyl('wp',(x,-40,3.4),(x,-40.2,4.35),.03,.03,st,R,5) for x in np.arange(-68,69,4) if abs(x)>5]
    for s in(1,-1): box('gp',(s*6.2,-40,2.4),(1.2,1.4,4.8),w,R,.05); g=box('gt',(s*8.6,-37.2,1.8),(5.4,.12,3.2),mat('gate',(.10,.14,.13),.5,.4),R)
    for a,b in((-66,-38),(66,-38),(66,38),(-66,38)):
        box('wt',(a,b,2.6),(3.4,3.4,5.2),w,R); box('wp',(a,b,5.35),(4.2,4.2,.25),w,R); [cyl('wl',(a+sx*1.7,b+sy*1.7,5.4),(a+sx*1.7,b+sy*1.7,7.6),.08,.08,st,R,6) for sx in(1,-1) for sy in(1,-1)]; box('wr',(a,b,7.7),(4.6,4.6,.14),mat('tin',(.17,.18,.19),.5,.5,noise=.2),R)
        if lit: light('SPOT',(a,b,7.2),5200*lit,(1,.84,.6),.3,(x0,y0,z),spot=70).parent=None; bpy.context.scene.collection.objects[-1].location=(x0+a,y0+b,z+7.2); glow((a,b,7.0),4,(1,.8,.5),1.4*lit,R)
    cyl('ot',(-56,6,0),(-56,6,7),.25,.25,st,R,8); cyl('ot2',(-56,6,7),(-56,6,10),2.2,2.2,mat('wtank',(.02,.02,.022),.5),R,18); box('gen',(-14,34,1),(3.4,1.6,1.8),mat('gpuy',(.70,.46,.05),.45,noise=.12),R,.05); [box('cr',(r.uniform(38,58),r.uniform(-34,-26),.5),(1.4,1.,.9),mat('crate',(.16,.12,.06),.9),R,.02,(0,0,r.uniform(0,3))) for _ in range(10)]
    for k in range(4): disc('dish',(14+3*k*0-10+8*k,26,11.6),(.6,-.6,.5),.7,st,R)
    for a,b in((-22,-30),(24,-28),(-50,-26),(6,6),(-12,4)): lp=(a,b); lamp_post(x0+a,y0+b,z,lit>0,r.uniform(0,6),520*lit)
    # clothes lines, poles and wires
    for x in(-60,-20,20,60): cyl('pl',(x,-46,-3),(x,-46,8),.12,.09,mat('trunk',(.085,.062,.042),.9,noise=.3,nscale=3),R,7); box('pa',(x,-46,7.6),(1.8,.1,.1),mat('trunk',(.085,.062,.042),.9,noise=.3,nscale=3),R)
    for x in(-60,-20,20):
        for q in(-.8,.8): pts=[(x+40*t,-46+q*.02,7.7-1.3*4*t*(1-t)+0*q) for t in np.linspace(0,1,9)]; [cyl('pw',a,b,.018,.018,chas(),R,4,False) for a,b in zip(pts,pts[1:])]
    return R
def pok2(p='night',k=1.25,seed=33,rot=(56,0,215),valley=520,n=4200,grade=True):
    sky(p,rot,k,st=p=='night'); o,h=mountains(seed=seed,hmax=1150,valley=valley,snow=1500,green=(.06,.068,.032)); r=np.random.default_rng(3); T=[]
    zc=float(h(0,0)[0]); h0=h; bl=lambda x,y: np.clip((np.maximum(np.abs(np.asarray(x,float))-78,np.abs(np.asarray(y,float))-60))/150,0,1)
    def h(x,y): k=bl(x,y); k=k*k*(3-2*k); return np.atleast_1d(h0(x,y)*k+(zc+2.6)*(1-k))
    if grade:
        co=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); m_=(np.abs(co[:,0])<260)&(np.abs(co[:,1])<240); k=bl(co[m_,0],co[m_,1]); k=k*k*(3-2*k); co[m_,2]=co[m_,2]*k+(zc+2.6)*(1-k); o.data.vertices.foreach_set('co',co.ravel()); o.data.update()
    else: h=h0
    for x,y in list(zip(r.normal(0,190,900),r.normal(-60,170,900)))+list(zip(r.uniform(-900,1500,n*2),r.uniform(-900,900,n*2))):
        if abs(x)<84 and -75<y<64: continue
        if len(T)<n: T.append((x,y,float(h(x,y)[0])))
    trees2(T,'conifer',2,smin=.8,smax=1.5); return h
