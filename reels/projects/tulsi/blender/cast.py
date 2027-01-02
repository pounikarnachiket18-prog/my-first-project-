"""The four characters of 'Tulsi Ko Paani De Diya'."""
from chars import *
G=(.62,.42,.14); BLACK=(.012,.009,.008)
def trim_hair(ch, keep):
    """Delete hair vertices that fail keep(co), e.g. to drop a ponytail before adding a bun or braid."""
    import bmesh
    o=ch['hair']; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.co)],context='VERTS'); bm.to_mesh(o.data); bm.free()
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
    k=marks(c); dot(c,0,k['eye'].z+.024,.0034,simple_mat('bindi',(.01,.004,.006),.35)); dot(c,.0145,k['nose'].z+.003,.002,simple_mat('stud',(.9,.7,.35),.2,1),flat=.8)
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
    k=marks(c); dot(c,0,k['eye'].z+.026,.0062,simple_mat('kumkum',(.3,.005,.012),.5),flat=.2)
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
def intruder():
    c=make('Chor',dict(gender=1.,age=.58,muscle=.62,weight=.5,height=.6,race=dict(asian=.1,caucasian=.65,african=.25)),
      {'head/head-rectangular':.5,'chin/chin-width-incr':.3},'in_young_m','short01',brow='eyebrow012',hair_args=dict(color=(.5,.45,.45)))
    h=head(c); R=c['rig'].data.bones; b,r=c['body'],c['rig']
    rc=cloth_mat('raincoat',(.014,.017,.022),rough=.28,folds=.7,zmin=.05)
    extract(b,'coat',lambda g,p:'helper-tights' in g and p[2]>.5 and abs(p[0])<R['wrist.L'].head_local.x,rc,r,offset=.02,smooth=8,wrinkle=.02)
    extract(b,'coatskirt',lambda g,p:'helper-skirt' in g,rc,r,offset=.02,wrinkle=.02)
    extract(b,'pant',lambda g,p:'helper-tights' in g and p[2]<.8 and p[2]>.05,rc,r,offset=.012)
    # hood: an open shell around the head, its rim pulled forward over the brow
    hc=Vector((0,0,h.z+.07)); V=[];F=[];N=36;K=14
    for i in range(K):
        t=i/(K-1); rr=(1-t**2.6)**.5 if t<1 else .02
        for j in range(N):
            a=2*math.pi*j/N; up=math.sin(a); w=.1*(1+.05*math.sin(5*a+t*4)); ht=.142 if up>0 else .15
            V.append(hc+Vector((math.cos(a)*w*rr,-.098+.235*t+(-.028*max(0,up)+.03*max(0,-up))*(1-t),up*ht*rr-.035*t)))
        if i: F+=[[(i-1)*N+j,(i-1)*N+(j+1)%N,i*N+(j+1)%N,i*N+j] for j in range(N)]
    o=mesh_obj('hood',V,F,rc); set_rest(o,V); bind(o,b,r,'head'); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.005
    return c
