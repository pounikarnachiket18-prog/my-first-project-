"""Core helpers: lofting, materials, render setup. Units = metres, aircraft nose = +X, up = +Z."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler
from scipy.interpolate import PchipInterpolator

SAFFRON=(1.0,.22,.02); GREEN=(.01,.22,.03); WHITE=(.8,.8,.8)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s=bpy.context.scene
    s.render.fps=24
    return s

def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); o.location=loc; o.rotation_mode='XYZ'; return link(o,parent)

def mesh(name,verts,faces,mat=None,parent=None,smooth=True,loc=(0,0,0),uv=None):
    me=bpy.data.meshes.new(name)
    verts=np.asarray(verts,dtype=float)
    me.from_pydata(verts.tolist(),[],[tuple(int(i) for i in f) for f in faces]); me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        try: me.set_sharp_from_angle(angle=math.radians(38))
        except Exception: pass
    if uv is not None:
        l=me.uv_layers.new(); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',np.asarray(uv,float)[idx].ravel())
    o=bpy.data.objects.new(name,me); o.location=loc
    if mat: me.materials.append(mat)
    return link(o,parent)

# ---------------------------------------------------------------- materials
MATS={}
def mat(name,color=(.5,.5,.5),rough=.5,metal=0.,emit=None,estr=1.,alpha=1.,trans=0.,noise=0.,nscale=3.,bump=0.,coat=0.):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Alpha'].default_value=alpha; b.inputs['Transmission Weight'].default_value=trans; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    if noise or bump:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=nscale; n.inputs['Detail'].default_value=6
        nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
        if noise:
            mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-noise; mr.inputs[4].default_value=1+noise
            mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=color
            nt.links.new(n.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs['Scale']); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
        if bump:
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05
            nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    MATS[name]=m; return m

def emis(name,color,strength):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*color,1); e.inputs[1].default_value=strength
    nt.links.new(e.outputs[0],o.inputs[0]); MATS[name]=m; return m

def paint(name,c1,c2,panel=1.0,rough=.42,camo_scale=.22,camo_sharp=.03):
    """Weathered aircraft paint: soft two-tone, panel lines, grime streaks."""
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes.get('Principled BSDF')
    tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=camo_scale; n.inputs['Detail'].default_value=2
    L(tc.outputs['Object'],n.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.5-camo_sharp; r.inputs[2].default_value=.5+camo_sharp; L(n.outputs[0],r.inputs[0])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*c1,1); mx.inputs[7].default_value=(*c2,1); L(r.outputs[0],mx.inputs[0])
    br=N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=panel; br.inputs['Mortar Size'].default_value=.008; br.inputs['Mortar Smooth'].default_value=.3
    br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.95,.95,.95,1); br.inputs['Mortar'].default_value=(.5,.5,.5,1)
    br.inputs['Brick Width'].default_value=1.3; br.inputs['Row Height'].default_value=.62; L(tc.outputs['Object'],br.inputs['Vector'])
    st=N('ShaderNodeMapping'); st.inputs['Scale'].default_value=(.6,2.2,2.2); L(tc.outputs['Object'],st.inputs[0])
    g=N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=1.2; g.inputs['Detail'].default_value=8; L(st.outputs[0],g.inputs['Vector'])
    gr=N('ShaderNodeMapRange'); gr.inputs[1].default_value=.35; gr.inputs[2].default_value=.65; gr.inputs[3].default_value=.88; gr.inputs[4].default_value=1.05; L(g.outputs[0],gr.inputs[0])
    m1=N('ShaderNodeMix'); m1.data_type='RGBA'; m1.blend_type='MULTIPLY'; m1.inputs[0].default_value=1; L(mx.outputs[2],m1.inputs[6]); L(br.outputs[0],m1.inputs[7])
    sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; L(m1.outputs[2],sc.inputs[0]); L(gr.outputs[0],sc.inputs['Scale']); L(sc.outputs[0],b.inputs['Base Color'])
    rr=N('ShaderNodeMapRange'); rr.inputs[3].default_value=rough+.15; rr.inputs[4].default_value=rough-.08; L(g.outputs[0],rr.inputs[0]); L(rr.outputs[0],b.inputs['Roughness'])
    MATS[name]=m; return m

def image_mat(name,img,strength=1.,alpha=False,seq=None,blend_emit=True):
    """Emissive image card. img = path or numpy HxWx4."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True) if isinstance(img,str) else img; t.name='IMG'; t.extension='CLIP'
    e=N('ShaderNodeEmission'); e.name='EMIT'; e.inputs[1].default_value=strength; L(t.outputs[0],e.inputs[0]); o=N('ShaderNodeOutputMaterial')
    if alpha:
        tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); fa=N('ShaderNodeMath'); fa.operation='MULTIPLY'; fa.name='FADE'; fa.inputs[1].default_value=1
        L(t.outputs[1],fa.inputs[0]); L(fa.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    else: L(e.outputs[0],o.inputs[0])
    return m

# ---------------------------------------------------------------- geometry
def loft(name,rows,material,parent=None,N=36,M=72,cy=0.,caps=True,mirror=False):
    """rows: (x, half_width, z_lo, z_hi, exponent[, y_centre]). Superellipse sections, monotone-interpolated along x."""
    r=np.array([list(a)+[cy]*(6-len(a)) for a in rows],float)
    o=np.argsort(r[:,0]); r=r[o]
    xs=np.unique(np.concatenate([np.linspace(r[0,0],r[-1,0],M),r[:,0]]))
    f=PchipInterpolator(r[:,0],r[:,1:],axis=0)(xs)
    th=np.linspace(0,2*np.pi,N,endpoint=False)+np.pi/N
    V=[]
    for x,(hw,zl,zh,n,yc) in zip(xs,f):
        c,s=np.cos(th),np.sin(th)
        y=yc+hw*np.sign(c)*np.abs(c)**(2/n); z=(zl+zh)/2+(zh-zl)/2*np.sign(s)*np.abs(s)**(2/n)
        V.append(np.stack([np.full(N,x),y,z],1))
    V=np.concatenate(V); K=len(xs); F=[]
    for i in range(K-1):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N; F.append((a,a+N,b+N,b))
    if caps: F.append(tuple(range(N-1,-1,-1))[::-1]); F.append(tuple((K-1)*N+j for j in range(N))[::-1])
    out=[mesh(name,V,F,material,parent)]
    if mirror:
        V2=V.copy();V2[:,1]*=-1; out.append(mesh(name+'_m',V2,[t[::-1] for t in F],material,parent))
    for q in out: fixn(q)
    return out
def fixn(o):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()

def wing(name,st,material,parent=None,vertical=False,mirror=True,K=14,cant=0.):
    """st: list of (x_LE, span_pos, height, chord, t/c). Span along Y (or Z if vertical, 'height' then = y)."""
    u=(1-np.cos(np.linspace(0,np.pi,K)))/2
    prof=np.concatenate([np.stack([u,2.2*np.sqrt(u+1e-9)*(1-u)*.62],1)[:],np.stack([u,-2.2*np.sqrt(u+1e-9)*(1-u)*.62],1)[::-1][1:-1]])
    n=len(prof);V=[]
    for (xl,sp,h,c,t) in st:
        x=xl-prof[:,0]*c; w=prof[:,1]*c*t
        V.append(np.stack([x,h+w,np.full(n,sp)],1) if vertical else np.stack([x,np.full(n,sp),h+w],1))
    V=np.concatenate(V);F=[]
    for i in range(len(st)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;F.append((a,b,b+n,a+n))
    F.append(tuple(range(n)));F.append(tuple((len(st)-1)*n+j for j in range(n)))
    out=[mesh(name,V,F,material,parent)]
    if mirror:
        V2=V.copy();V2[:,1]*=-1;out.append(mesh(name+'_m',V2,F,material,parent))
    for q in out: fixn(q)
    return out

def cyl(name,p0,p1,r0,r1=None,material=None,parent=None,N=20,caps=True):
    p0,p1=Vector(p0),Vector(p1); r1=r0 if r1 is None else r1
    d=(p1-p0).normalized(); a=d.orthogonal().normalized(); b=d.cross(a); V=[]
    for p,r in((p0,r0),(p1,r1)):
        for i in range(N): t=2*math.pi*i/N; V.append(p+a*r*math.cos(t)+b*r*math.sin(t))
    F=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
    if caps: F+= [tuple(range(N))[::-1],tuple(range(N,2*N))]
    return mesh(name,V,F,material,parent)
def box(name,c,s,material=None,parent=None,bev=0.,rot=None):
    x,y,z=[q/2 for q in s]
    V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh(name,V,F,material,parent,smooth=bev>0,loc=c)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='NONE'
    if rot: o.rotation_euler=rot
    return o
def grid(name,X,Y,Z,material=None,parent=None,smooth=True):
    ny,nx=X.shape; V=np.stack([X,Y,Z],-1).reshape(-1,3); I=np.arange(nx*ny).reshape(ny,nx)
    F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    o=bpy.data.objects.new(name,me)
    if material: me.materials.append(material)
    return link(o,parent)
def disc(name,c,normal,r,material,parent=None,r0=0.,N=48):
    n=Vector(normal).normalized(); a=(Vector((1,0,0))-n*n.x); a=a.normalized() if a.length>.1 else n.orthogonal().normalized(); b=n.cross(a); c=Vector(c)
    V=[c+(a*math.cos(t)+b*math.sin(t))*q for q in(r0,r) for t in np.linspace(0,2*math.pi,N,endpoint=False)]
    F=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)] if r0>0 else [tuple(range(N,2*N))]
    return mesh(name,V,F,material,parent,smooth=False)
def card(name,w,h,material,parent=None,loc=(0,0,0)):
    """Vertical card in local XY plane (faces +Z), use with TRACK_TO camera."""
    return mesh(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],material,parent,False,loc,uv=[(0,0),(1,0),(1,1),(0,1)])
def group_children(root):
    out=[]
    def rec(o):
        for c in o.children: out.append(c); rec(c)
    rec(root); return out
def join(root,keep=()):
    """Merge a root's direct mesh children into one mesh (fast sync)."""
    obs=[o for o in root.children if o.type=='MESH' and o.name not in keep]
    if len(obs)<2: return obs[0] if obs else None
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=obs[0],object=obs[0],selected_objects=obs,selected_editable_objects=obs):
        bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
    return obs[0]
def instance(root_col,name='inst',loc=(0,0,0),rot=(0,0,0),scale=1,parent=None):
    e=empty(name,parent,loc); e.rotation_euler=rot; e.scale=(scale,)*3; e.instance_type='COLLECTION'; e.instance_collection=root_col; return e
def to_collection(root,name):
    """Move root+children into an unlinked collection for instancing."""
    c=bpy.data.collections.new(name); sc=bpy.context.scene.collection
    for o in [root]+group_children(root): sc.objects.unlink(o); c.objects.link(o)
    return c

# ---------------------------------------------------------------- noise
def fbm(X,Y,seed=0,octaves=7,ridged=False,gain=.5,lac=2.03):
    rng=np.random.default_rng(seed); P=rng.permutation(512); P=np.concatenate([P,P]); ang=rng.random(512)*2*np.pi; gx,gy=np.cos(ang),np.sin(ang)
    def per(x,y):
        xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);xf=x-xi;yf=y-yi;xi&=511;yi&=511
        u=xf**3*(xf*(xf*6-15)+10);v=yf**3*(yf*(yf*6-15)+10)
        def g(i,j,a,b): h=P[(P[i&511]+j)&511]; return gx[h]*a+gy[h]*b
        n0=g(xi,yi,xf,yf)*(1-u)+g(xi+1,yi,xf-1,yf)*u; n1=g(xi,yi+1,xf,yf-1)*(1-u)+g(xi+1,yi+1,xf-1,yf-1)*u
        return (n0*(1-v)+n1*v)*1.5
    out=np.zeros_like(X,float);a=1.;f=1.;w=1.;tot=0
    for o in range(octaves):
        n=per(X*f+o*17.3,Y*f-o*9.1)
        if ridged: n=(1-np.abs(n))**2*w; w=np.clip(n*1.6,0,1)
        out+=a*n;tot+=a;a*=gain;f*=lac
    return out/tot

# ---------------------------------------------------------------- camera / render
def camera(lens=35,dof=None,fstop=2.8,clip=60000):
    c=bpy.data.cameras.new('cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=clip; c.clip_start=.05
    o=bpy.data.objects.new('cam',c); link(o); bpy.context.scene.camera=o; o.rotation_mode='QUATERNION'
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop
    return o
def look(o,pos,tgt,roll=0.):
    pos,tgt=Vector(pos),Vector(tgt); q=(tgt-pos).to_track_quat('-Z','Y')
    if roll: q=q@Euler((0,0,math.radians(roll))).to_quaternion()
    if o.get('_q'):
        p=Vector(o['_q']); from mathutils import Quaternion
        if Quaternion(o['_q']).dot(q)<0: q.negate()
    o.location=pos; o.rotation_quaternion=q; o['_q']=list(q)
def key(o,f,scale=False):
    o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
    if scale: o.keyframe_insert('scale',frame=f)
def render_setup(res=(720,1280),samples=5,mblur=True,pct=100):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=res; r.resolution_percentage=pct
    c=s.cycles; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=128; c.min_transparent_bounces=128; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=0; c.seed=1
    r.use_persistent_data=True; r.use_motion_blur=mblur; r.motion_blur_shutter=.5
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    r.image_settings.file_format='PNG'; r.image_settings.compression=15
def world(color=(.01,.015,.03),strength=1.,sky=None,zen=None,horizon=None):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value=strength
    if zen:
        N=nt.nodes.new;L=nt.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0])
        cr=N('ShaderNodeValToRGB'); L(sp.outputs[2],cr.inputs[0]); e=cr.color_ramp.elements
        e[0].position=0; e[0].color=(*horizon[0],1); e[1].position=1; e[1].color=(*zen,1)
        for k,c in enumerate(horizon[1:]): q=e.new(.06+.16*k); q.color=(*c,1)
        L(cr.outputs[0],bg.inputs[0])
    else: bg.inputs[0].default_value=(*color,1)
    return w
def sun(rot,strength,color=(1,1,1),angle=1.):
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=color; l.angle=math.radians(angle); o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(a) for a in rot]; return link(o)
def light(kind,loc,energy,color=(1,1,1),size=1.,target=None,parent=None,spot=60):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=color
    if kind=='AREA': l.size=size
    elif kind=='SPOT': l.spot_size=math.radians(spot); l.shadow_soft_size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); o.location=loc
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return link(o,parent)
def smooth(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
