"""The four characters of 'Tulsi Ko Paani De Diya'."""
from chars import *
G=(.62,.42,.14); BLACK=(.012,.009,.008)
def trim_hair(ch, keep):
    """Delete hair vertices that fail keep(co), e.g. to drop a ponytail before adding a bun or braid."""
    import bmesh
    o=ch['hair']; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.co)],context='VERTS'); bm.to_mesh(o.data); bm.free()
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
def hands(ch, mehndi=True, nail=None):
    """Henna pattern and nail colour, laid out along each hand so they move with the skin."""
    from pose import hand_rest
    b=ch['body']; B=ch['rig'].data.bones; co=keys_np(b.data.shape_keys.key_blocks[0]); vg={g.index:g.name for g in b.vertex_groups}; uv=np.zeros((len(co),3)); mk=np.zeros(len(co)); nl=np.zeros(len(co))
    for s in 'LR':
        H=np.array(hand_rest(ch,s)); w=np.array(B['wrist.'+s].head_local); q=(co-w)@H; x=(co[:,0]>0)==(s=='L')
        ok=x&(q[:,0]>-.06)&(np.abs(q[:,2])<.09)&(np.abs(q[:,1])<.09)&(np.abs(co[:,0])>abs(w[0])-.07); uv[ok,0]=(q[ok,0]+.05)/.24; uv[ok,1]=q[ok,2]/.1+.5; mk[ok]=1
    for v in b.data.vertices:
        if any(vg[g.group]=='fingernails' and g.weight>.5 for g in v.groups): nl[v.index]=1
    a=b.data.attributes.new('mh','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',uv.ravel()); a=b.data.attributes.new('mhm','FLOAT','POINT'); a.data.foreach_set('value',mk); a=b.data.attributes.new('nail','FLOAT','POINT'); a.data.foreach_set('value',nl)
    nt=b.data.materials[0].node_tree; L=nt.links.new; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); src=p.inputs['Base Color'].links[0].from_socket
    def at(n): x=nt.nodes.new('ShaderNodeAttribute'); x.attribute_name=n; return x
    def mul(x,y):
        m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; L(x,m.inputs[0])
        if isinstance(y,float): m.inputs[1].default_value=y
        else: L(y,m.inputs[1])
        return m.outputs[0]
    def mix(f,a,col):
        m=nt.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; L(f,m.inputs[0]); L(a,m.inputs[6]); m.inputs[7].default_value=(*col,1); return m.outputs[2]
    if mehndi:
        t=img(nt,TEX+'/mehndi.png',True); t.extension='CLIP'; L(at('mh').outputs['Vector'],t.inputs[0]); src=mix(mul(mul(t.outputs[0],at('mhm').outputs['Fac']),.86),src,(.075,.014,.006))
    if nail:
        f=at('nail').outputs['Fac']; src=mix(f,src,nail); r=nt.nodes.new('ShaderNodeMix'); L(f,r.inputs[0]); r.inputs[2].default_value=.46; r.inputs[3].default_value=.12; L(r.outputs[0],p.inputs['Roughness'])
    L(src,p.inputs['Base Color'])
def ring(ch,side,finger,mat,stone=None,r=.0079):
    a=ch['rig'].data.bones[f'finger{finger}-1.{side}']; h,t=a.head_local,a.tail_local; ax=(t-h).normalized(); p=h.lerp(t,.62)
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.0012,major_segments=28,minor_segments=8); o=bpy.context.object; o.name='ring'; o.data.transform(Matrix.Translation(p)@ax.to_track_quat('Z','Y').to_matrix().to_4x4()); o.data.materials.append(mat); bind(o,ch['body'],ch['rig'],a.name)
    if stone:
        from pose import hand_rest
        n=-Vector(hand_rest(ch,side).col[1]); bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=.0033); q=bpy.context.object; q.data.transform(Matrix.Translation(p+n*r)); q.data.materials.append(stone); bind(q,ch['body'],ch['rig'],a.name)
def jhumka(ch,mat,bead,big=1.):
    """Bell earrings hanging off each ear lobe."""
    b=ch['body']; co=keys_np(b.data.shape_keys.key_blocks[0]); e=ch['k']['eye']; nz=ch['k']['nose'].z
    sel=co[(np.abs(co[:,0])>.055)&(co[:,2]>nz-.03)&(co[:,2]<e.z+.03)&(co[:,1]>e.y+.05)&(co[:,1]<e.y+.13)]; ears=sel[np.abs(sel[:,0])>np.abs(sel[:,0]).max()-.016]; lz=ears[:,2].min(); lobe=np.abs(ears[ears[:,2]<lz+.008]*[1,0,0]).mean(0)+(ears[ears[:,2]<lz+.008]*[0,1,1]).mean(0)
    for s in (1,-1):
        c=Vector((s*abs(lobe[0])-s*.001,lobe[1]-.003,lobe[2]+.003)); pr=[(0,.004),(.003,.003),(.0035,0),(.002,-.003),(.0016,-.006),(.005,-.008),(.0088,-.013),(.0104,-.019),(.0104,-.021),(.0085,-.02),(0,-.014)]; pr=[(r*big,z*big) for r,z in pr]; S=22
        V=[c+Vector((r*math.cos(2*math.pi*k/S),r*math.sin(2*math.pi*k/S),z)) for r,z in pr for k in range(S)]; F=[[i*S+k,(i+1)*S+k,(i+1)*S+(k+1)%S,i*S+(k+1)%S] for i in range(len(pr)-1) for k in range(S)]
        o=mesh_obj('jhumka',V,F,mat); bind(o,b,ch['rig'],'head'); parts=[]
        for k in range(11): a=2*math.pi*k/11; q=c+Vector((math.cos(a)*.0098*big,math.sin(a)*.0098*big,-.0232*big)); parts.append(tube([q+Vector((0,0,.0015)),q,q-Vector((0,0,.0015))],[.0006,.0017,.0006],6))
        bind(mesh_obj('jb',*merge(parts),bead),b,ch['rig'],'head')
def necklace(ch,mat,drop,off=.008,n=70,r=.0032,zoff=0):
    """String of evenly spaced beads resting on the neck and chest."""
    bvh=surf(ch); h=head(ch); P=[]
    for i in range(72):
        a=2*math.pi*i/72; fr=.5+.5*math.cos(a); x=math.sin(a)*(.062+.02*(1-abs(math.cos(a)))); z=h.z-.03+zoff-drop*max(0,math.cos(a))**1.3+.022*max(0,-math.cos(a)); hit,nr,_,_=bvh.find_nearest(Vector((x,-.02-.1*math.cos(a),z))); P.append(hit+nr*off)
    for _ in range(6): P=[(P[i-1]+P[i]*2+P[(i+1)%72])/4 for i in range(72)]
    for i,p in enumerate(P):
        hit,nr,_,_=bvh.find_nearest(p); d=(p-hit).dot(nr)
        if d<off: P[i]=p+nr*(off-d)
    Q=P+[P[0]]; L=[0]
    for a,b in zip(Q,Q[1:]): L.append(L[-1]+(b-a).length)
    m=int(L[-1]/(r*2.15)); parts=[]; k=0
    for i in range(m):
        s=L[-1]*i/m
        while L[k+1]<s: k+=1
        p=Q[k].lerp(Q[k+1],(s-L[k])/(L[k+1]-L[k])); parts.append(tube([p+Vector((0,0,u*r)) for u in (-.95,-.55,0,.55,.95)],[r*.3,r*.84,r,r*.84,r*.3],8))
    o=mesh_obj('mala',*merge(parts),mat); bind(o,ch['body'],ch['rig'],skip=('upperarm','shoulder')); return o
def head(ch): return ch['rig'].data.bones['head'].head_local.copy()
def ananya():
    c=make('Ananya',dict(gender=0.,age=.45,muscle=.42,weight=.44,height=.45,cupsize=.4,race=dict(asian=.12,caucasian=.74,african=.14)),
      {'eyes/*-eye-scale-incr':.7,'eyes/*-eye-height2-incr':.3,'head/head-oval':.6,'mouth/mouth-upperlip-volume-incr':.2,'mouth/mouth-lowerlip-volume-incr':.25},'in_young_f','ponytail01',brow='eyebrow009',
      hair_args=dict(color=(.16,.13,.13),rough=.33),tint=(1.0,.97,.93))
    h=head(c); R=c['rig'].data.bones; sh=R['upperarm01.L'].head_local; b,r=c['body'],c['rig']
    k=cloth_mat('kurta',(.022,.04,.17),(.72,.62,.42),scale=36,neck=(h.z-.045,.085,.1),trim=G,thr=.15,zmin=.42)
    extract(b,'kurta',lambda g,p:'helper-tights' in g and p[2]>.72 and abs(p[0])<R['lowerarm01.L'].head_local.x+.06,k,r,offset=.009,smooth=6,wrinkle=.008)
    extract(b,'kurtaskirt',lambda g,p:'helper-skirt' in g,k,r,offset=.012,wrinkle=.01)
    extract(b,'churidar',lambda g,p:'helper-tights' in g and p[2]<.78 and p[2]>.07,cloth_mat('chu',(.6,.56,.47)),r,offset=.004)
    dm=border_mat('dupatta',(.72,.68,.6),(.05,.08,.28),.17,.012,motif=(.1,.14,.4),scale=16,rough=.7)
    z=sh.z
    drape(c,'dupatta',[(-.155,-.13,z-.30,1),(-.135,-.14,z-.12,.95),(-.105,-.09,z+.0,.7),(-.082,.0,z+.055,.55),(-.03,.07,z+.07,.5),(.03,.07,z+.07,.5),(.082,.0,z+.055,.55),(.105,-.09,z+.0,.7),(.135,-.14,z-.12,.95),(.155,-.13,z-.30,1)],.17,dm,off=.02,pleats=4,amp=.007,n=80)
    hc=h+Vector((0,-.02,.07)); c['hair'].data.transform(Matrix.Translation(hc+Vector((0,-.0065,-.0075)))@Matrix.Diagonal((1.055,1.05,1.07,1))@Matrix.Translation(-hc))
    hs=hair_solid((.012,.009,.009)); trim_hair(c,lambda p:not(p.z<h.z+.02 and p.y>.03))
    br=braid([(.0,.085,h.z+.07),(.03,.1,h.z+.0),(.075,.06,h.z-.07),(.1,-.045,z+.06),(.09,-.16,z-.05),(.085,-.2,z-.17),(.09,-.19,z-.33)],.018,hs); bind(br,b,r)
    c['k']=k=marks(c); gold=simple_mat('gold',(.85,.55,.18),.2,1); hands(c,True,(.16,.006,.012)); jhumka(c,gold,simple_mat('pearl',(.75,.7,.6),.2),1.15); ring(c,'R',4,gold,simple_mat('ruby',(.35,.005,.02),.05)); ring(c,'L',4,gold)
    rg,gg=simple_mat('glassred',(.28,.006,.014),.07),simple_mat('glassgreen',(.0,.14,.05),.07)
    for s in 'LR': bangles(c,s,[gold,rg,rg,gg,rg,rg],count=9,r=.0285,gap=.0062,thick=.0021)
    dot(c,0,k['eye'].z+.024,.0034,simple_mat('bindi',(.01,.004,.006),.35)); dot(c,.0145,k['nose'].z+.003,.002,simple_mat('stud',(.9,.7,.35),.2,1),flat=.8)
    return c
def aaji():
    c=make('Aaji',dict(gender=0.,age=.93,muscle=.35,weight=.58,height=.34,cupsize=.5,race=dict(asian=.12,caucasian=.74,african=.14)),
      {'eyes/*-eye-scale-incr':.45,'eyes/*-eye-bag-incr':.4,'cheek/*-cheek-volume-decr':.25,'head/head-round':.3},'in_old_f','ponytail01',brow='eyebrow005',hair_args=dict(grey=1.9,rough=.45,brow=(.16,.14,.13)))
    h=head(c); R=c['rig'].data.bones; sh=R['upperarm01.L'].head_local; b,r=c['body'],c['rig']; z=sh.z
    bl=cloth_mat('blouse',(.1,.012,.022),neck=(h.z-.035,.1,.085),trim=G)
    ex=(R['upperarm01.L'].head_local.x+R['lowerarm01.L'].head_local.x)/2+.03
    extract(b,'blouse',lambda g,p:'helper-tights' in g and p[2]>.8 and abs(p[0])<ex,bl,r,offset=.006,smooth=5,wrinkle=.005)
    sm=border_mat('saree',(.012,.085,.045),(.2,.015,.03),.3,.03,motif=(.6,.42,.12),scale=24)
    lo=cloth_mat('sareelow',(.012,.085,.045),(.6,.42,.12),scale=24,hem=(.08,.06,(.2,.015,.03)))
    extract(b,'sareelow',lambda g,p:'helper-skirt' in g,lo,r,offset=.016,wrinkle=.012)
    extract(b,'sareeleg',lambda g,p:'helper-tights' in g and .03<p[2]<.95 and abs(p[0])<.25,lo,r,offset=.012,smooth=8)
    drape(c,'pallu',[(-.16,-.06,z-.42,1.1),(-.08,-.17,z-.3,1.1),(.02,-.2,z-.17,.95),(.08,-.15,z-.03,.66),(.1,-.03,z+.055,.5),(.105,.08,z+.0,.6),(.1,.15,z-.18,.8),(.09,.17,z-.42,.9)],.3,sm,off=.018,pleats=5,amp=.009,n=70,m=54)
    gm=hair_solid((.42,.4,.38),.5); trim_hair(c,lambda p:not(p.z<h.z+.02 and p.y>.03))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.043,location=(0,0,0)); o=bpy.context.object; o.data.transform(Matrix.Translation((0,.118,h.z+.085))@Matrix.Diagonal((1,.75,1,1))); o.data.materials.append(gm); o.name='bun'
    for p in o.data.polygons: p.use_smooth=True
    bind(o,b,r,'head')
    fl=[]
    for i in range(46):
        a=2*math.pi*i/46; q=Vector((math.cos(a)*.05,.1+.006*math.sin(i*2.3),h.z+.085+math.sin(a)*.05)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.0062,location=q); fl.append(bpy.context.object)
    wm=simple_mat('gajra',(.8,.78,.68),.7)
    for f in fl:
        f.data.transform(f.matrix_world); f.matrix_world=Matrix(); f.data.materials.append(wm); bind(f,b,r,'head')
    c['k']=k=marks(c); gold=simple_mat('gold',(.85,.55,.18),.2,1); pearl=simple_mat('pearl',(.75,.7,.6),.2); hands(c,False); jhumka(c,gold,pearl,.8); ring(c,'R',4,gold); necklace(c,gold,.045,off=.013,r=.0036); necklace(c,simple_mat('mblack',(.008,.007,.007),.2),.09,off=.015,r=.0026)
    dot(c,0,k['eye'].z+.026,.0062,simple_mat('kumkum',(.3,.005,.012),.5),flat=.2)
    dot(c,.016,k['nose'].z+.002,.0027,simple_mat('nath',(.9,.62,.25),.2,1),flat=.8)
    gr=simple_mat('bgreen',(.0,.16,.05),.12); go=simple_mat('bgold',(.85,.55,.18),.2,1)
    for s in 'LR': bangles(c,s,[go,gr,gr,gr,gr],count=7)
    return c
def moustache(ch, mat, h, seed=3):
    import random; rn=random.Random(seed); bvh=surf(ch); parts=[]
    lip=ch['rig'].data.bones['oris05'].tail_local if 'oris05' in ch['rig'].data.bones else h
    zc=ch['mz']
    for i in range(420):
        x=rn.uniform(-.031,.031); z=zc+rn.uniform(-.0035,.0045)-abs(x)*.16; hit,nr,_,_=bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
        if not hit: continue
        d=Vector((.55*(1 if x>0 else -1)*min(1,abs(x)/.008),-.25,-1)).normalized(); L=rn.uniform(.007,.011); p=hit+nr*.0005
        parts.append(tube([p,p+d*L*.5+nr*.0028,p+d*L+nr*.0022],[.0007,.0006,.0002],4))
    o=mesh_obj('moustache',*merge(parts),mat); bind(o,ch['body'],ch['rig'],'head'); return o
def glasses(ch,h,ez,ex=.032,y=-.13):
    bm=simple_mat('frame',(.01,.01,.01),.25); parts=[]
    for s in (1,-1):
        pts=[Vector((s*ex+math.cos(a)*.0235*(1+.12*abs(math.cos(a))),y-.004*math.cos(a*2),ez+math.copysign(abs(math.sin(a))**.8,math.sin(a))*.0175)) for a in (2*math.pi*k/28 for k in range(29))]
        parts.append(tube(pts,.0016,8)); parts.append(tube(spline([(s*(ex+.026),y+.002,ez+.006),(s*.072,y+.03,ez+.006),(s*.077,-.03,ez+.004),(s*.076,.0,ez-.006)],14),.0015,6))
    parts.append(tube([(-ex+.025,y-.003,ez+.004),(0,y-.007,ez+.007),(ex-.025,y-.003,ez+.004)],.0015,6))
    o=mesh_obj('glasses',*merge(parts),bm); bind(o,ch['body'],ch['rig'],'head'); return o
def vinayak():
    c=make('Vinayak',dict(gender=1.,age=.76,muscle=.45,weight=.62,height=.5,race=dict(asian=.1,caucasian=.74,african=.16)),
      {'eyes/*-eye-scale-incr':.3,'eyes/*-eye-bag-incr':.3,'nose/nose-hump-incr':.25,'head/head-fat-incr':.25},'in_mid_m','short04',brow='eyebrow012',hair_args=dict(grey=4.5,rough=.5,brow=(.05,.045,.04)))
    h=head(c); R=c['rig'].data.bones; b,r=c['body'],c['rig']; c['mz']=marks(c)['philtrum'].z-.001
    ku=cloth_mat('kurtaM',(.6,.52,.38),neck=(h.z-.05,.07,.03),trim=(.5,.42,.3),placket=(h.z-.08,h.z-.3),folds=.5,zmin=.46)
    extract(b,'kurtaM',lambda g,p:'helper-tights' in g and p[2]>.7 and abs(p[0])<R['wrist.L'].head_local.x-.02,ku,r,offset=.011,smooth=8,wrinkle=.01)
    extract(b,'kurtaMs',lambda g,p:'helper-skirt' in g and p[2]<.9,ku,r,offset=.009,wrinkle=.012)
    extract(b,'pyjama',lambda g,p:'helper-tights' in g and p[2]<.8 and p[2]>.06,cloth_mat('pyj',(.55,.5,.42)),r,offset=.014,smooth=4)
    wa=cloth_mat('waistcoat',(.085,.04,.022),neck=(h.z-.055,.1,.03),opening=(.085,.98*h.z-.33,h.z-.07),stripes=((.03,.015,.01),55),rough=.8,folds=.3)
    sx=R['upperarm01.L'].head_local.x
    extract(b,'waistcoat',lambda g,p:'helper-tights' in g and p[2]>.84 and abs(p[0])<sx+.012,wa,r,offset=.027,smooth=10,thick=.004)
    moustache(c,simple_mat('mou',(.2,.19,.18),.6),h)
    ey=R['eye.L'].head_local; glasses(c,h,ey.z+.001,ex=ey.x,y=min(v.co.y for v in c['eyes'].data.vertices)-.019)
    return c
def outfit(ch, name, tint=(1,1,1), rough=.8, sat=1.):
    """One of the ready-made textured outfits, recoloured."""
    d=f'{MH}/clothes/{name}'; o=HS.add_mhclo_asset(f'{d}/{name}.mhclo',ch['body'],asset_type='Clothes',subdiv_levels=1,material_type='NONE')
    m,nt,b=node_mat(name); L=nt.links.new; t=img(nt,f'{d}/{name}_diffuse.png'); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L(t.outputs[0],hs.inputs['Color'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); L(hs.outputs[0],mx.inputs[6]); L(mx.outputs[2],b.inputs['Base Color']); L(t.outputs[1],b.inputs['Alpha'])
    n=img(nt,f'{d}/{name}_normal.png',True); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=1.4; L(n.outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.3
    o.data.materials.clear(); o.data.materials.append(m); return o
def gamcha_mat(c1=(.13,.012,.012),c2=(.25,.2,.145)):
    """Worn red checked cotton; rest.x / rest.z run along the cloth."""
    m=cloth_mat('gamcha',c1,rough=.92,folds=.5); nt=m.node_tree; L=nt.links.new; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color'].links[0].from_socket
    at=next(n for n in nt.nodes if n.type=='ATTRIBUTE'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'],sp.inputs[0]); f=None
    for k in (0,2):
        a=nt.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=62; L(sp.outputs[k],a.inputs[0]); q=nt.nodes.new('ShaderNodeMath'); q.operation='FLOORED_MODULO'; q.inputs[1].default_value=1; L(a.outputs[0],q.inputs[0])
        g=nt.nodes.new('ShaderNodeMath'); g.operation='LESS_THAN'; g.inputs[1].default_value=.42; L(q.outputs[0],g.inputs[0])
        if f is None: f=g.outputs[0]
        else: s=nt.nodes.new('ShaderNodeMath'); s.operation='ADD'; L(f,s.inputs[0]); L(g.outputs[0],s.inputs[1]); s2=nt.nodes.new('ShaderNodeMath'); s2.operation='MULTIPLY'; s2.inputs[1].default_value=.42; L(s.outputs[0],s2.inputs[0]); f=s2.outputs[0]
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L(f,mx.inputs[0]); L(src,mx.inputs[6]); mx.inputs[7].default_value=(*c2,1); L(mx.outputs[2],b.inputs['Base Color']); return m
def stubble(ch,mat,n=15000,seed=5):
    import random; rn=random.Random(seed); bvh=surf(ch); k=ch['k']; ph=k['philtrum']; e=k['eye']; parts=[]
    cy=e.y+.075
    for i in range(n):
        a=rn.uniform(-1.5,1.5); z=rn.uniform(ph.z-.078,ph.z+.02); d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,cy,z)); hit,nr,_,_=bvh.ray_cast(o+d*.3,-d)
        if not hit: continue
        x=abs(hit.x); dz=ph.z-hit.z
        line=.004-.0 if x<.03 else .004-(x-.03)*1.0                       # cheek line: moustache height, climbing to the sideburn
        if x<.03 and dz<-.003: continue
        if x>=.03 and hit.z>ph.z-.012+(x-.03)*1.15: continue
        if x<.027 and .0065<dz<.0265+(-.002): continue                    # lips
        if hit.y>cy-.015 and hit.z<ph.z-.035: continue
        if rn.random()<max(0,(ph.z-.055-hit.z)/.023): continue
        g=(nr*.55+Vector((0,0,-1))+Vector((rn.uniform(-.4,.4),rn.uniform(-.3,.3),0))).normalized(); ln=rn.uniform(.0014,.0034); p=hit-nr*.0002
        parts.append(tube([p,p+g*ln],[.0002,.00006],3))
    shadow(ch); o=mesh_obj('stubble',*merge(parts),mat); bind(o,ch['body'],ch['rig']); return o
def shadow(ch):
    """Five-o'clock shadow under the stubble, painted into the skin."""
    b=ch['body']; ph=ch['k']['philtrum']; e=ch['k']['eye']; co=keys_np(b.data.shape_keys.key_blocks[0]); v=[]
    for x,y,z in co:
        ax=abs(x); dz=ph.z-z; f=1. if dz>-.006+max(0,ax-.03)*-1.1+(.012 if ax>.03 else 0) else 0.
        if ax<.025 and .006<dz<.024: f=0.
        if y>e.y+.07 or dz>.075: f=0.
        v.append(f*max(0,min(1,(.078-dz)/.02)))
    a=b.data.attributes.new('beard','FLOAT','POINT'); a.data.foreach_set('value',v)
    nt=b.data.materials[0].node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); s=p.inputs['Base Color'].links[0].from_socket
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='beard'; m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=.62; nt.links.new(at.outputs['Fac'],m.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(m.outputs[0],mx.inputs[0]); nt.links.new(s,mx.inputs[6]); mx.inputs[7].default_value=(.035,.024,.02,1); nt.links.new(mx.outputs[2],p.inputs['Base Color'])
def wet_locks(ch,mat,n=46,seed=8):
    """Rain-soaked clumps falling over the forehead."""
    import random; rn=random.Random(seed); bvh=surf(ch); e=ch['k']['eye']; parts=[]
    for i in range(n):
        x0=rn.uniform(-.052,.05); ln=rn.uniform(.03,.066)*(1.15-abs(x0)*7); top=e.z+.083-abs(x0)*.35; pts=[]; drift=rn.uniform(-.014,.014); wob=rn.uniform(0,6)
        for j in range(9):
            t=j/8; x=x0+drift*t*t+.0022*math.sin(5*t+wob); z=top-ln*t; h,nr,_,_=bvh.ray_cast(Vector((x*.95,-1,z)),Vector((0,1,0)))
            if h: pts.append(h+nr*(.0075*(1-t)+.003+.003*math.sin(3.1*t)))
        if len(pts)>4: w=rn.uniform(.0011,.0026); parts.append(tube(pts,[w*(1-.85*(k/(len(pts)-1))**1.5) for k in range(len(pts))],6))
    o=mesh_obj('locks',*merge(parts),mat); bind(o,ch['body'],ch['rig'],'head'); return o
def scar(ch):
    """Old pale cut through the eyebrow and down the cheek."""
    bvh=surf(ch); e=ch['k']['eye']; P=[]
    for i in range(16):
        t=i/15; x=-e.x-.012+.013*t; z=e.z-.019-.03*t; h,n,_,_=bvh.ray_cast(Vector((x-.004,-1,z)),Vector((0,1,0))); P.append(h-n*.0003)
    o=mesh_obj('scar',*tube(P,[0.0002+.0009*math.sin(math.pi*min(1,.06+i/15)) for i in range(16)],6),simple_mat('scar',(.42,.2,.15),.38)); bind(o,ch['body'],ch['rig'],'head')
def face_wrap(ch,mat):
    """Gamcha tied over nose and mouth, knotted behind, gathered at the neck."""
    bvh=surf(ch); k=ch['k']; cy=k['eye'].y+.085; top=k['nose'].z+.016; bot=k['philtrum'].z-.125; N=96; K=30; rr=np.zeros((K,N)); 
    for i in range(K):
        for j in range(N):
            a=2*math.pi*j/N; d=Vector((math.sin(a),-math.cos(a),0)); z=top+(bot-top)*i/(K-1)-.0*(1-math.cos(a)); h,_,_,_=bvh.ray_cast(Vector((0,cy,z))+d*.16,-d); rr[i,j]=min((h-Vector((0,cy,z))).length if h else .07,.125)
    r0=rr.copy()
    for _ in range(10): rr=np.maximum(r0,(np.roll(rr,1,1)+np.roll(rr,-1,1)+np.roll(rr,2,1)+np.roll(rr,-2,1))/4)   # cloth bridges the hollows
    for _ in range(4): rr[1:-1]=np.maximum(r0[1:-1],(rr[:-2]+rr[2:])/2)
    V=[];T=[];F=[]
    for i in range(K):
        v=i/(K-1)
        for j in range(N):
            a=2*math.pi*j/N; fr=.5+.5*math.cos(a); back=1-fr; fold=.0032*math.sin(17*v+3.6*math.cos(a)+2.2*math.sin(2*a))*(1-.45*fr)+.0014*math.sin(31*v-5*math.cos(a+.5))+.003*max(0,v-.55)*math.sin(9*a+14*v)
            R=rr[i,j]+.0045+fold; z=top+(bot-top)*v+.02*back*(1-v)-.006*fr*math.cos(3*a)*(1-v); V.append((math.sin(a)*R,cy-math.cos(a)*R,z)); T.append((a*.09,0,v*.17+.02*math.sin(a)))
        if i: F+=[[(i-1)*N+j,(i-1)*N+(j+1)%N,i*N+(j+1)%N,i*N+j] for j in range(N)]
    o=mesh_obj('mask',V,F,mat); set_rest(o,T); bind(o,ch['body'],ch['rig'],skip=('upperarm','shoulder')); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.002; return o
def intruder(mask=True):
    c=make('Chor',dict(gender=1.,age=.7,muscle=.55,weight=.36,height=.58,race=dict(asian=.08,caucasian=.64,african=.28)),
      {'head/head-rectangular':.35,'cheek/*-cheek-volume-decr':.75,'cheek/*-cheek-bones-incr':.6,'chin/chin-prominent-incr':.3,'nose/nose-hump-incr':.5,'nose/nose-scale-horiz-incr':.3,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-trans-forward':.5,
       'eyes/*-eye-push1-in':.35,'eyes/*-eye-bag-incr':.7,'mouth/mouth-angles-down':.4,'mouth/mouth-lowerlip-volume-decr':.3,'asym/asym-nose-1-l':.5},'in_rough_m','short04',brow='eyebrow012',hair_args=dict(color=(.2,.17,.16),rough=.26,brow=(.008,.006,.005)),tint=(.84,.76,.72))
    for kb in c['brow'].data.shape_keys.key_blocks:
        for p in kb.data: p.co.y-=.0045
    c['k']=marks(c); h=head(c); R=c['rig'].data.bones; z=R['upperarm01.L'].head_local.z
    outfit(c,'male_casualsuit05',(.5,.46,.4),.72,.7)
    stubble(c,simple_mat('stub',(.012,.01,.009),.6)); scar(c); wet_locks(c,hair_solid((.01,.008,.007),.22)); g=gamcha_mat()
    hands(c,False); w=R['wrist.R'].head_local; e2=R['lowerarm01.R'].head_local; bangles(c,'R',[simple_mat('copper',(.5,.18,.07),.3,1)],count=1,r=.036,start=.03,thick=.0032); bangles(c,'L',[simple_mat('dhaga',(.01,.008,.008),.9)],count=3,r=.034,start=.02,gap=.003,thick=.0016)
    if mask: face_wrap(c,g)
    else: drape(c,'gamcha',[(-.1,-.16,z-.22,1),(-.09,-.14,z-.08,.95),(-.085,-.07,z+.03,.8),(-.07,.02,z+.075,.7),(-.03,.07,z+.085,.7),(.03,.07,z+.085,.7),(.07,.02,z+.075,.7),(.085,-.07,z+.03,.8),(.095,-.14,z-.08,.95),(.1,-.16,z-.3,1)],.13,g,off=.05,pleats=3,amp=.006,n=76)
    return c
def ajoba():
    c=make('Ajoba',dict(gender=1.,age=.92,muscle=.4,weight=.45,height=.45,race=dict(asian=.1,caucasian=.74,african=.16)),{'head/head-oval':.5},'in_mid_m','short04',brow='eyebrow012',hair_args=dict(grey=6,brow=(.3,.3,.3)))
    h=head(c); b,r=c['body'],c['rig']; c['k']=marks(c); c['mz']=c['k']['philtrum'].z-.001; ku=cloth_mat('k',(.6,.58,.54),neck=(h.z-.05,.07,.03),placket=(h.z-.08,h.z-.3)); extract(b,'k',lambda g,p:'helper-tights' in g and p[2]>.7,ku,r,offset=.011,smooth=8,wrinkle=.01)
    moustache(c,simple_mat('m',(.55,.55,.55),.6),h); e=c['k']['eye']; V=[];S=40
    for hgt,w in ((.052,1.06),(.085,1.02),(.118,.9)):
        for k in range(S): a=2*math.pi*k/S; V.append(Vector((math.cos(a)*.083*w,e.y+.085+math.sin(a)*.107*w,e.z+hgt-.02*math.sin(a))))
    for k in range(S): a=2*math.pi*k/S; V.append(Vector((math.cos(a)*.012,e.y+.085+math.sin(a)*.085,e.z+.134)))
    mesh_obj('topi',V,[[i*S+k,i*S+(k+1)%S,(i+1)*S+(k+1)%S,(i+1)*S+k] for i in range(3) for k in range(S)]+[[3*S+k for k in range(S)]],simple_mat('topi',(.7,.68,.63),.9)); return c
