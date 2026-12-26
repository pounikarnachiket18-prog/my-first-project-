"""Explaining scenes (no labels): cut-away mountain, glowing force / wind / route lines, 3D title."""
from extras import *
CUTY=-1.2
def glow(name='glow',c=(1.,.42,.05),s=9.): return emis(name,c,s)
def tube(P,r,m,name='tube',parent=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co',np.c_[np.asarray(P,float),np.ones(len(P))].ravel()); cu.materials.append(m); o=bpy.data.objects.new(name,cu); return link(o,parent)
def reveal(o,f,a,b):
    a=min(max(a,0),1); b=min(max(b,0),1); o.data.bevel_factor_start=min(a,b); o.data.bevel_factor_end=b; o.data.keyframe_insert('bevel_factor_start',frame=f); o.data.keyframe_insert('bevel_factor_end',frame=f); o.hide_render=b-a<.002; o.keyframe_insert('hide_render',frame=f)
class Line:
    """arc-length parametrised polyline"""
    def __init__(s,P): s.P=np.asarray(P,float); d=np.linalg.norm(np.diff(s.P,axis=0),axis=1); s.s=np.r_[0,np.cumsum(d)]; s.L=s.s[-1]
    def at(s,u): u=min(max(u,0),1)*s.L; return V([float(np.interp(u,s.s,s.P[:,k])) for k in range(3)])
def bead(r,m,name='bead'):
    me=bpy.data.meshes.get('bead_'+m.name)
    if not me: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; me=o.data; me.name='bead_'+m.name; me.materials.append(m)
    else: o=link(bpy.data.objects.new(name,me))
    o.scale=(r,)*3; return o
def cone(m,r=.32,h=.8):
    me=bpy.data.meshes.get('cone_'+m.name)
    if not me: bpy.ops.mesh.primitive_cone_add(radius1=r,depth=h,vertices=20); o=bpy.context.object; me=o.data; me.name='cone_'+m.name; me.materials.append(m); return o
    return link(bpy.data.objects.new('cone',me))
def aim(o,d): o.rotation_mode='XYZ'; o.rotation_euler=V(d).to_track_quat('Z','Y').to_euler()
def cutaway():
    """slice the mountain at y=CUTY so the inside is visible"""
    for n in('ground','water'):
        me=bpy.data.objects[n].data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); y=co[:,1].copy(); ys=np.unique(np.round(y,4)) if n=='ground' else None
        if n=='ground': k=ys[ys<CUTY].max(); co[np.abs(y-k)<1e-3,1]=CUTY; co[y<k-1e-3,1]=CUTY+.06; co[y<k-1e-3,2]=-300
        else: co[y<CUTY,2]=-300; co[:,1]=np.where((y<CUTY)&(y>CUTY-6),CUTY,co[:,1])
        me.vertices.foreach_set('co',co.ravel()); me.update()
    for o in list(bpy.data.objects):
        if o.name.startswith(('tree','rock')) and o.location.y<CUTY+.5: bpy.data.objects.remove(o)
    x=np.linspace(-140,170,900); zt=height(x,np.full_like(x,CUTY)); z=np.linspace(0,1,40)[None]**1.5; X=np.repeat(x[:,None],40,1); Z=zt[:,None]-(zt[:,None]+70)*z
    m,nt,b,N,L,tc=nodes('section',.95,.1); n=noise(N,L,tc,.16,7,(.35,1,2.6),.6); fi=noise(N,L,tc,1.5,8,None,.7); c=ramp(N,L,n,[(.34,(.018,.010,.006)),(.43,(.085,.042,.020)),(.49,(.028,.016,.010)),(.55,(.115,.060,.028)),(.64,(.035,.021,.014))]); c=mix(N,L,.7,c,ramp(N,L,fi,[(.3,(.5,.5,.5)),(.7,(1.35,1.3,1.25))]),'MULTIPLY'); L(c,b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.2; L(fi,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); grid('section',X,X*0+CUTY,Z,m,None,True)
    e=mat('soil',(.10,.16,.03),.95); b=MB()                                   # thin green lip along the slice
    for i in range(len(x)-1): b.beam((x[i],CUTY-.03,zt[i]-.12),(x[i+1],CUTY-.03,zt[i+1]-.12),.10,.42) if zt[i]>4 else None
    b.done('lip',e); w=[i for i in range(len(x)) if abs(x[i])<8 and zt[i]<0]; q=mat('wsec',(.012,.20,.24),.12)
    if w: a,c=w[0],w[-1]; V_=[(x[i],CUTY-.04,0) for i in range(a,c+1)]+[(x[i],CUTY-.04,zt[i]) for i in range(a,c+1)]; k=c-a+1; mesh('wsec',V_,[(i,i+1,i+1+k,i+k) for i in range(k-1)],q,None,False)
def anchors():
    """rock bolts: from the arch foundations deep into both mountains"""
    A=[]; g=glow('bolt',(1.,.16,.01),3.2)
    for s in(-1,1):
        for i,(dz,a) in enumerate(((.6,8),(-.5,20),(-1.7,33),(-2.9,47),(-3.8,62),(-4.1,78))):
            p=V((s*(SPAN+1.6),CUTY-.16,20.2+dz)); d=V((s*math.cos(math.radians(a)),0,-math.sin(math.radians(a)))); A.append((tube([p,p+d*(9.5-i*.35)],.10,g,'bolt'),p,d,9.5-i*.35,s,i))
    return A
def explode(o):
    """split a beam mesh into its beams"""
    me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,8,3); R=[]
    for q in co: c=q.mean(0); p=mesh('part',q-c,[(0,3,2,1),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)],me.materials[0],o,False,tuple(c)); p['h']=tuple(c); R.append(p)
    o.data=bpy.data.meshes.new('none'); return R
def relief():
    """relief model Katra (front) -> Srinagar valley (back), with road and railway"""
    reset(); u=np.linspace(-34,34,520); v=np.linspace(-30,64,700); X,Y=np.meshgrid(u,v,indexing='ij')
    def h(x,y):
        r=fbm(x/13+3,y/8,51,6,True); m=np.interp(y,[-30,-19,-8,6,22,30,35,50,58,64],[.25,.35,1.5,3.0,6.2,3.2,.10,.10,3.5,6.]); z=m*(.05+1.45*r)*(1-.55*np.exp(-((x-2.2*np.sin(y/9.)-1.)/2.4)**2))+.25*(fbm(x/2.2,y/2.2,53,5))*np.minimum(1,m); return z+np.interp(np.abs(x),[16,32],[0,2.2])*np.minimum(1,m*.6)
    Z=h(X,Y); m,nt,b,N,L,tc=nodes('relief',.95,.1); g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); ps=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],ps.inputs[0]); fi=noise(N,L,tc,1.8,8,None,.65); big=noise(N,L,tc,.35,5)
    gr=ramp(N,L,big,[(.3,(.030,.085,.014)),(.5,(.075,.15,.024)),(.7,(.16,.20,.04))]); gr=mix(N,L,.7,gr,ramp(N,L,fi,[(.3,(.5,.5,.5)),(.7,(1.4,1.4,1.3))]),'MULTIPLY'); rk=ramp(N,L,fi,[(.3,(.12,.10,.085)),(.7,(.34,.30,.25))]); q=N('ShaderNodeMapRange'); q.inputs[1].default_value=.62; q.inputs[2].default_value=.80; L(math_(N,L,'ADD',sp.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',big,.5),.4)),q.inputs[0]); c=mix(N,L,q.outputs[0],rk,gr)
    s=N('ShaderNodeMapRange'); s.inputs[1].default_value=4.0; s.inputs[2].default_value=4.7; L(math_(N,L,'ADD',ps.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',fi,.5),2.)),s.inputs[0]); L(mix(N,L,s.outputs[0],c,(.62,.68,.78)),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.12; L(fi,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); grid('relief',X,Y,Z,m,None,True); sky()
    T=trees_protos(); r=np.random.default_rng(5); x=r.uniform(-30,30,9000); y=r.uniform(-29,50,9000); z=h(x,y); sl=np.hypot(h(x+.2,y)-z,h(x,y+.2)-z)/.2
    for i in np.where((z<3.3)&(sl<.95))[0]: k=r.integers(4) if r.random()<.5 else 4+r.integers(2); instance(T[k],'tree',(x[i],y[i],z[i]-.03),(0,0,r.uniform(0,6)),r.uniform(.12,.24))
    y=np.linspace(-20,41,900); rx=2.2*np.sin(y/9.)+1.0; rail=np.c_[rx,y,np.full_like(y,0)]; hz=h(rx,y); k=np.ones(61)/61; sm=np.convolve(np.pad(hz,30,'edge'),k,'valid'); q_=sm*.8+.15; rail[:,2]=np.convolve(np.pad(np.where(hz-q_<.55,np.maximum(hz,q_)+.14,q_),7,'edge'),np.ones(15)/15,'valid')
    t=np.linspace(0,1,2400); yy=-20+61*t; am=np.interp(yy,[-20,-14,-6,22,32,41],[0,2.5,4.2,4.6,1.2,0]); xx=np.interp(yy,[-20,-8,24,41],[rx[0]+.0,-4.6,-5.0,rx[-1]])+am*np.sin(yy*1.25)*.62+.5*np.sin(yy*4.3)*np.minimum(1,am); road=np.c_[xx,yy,h(xx,yy)+.10]
    return Line(rail),Line(road),h
def pin(loc,m,h=2.6):
    e=empty('pin',None,loc); cyl('pn',(0,0,0),(0,0,h),.07,.07,mat('pinw',(.85,.85,.85),.3),e,10); o=bead(.52,m); o.parent=e; o.location=(0,0,h); return e
def title(at,yaw,scale=1.,em=.55,col=(1.,.52,.12)):
    """THE / CHENAB / BRIDGE as giant standing letters; returns the letters with their rest position"""
    fo=bpy.data.fonts.load('/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'); m=mat('gold',col,.26,.7,(1.,.42,.07),em); m['hz']=1; R=empty('title',None,at); R.rotation_euler=(0,0,yaw); R.scale=(scale,)*3; O=[]
    for tx,sz,z,sp in(('THE',4.6,18.6,1.25),('CHENAB',12.4,9.4,1.03),('BRIDGE',12.4,0,1.03)):
        L=[]; x=0
        for ch in tx:
            cu=bpy.data.curves.new(ch,'FONT'); cu.body=ch; cu.font=fo; cu.size=sz; cu.extrude=.11*sz/2; cu.bevel_depth=.012*sz; cu.bevel_resolution=2; cu.materials.append(m); o=link(bpy.data.objects.new('ltr',cu),R); o.rotation_euler=(math.pi/2,0,0); bpy.context.view_layer.update(); a=[c[0] for c in o.bound_box]; o['x0']=min(a); w=max(a)-min(a); L.append((o,x)); x+=w+.095*sz*sp
        x-=.095*sz*sp
        for o,px in L: o.location=(px-x/2-o['x0'],0,z); o['z']=z; O.append(o)
    return O
