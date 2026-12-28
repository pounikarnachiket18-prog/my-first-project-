"""Close-up realism for the crew: pore-level skin, true hair strands (brows, lashes, stubble, sides), wet eyes, worn cloth. realism(J,who) after crew()."""
from core import *; import humans as HU
from mathutils.bvhtree import BVHTree
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class NT:
    def __init__(s,nt): s.nt=nt
    def n(s,t,**k):
        x=s.nt.nodes.new('ShaderNode'+t)
        for a,b in k.items():
            if a[0]=='i' and a[1:].isdigit(): x.inputs[int(a[1:])].default_value=b
            elif a.startswith('_'): x.inputs[a[1:].replace('_',' ')].default_value=b
            else: setattr(x,a,b)
        return x
    def l(s,a,b): s.nt.links.new(a,b)
    def rng(s,src,a,b,c,d): m=s.n('MapRange',i1=a,i2=b,i3=c,i4=d); s.l(src,m.inputs[0]); return m.outputs[0]
    def math(s,op,a,b):
        m=s.n('Math',operation=op)
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            else: s.l(v,m.inputs[i])
        return m.outputs[0]
    def mix(s,a,b,f=1.,mode='MIX'):
        m=s.n('Mix',data_type='RGBA',blend_type=mode)
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            elif isinstance(v,tuple): m.inputs[i].default_value=(*v,1)
            else: s.l(v,m.inputs[i])
        return m.outputs[2]
def skin(who,tex,tint):
    m=bpy.data.materials.new('rskin_'+who); m.use_nodes=True; q=NT(m.node_tree); b=m.node_tree.nodes['Principled BSDF']; R=q.n('Attribute',attribute_name='rest').outputs[1]
    im=q.n('TexImage'); im.image=bpy.data.images.load(HU.H+tex,check_existing=True); im.interpolation='Cubic'
    col=q.mix(im.outputs[0],tint,1.,'MULTIPLY'); z=q.n('Attribute',attribute_name='zone'); zs=q.n('SeparateColor'); q.l(z.outputs[0],zs.inputs[0]); red,shade,oil=zs.outputs
    blot=q.n('TexNoise',_Scale=55.,_Detail=5.); q.l(R,blot.inputs[0]); fine=q.n('TexNoise',_Scale=420.,_Detail=3.); q.l(R,fine.inputs[0])
    col=q.mix(col,(1.12,.78,.70),q.math('MULTIPLY',red,q.rng(blot.outputs[0],.35,.65,.35,1.)),'MULTIPLY')      # blood under nose, cheeks, ears, lids
    col=q.mix(col,(.60,.56,.56),shade,'MULTIPLY')
    v=q.n('CombineColor'); mo=q.rng(fine.outputs[0],.3,.7,.86,1.12); mb=q.rng(blot.outputs[0],.3,.7,.88,1.10); mm=q.math('MULTIPLY',mo,mb); [q.l(mm,v.inputs[i]) for i in range(3)]; col=q.mix(col,v.outputs[0],1.,'MULTIPLY')
    sp=q.n('TexVoronoi',_Scale=170.); q.l(R,sp.inputs[0]); col=q.mix(col,(.62,.50,.45),q.math('MULTIPLY',q.rng(sp.outputs[0],.10,.17,1.,0.),q.rng(blot.outputs[0],.52,.62,0.,.55)),'MULTIPLY')   # freckles, sun spots
    q.l(col,b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.32 ; b.inputs['Subsurface Radius'].default_value=(1.,.32,.16); b.inputs['Subsurface Scale'].default_value=.0045; b.inputs['Subsurface Anisotropy'].default_value=.7
    q.l(q.math('SUBTRACT',q.rng(fine.outputs[0],.3,.7,.56,.40),q.math('MULTIPLY',oil,.13)),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.42
    # relief: pores, creases read from the photo texture, broad unevenness
    po=q.n('TexVoronoi',_Scale=950.); q.l(R,po.inputs[0]); po2=q.n('TexVoronoi',_Scale=1700.,feature='DISTANCE_TO_EDGE'); q.l(R,po2.inputs[0]); h=q.math('ADD',q.rng(po.outputs[0],.0,.45,0.,1.),q.math('MULTIPLY',q.rng(po2.outputs[0],0.,.12,0.,1.),.55)); lum=q.n('RGBToBW'); q.l(im.outputs[0],lum.inputs[0])
    n=None
    for src,st,d in((lum.outputs[0],.55,.004),(blot.outputs[0],.22,.004),(h,.42,.00028)):
        bp=q.n('Bump',_Strength=st,_Distance=d); q.l(src,bp.inputs['Height']); 
        if n: q.l(n,bp.inputs['Normal'])
        n=bp.outputs[0]
    q.l(n,b.inputs['Normal']); return m
def sculpt():
    """grown-up faces: reshape the two MakeHuman heads once, before any figure is built (garments and brows follow)"""
    B=HU.Z('base')
    if B.get('sculpted'): return
    B['sculpted']=1; bones=[str(b) for b in B['bones']]; wn=HU.np.zeros(len(B['a'])); vi=np.repeat(np.arange(len(wn)),np.diff(B['wOff'])); np.add.at(wn,vi,np.array([dict(HU.grp(b)).get('neck',0) for b in bones])[B['wBone'][:len(vi)]]*B['wVal'][:len(vi)])
    for k in'ab':
        X=HU.ax(B[k].astype(float)); H=dict(zip(bones,HU.ax(B['heads'][0 if k=='a' else 1].astype(float)))); lip=H['oris05']; eL=H['eye.L']; hd=(wn>.5)&(B['regions']==0); ns=X[hd][np.argmax(X[hd][:,0])]; top=X[hd][:,2].max(); D=np.zeros_like(X); p=k=='b'
        def g(c,r,d,sym=True):
            for s in((1,-1) if sym else (1,)):
                e=np.exp(-(((X-np.array(c)*(1,s,1))/r)**2).sum(1)); D[:]+=e[:,None]*np.array(d)*(1,s,1)*.001
        y0=X[hd][:,1].max(); g((lip[0]-.055,.050,lip[2]-.022),(.035,.022,.024),(1,6.0 if p else 4.0,-3.5))          # jaw corners
        g((lip[0]-.012,.0,lip[2]-.048),(.022,.026,.018),(4.5,0,-4.5 if p else -3),False)                                # chin
        g((lip[0]-.020,.016,lip[2]-.046),(.022,.014,.018),(1.5,2.5,-2))
        g((eL[0]+.022,.026,eL[2]+.020),(.018,.022,.009),(4.2 if p else 3.,0,-2.2)); g((eL[0]+.030,0,eL[2]+.018),(.018,.012,.010),(2.4,0,0),False)  # brow ridge
        g((eL[0]+.0,.050,eL[2]-.024),(.026,.018,.014),(1.5,2.8,.5)); g((eL[0]-.010,.048,lip[2]+.010),(.03,.018,.020),(-1.5,-3.6 if p else -2.4,0))  # cheekbone, hollow
        g((ns[0]-.010,.013,ns[2]-.004),(.016,.010,.010),(0,2.6 if p else 1.8,0)); g((ns[0]-.004,0,ns[2]+.022),(.014,.010,.016),(2.6 if p else 1.2,0,0),False); g((ns[0],0,ns[2]),(.012,.014,.012),(1.,0,-1.6),False)     # nose
        g((lip[0],0,lip[2]-.008),(.014,.034,.0075),(-2.6 if p else -1.6,0,0),False); g((lip[0],0,lip[2]-.029),(.014,.030,.0075),(-2.4 if p else -1.4,0,0),False)   # thinner lips
        nf=lambda a,b,r,d:[g(np.array(a)+(np.array(b)-a)*t,(r,)*3,d) for t in np.linspace(0,1,6)]
        nf((ns[0]-.020,.021,ns[2]-.002),(lip[0]-.010,.034,lip[2]-.012),.0052,(-.9 if p else -.5,-.3,0))                 # nose-to-mouth fold
        nf((eL[0]+.016,.014,eL[2]-.013),(eL[0]+.012,.034,eL[2]-.019),.0050,(-.8 if p else -.4,0,0))                    # under the eyes
        ob=np.array([b.startswith(('eye.','tongue')) for b in bones]); ey=np.zeros(len(X)); np.add.at(ey,vi,ob[B['wBone'][:len(vi)]]*B['wVal'][:len(vi)]); D*=(wn*(1-np.clip(ey,0,1)))[:,None]; X=X+D; B[k]=np.stack([X[:,1],X[:,2],X[:,0]],-1).astype(np.float32)/HU.SC
def hairmat(n,c,rough=.38):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; q=NT(m.node_tree); r=q.n('Attribute',attribute_name='tone'); q.l(q.mix(tuple(x*.45 for x in c),tuple(min(1,x*2.1) for x in c),r.outputs[2]),b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.55; b.inputs['Anisotropic'].default_value=.4; MATS[n]=m; return m
def strands(name,P,D,L,rad,m,parent,rg,curl=.2,grav=(0,0,-1),seg=4,keys=None):
    """tapered three-sided hairs. P roots, D directions, L lengths. keys: {name: root displacement}"""
    n=len(P); D=D/np.linalg.norm(D,axis=1,keepdims=True); A=np.cross(D,rg.normal(size=(n,3))); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(D,A); bend=(rg.normal(size=(n,3))*.5+np.array(grav))*curl; V=np.zeros((n,seg+1,3,3))
    rad=np.broadcast_to(np.asarray(rad,float),(n,))
    for s in range(seg+1):
        t=s/seg; c=P+(D*t+bend*t*t)*L[:,None]; r=rad*(1-.88*t)
        for j in range(3): a=2*math.pi*j/3; V[:,s,j]=c+(A*math.cos(a)+B*math.sin(a))*r[:,None]
    base=np.arange(n)[:,None]*(seg+1)*3; f=np.array([(s*3+j,s*3+(j+1)%3,(s+1)*3+(j+1)%3,(s+1)*3+j) for s in range(seg) for j in range(3)]); F=(base[:,None]+f[None]).reshape(-1,4); V=V.reshape(-1,3)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(calc_edges=True)
    k=(seg+1)*3; me.attributes.new('tone','FLOAT','POINT').data.foreach_set('value',np.repeat(rg.random(n)**1.6,k).astype(np.float32)); me.materials.append(m); o=bpy.data.objects.new(name,me); link(o,parent); out={}
    for kn,d in(keys or {}).items(): 
        if not me.shape_keys: o.shape_key_add(name='Basis')
        kb=o.shape_key_add(name=kn); kb.data.foreach_set('co',(V+np.repeat(d,k,0)).ravel()); out[kn]=kb
    return o,out
def sample(V,T,dens,rg):
    """random points on triangles T, dens = hairs per square metre at each vertex"""
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; nr=np.cross(b-a,c-a); A=np.linalg.norm(nr,axis=1)/2; n=rg.poisson(A*dens[T].mean(1)); i=np.repeat(np.arange(len(T)),n); u,v=rg.random(len(i)),rg.random(len(i)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; w=np.stack([1-u-v,u,v],1); return (V[T[i]]*w[...,None]).sum(1),nr[i]/np.maximum(np.linalg.norm(nr[i],axis=1,keepdims=True),1e-12),T[i],w
def realism(J,who='pilot',exprs=(),hair=True):
    """exprs: list of dicts returned by crew.expression(), whose shape keys the hairs must follow"""
    k,bo,ids,i=J['_i']; pil=who=='pilot'; rg=np.random.default_rng(4 if pil else 7); X,Y,W,P,TR,dz,cx=HU.build(k); Pn=P['neck']; B=HU.Z('base'); nk=J['neck']; V=Y[ids]; hn=V-Pn; bones=[str(b) for b in B['bones']]; hd=HU.ax(B['heads'][0 if k=='a' else 1].astype(float))-np.array([cx,0,dz])-Pn; H=dict(zip(bones,hd)); lip=H['oris05']
    wn=W[ids][:,2]; me=bo.data; me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',V.astype(np.float32).ravel())
    head=wn>.55; eL,eR=H['eye.L'],H['eye.R']; er=.0125; x1=hn[head][:,0].max(); f=lambda c,r:np.exp(-(((hn-c)/r)**2).sum(1)); nose=hn[head][np.argmax(hn[head][:,0])]; sd=lambda c,r:f(np.array(c),np.array(r))+f(np.array(c)*(1,-1,1),np.array(r))
    ear=(np.abs(hn[:,1])>np.abs(hn[head][:,1]).max()-.022)*head
    red=np.clip(.75*f(nose+(-.012,0,.002),np.array((.022,.018,.018)))+.55*sd((nose[0]-.035,.042,nose[2]-.002),(.03,.026,.022))+.6*ear+.45*sd((eL[0]+.012,eL[1],eL[2]-.012),(.02,.02,.007)),0,1)
    shade=np.clip(.55*sd((eL[0]+.010,eL[1]-.004,eL[2]-.014),(.022,.017,.007))+.35*sd((eL[0]+.010,eL[1],eL[2]+.012),(.02,.02,.006)),0,.8)
    # shaved shadow under the stubble
    d=hn-lip; ay=np.abs(d[:,1]); zz=d[:,2]+.0185; front=head*(hn[:,0]>eL[0]-.085); mouth=np.exp(-((zz)/.0105)**2-(ay/.031)**4)*(d[:,0]>-.035)
    jaw=sm(-.006,-.017,zz)*(1-sm(.036,.054,-zz-.10*ay))+sm(.050,.064,ay)*sm(.040,.0,zz); mus=np.exp(-((zz-.0140)/.0070)**2)*(1-sm(.027,.037,ay)); chk=1-sm(.004+.040*sm(.045,.08,ay),.022+.040*sm(.045,.08,ay),zz); brd=np.clip(np.maximum(jaw*chk,mus*1.05)*front*(1-mouth),0,1)
    shade=np.clip(shade+brd*(.34 if pil else .55),0,.9); oil=np.clip(f(nose+(-.01,0,.004),np.array((.03,.012,.02)))+.8*f(np.array((x1-.02,0,eL[2]+.045)),np.array((.03,.04,.02)))+.4*sd((nose[0]-.03,.045,eL[2]-.02),(.03,.02,.012)),0,1)
    me.color_attributes.new('zone','FLOAT_COLOR','POINT').data.foreach_set('color',np.stack([red,shade,oil,np.ones_like(red)],-1).astype(np.float32).ravel())
    me.materials[0]=skin(who,'skin_middleage_caucasian_male.jpg' if pil else 'skin_young_asian_male.jpg',(.50,.375,.285) if pil else (.60,.45,.35)); s=bo.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=2
    if not hair: return
    T=[];[T.extend([(p.vertices[0],p.vertices[a],p.vertices[a+1]) for a in range(1,len(p.vertices)-1)]) for p in me.polygons]; T=np.array(T); T=T[head[T].all(1)]
    KB={}
    for x in exprs:
        for kb in x['kb']:
            if kb.id_data==me.shape_keys: c=np.empty(len(ids)*3); kb.data.foreach_get('co',c); KB[kb.name]=(x,c.reshape(-1,3)-V)
    def reg(o,res): 
        for n,kb in res.items(): kb.value=next((q.value for q in KB[n][0]['kb']),0.); KB[n][0]['kb'].append(kb)
    foll=lambda tri,w:{n:(d_[tri]*w[...,None]).sum(1) for n,(x,d_) in KB.items()}
    blk=hairmat('hair_'+who,(.020,.013,.010) if pil else (.013,.010,.009)); down=np.array((0,0,-1.))
    # stubble
    p,nr,tri,w=sample(hn,T,brd**1.3*(520000 if pil else 1500000),rg); pr=down*.9+nr*.75+rg.normal(size=p.shape)*.30; reg(*strands('stubble',p-nr*.0004,pr,rg.uniform(.0010,.0026,len(p))*(1. if pil else 2.6),rg.uniform(.00004,.00007,len(p)),blk,nk,rg,.25,seg=2,keys=foll(tri,w)))
    # fine face fuzz catching rim light
    p,nr,tri,w=sample(hn,T,head*(hn[:,0]>eL[0]-.07)*(1-brd)*60000.*(np.abs(hn[:,2]-eL[2])>.012),rg); reg(*strands('fuzz',p,down*.8+nr*.55+rg.normal(size=p.shape)*.3,rg.uniform(.0008,.002,len(p)),.000018,hairmat('fuzz',(.30,.21,.15),.5),nk,rg,.2,seg=2,keys=foll(tri,w)))
    # brows: grow where the painted brow is
    n='eyebrows_eyebrow001' if i%2 else 'eyebrows_eyebrow006'; old=J['_px'][n]; Vb,Fb,Ub,wb,_,df,_=HU.proxy(n,k); im=bpy.data.images.load(HU.H+df,check_existing=True); wd,ht=im.size; al=np.empty(wd*ht*4,np.float32); im.pixels.foreach_get(al); al=al.reshape(ht,wd,4)[...,3]; tr=[];uv=[]
    for f_,u in zip(Fb,Ub):
        for a in range(1,len(f_)-1): tr.append((f_[0],f_[a],f_[a+1])); uv.append((u[0],u[a],u[a+1]))
    tr=np.array(tr); uv=np.array(uv); a,b,c=(Vb[tr[:,j]]-Pn for j in range(3)); nr=np.cross(b-a,c-a); A=np.linalg.norm(nr,axis=1)/2; m_=rg.poisson(A*6.5e6); q=np.repeat(np.arange(len(tr)),m_); u,v=rg.random(len(q)),rg.random(len(q)); fl=u+v>1; u[fl],v[fl]=1-u[fl],1-v[fl]; w=np.stack([1-u-v,u,v],1); p=(np.stack([a,b,c],1)[q]*w[...,None]).sum(1); t=(uv[q]*w[...,None]).sum(1); ok=al[np.clip((t[:,1]%1*ht).astype(int),0,ht-1),np.clip((t[:,0]%1*wd).astype(int),0,wd-1)]>.12+.25*rg.random(len(q)); ok&=np.cross(b-a,c-a)[q][:,0]>0
    p,w,q=p[ok],w[ok],q[ok]; p=p+np.stack([0*p[:,0],0*p[:,0],rg.normal(size=len(p))*.0017-.0006],1); sg=np.sign(p[:,1]); lat=np.clip((np.abs(p[:,1])-.012)/.04,0,1); dr=np.stack([.22+0*sg,sg*(.35+.75*lat),.95-1.25*lat],1)+rg.normal(size=p.shape)*.16
    bt=BVHTree.FromPolygons(hn.tolist(),T.tolist()); p2=[];kk=[]
    for z_ in p: h=bt.find_nearest(Vector(z_)); p2.append(tuple(h[0]-h[1]*.0003)); kk.append(h[2])
    p2=np.array(p2); tri=T[np.array(kk)]; w3=np.ones((len(p2),3))/3; reg(*strands('brow',p2,dr,rg.uniform(.0065,.0105,len(p2)),rg.uniform(.00005,.000085,len(p2)),blk,nk,rg,.22,(-.4,0,-.4),4,foll(tri,w3))); old.hide_render=True
    # lashes along the lid edge
    Lp=[];Ld=[];Ll=[];Lt=[]
    for c,s_ in((eL,1),(eR,-1)):
        for y in np.linspace(-.0145,.0150,240):
            y+=rg.normal()*.0001
            for up in(1,-1):
                if up<0 and rg.random()<.45: continue
                for z in np.arange(0,.012,.00025):
                    h=bt.ray_cast(Vector((x1+.05,c[1]+y,c[2]-.0008+up*z)),Vector((-1,0,0)))
                    if h[0] and h[0].x>c[0]+math.sqrt(max(0,.0128**2-y*y))-.0016: Lp.append(tuple(h[0]+Vector((-.0006,0,0)))); Ld.append((1.,y/.015*.75+rg.normal()*.10,up*(.30+.2*rg.random())-(.12 if up>0 else 0))); Ll.append((.0072 if up>0 else .0038)*rg.uniform(.75,1.1)); Lt.append(h[2]); break
    if Lp: Lp=np.array(Lp); reg(*strands('lash',Lp,np.array(Ld),np.array(Ll),.00006,hairmat('lashm',(.006,.005,.005)),nk,rg,.35,(0,0,1),4,foll(T[np.array(Lt)],np.ones((len(Lp),3))/3)))
    # clipped hair on the sides and back, under the cap
    hb=hn[head][:,2].max()-.050; ex=(eL[0]-.093); side=head*sm(hb+.02,hb-.0,hn[:,2])*sm(ex+.052,ex+.040,hn[:,0]+.35*np.clip(eL[2]-.005-hn[:,2],0,.05))*sm(eL[2]-.058,eL[2]-.044,hn[:,2]+.25*np.clip(ex-hn[:,0],0,.08))*(~((np.abs(hn[:,1])>.074)&(hn[:,0]>ex-.02)&(hn[:,2]<eL[2]+.022)))
    p,nr,tri,w=sample(hn,T,side*2.4e6,rg); dr=np.array((-.55,0,-.85))+nr*.42+rg.normal(size=p.shape)*.16; strands('clip',p-nr*.0005,dr,rg.uniform(.008,.017,len(p)),rg.uniform(.000045,.00008,len(p)),blk,nk,rg,.12,seg=3)
    for o in J['root'].children: 
        if o.name.startswith('hair_s'): o.hide_render=True
    # eyes: moist sclera, dark iris
    e=J['_px']['eyes_high-poly'].data.materials[0]; 
    for x in e.node_tree.nodes:
        if x.type=='TEX_IMAGE': x.image=bpy.data.images.load(HU.H+'eyes_darkbrown.png',check_existing=True)
        if x.type=='MIX': x.inputs[7].default_value=(.66,.57,.50,1)
    b=e.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.09; b.inputs['Specular IOR Level'].default_value=.28; b.inputs['Coat Weight'].default_value=0.; b.inputs['Subsurface Weight'].default_value=.1; b.inputs['Subsurface Scale'].default_value=.002; b.inputs['Subsurface Radius'].default_value=(1,.4,.3)
def fabric(m,weave=2600.,wear=.35,fold=.7):
    """upgrade a humans.cloth() material: twill weave, crease wear, sharp folds, dust"""
    if m.get('real'): return
    m['real']=1; q=NT(m.node_tree); nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=q.n('TexCoord').outputs[3]; col=b.inputs['Base Color'].links[0].from_socket; nor=b.inputs['Normal'].links[0].from_socket
    mp=q.n('Mapping'); mp.inputs[3].default_value=(1.,1.,.38); mp.inputs[2].default_value=(.35,.25,.5); q.l(tc,mp.inputs[0]); wr=q.n('TexNoise',_Scale=13.,_Detail=3.,_Roughness=.45,_Distortion=1.1); wr.noise_type='RIDGED_MULTIFRACTAL'; q.l(mp.outputs[0],wr.inputs[0]); rid=q.rng(wr.outputs[0],.1,2.2,0.,1.)
    dirt=q.n('TexNoise',_Scale=4.,_Detail=8.,_Roughness=.65); q.l(tc,dirt.inputs[0]); col=q.mix(col,(1.22,1.18,1.10),q.math('MULTIPLY',q.rng(rid,.35,1.,0.,1.),wear),'MULTIPLY'); col=q.mix(col,(.24,.20,.15),q.rng(dirt.outputs[0],.50,.78,0.,.30)); 
    w1=q.n('TexNoise',_Scale=weave/5,_Detail=1.); q.l(tc,w1.inputs[0]); w2=q.n('TexNoise',_Scale=900.,_Detail=2.); q.l(tc,w2.inputs[0]); wv=q.math('ADD',w1.outputs[0],w2.outputs[0]); col=q.mix(col,(.72,.72,.72),q.rng(wv,.4,1.4,.55,0.),'MULTIPLY'); q.l(col,b.inputs['Base Color'])
    n=nor
    for src,st,d in((rid,fold,.012),(wv,.35,.0004)): bp=q.n('Bump',_Strength=st,_Distance=d); q.l(src,bp.inputs['Height']); q.l(n,bp.inputs['Normal']); n=bp.outputs[0]
    q.l(n,b.inputs['Normal']); b.inputs['Sheen Weight'].default_value=0.; b.inputs['Specular IOR Level'].default_value=.08; b.inputs['Roughness'].default_value=.82
def cloths():
    for n,m in MATS.items():
        if n.startswith('cl_'): fabric(m)
        elif n.startswith(('captan','capbr')): fabric(m,3200.,.25,.15)
        elif n.startswith('scarf'): fabric(m,1900.,.2,.5)
