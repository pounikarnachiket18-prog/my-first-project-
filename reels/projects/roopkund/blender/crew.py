"""Pilot and co-pilot matched to the earlier reel: tan cap, green headset, olive jacket with zip, grey harness, tan scarf, tricolour sleeve band."""
from core import *; import humans as HU
from heli import tube
from mathutils.bvhtree import BVHTree
TAN=(.40,.29,.165)
def g_(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def webbing():
    if 'web' in MATS: return MATS['web']
    m=mat('web',(.10,.105,.125),.8); nt=m.node_tree; N=nt.nodes.new; b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); w=N('ShaderNodeTexWave'); w.inputs['Scale'].default_value=55; w.bands_direction='DIAGONAL'; nt.links.new(tc.outputs['Object'],w.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.002; nt.links.new(w.outputs[1],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.07,.075,.09,1); r.color_ramp.elements[1].color=(.17,.175,.20,1); nt.links.new(w.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); return m
def expr_delta(k,e):
    """Displacement of base-mesh vertices for an expression: jaw (deg), brow, lids, gaze (yaw,pitch deg)"""
    B=HU.Z('base'); X=HU.build(k)[0].copy(); X0=X.copy(); bones=[str(b) for b in B['bones']]; vi=np.repeat(np.arange(len(X)),np.diff(B['wOff'])); w=lambda n:np.bincount(vi[(bi:=B['wBone'][:len(vi)])==bones.index(n)],B['wVal'][:len(vi)][bi==bones.index(n)],len(X))
    H=dict(zip(bones,HU.ax(B['heads'][0 if k=='a' else 1].astype(float)))); W=lambda *n:sum(w(q) for q in n)
    ob=W('oculi01.L','oculi01.R'); X[:,2]+=ob*.010*e.get('brow',0); X[:,1]*=1+ob*.0*0
    X[:,2]+=W('orbicularis03.L','orbicularis03.R')*.0042*e.get('lids',0); X[:,2]-=W('orbicularis04.L','orbicularis04.R')*.0016*e.get('lids',0)
    j=e.get('jaw',0)
    if j:
        wj=np.clip(W('jaw','oris01')+.62*W('oris07.L','oris07.R')+.18*W('risorius03.L','risorius03.R'),0,1)+W(*[b for b in bones if b.startswith('tongue')]); p=H['jaw']; R=np.array(Matrix.Rotation(math.radians(j),3,'Y')); X+=np.clip(wj,0,1)[:,None]*((X-p)@R.T+p-X)
        c=W('oris03.L','oris03.R','oris07.L','oris07.R')*g_(.008,.03,np.abs(X[:,1])); X[:,1]*=1-.10*c*j/14
    yw,pt=e.get('gaze',(0,0))
    if yw or pt:
        for s in'LR':
            c=X0[np.abs(X0-H['eye.'+s]).max(1)<.02]; we=W('eye.'+s)>.5; p=H['eye.'+s]; R=np.array(Matrix.Rotation(math.radians(yw),3,'Z')@Matrix.Rotation(math.radians(pt),3,'Y')); X[we]=(X[we]-p)@R.T+p
    return X-X0
def proxy_delta(n,k,D): P=HU.Z(n); r=P['refs'].reshape(-1,3).astype(int); w=P['weights'].reshape(-1,3); return (D[r]*w[...,None]).sum(1)
def expression(J,name,e):
    """shape key 'name' on the head meshes; set its value 0..1 with set_expr"""
    k,bo,ids,i=J['_i']; D=expr_delta(k,e); out=[]
    for o,d in[(bo,D[ids])]+[(o,proxy_delta(n,k,D)) for n,o in J['_px'].items()]:
        if np.abs(d).max()<1e-6: continue
        if not o.data.shape_keys: o.shape_key_add(name='Basis')
        kb=o.shape_key_add(name=name); co=np.empty(len(o.data.vertices)*3); kb.data.foreach_get('co',co); kb.data.foreach_set('co',(co.reshape(-1,3)+d).ravel()); out.append(kb)
    lt=J['lowteeth']; j=e.get('jaw',0); return dict(kb=out,lt=lt,jaw=math.radians(j))
def set_expr(x,v,frame=None):
    for kb in x['kb']:
        kb.value=v
        if frame is not None: kb.keyframe_insert('value',frame=frame)
    if x['jaw']:
        x['lt'].rotation_euler=(0,x['jaw']*v,0)
        if frame is not None: x['lt'].keyframe_insert('rotation_euler',frame=frame)
def crew(who='pilot',headset=True):
    import real; real.sculpt()
    pil=who=='pilot'; HU._n[0]=1 if pil else 2; before=set(bpy.data.objects)
    J=HU.person(color=(.115,.145,.066) if pil else (.10,.12,.062),head='none',outfit='outfit_male_casualsuit01',name=who); new=[o for o in bpy.data.objects if o not in before]
    k,bo,ids,i=J['_i']; _,Y,W,P,TR,dz,cx=HU.build(k); J['_px']={'eyebrows_eyebrow001' if i%2 else 'eyebrows_eyebrow006':next(o for o in new if o.name.startswith('eyebro')),'eyes_high-poly':next(o for o in new if o.name.startswith('eyes_h'))}
    em=J['_px']['eyes_high-poly'].data.materials[0]; em.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.10; em.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.35
    for n in em.node_tree.nodes:
        if n.type=='MIX': n.inputs[7].default_value=(1.25,1.0,.80,1)
    V,F,_,w,_,_,_=HU.proxy('outfit_male_casualsuit01',k); tris=[tuple(map(int,f)) for f in F]; T=BVHTree.FromPolygons(V.tolist(),tris); nk,ch=J['neck'],J['chest']; Pn,Pc=P['neck'],P['chest']
    # -------- head metrics (neck space)
    B=HU.Z('base'); hv=Y[(B['regions']==0)&(W[:,2]>.9)]-Pn; cz=hv[:,2].max(); cr=hv[hv[:,2]>cz-.10]; x0,x1=hv[:,0].min(),cr[:,0].max(); cxh=(x0+x1)/2; rx=(x1-x0)/2; ry=cr[:,1].max()
    tan=HU.cloth('captan',TAN,None,None,.10) if pil else HU.cloth('capbr',(.235,.175,.105),None,None,.10); seam=mat('seam',(.17,.115,.06),.9); hb=cz-.066   # cap band height
    import bmesh
    for o in new:
        if o.name.startswith('hair_s'):
            bm=bmesh.new(); bm.from_mesh(o.data); lim=cxh+rx*.30+Pn[0]; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().x>lim or f.calc_center_median().z>cz-.02+Pn[2]],context='FACES'); bm.to_mesh(o.data); bm.free()
    for o in new:
        if o.name.startswith('alsuit'):   # open the shirt collar under the scarf
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (q_:=f.calc_center_median()).z>Pn[2]-.062 and math.hypot(q_.x-Pn[0]+.0,q_.y)<.118],context='FACES'); bm.to_mesh(o.data); bm.free()
    # cap: tall six-panel crown plus long curved brim
    a,b,h=rx+.0125,ry+.0125,.092; N=60;R=16; pr=lambda t:(1-t**2.7)**(1/2.7); V2=[];F2=[]
    pt=lambda t,an,o=0.:(cxh-.004+(a+o)*pr(t)*math.cos(an)+.010*t*math.cos(an),(b+o)*pr(t)*math.sin(an),hb+(h+o)*t+.012*math.cos(an)*t*(1-t))
    for r in range(R+1):
        for j in range(N): V2.append(pt(r/R,2*math.pi*j/N))
    F2=[(r*N+j,r*N+(j+1)%N,(r+1)*N+(j+1)%N,(r+1)*N+j) for r in range(R) for j in range(N)]; o=mesh('cap',V2,F2,tan,nk); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.005; s.offset=0
    for q in range(6): tube('seam',[pt(t,q*math.pi/3+.52,.0022) for t in np.linspace(.03,.985,14)],.0011,seam,nk,5)
    tube('band',[pt(.035,t,.001) for t in np.linspace(0,2*math.pi,50,endpoint=False)],.0016,seam,nk,5,True); V2=[];n=28;m_=9
    for i_ in range(n+1):
        an=(i_/n-.5)*2*1.12
        for j in range(m_+1): q=j/m_; L=.078*max(0,math.cos(an*1.40))**.55; x,y,z=pt(0.0,an); V2.append((x+L*q*math.cos(an*.35),y+L*q*math.sin(an*.35)*.55,z+.004-.020*q*q*(1-.2*abs(an))-.026*(an/1.12)**2*(.35+.65*q)))
    o=mesh('brim',V2,[(i_*(m_+1)+j,(i_+1)*(m_+1)+j,(i_+1)*(m_+1)+j+1,i_*(m_+1)+j+1) for i_ in range(n) for j in range(m_)],tan,nk); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.004
    # -------- headset (separable: shot 1 carries it by hand first)
    hs=empty('headset',nk); J['headset']=hs; gr=mat('cupg',(.055,.115,.060),.28,coat=.5); bl=mat('hsblk',(.012,.012,.013),.42); ez=cz-.140; ex=cxh-.010; ey=ry+.010
    for sg in(1,-1):
        for r_,d,mt in((.040,.018,bl),(.035,.032,gr)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1); o=bpy.context.object; o.name='cup'; o.data.materials.append(mt); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.parent=hs; o.location=(ex,sg*(ey+(.006 if mt is bl else .018)),ez); o.scale=(r_*.86,d*.75,r_*1.12)
        for dx in(-.012,.012): cyl('wire',(ex+dx,sg*(ey+.028),ez+.02),(ex+dx*.6,sg*(ey+.020),ez+.105),.0018,.0018,mat('steel',(.42,.42,.40),.35,.9),hs,6)
    arc=[(ex,(ey+.014)*math.cos(t),ez+.095+(cz-ez-.095+.030)*math.sin(t)**.85) for t in np.linspace(.0,math.pi,26)]; tube('hband',arc,.0070,bl,hs,10); tube('hband2',[(p[0]+.008,p[1],p[2]) for p in arc],.007,bl,hs,10)
    mx=x1+.030; tube('boom',[(ex+.01,ey+.036,ez-.022),(ex+.035,ey+.038,ez-.040),(ex+.070,ey+.022,ez-.058),(mx-.03,.055,ez-.070),(mx-.012,.036,ez-.073)],.0032,bl,hs,8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); o=bpy.context.object; o.data.materials.append(mat('foam',(.010,.010,.011),.95)); o.parent=hs; o.location=(mx-.005,.026,ez-.073); o.scale=(.011,.015,.011)
    # -------- teeth
    tw=mat('teeth',(.78,.74,.66),.25); lt=empty('lowteeth',nk); jh=HU.ax(B['heads'][0 if k=='a' else 1].astype(float))[[str(q) for q in B['bones']].index('jaw')]-np.array([cx,0,dz])-Pn; lt.location=tuple(jh); J['lowteeth']=lt
    lip=HU.ax(B['heads'][0 if k=='a' else 1].astype(float))[[str(q) for q in B['bones']].index('oris05')]-np.array([cx,0,dz])-Pn
    for up,par,of in((True,nk,np.zeros(3)),(False,lt,jh)):
        for q in range(-5,6):
            t=q*.21; x=lip[0]-.0165-.030*(1-math.cos(t)); y=.0285*math.sin(t); z=lip[2]-(.0150 if up else .0262); wd=.0062 if abs(q)>1 or not up else .0078
            box('tooth',tuple(np.array((x,y,z))-of),(.005,wd,.0095),tw,par,.0016,(0,0,t*.9))
    # -------- stubble / beard painted on the skin
    ca=bo.data.color_attributes['beard']; f=Y[ids]-Pn-lip; front_=(W[ids][:,2]>.55)*(Y[ids][:,0]-Pn[0]>cxh-.035); ay=np.abs(f[:,1]); zz=f[:,2]+.0185; mouth=np.exp(-((zz+.0)/.0095)**2-(ay/.030)**4)*(f[:,0]>-.035)
    jaw_=g_(-.004,-.016,zz)*(1-g_(.040,.058,-zz-.10*ay))+g_(.055,.068,ay)*g_(.035,.0,zz); mus=np.exp(-((zz-.0135)/.0062)**2)*(1-g_(.026,.036,ay))*(f[:,0]>-.03); chk=1-g_(.012+.030*g_(.04,.07,ay),.030+.030*g_(.04,.07,ay),zz)
    nz=np.random.default_rng(3).uniform(.8,1.,len(ids)); amt=np.clip(np.maximum(jaw_*chk,mus*1.1)*front_*(1-mouth)*(.30 if pil else .86)*nz,0,.92); t=np.array((.9,1.,1.06)); ca.data.foreach_set('color',np.concatenate([1-amt[:,None]*t/1.06,np.ones((len(ids),1))],1).astype(np.float32).ravel())
    # -------- scarf
    sc=HU.cloth('scarf'+('' if pil else '2'),(.36,.28,.175) if pil else (.22,.23,.21),None,None,1.2); zt=P['neck'][2]; V2=[];F2=[];n=72;m_=14; rg=np.random.default_rng(5 if pil else 9); nx=(P['neck'][0]+P['chest'][0]*.0)-.004; phs=rg.uniform(0,6.28,6)
    for i_ in range(n):
        an=2*math.pi*i_/n; f=math.cos(an)
        for j in range(m_+1):
            q=j/m_; rr=.066+.052*q+.012*math.sin(q*math.pi*2.2+phs[0]+.7*math.sin(an*2))+.006*math.sin(an*5+q*7+phs[1]); z=zt-.014-.070*q-.030*max(0,f)*q-.012*max(0,f)+.006*math.sin(an*3+phs[2]+q*4); V2.append((nx+.012+rr*f*1.06,rr*math.sin(an)*(1.04+.18*q),z))
    F2=[(i_*(m_+1)+j,((i_+1)%n)*(m_+1)+j,((i_+1)%n)*(m_+1)+j+1,i_*(m_+1)+j+1) for i_ in range(n) for j in range(m_)]; o=mesh('scarf',np.array(V2)-Pc,F2,sc,ch); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.007; s=o.modifiers.new('u','SUBSURF'); s.levels=s.render_levels=1
    # -------- ribbons laid on the jacket
    def front(y,z,off=.004): h=T.ray_cast(Vector((.6,y,z)),Vector((-1,0,0))); return (h[0]+Vector((off,0,0))) if h[0] else None
    def topd(x,y,off=.006): h=T.ray_cast(Vector((x,y,2.2)),Vector((0,0,-1))); return (h[0]+Vector((0,0,off))) if h[0] else None
    def ribbon(nm,L,wd,m,th=.004):
        L=[p for p in L if p is not None]; q=np.array([tuple(p) for p in L]); 
        for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        V=[];d=np.gradient(q,axis=0); 
        for p,t in zip(q,d):
            t=t/np.linalg.norm(t); lat=np.array([0,1.,0]); lat=lat-t*lat.dot(t); lat/=np.linalg.norm(lat); V+=[p-lat*wd/2,p,p+lat*wd/2]
        F=[(3*i+a,3*i+a+1,3*i+a+4,3*i+a+3) for i in range(len(q)-1) for a in(0,1)]; o=mesh(nm,np.array(V)-Pc,F,m,ch); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=0; return q
    wb=webbing(); stl=mat('buckle',(.30,.30,.31),.28,.9); zs=P['shL'][2]; hz=.93+.10
    zp=[front(0,z,.003) for z in np.linspace(zs-.045,hz,30)]; q=ribbon('ziptape',zp,.026,mat('ziptape',(.012,.013,.010),.8),.003); wh=mat('ziptooth',(.72,.72,.68),.35)
    d=0; 
    for a_,b_ in zip(q[:-1],q[1:]):
        for u in(.0,.5): p=a_+(b_-a_)*u-Pc; box('zt',tuple(p+(.003,0,0)),(.003,.014,.0036),wh,ch)
    for sg in(1,-1):
        c0=Vector((P['neck'][0]-.015,sg*.090,zs-.075)); L=[]
        for an in np.linspace(125,8,22):
            d=Vector((math.cos(math.radians(an)),0,math.sin(math.radians(an)))); h=T.ray_cast(c0+d*.45,-d); L.append(h[0]+d*.017 if h[0] else None)
        L+=[front(sg*.088,z,.008) for z in np.linspace(zs-.09,hz+.02,24)]; q=ribbon('strap',L,.043,wb,.005)
        for z in(zs-.17,hz+.09):
            p=q[np.argmin(np.abs(q[:,2]-z)+(q[:,0]<P['neck'][0]+.02))]-Pc; [box('bk',tuple(p+(.006,0,dz_)),(.008,.054,.007),stl,ch,.002) for dz_ in(-.014,0,.014)]; [box('bk',tuple(p+(.006,s2*.025,0)),(.008,.006,.034),stl,ch,.002) for s2 in(1,-1)]
    L=[front(y,hz+.115,.006) for y in np.linspace(-.10,.10,15)]; L=[np.array(p) for p in L if p is not None]; V2=[];[V2.extend([p-Pc+(0,0,-.018),p-Pc+(0,0,.018)]) for p in L]; o=mesh('cstrap',V2,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(L)-1)],wb,ch); o.modifiers.new('s','SOLIDIFY').thickness=.005
    box('cb',tuple(L[len(L)//2]-Pc+(.010,0,0)),(.014,.056,.046),stl,ch,.005); box('cbi',tuple(L[len(L)//2]-Pc+(.016,0,0)),(.008,.034,.026),mat('hsblk'),ch,.003)
    # -------- tricolour band on the left sleeve, diagonal as before
    for sd in(('L',1),):
        sh=np.array(P['sh'+sd[0]]); el=np.array(P['el'+sd[0]]); d=(el-sh)/np.linalg.norm(el-sh); u=np.cross(d,(0,1,0)); u/=np.linalg.norm(u); v=np.cross(d,u); n=44
        for bi,(cl,nm) in enumerate((((.95,.24,.02),'saf'),((.80,.80,.77),'whb'),((.02,.24,.05),'grn'))):
            V2=[]
            for i_ in range(n):
                an=2*math.pi*i_/n; r_=u*math.cos(an)+v*math.sin(an)
                for e_ in(0,.5,1):
                    c=sh+d*(.118+.026*(bi+e_)-.028*r_[1]*sd[1]-.012*r_[0]); hit=T.ray_cast(Vector(c+r_*.16),Vector(-r_)); rr=(np.array(hit[0])-c).dot(r_) if hit[0] and hit[3]<.15 else .055; V2.append(c+r_*(min(rr,.085)+.0075)-sh)
            mesh('tri',V2,[(i_*3+a_,((i_+1)%n)*3+a_,((i_+1)%n)*3+a_+1,i_*3+a_+1) for i_ in range(n) for a_ in(0,1)],mat(nm,cl,.8),J['sh'+sd[0]])
    if not headset: [setattr(o,'hide_render',True) for o in group_children(hs)]
    return J
def rot(J,**k):
    for n,a in k.items(): J[n].rotation_euler=[math.radians(q) for q in a]
def sit(J,look_=(0,0,0),arms=True):
    rot(J,hpL=(4,-82,0),hpR=(-4,-82,0),knL=(0,62,0),knR=(0,62,0),anL=(0,12,0),anR=(0,12,0),chest=(0,2,0),neck=look_)
    if arms: rot(J,shL=(6,-34,0),elL=(0,-48,-8),shR=(-6,-34,0),elR=(0,-48,8))
