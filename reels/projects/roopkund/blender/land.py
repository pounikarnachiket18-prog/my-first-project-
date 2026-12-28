"""Himalayan ground: heightfields, snow/rock shader, sky, haze, mist cards, scree, and the Roopkund bowl. Metres."""
import os
from core import *
from scipy.ndimage import gaussian_filter, map_coordinates
TEX=os.environ.get('ROOP_TEX','/tmp/tex')
def nd(N,L,op,a,b=0.,c=None):
    m=N('ShaderNodeMath'); m.operation=op
    for i,q in enumerate((a,b)+((c,) if c is not None else ())):
        if hasattr(q,'node'): L(q,m.inputs[i])
        else: m.inputs[i].default_value=q
    return m.outputs[0]
def mixc(N,L,f,a,b,mode='MIX'):
    m=N('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    if hasattr(f,'node'): L(f,m.inputs[0])
    else: m.inputs[0].default_value=f
    for i,q in((6,a),(7,b)):
        if hasattr(q,'node'): L(q,m.inputs[i])
        else: m.inputs[i].default_value=(*q,1)
    return m.outputs[2]
def rmp(N,L,src,st):
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=st[0][0]; e[0].color=(*st[0][1],1); e[1].position=st[-1][0]; e[1].color=(*st[-1][1],1)
    for p,c in st[1:-1]: q=e.new(p); q.color=(*c,1)
    L(src,r.inputs[0]); return r.outputs[0]
def ns(N,L,vec,s,d=6,ro=.55,sc=None,dist=0.):
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=dist
    if sc: mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L(vec,mp.inputs[0]); vec=mp.outputs[0]
    L(vec,n.inputs[0]); return n.outputs[0]
def ground_mat(name,k=1.,snow=(.62,.80),rockA=(.085,.075,.068),rockB=(.27,.235,.20),snowline=None,bump=1.,warm=(1,1,1),snowcol=(.80,.85,.93),snow_attr=False):
    """k: feature size in metres. snow: range of (normal.z + noise) where snow sticks."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.2; tc=N('ShaderNodeTexCoord'); P=tc.outputs['Object']; g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); up=sp.outputs[2]
    big=ns(N,L,P,.05/k,5); st=ns(N,L,P,.12/k,8,.62,(.35,.35,2.2),.6); fi=ns(N,L,P,.9/k,9,.72); mc_=ns(N,L,P,7/k,6,.7)
    rock=rmp(N,L,st,[(.30,rockA),(.46,tuple((a+b_)/2*w for a,b_,w in zip(rockA,rockB,(1.08,1,.9)))),(.60,rockB),(.74,tuple(c*.62 for c in rockB))]); rock=mixc(N,L,.8,rock,rmp(N,L,fi,[(.30,(.32,.32,.34)),(.50,(.85,.84,.82)),(.72,(1.5,1.46,1.4))]),'MULTIPLY')
    f=nd(N,L,'ADD',up,nd(N,L,'MULTIPLY',nd(N,L,'SUBTRACT',big,.5),.45)); f=nd(N,L,'ADD',f,nd(N,L,'MULTIPLY',nd(N,L,'SUBTRACT',fi,.5),.42))
    if snowline: ps=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],ps.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=snowline[0]; mr.inputs[2].default_value=snowline[1]; mr.inputs[3].default_value=-.5; mr.inputs[4].default_value=.12; L(ps.outputs[2],mr.inputs[0]); f=nd(N,L,'ADD',f,mr.outputs[0])
    if snow_attr: at=N('ShaderNodeVertexColor'); at.layer_name='snow'; sa=N('ShaderNodeSeparateColor'); L(at.outputs[0],sa.inputs[0]); f=nd(N,L,'ADD',f,nd(N,L,'SUBTRACT',nd(N,L,'MULTIPLY',sa.outputs[0],1.2),.6))
    mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=snow[0]; mr.inputs[2].default_value=snow[1]; L(f,mr.inputs[0]); s=mr.outputs[0]
    L(mixc(N,L,s,rock,mixc(N,L,mc_,tuple(c*.93 for c in snowcol),snowcol)),b.inputs['Base Color']); ro=N('ShaderNodeMapRange'); ro.inputs[3].default_value=.92; ro.inputs[4].default_value=.55; L(s,ro.inputs[0]); L(ro.outputs[0],b.inputs['Roughness'])
    inv=nd(N,L,'SUBTRACT',1.,nd(N,L,'MULTIPLY',s,.86)); h=nd(N,L,'ADD',nd(N,L,'MULTIPLY',st,2.2),nd(N,L,'ADD',fi,nd(N,L,'MULTIPLY',mc_,.16))); h=nd(N,L,'ADD',nd(N,L,'MULTIPLY',h,inv),nd(N,L,'MULTIPLY',big,.8)); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85*bump; bp.inputs['Distance'].default_value=1.1*k; L(h,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m; return m
def erode(z,cell,it=60,talus=.9,flow=0.):
    """thermal relaxation: turns noise spikes into straight scree slopes under sharp ridges"""
    for _ in range(it):
        for ax in(0,1):
            for s in(1,-1):
                d=z-np.roll(z,s,ax); ex=np.clip(d-talus*cell,0,None)*.22; z=z-ex; z=z+np.roll(ex,-s,ax)
    return z
def gullies(z,cell,amp,n=5):
    """crude drainage: carve where the surface is concave at several scales"""
    for k in range(n): s=(1.4*2**k); c=gaussian_filter(z,s)-z; z=z-np.clip(c,0,None)*amp*(.8**k)
    return z
def haze(col=(.42,.60,.86),d0=300,d1=9000,mx=.8,power=.8,low=None,skip=()):
    """aerial perspective in the material; low=(z0,z1,colour,amount): valley mist by height. Costs no volume rendering."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('hz') or m.name in skip: continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        N=nt.nodes.new; L=nt.links.new; s=o.inputs[0].links[0].from_socket; cd=N('ShaderNodeCameraData'); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=d0; mr.inputs[2].default_value=d1; L(cd.outputs['View Distance'],mr.inputs[0]); p=nd(N,L,'MULTIPLY',nd(N,L,'POWER',mr.outputs[0],power),mx); c=col
        if low:
            g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); q=N('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; q.inputs[1].default_value=low[1]; q.inputs[2].default_value=low[0]; q.inputs[3].default_value=0; q.inputs[4].default_value=low[3]; n=ns(N,L,g.outputs['Position'],1/(low[1]-low[0]+1)*1.4,5,.55); L(nd(N,L,'ADD',sp.outputs[2],nd(N,L,'MULTIPLY',nd(N,L,'SUBTRACT',n,.5),(low[1]-low[0])*1.1)),q.inputs[0]); w=nd(N,L,'MULTIPLY',q.outputs[0],nd(N,L,'MINIMUM',nd(N,L,'MULTIPLY',mr.outputs[0],7.),1.)); c=mixc(N,L,w,col,low[2]); p=nd(N,L,'MAXIMUM',p,w)
        lp=N('ShaderNodeLightPath'); p=nd(N,L,'MULTIPLY',p,lp.outputs[0]); e=N('ShaderNodeEmission'); 
        if hasattr(c,'node'): L(c,e.inputs[0])
        else: e.inputs[0].default_value=(*c,1)
        x=N('ShaderNodeMixShader'); L(p,x.inputs[0]); L(s,x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m['hz']=1
def sky(st,cloud=.0,strength=1.,ccol=(1,1,1),scale=(1.5,1.5,5.),seed=0.,th=(.52,.68),sundir=None,suncol=(1,.75,.45)):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; bg=nt.nodes.get('Background') or N('ShaderNodeBackground'); tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); c=rmp(N,L,sp.outputs[2],st)
    if cloud:
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; mp.inputs['Location'].default_value=(seed,seed*.7,0); L(tc.outputs['Generated'],mp.inputs[0]); n=ns(N,L,mp.outputs[0],1.7,10,.55,None,.15); f=rmp(N,L,n,[(th[0],(0,0,0)),(th[1],(cloud,)*3)]); n2=ns(N,L,mp.outputs[0],3.4,8,.6); c=mixc(N,L,f,c,mixc(N,L,rmp(N,L,n2,[(.35,(0,0,0)),(.62,(1,1,1))]),tuple(q*.74 for q in ccol),ccol))
    if sundir:
        dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(tc.outputs['Generated'],dt.inputs[0]); dt.inputs[1].default_value=Vector(sundir).normalized(); g=nd(N,L,'POWER',nd(N,L,'MAXIMUM',dt.outputs['Value'],0.),9.); c=mixc(N,L,nd(N,L,'MULTIPLY',g,.75),c,suncol)
    L(c,bg.inputs[0]); bg.inputs[1].default_value=strength; return w
def suncard(d,strength,color=(1,.95,.86),angle=.8):
    """sun from direction d (towards the sun)"""
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=color; l.angle=math.radians(angle); o=bpy.data.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); return link(o)
def fog_png(s):
    p=f'{TEX}/mist{s}.png'
    if not os.path.exists(p):
        import cv2; os.makedirs(TEX,exist_ok=True); y,x=np.mgrid[0:512,0:1024]; n=fbm(x/210.,y/95.,40+s,8)+.35*fbm(x/60.,y/38.,90+s,5); u=np.abs(x-512)/512; v=y/512-.55; a=np.clip(1-u**2,0,1)**1.3*np.exp(-(v/.22)**2)*np.clip(.55+1.35*n,0,1); a=np.clip(a*1.2,0,1)*np.clip((512-y)/90,0,1)*np.clip(y/90,0,1); l=np.clip(.86+.35*n,.6,1); cv2.imwrite(p,(np.dstack([l,l,l,a])*255).astype(np.uint8))
    return p
def mist(loc,w,h,cam,col=(.86,.92,1.),op=.6,s=0):
    m=bpy.data.materials.new('mist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(fog_png(s%5),check_existing=True); t.extension='CLIP'; e=N('ShaderNodeEmission'); L(mixc(N,L,1.,t.outputs[0],col,'MULTIPLY'),e.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); lp=N('ShaderNodeLightPath'); x=N('ShaderNodeMixShader'); L(nd(N,L,'MULTIPLY',nd(N,L,'MULTIPLY',t.outputs[1],op),lp.outputs[0]),x.inputs[0]); L(tr.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); m['hz']=1
    c=card('mist',w,h,m,None,loc); k=c.constraints.new('TRACK_TO'); k.target=cam; k.track_axis='TRACK_Z'; k.up_axis='UP_Y'; c.visible_shadow=False; c.visible_diffuse=False; c.visible_glossy=False; return c
def rocks(k=6,m=None,detail=4):
    P=[]
    for i in range(k):
        r=np.random.default_rng(50+i); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail,radius=1); o=bpy.context.object; me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        for _ in range(16): n=r.normal(size=3); n/=np.linalg.norm(n); d=r.uniform(.52,.85); e=co@n-d; co-=np.outer(np.maximum(e,0)*.94,n)
        co*=(1,r.uniform(.6,1),r.uniform(.42,.85)); co+=.025*np.sin(co[:,[1,2,0]]*6+i); me.vertices.foreach_set('co',co.ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.45); me.materials.append(m); bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None; P.append(me)
    return P
def put(me,loc,rot=(0,0,0),s=1.,name='i'): o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3 if np.isscalar(s) else s; bpy.context.scene.collection.objects.link(o); return o
def stone_mat(name='stone',a=(.13,.115,.10),b=(.40,.36,.31),snow=True,k=1.):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.9; bs.inputs['Specular IOR Level'].default_value=.2; tc=N('ShaderNodeTexCoord'); f=ns(N,L,tc.outputs['Object'],1.7*k,9,.7); oi=N('ShaderNodeObjectInfo'); c=rmp(N,L,f,[(.28,a),(.5,tuple((x+y)/2 for x,y in zip(a,b))),(.72,b)]); c=mixc(N,L,1.,c,rmp(N,L,oi.outputs['Random'],[(0,(.60,.58,.57)),(.5,(1,.96,.9)),(1,(1.25,1.12,.98))]),'MULTIPLY')
    if snow: g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=1.24; mr.inputs[2].default_value=1.40; L(nd(N,L,'ADD',sp.outputs[2],nd(N,L,'ADD',nd(N,L,'MULTIPLY',f,.5),nd(N,L,'MULTIPLY',oi.outputs['Random'],.25))),mr.inputs[0]); c=mixc(N,L,mr.outputs[0],c,(.80,.85,.92))
    L(c,bs.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.1; L(f,bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal']); MATS[name]=m; return m
# ---------------------------------------------------------------- big range (shots 1, 2, 3, 5a)
def range_h(X,Y,seed=3,relief=2600,valley=None,wl=5200.,cell=None):
    """ridged Himalayan relief with a flight valley along +X"""
    wx=fbm(X/wl*1.3,Y/wl*1.3,seed+7,4)*.35; wy=fbm(X/wl*1.3+9,Y/wl*1.3,seed+8,4)*.35; r=fbm(X/wl+wx,Y/wl+wy,seed,9,True,.52); r2=fbm(X/wl*2.6+wx,Y/wl*2.6-wy,seed+3,8,True,.5); z=relief*(1.25*np.clip(r-.28,0,None)**1.18+.42*r*r2)
    if valley: c=valley(X); d=np.abs(Y-c); w=np.clip((d-140)/1500,0,1); z=z*(.10+.90*w**.85)+w**1.4*relief*.18
    if cell: z=erode(z,cell,40,1.15); z=gullies(z,cell,.55)
    return z
# ---------------------------------------------------------------- Roopkund bowl
LAKE_R=15.
def lake_r(an): return LAKE_R*(1+.055*np.sin(an*2+.6)+.035*np.sin(an*3+2.)+.018*np.sin(an*7+1))
def bowl_h(X,Y,fine=True):
    """lake surface z=0. steep wall behind (+Y) and to the sides, open scree fan towards the camera (-Y)"""
    an=np.arctan2(Y,X); R=np.hypot(X,Y); d=R-lake_r(an); n=fbm(X/60,Y/60,11,7,True); m=fbm(X/14,Y/14,12,6); back=np.clip(.5+.62*np.sin(an+.12),0,1); steep=.13+.80*back**1.05; p=np.clip(d,0,None)
    z=np.where(d<0,np.maximum(d*.13,-1.25),0.)+p*.085*(1-np.exp(-p/5)); e=np.clip(d-5,0,None); z=z+steep*e*(1-np.exp(-e/22))*(1-.35*np.clip(e/420,0,1)); a=np.clip(d/40,0,1)
    z=z+a*(n-.42)*(7+50*back)+a**1.6*np.clip(e/160,0,1)*(fbm(X/150,Y/150,14,8,True)-.35)*150*(.12+1.05*back); z=z+np.clip(d/6,0,1)*m*1.0*(.3+.7*a)
    if fine: z=z+np.clip((d+4)/4,0,1)*fbm(X/2.6,Y/2.6,13,5)*.20+np.clip((d+1)/3,0,1)*fbm(X/.8,Y/.8,17,4)*.05
    return z
def snow_h(X,Y):
    """0..1 snow cover: drifts in hollows, along the back shore and up the wall"""
    an=np.arctan2(Y,X); d=np.hypot(X,Y)-lake_r(an); b=np.clip(.5+.62*np.sin(an+.12),0,1); q=fbm(X/9,Y/9,51,7); q2=fbm(X/38,Y/38,52,5); v=.30+1.25*q+.7*q2+.34*b-.30*np.clip(1-np.abs(d-7)/9,0,1)*(1-b)+.12*np.clip(d/60,0,1); g=np.clip((v-.50)/.16,0,1); return g*g*(3-2*g)*np.clip((d+.3)/.8,0,1)
def lake_maps(n=2600,ext=18.):
    """baked maps for the lake: R ice thickness 0..1, G snow on ice, B fractures, A height; computed once"""
    import cv2; p=f'{TEX}/lake_{n}.png'
    if os.path.exists(p): return p
    from scipy.spatial import cKDTree
    os.makedirs(TEX,exist_ok=True); x=np.linspace(-ext,ext,n,dtype=np.float32); X,Y=np.meshgrid(x,x); g=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); f=.10+.052*Y-.014*X+1.05*fbm(X/8.5,Y/8.5,71,8)+.20*fbm(X/1.6,Y/1.6,72,5); d=np.hypot(X,Y)-lake_r(np.arctan2(Y,X)); f=f+.30*g(-1.6,.2,d)*g(-9,4,Y)      # shore ice
    solid=g(.10,.17,f); r=np.random.default_rng(4); P=r.uniform(-ext,ext,(5200,2)); wx=X+.35*fbm(X/1.1,Y/1.1,73,4); wy=Y+.35*fbm(X/1.1,Y/1.1,74,4); dd,ii=cKDTree(P).query(np.stack([wx,wy],-1).reshape(-1,2).astype(np.float32),k=2,workers=4); e=(dd[:,1]-dd[:,0]).reshape(n,n); c=ii[:,0].reshape(n,n); fc=np.zeros(len(P)); cn=np.bincount(c.ravel(),minlength=len(P)); fc=np.bincount(c.ravel(),f.ravel(),minlength=len(P))/np.maximum(cn,1); sel=(fc+r.normal(0,.045,len(P)))>.045; gap=g(.05,.11,e+.10*(fbm(X/.5,Y/.5,75,3)))      # floes: whole cells break off the sheet
    floe=sel[c]*gap*(f<.17)*(f>-.09); ice=np.maximum(solid,floe*.72); th=np.where(solid>.5,.45+.55*g(.12,.42,f),.42+.25*r.random(len(P))[c]*floe)*np.clip(ice*1.5,0,1)
    sn=g(-.10,.16,fbm(X/3.4+.6*fbm(X/5,Y/5,76,3),Y/1.9,77,8)+.55*(f-.30))*solid; sn=np.maximum(sn,floe*g(.45,.8,r.random(len(P))[c])*.75)       # wind-blown snow, streaked along X
    cr=np.zeros((n,n),np.float32); rr=np.random.default_rng(12)
    for k in range(34):       # long branching fractures
        a=rr.uniform(0,2*np.pi); q=np.array(rr.uniform(-12,12,2)); L=rr.uniform(3,15); pts=[q.copy()]; w=1 if k>9 else 2
        for _ in range(int(L/.22)): a+=rr.normal(0,.20); q=q+.22*np.array((np.cos(a),np.sin(a))); pts.append(q.copy())
        cv2.polylines(cr,[((np.array(pts)+ext)/(2*ext)*(n-1)*8).astype(np.int32)],False,1.,w,cv2.LINE_AA,3)
        if rr.random()<.6: 
            q=pts[len(pts)//2].copy(); a+=rr.choice((-1,1))*rr.uniform(.6,1.2); pts=[q.copy()]
            for _ in range(int(L/.5)): a+=rr.normal(0,.22); q=q+.22*np.array((np.cos(a),np.sin(a))); pts.append(q.copy())
            cv2.polylines(cr,[((np.array(pts)+ext)/(2*ext)*(n-1)*8).astype(np.int32)],False,.8,1,cv2.LINE_AA,3)
    cr=np.clip(cr+.35*cv2.GaussianBlur(cr,(0,0),2.2),0,1)*(1-.75*sn); h=np.clip(th*.45+sn*(.35+.5*(fbm(X/1.2,Y/.7,78,6)+.3)),0,1)*ice
    cv2.imwrite(p,(np.dstack([cr,sn,th,np.clip(h,0,1)])*65535).astype(np.uint16)); return p
def lake_surface():
    """water with real depth over a stony bed, plus the ice from lake_maps"""
    ext=18.; m=bpy.data.materials.new('lakew'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); P=g.outputs['Position']; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/(2*ext),-1/(2*ext),1); mp.inputs['Location'].default_value=(.5,.5,0); L(P,mp.inputs[0])
    t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(lake_maps()); t.image.colorspace_settings.name='Non-Color'; t.image.alpha_mode='CHANNEL_PACKED'; t.interpolation='Cubic'; t.extension='EXTEND'; L(mp.outputs[0],t.inputs[0]); sc=N('ShaderNodeSeparateColor'); L(t.outputs[0],sc.inputs[0]); th,sn,cr=sc.outputs[0],sc.outputs[1],sc.outputs[2]; h=t.outputs[1]
    at=N('ShaderNodeAttribute'); at.attribute_name='depth'; dep=at.outputs['Fac']
    # water: see the bed through it, absorbing with depth
    ab=nd(N,L,'SUBTRACT',1.,nd(N,L,'EXPONENT',nd(N,L,'MULTIPLY',dep,-3.1))); body=N('ShaderNodeBsdfDiffuse'); L(rmp(N,L,nd(N,L,'MULTIPLY',dep,.8),[(0,(.050,.105,.085)),(.35,(.018,.085,.085)),(1,(.006,.045,.058))]),body.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.70,.86,.80,1); w=N('ShaderNodeMixShader'); L(ab,w.inputs[0]); L(tr.outputs[0],w.inputs[1]); L(body.outputs[0],w.inputs[2])
    n1=ns(N,L,P,1.9,5,.55,(1.,2.2,1.)); n2=ns(N,L,P,7.,4,.5,(1.,1.8,1.)); bw=N('ShaderNodeBump'); bw.inputs['Strength'].default_value=.22; bw.inputs['Distance'].default_value=.05; L(nd(N,L,'ADD',n1,nd(N,L,'MULTIPLY',n2,.3)),bw.inputs['Height']); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.05; L(bw.outputs[0],gl.inputs['Normal']); fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.333; L(bw.outputs[0],fr.inputs['Normal']); w2=N('ShaderNodeMixShader'); L(fr.outputs[0],w2.inputs[0]); L(w.outputs[0],w2.inputs[1]); L(gl.outputs[0],w2.inputs[2])
    # ice: thin = dark and glassy, thick = grey-blue with bubbles, snow on top = white and rough
    bub=ns(N,L,P,2.3,9,.72); fro=ns(N,L,P,14.,6,.7); c=rmp(N,L,th,[(.30,(.055,.125,.135)),(.55,(.20,.31,.335)),(.80,(.36,.46,.49)),(1.,(.47,.56,.58))]); c=mixc(N,L,.75,c,rmp(N,L,bub,[(.28,(.55,.60,.64)),(.50,(1,1,1)),(.70,(1.55,1.5,1.45))]),'MULTIPLY'); c=mixc(N,L,nd(N,L,'MULTIPLY',cr,.62),c,(.66,.74,.77)); sc_=mixc(N,L,fro,(.70,.74,.79),(.86,.88,.91)); c=mixc(N,L,sn,c,sc_)
    b=N('ShaderNodeBsdfPrincipled'); L(c,b.inputs['Base Color']); ro=N('ShaderNodeMapRange'); ro.inputs[3].default_value=.20; ro.inputs[4].default_value=.85; L(sn,ro.inputs[0]); L(nd(N,L,'ADD',ro.outputs[0],nd(N,L,'MULTIPLY',fro,.12)),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.45; bi=N('ShaderNodeBump'); bi.inputs['Strength'].default_value=.8; bi.inputs['Distance'].default_value=.16; L(nd(N,L,'ADD',h,nd(N,L,'ADD',nd(N,L,'MULTIPLY',fro,.05),nd(N,L,'MULTIPLY',cr,-.10))),bi.inputs['Height']); L(bi.outputs[0],b.inputs['Normal'])
    a=N('ShaderNodeMapRange'); a.interpolation_type='SMOOTHSTEP'; a.inputs[1].default_value=.20; a.inputs[2].default_value=.36; L(th,a.inputs[0]); x=N('ShaderNodeMixShader'); L(a.outputs[0],x.inputs[0]); L(w2.outputs[0],x.inputs[1]); L(b.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0])
    v=np.linspace(-ext,ext,420); X,Y=np.meshgrid(v,v); import cv2; H=cv2.resize(cv2.imread(lake_maps(),-1)[...,3].astype(np.float32)/65535,(420,420),interpolation=cv2.INTER_AREA); H=cv2.resize(H,(420,420)); O=grid('lake',X,Y,H*.10,m); at=O.data.attributes.new('depth','FLOAT','POINT'); at.data.foreach_set('value',np.clip(-bowl_h(X,Y),0,3).astype(np.float32).ravel()); return O
def slabs(k,detail=2,m=None):
    """angular shattered slate"""
    P=rocks(k,m,detail)
    for i,me in enumerate(P):
        r=np.random.default_rng(300+i); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)*(1,r.uniform(.55,.95),r.uniform(.28,.70)); me.vertices.foreach_set('co',co.ravel()); me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); me.name=f'slab{i}'
    return P
def scree_tiles(k,m,size=2.4,n=420,seed=0,big=.16):
    """flat patches of a few hundred stones, instanced over the ground"""
    B=[]; 
    for me in slabs(9,2 if n<425 or big<.2 else 1,None): co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); B.append((co.reshape(-1,3),np.array([p.vertices[:] for p in me.polygons])))
    out=[]
    for q in range(k):
        r=np.random.default_rng(seed+q); V=[];F=[];o=0
        for i in range(n):
            v,f=B[r.integers(9)]; s=min(big,.014*r.random()**(-.55)); R=np.array(Euler((r.normal()*.35,r.normal()*.35,r.uniform(0,6.28))).to_matrix()); rad=size*.62*math.sqrt(r.random()); a=r.uniform(0,6.28); V.append(v*s@R.T+(rad*math.cos(a),rad*math.sin(a),s*.10)); F.append(f+o); o+=len(v)
        V=np.concatenate(V);F=np.concatenate(F); me=bpy.data.meshes.new(f'scree{q}'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(m); out.append(me)
    return out
def slate_mat():
    m=bpy.data.materials.new('slate'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.3; b.inputs['Roughness'].default_value=.8; g=N('ShaderNodeNewGeometry'); f=ns(N,L,g.outputs['Position'],9,8,.7); c=rmp(N,L,g.outputs['Random Per Island'],[(0,(.075,.070,.068)),(.30,(.155,.140,.125)),(.60,(.215,.190,.160)),(.82,(.165,.120,.088)),(1,(.30,.275,.24))]); L(mixc(N,L,.8,c,rmp(N,L,f,[(.30,(.45,.45,.47)),(.52,(1,1,1)),(.72,(1.5,1.45,1.35))]),'MULTIPLY'),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.012; L(f,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
