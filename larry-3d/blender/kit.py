"""Realistic scene kit: materials, modelling helpers, lights, camera. Metres, Z up."""
import bpy, math, random, os, bmesh
import numpy as np
from mathutils import Vector as V, Matrix, noise
R=os.path.dirname(os.path.abspath(__file__)); FONT=R+'/../fonts/NotoSans-Bold.ttf'; MATS={}; MESH={}
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); MESH.clear(); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; return bpy.context.scene
def sky(c,k=1):
    w=bpy.context.scene.world; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBackground'); o=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(b.outputs[0],o.inputs[0]); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=k
def fog(d,c=(.7,.8,1),lo=(-20,-20,-1),hi=(20,20,10),g=.3):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); v=nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; v.inputs['Color'].default_value=(*c,1); v.inputs['Anisotropy'].default_value=g; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(v.outputs[0],o.inputs['Volume'])
    return box([(a+b)/2 for a,b in zip(lo,hi)],[b-a for a,b in zip(lo,hi)],m,0)
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mat(n,c=(.5,.5,.5),rough=.5,metal=0,emit=0,bump=0,scale=40,var=0,spec=.5,coat=0,img=None,stretch=(1,1,1),trans=0,ecol=None,gen=False):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=bsdf(m); I=b.inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec; I['Coat Weight'].default_value=coat; I['Transmission Weight'].default_value=trans
    if emit: I['Emission Color'].default_value=(*(ecol or c),1); I['Emission Strength'].default_value=emit
    if img:
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); L(t.outputs[0],I['Base Color'])
        if emit: L(t.outputs[0],I['Emission Color'])
    if bump or var:
        tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Generated' if gen else 'Object'],mp.inputs[0]); t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=6; L(mp.outputs[0],t.inputs[0])
        if bump: p=N('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.01; L(t.outputs[0],p.inputs['Height']); L(p.outputs[0],I['Normal'])
        if var and not img: r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=1-var; r.inputs[4].default_value=1+var*.5; L(t.outputs[0],r.inputs[0]); h=N('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*c,1); L(r.outputs[0],h.inputs['Value']); L(h.outputs[0],I['Base Color'])
    MATS[n]=m; return m
def glass(n='glass',k=.1,rough=.02,tint=(1,1,1)):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; x=N('ShaderNodeMixShader'); f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.45
    nt.links.new(f.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); MATS[n]=m; return m
def obj(me,name='o',parent=None):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def mesh(v,f,m,smooth=False,uv=None,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); m and me.materials.append(m)
    if uv is not None: me.uv_layers.new().data.foreach_set('uv',np.array(uv,np.float32).ravel())
    return obj(me,name)
def box(c,s,m,bev=0,rot=(0,0,0)):
    """Instanced box: same size+material share a mesh. Front (-Y) face carries the whole image."""
    k=('b',tuple(round(a,4) for a in s),m.name,bev)
    if k not in MESH:
        x,y,z=[a/2 for a in s]; v=[(-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z),(-x,y,-z),(x,y,-z),(x,y,z),(-x,y,z)]; f=[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)]; q=[(0,0),(1,0),(1,1),(0,1)]; e=[(.02,.02),(.06,.02),(.06,.06),(.02,.06)]
        me=bpy.data.meshes.new('box'); me.from_pydata(v,[],f); me.materials.append(m); me.uv_layers.new().data.foreach_set('uv',np.array(q+q+e*4,np.float32).ravel())
        if bev: b=bmesh.new(); b.from_mesh(me); bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=2,affect='EDGES',profile=.6); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.6)
        MESH[k]=me
    o=obj(MESH[k]); o.location=c; o.rotation_euler=rot; return o
def lathe(c,prof,ms,seg=24,rot=(0,0,0),key=None):
    """Revolve [(r,z,material index)]; image wraps around with v over each material band."""
    k=('l',key) if key else None
    if k and k in MESH: o=obj(MESH[k]); o.location=c; o.rotation_euler=rot; return o
    v=[];f=[];uv=[];mi=[]; n=len(prof); bands={}
    for r,z,i in prof: a=bands.setdefault(i,[z,z]); a[0]=min(a[0],z); a[1]=max(a[1],z)
    for r,z,_ in prof: v+=[(r*math.sin(2*math.pi*j/seg),-r*math.cos(2*math.pi*j/seg),z) for j in range(seg)]
    for i in range(n-1):
        g=prof[i+1][2]; lo,hi=bands[g]; lo=min(lo,prof[i][1]) if prof[i][2]==g else lo
        for j in range(seg): f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j)); mi.append(g); d=max(hi-lo,1e-6); u0,u1=(j/seg*2+.5)%1,0; u1=u0+2/seg; a,b=(prof[i][1]-lo)/d,(prof[i+1][1]-lo)/d; uv+=[(u0,a),(u1,a),(u1,b),(u0,b)]
    me=bpy.data.meshes.new('lathe'); me.from_pydata(v,[],f); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(f)); me.uv_layers.new().data.foreach_set('uv',np.array(uv,np.float32).ravel()); me.set_sharp_from_angle(angle=.7)
    if k: MESH[k]=me
    o=obj(me); o.location=c; o.rotation_euler=rot; return o
def wire(pts,r,m,cyc=False,res=3,smooth=False):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.resolution_u=8
    s=c.splines.new('BEZIER' if smooth else 'POLY'); P=s.bezier_points if smooth else s.points; P.add(len(pts)-1)
    for p,q in zip(P,pts):
        if smooth: p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
        else: p.co=(*q,1)
    s.use_cyclic_u=cyc; c.materials.append(m); return obj(c,'wire')
def text(s,loc,size,m,rot=(math.pi/2,0,0),ex=.004,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ex; c.align_x=align; c.align_y='CENTER'; c.font=bpy.data.fonts.load(FONT,check_existing=True); o=obj(c,'t'); o.location=loc; o.rotation_euler=rot; c.materials.append(m); return o
def light(kind,loc,e,c=(1,1,1),size=.3,to=None,sy=None,spread=None,gloss=True):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=c; o=obj(l,'l'); o.location=loc; o.visible_glossy=gloss
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
        if spread: l.spread=math.radians(spread)
    elif kind!='SUN': l.shadow_soft_size=size
    if to is not None: o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(): c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.01; o=obj(c,'cam'); bpy.context.scene.camera=o; return o
def aim(cam,p,t,lens=35,focus=None,f=2.0,roll=0):
    cam.location=p; cam.rotation_euler=((V(t)-V(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler(); cam.data.lens=lens
    if focus is not None: d=cam.data.dof; d.use_dof=True; d.focus_distance=(V(focus)-V(p)).length; d.aperture_fstop=f
def ss(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def setup(res=(720,1280),samples=48,pct=100,exp=0):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES';
    if os.environ.get("THREADS"): r.threads_mode="FIXED"; r.threads=int(os.environ["THREADS"])
    if 1: r.resolution_x,r.resolution_y=res; r.resolution_percentage=pct; r.use_persistent_data=True; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=10; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=exp; r.image_settings.file_format='PNG'
