"""Ground systems, people, environments, FX cards."""
from aircraft import *
import os
TEX=os.environ.get('FILM_TEX','/tmp/claude-0/s/319548515733/scratchpad/tex'); BRAND=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','brand')
SEQ=[]   # (image, folder, count, fn(frame)->index)

# ------------------------------------------------------------- decals / JKI livery
def decal_mat(path,rough=.4,estr=0.):
    n='dec_'+os.path.basename(path)+str(estr)
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(path),check_existing=True); t.extension='CLIP'
    nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=rough
    if estr: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=estr
    MATS[n]=m; return m
def fus_decal(root,path,xc,w,h,r,side,zc=0.):
    """Decal wrapped on a cylinder of radius r; reads correctly from either side."""
    V=[];uv=[];F=[];n=12
    for j in range(n+1):
        a=(zc+h*(j/n-.5))/r
        for i in(0,1):
            V.append((xc+side*w/2*(1 if i==0 else -1),side*(r+.006)*math.cos(a),(r+.006)*math.sin(a))); uv.append((i,j/n))
    for j in range(n): F.append((2*j,2*j+1,2*j+3,2*j+2))
    return mesh('decal',V,F,decal_mat(path),root,True,uv=uv)
def flat_decal(root,path,pts,estr=0.): o=mesh('decal',pts,[(0,1,2,3)],decal_mat(path,estr=estr),root,False,uv=[(0,0),(1,0),(1,1),(0,1)]); o.visible_shadow=False; o.visible_diffuse=False; return o

def decoy_jki():
    """Decoy master with Just KnowIt livery: brand red, white brain mark + wordmark."""
    MATS.pop('p_dec',None); paint('p_dec',(.52,.012,.014),(.46,.010,.012),1.6,rough=.36,camo_sharp=.2); r=decoy()
    for s in(1,-1):
        fus_decal(r,BRAND+'/wordmark.png',1.36,1.62,.19,.272,s,.03); fus_decal(r,BRAND+'/brain.png',-1.45,.36,.38,.272,s,.03)
        x0,x1=(-2.10,-2.62) if s>0 else(-2.62,-2.10); flat_decal(r,BRAND+'/brain.png',[(x0-.06,s*.062,.42),(x1-.06,s*.062,.42),(x1-.06,s*.05,1.0),(x0-.06,s*.05,1.0)])
        flat_decal(r,BRAND+'/wordmark.png',[(-.62,s*1.35+.85,.085),(-.62,s*1.35-.85,.085),(-.42,s*1.35-.85,.098),(-.42,s*1.35+.85,.098)])
    return r

# ------------------------------------------------------------- FX cards
def seq_img(folder,fn):
    fs=sorted(os.listdir(f'{TEX}/{folder}')); im=bpy.data.images.load(f'{TEX}/{folder}/{fs[0]}',check_existing=False); SEQ.append((im,folder,fs,fn)); return im
def update_seq(f):
    for im,fo,fs,fn in SEQ:
        i=fn(f); i=max(0,min(len(fs)-1,int(i))); p=f'{TEX}/{fo}/{fs[i]}'
        if im.filepath!=p: im.filepath=p; im.reload()
def fx(kind,loc,size,start,speed=1.,strength=6.,loop=False,flip=False,fade=None):
    """Billboard explosion. size=height in m, base at loc. Hidden before start."""
    n=len(os.listdir(f'{TEX}/{kind}')); im=seq_img(kind,(lambda f:((f-start)*speed)%n) if loop else (lambda f:(f-start)*speed)); m=image_mat('fx',im,strength*.42,True); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; sp=N('ShaderNodeSeparateColor'); L(nt.nodes['IMG'].outputs[0],sp.inputs[0]); d=N('ShaderNodeMath'); d.operation='SUBTRACT'; d.use_clamp=True; L(sp.outputs[0],d.inputs[0]); L(sp.outputs[1],d.inputs[1]); a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L(d.outputs[0],a.inputs[0]); a.inputs[1].default_value=.26; L(sp.outputs[1],a.inputs[2]); cc=N('ShaderNodeCombineColor'); L(sp.outputs[0],cc.inputs[0]); L(a.outputs[0],cc.inputs[1]); L(sp.outputs[2],cc.inputs[2]); L(cc.outputs[0],nt.nodes['EMIT'].inputs[0])
    w=size*132/168; z0=0 if kind!='air' else -size/2; o=mesh('fx',[(-w/2,0,z0),(w/2,0,z0),(w/2,0,z0+size),(-w/2,0,z0+size)],[(0,1,2,3)],m,None,False,loc,uv=[(1,0),(0,0),(0,1),(1,1)] if flip else [(0,0),(1,0),(1,1),(0,1)])
    o.visible_shadow=False; c=o.constraints.new('LOCKED_TRACK' if kind!='air' else 'TRACK_TO')
    c.target=bpy.context.scene.camera
    if kind!='air': c.track_axis='TRACK_NEGATIVE_Y'; c.lock_axis='LOCK_Z'
    else: c.track_axis='TRACK_NEGATIVE_Y'; c.up_axis='UP_Z'
    if not loop:
        if start>0: o.hide_render=True; o.keyframe_insert('hide_render',frame=0); o.hide_render=False; o.keyframe_insert('hide_render',frame=int(start)); o.animation_data and None
        if start>0:
            e=light('POINT',Vector(loc)+Vector((0,0,size*.25)),0,(1,.45,.16),size*.12)
            pk=size*size*(260 if kind!='air' else 160)
            for df,k in((-1,0),(0,1.),(4/speed,.8),(12/speed,.3),(26/speed,.06),(44/speed,0)): e.data.energy=pk*k; e.data.keyframe_insert('energy',frame=int(start+df))
    return o
def wisp(loc,w,k=0,color=(.55,.68,.95),strength=.5,alpha=1.):
    n=f'wisp{k}_{strength:.2f}_{alpha:.2f}_{color[0]:.2f}'
    if n not in MATS:
        m=image_mat(n,f'{TEX}/wisp{k}.png',strength,True); nt=m.node_tree; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*color,1)
        nt.links.new(nt.nodes['IMG'].outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],nt.nodes['EMIT'].inputs[0]); nt.nodes['FADE'].inputs[1].default_value=alpha; MATS[n]=m
    o=card('wisp',w,w*2/3,MATS[n],None,loc); c=o.constraints.new('TRACK_TO'); c.target=bpy.context.scene.camera; c.track_axis='TRACK_Z'; c.up_axis='UP_Y'; o.visible_shadow=False; o.visible_diffuse=False; return o
def moon(d,dist,size,strength=3.):
    v=Vector(d).normalized()*dist; o=card('moon',size,size,image_mat('moon',f'{TEX}/moon.png',strength,True),None,v); c=o.constraints.new('TRACK_TO'); c.target=bpy.context.scene.camera; c.track_axis='TRACK_Z'; c.up_axis='UP_Y'; return o
def stars(n=700,R=30000,seed=1,smin=9,smax=26,st=2.2):
    r=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        d=r.standard_normal(3); d[2]=abs(d[2])+.03; d=Vector(d/np.linalg.norm(d)); a=d.orthogonal().normalized(); b=d.cross(a); s=smin+(smax-smin)*r.random()**5; k=len(V)
        for u,v in((1,0),(0,1),(-1,0),(0,-1)): V.append(d*R+a*u*s+b*v*s)
        F.append((k,k+1,k+2,k+3))
    return mesh('stars',V,F,emis('star',(.8,.88,1),st),None,False)
def haze(color,dist,height=None,maxf=.97):
    """Aerial perspective added to every material (camera rays only)."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('hz') or m.name.startswith(('star','moon','core','flame','fx','wisp','bcn','nohaze','sky')): continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; N=nt.nodes.new;L=nt.links.new; cd=N('ShaderNodeCameraData'); a=N('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-dist; L(cd.outputs[2],a.inputs[0]); e=N('ShaderNodeMath'); e.operation='EXPONENT'; L(a.outputs[0],e.inputs[0]); s=N('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; L(e.outputs[0],s.inputs[1]); f=s.outputs[0]
        if height:
            g=N('ShaderNodeNewGeometry'); z=N('ShaderNodeSeparateXYZ'); L(g.outputs[0],z.inputs[0]); d=N('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=-height; L(z.outputs[2],d.inputs[0]); x=N('ShaderNodeMath'); x.operation='EXPONENT'; L(d.outputs[0],x.inputs[0]); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.use_clamp=True; L(x.outputs[0],q.inputs[0]); L(f,q.inputs[1]); f=q.outputs[0]
        lp=N('ShaderNodeLightPath'); y=N('ShaderNodeMath'); y.operation='MULTIPLY'; L(lp.outputs[0],y.inputs[0]); L(f,y.inputs[1]); y2=N('ShaderNodeMath'); y2.operation='MULTIPLY'; y2.inputs[1].default_value=maxf; L(y.outputs[0],y2.inputs[0])
        em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*color,1); mx=N('ShaderNodeMixShader'); L(y2.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m['hz']=1

# ------------------------------------------------------------- people
def person(uniform,skin=(.20,.115,.07),head='helmet',vest=None,name='P',boots=(.02,.018,.015)):
    """Articulated figure (1.75 m). Returns root with joint dict for pose()/walk()."""
    um=uniform; sk=mat('skin%.2f'%skin[0],skin,.55); bt=mat('boot',boots,.6); root=empty(name); J={'root':root}; hip=empty('hip',root,(0,0,.93)); J['hip']=hip
    def limb(par,L,r0,r1,m): 
        o=loft('limb',[(.055,r0*.25,-r0*.25,r0*.25,2),(.035,r0*.75,-r0*.75,r0*.75,2),(-.01,r0,-r0,r0,2),(-L*.35,r0*1.08,-r0*1.08,r0*1.08,2),(-L*.9,r1,-r1,r1,2),(-L,r1*.8,-r1*.8,r1*.8,2)],m,par,14,12)[0]; o.rotation_euler=(0,-math.pi/2,0); return o
    loft('pelvis',[(-.10,.13,-.10,.10,2.3),(0,.175,-.125,.125,2.4),(.12,.16,-.115,.115,2.4)],um,hip,18,8)[0].rotation_euler=(0,-math.pi/2,0)
    ch=empty('chest',hip,(0,0,.10)); J['chest']=ch
    t=loft('torso',[(-.03,.155,-.11,.11,2.4),(.12,.165,-.12,.125,2.4),(.28,.20,-.125,.14,2.4),(.40,.205,-.11,.125,2.4),(.47,.13,-.075,.085,2.2),(.51,.06,-.055,.06,2)],um,ch,24,20)[0]; t.rotation_euler=(0,-math.pi/2,0)
    if vest:
        v=loft('vest',[(.05,.165,-.135,.14,2.4),(.12,.176,-.145,.15,2.5),(.33,.185,-.142,.15,2.5),(.42,.150,-.115,.12,2.4),(.455,.10,-.08,.09,2.2)],vest,ch,24,12)[0]; v.rotation_euler=(0,-math.pi/2,0)
        for q in(-.09,.0,.09): box('pouch',(.16,q,.17),(.05,.075,.13),vest,ch,.01)
    nk=empty('neck',ch,(.0,0,.50)); J['neck']=nk; cyl('nk',(0,0,-.03),(0.01,0,.08),.055,.052,sk,nk,12)
    h=loft('head',[(.04,.045,-.06,.055,2),(.09,.066,-.085,.085,2.2),(.16,.078,-.095,.098,2.2),(.23,.072,-.09,.088,2.1),(.285,.03,-.04,.035,2)],sk,nk,20,18)[0]; h.rotation_euler=(0,-math.pi/2,0)
    mesh('nose',[(.085,-.014,.115),(.085,.014,.115),(.118,0,.12),(.092,0,.165)],[(0,1,2),(1,3,2),(3,0,2)],sk,nk,True)
    for s in(1,-1): loft('ear',[(-.012,.008,.12,.18,2,s*.08),(.012,.008,.12,.18,2,s*.08)],sk,nk,8,3)
    if head in('helmet','pilot'):
        m=mat('hel_g',(.13,.14,.09),.7,noise=.15,nscale=20) if head=='helmet' else mat('helmet',(.55,.57,.58),.3); c=loft('hel',[(.165 if head=='helmet' else .08,.105,-.13,.12,2.1),(.20,.108,-.13,.12,2.1),(.27,.088,-.105,.10,2),(.315,.03,-.045,.04,2)],m,nk,22,14)[0]; c.rotation_euler=(0,-math.pi/2,0)
        if head=='pilot': v=loft('vis',[(.12,.093,-.128,-.02,2.2),(.21,.093,-.130,-.02,2.2)],mat('visor',(.01,.01,.012),.05,.3),nk,18,6)[0]; v.rotation_euler=(0,-math.pi/2,0)
    else:
        c=loft('hair',[(.17,.082,-.045,.103,2.1),(.235,.079,-.099,.092,2.1),(.295,.032,-.045,.04,2)],mat('hair',(.012,.01,.009),.5),nk,20,12)[0]; c.rotation_euler=(0,-math.pi/2,0)
        if head=='cap': c=loft('cap',[(.215,.090,-.112,.105,2.1),(.27,.088,-.105,.10,2.1),(.30,.05,-.06,.06,2)],um,nk,20,8)[0]; c.rotation_euler=(0,-math.pi/2,0); box('peak',(.12,0,.222),(.09,.13,.01),um,nk,.004)
        if head in('headset','cap_hs','defender'):
            hm=mat('hset',(.02,.02,.022),.4)
            for s in(1,-1): cyl('cup',(0,s*.075,.15),(0,s*.105,.15),.042,.036,hm if head!='defender' else mat('defr',(.5,.30,.02),.4),nk,16)
            pts=[(0,.095*math.cos(a),.16+.145*math.sin(a)) for a in np.linspace(0,math.pi,14)]
            for a,b in zip(pts,pts[1:]): cyl('band',a,b,.010,.010,hm,nk,6)
            if head!='defender': cyl('mic',(0,.09,.13),(.11,.05,.075),.005,.005,hm,nk,6); loft('micb',[(.10,.004,.07,.08,2,.052),(.115,.011,.064,.086,2,.05),(.13,.004,.07,.08,2,.048)],hm,nk,8,5)
    for s,n in((1,'L'),(-1,'R')):
        sh=empty('sh'+n,ch,(0,s*.205,.405)); el=empty('el'+n,sh,(0,0,-.29)); limb(sh,.30,.058,.043,um); limb(el,.25,.044,.031,um)
        hd=loft('hand',[(0,.022,-.03,.03,2.4),(-.07,.018,-.042,.042,2.6),(-.17,.012,-.030,.030,2.4)],sk,el,10,8)[0]; hd.rotation_euler=(0,-math.pi/2,0); hd.location=(0,0,-.235)
        hp=empty('hp'+n,hip,(0,s*.095,0)); kn=empty('kn'+n,hp,(0,0,-.43)); limb(hp,.44,.088,.062,um); limb(kn,.40,.062,.048,um); loft('boot',[(-.10,.035,-.50,-.42,2.5),(-.06,.045,-.50,-.36,2.5),(.05,.048,-.50,-.36,2.5),(.13,.046,-.50,-.42,2.5),(.19,.03,-.50,-.45,2.5)],bt,kn,12,12)
        J.update({'sh'+n:sh,'el'+n:el,'hp'+n:hp,'kn'+n:kn})
    return J
def sit(J,typing=True,lean=.12):
    J['hip'].location=(0,0,.55)
    for n,s in(('L',1),('R',-1)): J['hp'+n].rotation_euler=(0,-1.5,s*.12); J['kn'+n].rotation_euler=(0,1.5,0); J['sh'+n].rotation_euler=(s*.12,-.62,0); J['el'+n].rotation_euler=(0,-.95 if typing else -.5,-s*.25)
    J['chest'].rotation_euler=(0,lean,0)
def walk(J,ph,run=False):
    a=.45 if not run else .85; s=math.sin(ph); J['hpL'].rotation_euler=(0,-a*s-.05,0); J['hpR'].rotation_euler=(0,a*s-.05,0)
    k=lambda p:.12+(.75 if not run else 1.45)*max(0,math.sin(p))**1.5
    J['knL'].rotation_euler=(0,k(ph+math.pi/2+.7+0) if False else k(ph-math.pi/2+math.pi),0); J['knR'].rotation_euler=(0,k(ph-math.pi/2),0)
    J['shL'].rotation_euler=(.10,a*.75*s,0); J['shR'].rotation_euler=(-.10,-a*.75*s,0); e=-.35 if not run else -1.4; J['elL'].rotation_euler=(0,e,0); J['elR'].rotation_euler=(0,e,0)
    J['chest'].rotation_euler=(0,.04 if not run else .22,.08*s); J['hip'].location=(0,0,.92+.022*math.cos(2*ph)-(.03 if run else 0))
def key_person(J,f):
    for n,o in J.items(): key(o,f)
def camo_mat(name):
    n='cm_'+name
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{TEX}/{name}.png',check_existing=True); t.projection='BOX'; t.projection_blend=.2; t.interpolation='Closest'
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,1.5,1.5); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; MATS[n]=m; return m
def soldier_in(name='jawan'): J=person(camo_mat('camo_in'),head='helmet',vest=mat('vest_in',(.10,.11,.06),.9),name=name); rifle(J); return J
def rifle(J):
    g=mat('gun',(.012,.012,.013),.45,.4); e=empty('gun',J['chest'],(.24,-.02,.22)); e.rotation_euler=(0,.55,1.1)
    box('rc',(0,0,0),(.28,.04,.075),g,e,.008); cyl('brl',(.14,0,.012),(.46,0,.012),.011,.011,g,e,8); box('hg',(.22,0,.0),(.18,.045,.05),g,e,.01); box('mg',(.02,0,-.11),(.05,.028,.17),g,e,.006,(0,-.2,0)); box('st',(-.24,0,-.02),(.24,.035,.09),g,e,.01); box('gr',(-.09,0,-.08),(.04,.032,.10),g,e,.006,(0,.3,0)); box('op',(.0,0,.065),(.10,.035,.04),g,e,.008)

# ------------------------------------------------------------- vehicles / systems
def wheel(par,x,y,r=.62,w=.42):
    t=mat('tyreV',(.018,.017,.015),.9); h=mat('hubV',(.10,.11,.07),.6); s=1 if y>0 else -1
    P=[(-w/2,r*.62),(-w/2,r*.9),(-w*.36,r),(w*.36,r),(w/2,r*.9),(w/2,r*.62)];V=[];N=28
    for i in range(N):
        a=2*math.pi*i/N; k=1 if i%2 else .985
        for(b,q) in P: V.append((q*k*math.cos(a),b,q*k*math.sin(a)))
    F=[(i*6+k,((i+1)%N)*6+k,((i+1)%N)*6+k+1,i*6+k+1) for i in range(N) for k in range(5)]
    o=mesh('tyre',V,F,t,par,loc=(x,y,r)); fixn(o); cyl('hub',(x,y-w*.42,r),(x,y+w*.42,r),r*.63,r*.63,h,par,20); cyl('hub2',(x,y+s*w*.4,r),(x,y+s*w*.56,r),r*.25,r*.2,h,par,12); return o
def truck8(name,m,L=12.4,W=3.0,axles=(4.6,2.6,-2.4,-4.4)):
    """Heavy 8x8 TEL chassis (front = +X)."""
    root=empty(name); d=mat('chas',(.02,.02,.018),.8); g=mat('vglass',(.01,.014,.018),.05,0,coat=1)
    box('frame',(0,0,1.05),(L*.97,1.1,.42),d,root,.03); box('deck',(-1.6,0,1.42),(L*.70,W,.22),m,root,.03)
    for x in axles:
        for s in(1,-1): wheel(root,x,s*(W/2-.22))
        cyl('axle',(x,-W/2+.3,.62),(x,W/2-.3,.62),.13,.13,d,root,10)
    cx=L/2-1.1; loft('cab',[(cx+1.15,W*.44,.85,1.75,7),(cx+1.05,W*.48,.8,2.1,7),(cx+.72,W*.48,.8,2.95,7),(cx-.9,W*.48,.8,3.0,7),(cx-1.0,W*.46,.8,2.9,7)],m,root,32,20)
    for s in(1,-1):
        mesh('ws',[(cx+1.075,s*.06,2.12),(cx+1.075,s*W*.42,2.12),(cx+.79,s*W*.42,2.82),(cx+.79,s*.06,2.82)],[(0,1,2,3)],g,root,False); box('sw',(cx+.1,s*W*.482,2.4),(.95,.02,.6),g,root); box('door',(cx+.1,s*W*.485,1.55),(1.05,.015,.95),m,root)
        box('hl',(cx+1.13,s*W*.34,1.15),(.08,.34,.2),mat('hl',(.6,.6,.55),.1),root,.02); box('mir',(cx+.95,s*(W/2+.12),2.35),(.06,.18,.42),d,root,.02); cyl('ex',(cx-1.25,s*W*.42,1.4),(cx-1.25,s*W*.42,3.1),.09,.09,d,root,10)
        for x in(axles[1]-1.45,-.6): box('bx',(x,s*(W/2-.3),.95),(1.3,.55,.62),m,root,.03)
        box('mud',((axles[0]+axles[1])/2,s*(W/2-.22),1.36),(3.6,.5,.06),m,root,.01); box('mud',((axles[2]+axles[3])/2,s*(W/2-.22),1.30),(3.7,.5,.06),m,root,.01)
        for x in(-L*.46,1.2): cyl('jack',(x,s*(W/2+.1),1.3),(x,s*(W/2+.1),.08),.07,.07,mat('chrome',(.8,.8,.8),.12,1),root,10); cyl('pad',(x,s*(W/2+.1),.08),(x,s*(W/2+.1),0),.26,.26,d,root,14)
    box('bump',(L/2+.02,0,.82),(.2,W*.94,.4),m,root,.04); box('grl',(cx+1.17,0,1.55),(.04,1.1,.42),d,root); return root
def s400_launcher(m,name='S400',hq9=False):
    """5P85-type TEL: four canisters (HQ-9 variant: same four-tube layout, slab rear cab, sand paint)."""
    r=truck8(name,m,12.8 if not hq9 else 11.6); r['kind']='tel'; piv=empty(name+'_piv',r,(-5.6,0,1.7)); d=mat('chas',(.02,.02,.018),.8); cr=mat('cap',(.32,.33,.26),.6) if not hq9 else mat('cap9',(.42,.36,.24),.6)
    R,L=(.50,7.9) if not hq9 else(.42,7.0)
    for y in(-1,1):
        for z in(0,1):
            c=(y*(R+.05),.55+z*(2*R+.08)); cyl('can',(0,c[0],c[1]),(L,c[0],c[1]),R,R,m,piv,28); cyl('capf',(L,c[0],c[1]),(L+.10,c[0],c[1]),R*1.07,R*1.02,cr,piv,28); cyl('capb',(-.12,c[0],c[1]),(0,c[0],c[1]),R*1.05,R*1.07,cr,piv,28)
            for x in np.linspace(.8,L-.6,6): cyl('rib',(x,c[0],c[1]),(x+.10,c[0],c[1]),R*1.055,R*1.055,m,piv,28)
            cyl('tubr',(.3,c[0]*1.95,c[1]),(L-.4,c[0]*1.95,c[1]),.045,.045,d,piv,8)
    box('cradle',(2.6,0,.0),(5.4,1.3,.18),m,piv,.03)
    for x in(.5,3.2,6.2): box('clamp',(x,0,.55+R+.04),(.22,2*(2*R+.12),4*R+.25),m,piv,.02)
    h=empty(name+'_ram',r,(-1.0,0,1.5)); 
    r['pivot']=piv.name; box('gen',(2.6,0,2.0),(1.7,2.5,1.0),m,r,.05)
    for k in range(5): box('lv',(2.6,1.26,1.65+.16*k),(1.3,.02,.05),d,r)
    return r,piv
def s400_radar(m,name='92N6',hq9=False):
    """Engagement-radar vehicle: tall tilted phased-array face on a rotating turret."""
    r=truck8(name,m,12.0); d=mat('chas',(.02,.02,.018),.8); fc=mat('array' if not hq9 else 'array9',(.21,.235,.15) if not hq9 else (.36,.31,.2),.55); tur=empty(name+'_tur',r,(-1.6,0,1.55)); cyl('ring',(0,0,0),(0,0,.35),1.1,1.05,d,tur,28); box('cabin',(-.35,0,1.25),(2.5,2.7,1.8),m,tur,.06)
    a=empty(name+'_ant',tur,(.95,0,2.0)); a.rotation_euler=(0,-.22,0); H,W=(3.9,2.9) if not hq9 else(3.0,3.0); box('fr',(0,0,H/2),(.42,W,H),m,a,.06); box('face',(.22,0,H/2),(.05,W*.9,H*.92),fc,a,.02)
    V=[];F=[]
    for i in range(18):
        for j in range(int(18*H/W)):
            y=-W*.42+W*.84*i/17; z=H*.07+H*.86*j/(int(18*H/W)-1); k=len(V); s=.035; V+=[(.262,y-s,z-s),(.262,y+s,z-s),(.262,y+s,z+s),(.262,y-s,z+s)]; F.append((k,k+1,k+2,k+3))
    mesh('elem',V,F,mat('el',(.05,.055,.04),.4),a,False); box('gen',(3.0,0,2.05),(1.5,2.5,1.1),m,r,.05); return r,tur
def akash_launcher(m,name='Akash'):
    """Akash launcher: three ready missiles on a trainable, elevating rail set, on tracked hull."""
    r=empty(name); d=mat('chas',(.02,.02,.018),.8); W=2.9
    loft('hull',[(3.5,W*.36,.9,1.25,7),(3.1,W*.40,.6,1.5,7),(2.0,W*.42,.45,1.68,7),(-3.3,W*.42,.45,1.68,7),(-3.5,W*.40,.7,1.6,7)],m,r,28,20)
    for s in(1,-1):
        box('sp',(-.1,s*W*.43,1.42),(6.6,.52,.42),m,r,.04)
        for i in range(6): cyl('rw',(2.35-i*.95,s*(W/2-.32),.42),(2.35-i*.95,s*(W/2+.02),.42),.36,.36,mat('tyreV',(.018,.017,.015),.9),r,20); cyl('rh',(2.35-i*.95,s*(W/2),.42),(2.35-i*.95,s*(W/2+.05),.42),.17,.15,m,r,12)
        for x in(3.05,-3.15): cyl('sprk',(x,s*(W/2-.32),.72),(x,s*(W/2+.02),.72),.32,.32,d,r,16)
        pts=[(3.38,.72),(3.2,1.02),(-3.3,1.02),(-3.48,.72),(-3.2,.42),(-2.6,.06),(2.5,.06),(3.1,.42)]; tot=[]
        for (x0,z0),(x1,z1) in zip(pts,pts[1:]+pts[:1]):
            n=max(1,int(math.hypot(x1-x0,z1-z0)/.17))
            for i in range(n):
                t=(i+.5)/n; tot.append((x0+(x1-x0)*t,z0+(z1-z0)*t,math.atan2(z1-z0,x1-x0)))
        for x,z,a in tot: box('tl',(x,s*(W/2-.15),z),(.14,.42,.05),mat('trk',(.035,.032,.028),.6,.5),r,0,(0,-a,0))
    tr=empty(name+'_tr',r,(-.6,0,1.7)); cyl('ring',(0,0,0),(0,0,.3),.95,.9,m,tr,28); el=empty(name+'_el',tr,(-.7,0,.85))
    for s in(1,-1): mesh('arm',[(-1.0,s*.75,.3),(.4,s*.75,.3),(-.45,s*.75,1.1),(-1.0,s*.75,1.1),(-1.0,s*.68,.3),(.4,s*.68,.3),(-.45,s*.68,1.1),(-1.0,s*.68,1.1)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,tr,False)
    MS=[]
    for i,y in enumerate((-1.0,0,1.0)):
        box('rail',(1.6,y,.12),(4.6,.16,.2),m,el,.02); q=akash_missile(el,f'{name}_m{i}'); q.location=(2.2,y,.46); MS.append(q)
    box('bm',(.3,0,.05),(.3,2.5,.22),m,el,.02); box('bm',(2.7,0,.05),(.3,2.5,.22),m,el,.02); return r,tr,el,MS
def akash_missile(par=None,name='AkashM'):
    e=empty(name,par); w=mat('akw',(.70,.70,.66),.4); g=mat('akg',(.05,.055,.05),.5); R=.175
    loft('b',[(2.9,.01,-.01,.01,2),(2.4,.09,-.09,.09,2),(1.9,.14,-.14,.14,2),(1.5,R,-R,R,2),(-2.9,R,-R,R,2)],w,e,24,30); loft('n',[(2.91,.011,-.011,.011,2),(2.4,.093,-.093,.093,2),(2.1,.123,-.123,.123,2)],g,e,24,10)
    for k in range(4):
        q=empty('q',e); q.rotation_euler=(math.pi/4+k*math.pi/2,0,0); cyl('duct',(1.0,.235,0),(-2.6,.235,0),.055,.06,g,q,12); q2=empty('q2',e); q2.rotation_euler=(k*math.pi/2,0,0)
        wing('w',[(.35,.16,0,.75,.04),(-.1,.55,0,.28,.04)],w,q2,mirror=False); wing('t',[(-2.25,.16,0,.62,.04),(-2.5,.56,0,.36,.04)],w,q2,mirror=False)
    return e
def rocket_flame(par,x,r,L,name,p=1.):
    f=mesh('flame',*flame_geo(r),burn_flame('flame_'+name),par); f.location=(x,0,0); f.scale=(L,1.3,1.3); MATS['flame_'+name].node_tree.nodes['POWER'].inputs[1].default_value=38*p; return f
def s400_missile(par=None,name='48N6'):
    e=empty(name,par); w=mat('48w',(.55,.56,.52),.4); R=.26; loft('b',[(3.75,.01,-.01,.01,2),(3.0,.12,-.12,.12,2),(1.9,.24,-.24,.24,2),(1.5,R,-R,R,2),(-3.75,R,-R,R,2)],w,e,24,30)
    for k in range(4): q=empty('q',e); q.rotation_euler=(math.pi/4+k*math.pi/2,0,0); wing('t',[(-2.9,.24,0,.8,.04),(-3.25,.62,0,.42,.04)],w,q,mirror=False)
    return e

# ------------------------------------------------------------- command centre
def command_room(state='amber',wallseq='wallA',lang='ur',off=0,wspeed=1.,people=True):
    """Tiered operations room; main wall at x=13, camera side at x<0."""
    dk=mat('rm_wall',(.035,.04,.045),.7,noise=.15); fl=mat('rm_floor',(.02,.022,.025),.16,noise=.2,nscale=1.2); ds=mat('rm_desk',(.055,.06,.062),.38); bz=mat('bezel',(.008,.008,.009),.35); red=state=='red'
    box('floor',(4,0,-.05),(24,16,.1),fl); box('wallF',(13.6,0,4),(.3,16,9),dk); box('wallL',(4,8,4),(24,.3,9),dk); box('wallR',(4,-8,4),(24,.3,9),dk); box('ceil',(4,0,8.1),(24,16,.2),mat('ceil',(.012,.013,.015),.9)); box('wallB',(-8,0,4),(.3,16,9),dk)
    for y in np.arange(-7,7.1,2): box('pil',(13.4,y,4),(.12,.10,8),mat('rm_tr',(.09,.10,.11),.4,.5))
    for x in np.arange(-6,13,3.2):
        box('beam',(x,0,7.7),(.25,16,.4),ds)
        for y in(-5,0,5): box('lampc',(x+1.2,y,7.55),(.9,.14,.05),emis('lampc',(.35,.6,1.) if not red else (1,.12,.06),3.5 if not red else 3.0))
    for s in(1,-1):
        for z in(6.6,6.9,7.2): cyl('duct',(-7,s*7.4,z),(13,s*7.4,z),.09,.09,mat('rm_tr',(.09,.10,.11),.4,.5))
    im=seq_img(wallseq,lambda f:off+f*wspeed); w,h=7.0,6.0; cz=3.95; s_=1 
    m=image_mat('wall',im,2.6); mesh('wall',[(13.3,w/2,cz-h/2),(13.3,-w/2,cz-h/2),(13.3,-w/2,cz+h/2),(13.3,w/2,cz+h/2)],[(0,1,2,3)],m,None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); box('wb',(13.38,0,cz),(.12,w+.3,h+.3),bz,None,.03)
    fd=f'sm_{state}_{lang}'
    for k,(y,z) in enumerate([(s*5.7,z) for s in(1,-1) for z in(2.2,4.35,6.5)]):
        mesh('sd',[(13.3,y+1.3,z-.95),(13.3,y-1.3,z-.95),(13.3,y-1.3,z+.95),(13.3,y+1.3,z+.95)],[(0,1,2,3)],image_mat(f'sd{k}',f'{TEX}/{fd}/{k}.png',2.0),None,False,uv=[(0,0),(1,0),(1,1),(0,1)]); box('sb',(13.38,y,z),(.1,2.75,2.05),bz,None,.02)
    a=light('AREA',(12.9,0,4.3),420 if not red else 380,(.35,1.,.68) if lang=='ur' and not red else (.35,.7,1.) if not red else (1,.22,.14),6); a.rotation_euler=(0,math.pi/2,0)
    for x in(-3,3,8): light('AREA',(x,0,7.4),70 if not red else 55,(.35,.6,1.) if not red else (1,.14,.08),3)
    if lang=='ur': flat_decal(None,f'{TEX}/sg_cc.png',[(13.2,1.9,7.12),(13.2,-1.9,7.12),(13.2,-1.9,7.88),(13.2,1.9,7.88)],.5)
    r=np.random.default_rng(3); P=[]; um=mat('paf',(.10,.13,.17),.85,noise=.1) if lang=='ur' else camo_mat('camo_in')
    for ri,x in enumerate((1.2,4.4,7.6)):
        for yi,y in enumerate((-4.6,-1.55,1.55,4.6)):
            box('dt',(x,y,.76),(.95,2.5,.05),ds,None,.015); box('df',(x+.42,y,.4),(.05,2.4,.72),ds); box('dl',(x+.445,y,.1),(.01,2.3,.03),emis('dled',(.1,.5,1.) if not red else (1,.1,.05),3))
            for q,dy in enumerate((-.62,.0,.62)):
                k=int(r.integers(0,6)); e=empty('mon',None,(x+.22,y+dy,1.10)); e.rotation_euler=(0,.12,-dy*.35); box('mb',(.02,0,0),(.03,.58,.40),bz,e,.008); mesh('ms',[(0,.27,-.18),(0,-.27,-.18),(0,-.27,.18),(0,.27,.18)],[(0,1,2,3)],image_mat(f'mon{ri}{yi}{q}',f'{TEX}/{fd}/{k}.png',2.4),e,False,uv=[(0,0),(1,0),(1,1),(0,1)]); cyl('stnd',(.03,0,-.33),(.03,0,-.1),.02,.02,bz,e,8)
            box('kb',(x-.2,y,.79),(.16,.46,.02),bz,None,.005); cyl('mug',(x-.1,y+.85,.785),(x-.1,y+.85,.885),.04,.04,mat('mug',(.5,.5,.48),.3),None,14); box('fold',(x-.15,y-.85,.79),(.3,.22,.015),mat('paper',(.6,.6,.55),.8),None,0,(0,0,.3))
            l=light('POINT',(x-.15,y,1.12),5,(.4,1.,.75) if not red else (1,.4,.3),.15)
            if people:
                J=person(um,head=('headset','cap_hs','headset','cap_hs')[yi] if lang=='ur' else 'headset',name=f'op{ri}{yi}'); J['root'].location=(x-.62,y+.1*r.standard_normal(),-.03); sit(J,True,.10+.12*r.random()); J['neck'].rotation_euler=(0,-.12+.1*r.random(),.25*r.standard_normal()); P.append(J)
                c=mat('chair',(.025,.025,.028),.7); box('cs',(x-.68,y,.46),(.46,.46,.07),c,None,.03); box('cb',(x-.93,y,.86),(.06,.44,.55),c,None,.03); cyl('cl',(x-.68,y,.05),(x-.68,y,.43),.03,.03,mat('rm_tr',(.09,.10,.11),.4,.5))
    if people:
        J=person(um,head='cap',name='cdr'); J['root'].location=(-.9,.25,0); J['shL'].rotation_euler=(.25,.35,0); J['shR'].rotation_euler=(-.25,.35,0); J['elL'].rotation_euler=(-.8,-.3,0); J['elR'].rotation_euler=(.8,-.3,0); P.append(J)
    return P
def beacon(loc,color=(1,.06,.03),r=.09,name='bcn'):
    return loft('bcn',[(-r,.02,-r*.3,r*.3,2),(0,r,-r,r,2),(r,.02,-r*.3,r*.3,2)],emis(name,color,30),None,12,8)[0]

# ------------------------------------------------------------- airbase
def rw_mat(name='asph',col=(.055,.056,.06)):
    if name in MATS: return MATS[name]
    m=mat(name,col,.72,noise=.28,nscale=.35,bump=.25); return m
def strip(x0,x1,y0,y1,z,m): return mesh('strip',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,None,False)
def merged(name,quads,m):
    V=[];F=[]
    for q in quads: k=len(V); V+=q; F.append(tuple(range(k,k+len(q))))
    return mesh(name,V,F,m,None,False)
def rect(x,y,a,b,z): return [(x-a/2,y-b/2,z),(x+a/2,y-b/2,z),(x+a/2,y+b/2,z),(x-a/2,y+b/2,z)]
def hangar(x,y,rot=0,w=24,d=30,h=9,m=None,lit=True,number=None):
    """Hardened aircraft shelter, open front facing local +X."""
    e=empty('has',None,(x,y,0)); e.rotation_euler=(0,0,rot); m=m or mat('conc',(.24,.235,.215),.85,noise=.25,nscale=.6,bump=.3); N=20;V=[];F=[]
    for X in(0,-d):
        for i in range(N+1): t=math.pi*i/N; V.append((X,-w/2*math.cos(t),h*math.sin(t)**.8))
        for i in range(N+1): t=math.pi*i/N; V.append((X,-(w/2-.9)*math.cos(t),(h-.8)*math.sin(t)**.8))
    n=N+1
    for i in range(N): F+=[(i,i+1,2*n+i+1,2*n+i),(n+i,3*n+i,3*n+i+1,n+i+1),(i,n+i,n+i+1,i+1)]
    mesh('hs',V,F,m,e); mesh('bk',[V[3*n+i] for i in range(n)],[tuple(range(n))],m,e,False); strip_=mesh('fl',rect(-d/2,0,d,w*.92,.03),[(0,1,2,3)],mat('concf',(.20,.20,.19),.6,noise=.2),e,False)
    if lit:
        for X in(-6,-16,-25): box('lt',(X,0,h-1.3),(.3,5,.12),emis('hlamp',(1,.82,.55),22),e); 
        light('AREA',(-9,0,h-1.6),1500,(1,.80,.55),7,parent=e)
    return e
def mast(x,y,h=18,en=9000,col=(1,.86,.66),tgt=None):
    s=mat('steel',(.25,.26,.27),.5,.6); cyl('mst',(x,y,0),(x,y,h),.22,.12,s,None,10); box('hd',(x,y,h),(.5,2.4,.8),s,None,.03); t=tgt or(x,y*.4,0); d=(Vector(t)-Vector((x,y,h))).normalized(); 
    for q in(-.8,0,.8): p=Vector((x,y+q,h))+d*.42; disc('lamp',p,d,.3,emis('flood',col,45),None,0,12)
    light('SPOT',Vector((x,y,h))+d*.8,en,col,.6,t,spot=95)
def tower(x,y,m,h=22):
    g=mat('vglass',(.01,.014,.018),.05,0,coat=1); box('tw',(x,y,h*.4),(5,5,h*.8),m,None,.1); loft_=cyl('tc0',(x,y,h*.8),(x,y,h*.86),3.2,4.6,m,None,8); cyl('tc1',(x,y,h*.86),(x,y,h),4.3,5.0,g,None,8); cyl('tc2',(x,y,h),(x,y,h+.6),5.3,5.3,m,None,8); cyl('ant',(x,y,h),(x,y,h+7),.08,.04,mat('steel',(.25,.26,.27),.5,.6)); disc('tl',(x,y,h*.93),(0,0,1),3.9,emis('twl',(.5,.8,.7),1.2)); b=beacon((0,0,0)); b.location=(x,y,h+7.1)
    for z in range(1,6): 
        for q in(-1.2,1.2): box('win',(x-2.52,y+q,z*2.9),(.05,.9,1.1),emis('winw',(1,.75,.42),3) if (z+int(q))%3 else g)
def airbase(country='in',crowd=True,L=2800):
    """Runway along X (centre y=0), taxiway y=95, apron + shelters y>140."""
    gr=mat('grass_'+country,(.085,.088,.040) if country=='in' else (.13,.115,.07),.95,noise=.45,nscale=.05,bump=.5); a=rw_mat(); c=mat('apron',(.19,.188,.175),.75,noise=.22,nscale=.12,bump=.2); wh=mat('mkw',(.62,.62,.60),.7,noise=.25,nscale=.8); ye=mat('mky',(.62,.42,.03),.7,noise=.2)
    strip(-6000,6000,-6000,6000,-.04,gr); strip(-L/2,L/2,-23,23,0,a); strip(-L/2,L/2,-30,-23,-.012,c); strip(-L/2,L/2,23,30,-.012,c); strip(-L/2,L/2,84,106,-.008,a); strip(-420,420,140,235,-.006,c)
    for x in(-L/2+60,-300,0,300,L/2-60): strip(x-12,x+12,23,88,-.010,a); 
    for x in(-300,0,300): strip(x-12,x+12,100,150,-.010,a)
    Q=[rect(x,0,30,.9,.006) for x in np.arange(-L/2+130,L/2-120,50)]+[rect(0,s*21.5,L-10,.9,.006) for s in(1,-1)]
    for e in(1,-1):
        Q+=[rect(e*(L/2-25),y,30,1.8,.006) for y in np.arange(-19.5,20,3.55) if abs(y)>1.2]; Q+=[rect(e*(L/2-300),s*8,50,7,.006) for s in(1,-1)]
        for k,n in((150,3),(450,2),(600,1)): Q+=[rect(e*(L/2-k),s*(7+2.6*j),22,1.8,.006) for s in(1,-1) for j in range(n)]
    merged('marks',Q,wh)
    Y=[rect(0,95,L,.28,.002)]+[rect(x,60,.28,72,.002) for x in(-300,0,300)]+[rect(x,125,.28,60,.002) for x in(-300,0,300)]+[rect(0,150,800,.28,.002)]; merged('ym',Y,ye)
    # tyre rubber
    merged('rub',[rect(e*(L/2-330)+r_*30,s*(2.6+.4*r_),260,.7,.004) for e in(1,-1) for s in(1,-1) for r_ in(0,1,-1)],mat('rub',(.028,.028,.03),.6))
    P=[]
    for x in np.arange(-L/2,L/2+1,50):
        for s in(1,-1): P.append((x,s*24.5,.45))
    def dots(name,P,r,m):
        V=[];F=[]
        for(x,y,z) in P:
            k=len(V); V+=[(x-r,y,z),(x,y-r,z),(x+r,y,z),(x,y+r,z),(x,y,z+r),(x,y,z-r)]; F+=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4),(k+1,k,k+5),(k+2,k+1,k+5),(k+3,k+2,k+5),(k,k+3,k+5)]
        return mesh(name,V,F,m,None,False)
    dots('rwl',P,.24,emis('rwl',(1,.88,.62),90)); dots('txl',[(x,95+s*12,.3) for x in np.arange(-L/2,L/2,30) for s in(1,-1)],.13,emis('txl',(.05,.18,1.),50)); dots('cl',[(x,0,.05) for x in np.arange(-L/2+20,L/2,30)],.07,emis('ccl',(1,.95,.85),30)); dots('thr',[(-L/2-2,y,.3) for y in np.arange(-22,23,3)],.2,emis('thg',(.05,1,.25),45)); dots('end',[(L/2+2,y,.3) for y in np.arange(-22,23,3)],.2,emis('thr',(1,.05,.03),45))
    wl=mat('bldg_'+country,(.40,.37,.30) if country=='in' else (.44,.38,.28),.85,noise=.15,nscale=.5)
    for x in range(-360,361,72): hangar(x,262,-math.pi/2,26,32,9.5,mat('camoH_'+country,(.16,.17,.10) if country=='in' else (.27,.23,.15),.9,noise=.4,nscale=.12,bump=.3))
    tower(-440,215,wl); r=np.random.default_rng(5); g=emis('winw',(1,.75,.42),3)
    for i in range(16):
        x=-900+120*i+r.uniform(-20,20); y=330+r.uniform(0,90); w,d,h=r.uniform(18,46),r.uniform(12,18),r.uniform(4,11); box('bd',(x,y,h/2),(w,d,h),wl,None,.05); box('par',(x,y,h+.25),(w+.6,d+.6,.5),wl)
        merged('w',[[(x-w/2+2+k*3.2,y-d/2-.03,z),(x-w/2+3.4+k*3.2,y-d/2-.03,z),(x-w/2+3.4+k*3.2,y-d/2-.03,z+1.2),(x-w/2+2+k*3.2,y-d/2-.03,z+1.2)] for k in range(int(w/3.2)-1) for z in np.arange(1.2,h-1.3,3.2) if r.random()<.45] or [rect(x,y,.1,.1,-1)],g); cyl('wt',(x+w/4,y,h),(x+w/4,y,h+1.8),1.1,1.1,mat('wtank',(.02,.02,.022),.5),None,12)
    trees([(r.uniform(-1500,1500),r.uniform(420,900)) for _ in range(260)],'round',5); trees([(r.uniform(-1500,1500),-r.uniform(160,700)) for _ in range(200)],'round',6)
    fence(-1400,1400,-120)
    for x in range(-396,400,144): mast(x,236,17,190000,tgt=(x,178,0))
def fence(x0,x1,y):
    s=mat('steel',(.25,.26,.27),.5,.6); merged('fw',[[(x0,y,z),(x1,y,z),(x1,y,z+.03),(x0,y,z+.03)] for z in np.arange(.3,2.6,.24)],s); merged('fp',[[(x-.05,y,0),(x+.05,y,0),(x+.05,y,2.9),(x-.05,y,2.9)] for x in np.arange(x0,x1,3.5)],s)
TREE={}
def trees(P,kind,seed=0,z=None,smin=.75,smax=1.35):
    r=np.random.default_rng(seed)
    if kind not in TREE or TREE[kind].name not in bpy.data.collections:
        root=empty('tree_'+kind); q=np.random.default_rng(1)
        lf=mat('leaf_'+kind,(.030,.055,.018) if kind=='round' else (.018,.040,.022),.9,noise=.5,nscale=2.); tk=mat('trunk',(.06,.045,.03),.9); V=[];F=[]
        def blob(c,R,sq,n=9,m=7):
            k=len(V)
            for i in range(m):
                ph=math.pi*(i+.5)/m
                for j in range(n): th=2*math.pi*j/n; d=R*(1+.28*q.standard_normal()); V.append((c[0]+d*math.sin(ph)*math.cos(th),c[1]+d*math.sin(ph)*math.sin(th),c[2]+d*sq*math.cos(ph)))
            for i in range(m-1):
                for j in range(n): F.append((k+i*n+j,k+(i+1)*n+j,k+(i+1)*n+(j+1)%n,k+i*n+(j+1)%n))
            F.append(tuple(k+j for j in range(n))); F.append(tuple(k+(m-1)*n+j for j in range(n)))
        if kind=='round':
            cyl('tk',(0,0,0),(0,0,3.6),.28,.16,tk,root,7)
            for i in range(9): blob((q.normal(0,1.5),q.normal(0,1.5),4.8+q.normal(0,1.0)),q.uniform(1.2,2.0),.8)
        else:
            cyl('tk',(0,0,0),(0,0,12),.30,.05,tk,root,6)
            for i in range(11):
                u=i/10; R=3.3*(1-u)**.85+.25; z0=1.8+u*11.5; k=len(V); n=14
                for j in range(n): th=2*math.pi*j/n; d=R*(1 if j%2 else .62)*(1+.12*q.standard_normal()); V.append((d*math.cos(th),d*math.sin(th),z0-.45*R*.5))
                V.append((0,0,z0+1.5))
                for j in range(n): F.append((k+j,k+(j+1)%n,k+n))
        mesh('lv',V,F,lf,root,kind=='round'); TREE[kind]=to_collection(root,'tree_'+kind)
    for i,p in enumerate(P):
        x,y=p[:2]; zz=p[2] if len(p)>2 else 0; e=instance(TREE[kind],'t',(x,y,zz-.1),(0,0,r.uniform(0,6.28)),r.uniform(smin,smax))
# ------------------------------------------------------------- terrain
def mountains(size=16000,n=900,seed=3,hmax=2000,valley=900,snow=1250,name='mtn',floor=0.,night=False,green=(.045,.06,.022),axis=0.):
    """Kashmir-type valley along X: ridged Himalayan terrain, conifer/rock/snow by altitude+slope."""
    u=np.linspace(-1,1,n); X,Y=np.meshgrid(u*size/2,u*size/2); k=1/3600.
    w=fbm(X*k*.7,Y*k*.7,seed+5,4)*.5; R=fbm(X*k+w,Y*k+w,seed,10,ridged=True,gain=.53); R=(R-R.min())/(R.max()-R.min())
    yc=axis+350*np.sin(X/2300.)+160*np.sin(X/900.+1); d=np.abs(Y-yc); t=np.clip((d-valley*.45)/(valley*2.6),0,1); ex=np.clip((np.abs(X)-3600)/3200,0,1); t=np.maximum(t,.85*ex); t=t*t*(3-2*t); Z=(t*(.16+.95*R)*hmax + np.clip(1-t*6,0,1)*8*fbm(X/160,Y/160,seed+9,4)); Z+=floor
    if name in MATS: m=MATS[name]
    else:
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new;L=nt.links.new; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95
        g=N('ShaderNodeNewGeometry'); p=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],p.inputs[0]); q=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],q.inputs[0])
        no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.004; no.inputs['Detail'].default_value=9; L(g.outputs['Position'],no.inputs['Vector']); nn=N('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=.05; nn.inputs['Detail'].default_value=6; L(g.outputs['Position'],nn.inputs['Vector'])
        def ramp(a,b_,s): r=N('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b_; L(s,r.inputs[0]); return r.outputs[0]
        def ma(op,a,b_): x=N('ShaderNodeMath'); x.operation=op; (L(a,x.inputs[0]) if hasattr(a,'links') else setattr(x.inputs[0],'default_value',a)); (L(b_,x.inputs[1]) if hasattr(b_,'links') else setattr(x.inputs[1],'default_value',b_)); return x.outputs[0]
        def mixc(f,a,b_):
            x=N('ShaderNodeMix'); x.data_type='RGBA'; L(f,x.inputs[0])
            for s,v in((6,a),(7,b_)): (L(v,x.inputs[s]) if hasattr(v,'links') else setattr(x.inputs[s],'default_value',(*v,1)))
            return x.outputs[2]
        gz=ma('ADD',p.outputs[2],ma('MULTIPLY',ma('SUBTRACT',no.outputs[0],.5),900.)); veg=mixc(ramp(.35,.65,nn.outputs[0]),green,tuple(c*.45 for c in green)); rock=mixc(ramp(.35,.65,nn.outputs[0]),(.11,.10,.09),(.055,.052,.05))
        c1=mixc(ramp(snow*.55,snow*.85,gz),veg,rock); c1=mixc(ma('SUBTRACT',1.,ramp(.50,.72,q.outputs[2])),c1,rock); sn=ma('MULTIPLY',ramp(snow*.85,snow*1.15,gz),ramp(.42,.66,q.outputs[2])); L(mixc(sn,c1,(.80,.84,.90)),b.inputs['Base Color'])
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=10; b.inputs['Specular IOR Level'].default_value=0; L(nn.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m
    o=grid(name,X,Y,Z,m)
    def h(x,y):
        i=(np.asarray(x)/size+.5)*(n-1); j=(np.asarray(y)/size+.5)*(n-1); from scipy.ndimage import map_coordinates; return map_coordinates(Z,[np.atleast_1d(j),np.atleast_1d(i)],order=1,mode='nearest')
    return o,h
def cloud_sea(size=14000,n=900,seed=2,h=620,z=0.,col=(.80,.84,.92),emit=(.050,.072,.130)):
    u=np.linspace(-1,1,n); X,Y=np.meshgrid(u*size/2,u*size/2); k=1/1500.; a=lambda c,sd,o: np.sqrt(fbm(X*k*c,Y*k*c,sd,o,gain=.45)**2+.012); big=fbm(X*k*.45,Y*k*.45,seed+4,3); Z=z+h*(.60*big+.32*a(1.4,seed,2)+.15*a(3.6,seed+7,2)+.055*a(9,seed+8,2)+.022*a(22,seed+9,2))
    m=mat('cloudsea',col,1.); bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Emission Color'].default_value=(*emit,1); bs.inputs['Emission Strength'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0
    return grid('sea',X,Y,Z,m)
# ------------------------------------------------------------- towns
def pk_town(cx,cy,nx,ny,seed=0,lit=.35,step=17,mosque=True,skip=None):
    """Potohar/Punjab urban fabric: flat-roofed brick & plaster houses, parapets, stair-heads, water tanks, minarets."""
    r=np.random.default_rng(seed); cols=[(.36,.25,.18),(.42,.36,.27),(.46,.42,.35),(.30,.19,.13),(.38,.36,.33)]; B={i:([],[]) for i in range(5)}; W=([],[]); K=([],[])
    def add(T,x,y,z,a,b,h):
        V,F=T; k=len(V); V+=[(x-a/2,y-b/2,z),(x+a/2,y-b/2,z),(x+a/2,y+b/2,z),(x-a/2,y+b/2,z),(x-a/2,y-b/2,z+h),(x+a/2,y-b/2,z+h),(x+a/2,y+b/2,z+h),(x-a/2,y+b/2,z+h)]; F+=[(k+4,k+5,k+6,k+7),(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7)]
    for i in range(nx):
        for j in range(ny):
            x=cx+(i-nx/2)*step+(6 if (i//5)%2 else 0)+r.uniform(-1.5,1.5)+7*(i//6); y=cy+(j-ny/2)*step+r.uniform(-1.5,1.5)+8*(j//5)
            if r.random()<.10 or (skip and skip(x,y)): continue
            a,b=r.uniform(9,14.5),r.uniform(9,14.5); fl=int(r.choice([1,2,2,3,3,4])); h=3.3*fl; T=B[int(r.integers(0,5))]; add(T,x,y,0,a,b,h)
            for sx,sy,la,lb in((0,b/2,a,.22),(0,-b/2,a,.22),(a/2,0,.22,b),(-a/2,0,.22,b)): add(T,x+sx,y+sy,h,la,lb,.95)
            if r.random()<.7: add(T,x+a*.25,y+b*.25,h,3,3.4,2.6)
            if r.random()<.6: add(K,x-a*.25,y-b*.2,h+.6,1.5,1.5,1.5)
            for z in range(fl):
                for sx,sy in((0,-1),(1,0),(0,1),(-1,0)):
                    for q in(-.27,.27):
                        if r.random()<lit*.5: (add(W,x+q*a,y+sy*(b/2+.02),z*3.3+1.1,1.3,.06,1.25) if sy else add(W,x+sx*(a/2+.02),y+q*b,z*3.3+1.1,.06,1.3,1.25))
    for i,(V,F) in B.items():
        if F: mesh('tw',V,F,mat(f'pkh{i}',cols[i],.9,noise=.2,nscale=.4),None,False)
    if W[1]: mesh('tww',*W,emis('winw',(1,.75,.42),3),None,False)
    if K[1]: mesh('twk',*K,mat('wtank',(.02,.02,.022),.5),None,False)
    if mosque: mosque_(cx+nx*step*.12,cy-ny*step*.1)
def mosque_(x,y):
    w=mat('mosq',(.58,.56,.50),.7); g=mat('mosg',(.05,.22,.12),.4); box('mq',(x,y,4),(22,18,8),w,None,.05); 
    def dome(cx,cy,z,R): loft('dm',[(0,R*.92,-R*.92,R*.92,2),(R*.35,R*1.02,-R*1.02,R*1.02,2),(R*.8,R*.78,-R*.78,R*.78,2),(R*1.15,R*.32,-R*.32,R*.32,2),(R*1.45,.05,-.05,.05,2)],g,None,24,20)[0].matrix_world=Matrix.Translation((cx,cy,z))@Euler((0,-math.pi/2,0)).to_matrix().to_4x4()
    dome(x,y,8,5.); dome(x-7.5,y,8,2.4); dome(x+7.5,y,8,2.4)
    for sx in(1,-1):
        cx,cy=x+sx*13,y-9; cyl('mn',(cx,cy,0),(cx,cy,24),1.4,1.0,w,None,14); cyl('mb',(cx,cy,17),(cx,cy,17.8),1.9,1.9,w,None,14); cyl('mb',(cx,cy,24),(cx,cy,24.8),1.7,1.7,w,None,14); cyl('mc',(cx,cy,24.8),(cx,cy,27.5),.8,.8,w,None,12); dome(cx,cy,27.5,1.1); disc('ml',(cx,cy-1.2,20),(0,-1,0),.3,emis('mlg',(.2,1,.45),12))
def kashmir_house(x,y,z,rot,r,big=1.):
    e=empty('kh',None,(x,y,z)); e.rotation_euler=(0,0,rot); w,d,h=9*big,7.5*big,6.2*big; b=mat('kbrick',(.27,.13,.08),.9,noise=.25,nscale=2.); t=mat('kwood',(.13,.075,.035),.8); ro=mat(('ktin1','ktin2','ktin3')[int(r.integers(0,3))],((.20,.21,.22),(.22,.06,.045),(.07,.13,.09))[int(r.integers(0,3))],.45,.4,noise=.15); box('kb',(0,0,h/2),(w,d,h),b,e); box('kt',(0,0,h*.5),(w+.12,d+.12,.25),t,e)
    o=.9; H=3.6*big; V=[(-w/2-o,-d/2-o,h),(w/2+o,-d/2-o,h),(w/2+o,d/2+o,h),(-w/2-o,d/2+o,h),(-w/2-o,0,h+H),(w/2+o,0,h+H)]; mesh('kr',V,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],ro,e,False)
    for zz in(1.1,h*.5+.9):
        for q in(-.3,0,.3):
            for s in(1,-1): box('kw',(q*w,s*(d/2+.03),zz+.6),(1.1,.06,1.35),emis('winw',(1,.75,.42),3) if r.random()<.45 else mat('vglass',(.01,.014,.018),.05,0,coat=1),e); box('kf',(q*w,s*(d/2+.02),zz+.6),(1.35,.05,1.6),t,e)
def road(pts,w=8.,z=.08,marks=True,hf=None):
    m=rw_mat('road',(.05,.05,.052)); wl=mat('mkw',(.62,.62,.60),.7,noise=.25,nscale=.8); P=[Vector((*p[:2],0)) for p in pts]
    V=[];F=[];Q=[];n=len(P)
    for i,p in enumerate(P):
        t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); s=Vector((-t.y,t.x,0)); zz=(float(hf(p.x,p.y)[0]) if hf else 0)+z; V+=[(p+s*w/2)+Vector((0,0,zz)),(p-s*w/2)+Vector((0,0,zz))]
        if i<n-1: F.append((2*i,2*i+1,2*i+3,2*i+2))
        if marks and i%2==0 and i<n-1:
            q=p.lerp(P[i+1],.6); Q.append([p+s*.08+Vector((0,0,zz+.02)),p-s*.08+Vector((0,0,zz+.02)),q-s*.08+Vector((0,0,zz+.02)),q+s*.08+Vector((0,0,zz+.02))])
    mesh('road',V,F,m,None,False); marks and merged('rm',Q,wl)
def signboard(tex,x,y,z,rot,w=4.,h=4.,leg=2.4):
    e=empty('sg',None,(x,y,z)); e.rotation_euler=(0,0,rot); s=mat('steel',(.25,.26,.27),.5,.6)
    for q in(-w*.35,w*.35): cyl('lg',(.06,q,0),(.06,q,leg+h),.07,.07,s,e,8)
    box('bk',(.03,0,leg+h/2),(.04,w,h),s,e); flat_decal(e,f'{TEX}/{tex}.png',[(-.0,w/2,leg),(-.0,-w/2,leg),(-.0,-w/2,leg+h),(-.0,w/2,leg+h)],.12); return e

def drone(name='Drone'):
    """Generic one-way delta drone."""
    r=empty(name); p=mat('drn',(.16,.165,.17),.6,noise=.1); d=mat('chas',(.02,.02,.018),.8)
    loft('b',[(1.7,.02,-.02,.02,2),(1.3,.16,-.15,.16,2),(-1.0,.19,-.17,.19,2),(-1.5,.08,-.08,.08,2)],p,r,20,24); wing('w',[(1.0,.1,0,2.2,.05),(-.75,1.25,0,.55,.05)],p,r)
    for s in(1,-1): wing('f',[(-.6,-.3,s*1.25,.6,.05),(-.75,.35,s*1.25,.45,.05)],p,r,True,False)
    pr=empty('prop',r,(-1.55,0,0)); box('bl',(0,0,0),(.03,.95,.07),d,pr); disc('core',(-1.52,0,.05),(-1,0,0),.05,emis('core_dr',(1,.35,.08),14),r); return r
