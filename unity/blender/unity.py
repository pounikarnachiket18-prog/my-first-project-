"""Statue of Unity, miniature world. 1 unit = 10 m: statue 18.2 (182 m) on a 5.8 plinth. python unity.py OUT f0 f1 step width samples"""
import sys, os, math, time
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../../film/blender',R+'/../../chenab/blender']
import world as W
from world import *
K=.18; BASE=5.8
# ------------------------------------------------------------------ Narmada valley: wide river, statue on a rocky island, green Satpura hills
def rc_(y): return 0*np.asarray(y,float)
def height_(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); c=10*np.sin(y/70)*np.clip(np.abs(y)/60,0,1); a=np.abs(x-c); n=fbm(x/40,y/40,3,6,True)-.45; m=fbm(x/9,y/9,5,5)
    hill=np.interp(a,[0,27,30,36,60,110,300,600],[-2,-2,.6,3.5,11,27,42,60])+np.interp(a,[30,60,120],[0,14,40])*n+m*np.interp(a,[28,40],[.3,1.8])
    r=np.hypot(x/1.25,(y-2)/1.0)+1.6*(fbm(x/7,y/7,11,4)-.0); isl=np.interp(r,[0,9.5,11.5,14],[1.7,1.6,.5,-2])+.35*m*np.interp(r,[7,10],[0,1]); return np.maximum(hill,isl)
W.rc=rc_; W.height=height_; W.CUT=[-2,-1]
def valley_():
    terrain(); w=water(); co=np.empty(len(w.data.vertices)*3); w.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); co[:,0]*=7; w.data.vertices.foreach_set('co',co.ravel()); scatter(9000,1200)
    for o in list(bpy.data.objects):
        if o.name.startswith(('tree','rock')) and math.hypot(o.location.x,o.location.y)<9.6: bpy.data.objects.remove(o)
    r=np.random.default_rng(3); T=[c for c in bpy.data.collections if c.name.startswith(('tr','pn'))]
    for _ in range(190):
        a=r.uniform(0,6.28); q=r.uniform(8.2,11.2); x,y=1.25*q*math.cos(a),2+q*math.sin(a); z=float(height_(x,y))
        if z>.7 and abs(x)>2.2: instance(T[r.integers(len(T))],'isl',(x,y,z-.1),(0,0,r.uniform(0,6)),r.uniform(.35,.7))
    sky()
def plinth():
    c=concrete(); st=mat('stone',(.42,.36,.29),.8,0,noise=.18,nscale=1.5); n=16
    for z0,z1,r0,r1,m in((1.2,2.2,7.2,7.0,c),(2.2,4.4,5.2,4.4,st),(4.4,5.4,4.2,3.9,c),(5.4,BASE,3.3,3.2,st)):
        P=[]
        for z,rr in((z0,r0),(z1,r1)): P+=[(rr*(1 if i%2==0 else .84)*math.cos(math.pi*i/n*2),rr*(1 if i%2==0 else .84)*math.sin(math.pi*i/n*2),z) for i in range(n)]
        mesh('pl',P,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],m,None,False)
    q=MB(); [q.beam((x,-.9+1.8*k,2.0),(x+4,-.9+1.8*k,2.0),.12,.35) for x in np.arange(6,34,4) for k in(0,1)]; q.box((20,0,2.2),(29,2.0,.12)); [q.box((x,0,.4),(.35,1.5,3.2)) for x in np.arange(12,34,4)]; q.done('walk',c)
def bronze():
    m,nt,b,N,L,tc=nodes('bronze',.40,.5); b.inputs['Metallic'].default_value=.86; a=noise(N,L,tc,.55,7,(1,1,.35),.6); f=noise(N,L,tc,5,6,None,.6); c=ramp(N,L,a,[(.3,(.20,.115,.060)),(.5,(.36,.215,.115)),(.72,(.50,.32,.18))]); oi=N('ShaderNodeObjectInfo'); c=mix(N,L,1.,c,ramp(N,L,oi.outputs['Random'],[(0,(.80,.80,.80)),(1,(1.16,1.13,1.10))]),'MULTIPLY'); L(mix(N,L,.4,c,ramp(N,L,f,[(.3,(.7,)*3),(.7,(1.2,)*3)]),'MULTIPLY'),b.inputs['Base Color']); L(ramp(N,L,f,[(.3,(.33,)*3),(.7,(.50,)*3)]),b.inputs['Roughness']); return m
def load():
    d=np.load(R+'/../statue.npz'); v=d['v'].astype(float)*K; v[:,2]+=BASE; f=d['f'][:,::-1]; n=np.zeros_like(v); t=v[f]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); [np.add.at(n,f[:,i],fn) for i in range(3)]; return v,f,n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def panels(v,f,n,row=.46,arc=.50):
    """cut the skin into bronze plates that can fly"""
    m=bronze(); c=v[f].mean(1); z=c[:,2]-BASE; k=np.floor(z/row).astype(int); a=np.arctan2(c[:,0],-c[:,1]); P=[]
    head=z>87*K; rad=np.where(head,1.0,3.0); nb=np.maximum(6,(2*np.pi*rad/np.where(head,.42,arc))).astype(int); s=np.floor(((a+np.pi)/(2*np.pi)+.5/nb*(k%2))%1*nb).astype(int); r_=np.hypot(c[:,0],c[:,1])>np.where((z<50*K)&(z>24*K),2.62,99); key_=k*4000+s*2+r_; o_=np.argsort(key_,kind='stable'); ks=key_[o_]; cut=np.r_[0,np.nonzero(np.diff(ks))[0]+1,len(ks)]
    for i,j in zip(cut,cut[1:]):
        F=f[o_[i:j]]; u,inv=np.unique(F,return_inverse=True); vv=v[u]; q=vv.mean(0); me=bpy.data.meshes.new('pn'); me.vertices.add(len(u)); me.vertices.foreach_set('co',((vv-q)*.988).ravel()); F=inv.reshape(-1,3); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.normals_split_custom_set_from_vertices(n[u].tolist()); me.materials.append(m); o=link(bpy.data.objects.new('panel',me)); o.location=q; o['q']=list(q); nn=n[u].mean(0); o['n']=list(nn/(np.linalg.norm(nn)+1e-6)); P.append(o)
    return P
def frame_(v,f,n):
    """steel space frame following the skin, 25 cm inside"""
    st=mat('frame',(.26,.28,.30),.45,.3); me=bpy.data.meshes.new('fr'); s=v-n*.16; me.vertices.add(len(s)); me.vertices.foreach_set('co',s.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3)); me.update(calc_edges=True); o=link(bpy.data.objects.new('fr',me)); d=o.modifiers.new('d','DECIMATE'); d.ratio=5200/len(f); w=o.modifiers.new('w','WIREFRAME'); w.thickness=.055; w.use_even_offset=False; me.materials.append(st); return o,st
def rise(m,name):
    """material only exists below a height that can be keyed"""
    nt=m.node_tree; o=nt.nodes['Material Output']; N=nt.nodes.new; L=nt.links.new; s=o.inputs[0].links[0].from_socket; g=N('ShaderNodeNewGeometry'); z=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],z.inputs[0]); c=N('ShaderNodeMath'); c.operation='GREATER_THAN'; c.name=name; L(z.outputs[2],c.inputs[0]); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); L(c.outputs[0],x.inputs[0]); L(s,x.inputs[1]); L(t.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return c.inputs[1]
def cores():
    m=concrete().copy(); H=81*K+BASE; O=[]
    for s in(-1,1): O.append(cyl('core',(s*.92,.12,BASE-.2),(s*.98,.12,H),.50,.42,m,None,32))
    q=MB(); [q.box((0,.12,z),(1.7,.34,.22)) for z in np.arange(BASE+4,H,1.3)]; O.append(q.done('tie',m)); return m
def tcrane(x,y,top,rz):
    y_=mat('craneY',(.72,.36,.03),.45,.1); g=float(height_(x,y))-.2; q=MB(); w=.17
    for a in(-w,w):
        for b in(-w,w): q.beam((x+a,y+b,g),(x+a,y+b,top),.055)
    for i,z in enumerate(np.arange(g,top-.4,.4)):
        s=1 if i%2 else -1
        for b in(-w,w): q.beam((x-w*s,y+b,z),(x+w*s,y+b,z+.4),.03); q.beam((x+b,y-w*s,z),(x+b,y+w*s,z+.4),.03)
    q.done('mast',y_); e=empty('jib',None,(x,y,top)); q=MB(); q.box((0,0,.15),(.55,.5,.4)); q.beam((0,0,0),(0,0,1.5),.10)
    for b,z in((-.14,.35),(.14,.35),(0,.65)): q.beam((-2.6,b,z),(9.5,b,z),.05)
    for i,u in enumerate(np.arange(-2.6,9.4,.42)): q.beam((u,-.14,.35),(u+.21,0,.65),.028); q.beam((u+.21,0,.65),(u+.42,.14,.35),.028)
    q.beam((0,0,1.5),(6.5,0,.65),.03); q.beam((0,0,1.5),(-2.4,0,.65),.03); q.box((-2.3,0,.1),(.7,.5,.6)); q.done('jib',y_,e); b=MB(); b.beam((7,0,.4),(7,0,-3.2),.022); b.box((7,0,-3.3),(.14,.14,.2)); b.done('line',mat('cable',(.10,.10,.11),.4,.6),e); e.rotation_euler.z=rz; return e
def E(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def mx(a,b,t): return a+(b-a)*t
def clip(n=156):
    reset(); valley_(); plinth(); v,f,nn=load(); P=panels(v,f,nn); fr,fm=frame_(v,f,nn); cm=cores(); zc=rise(cm,'zc'); zf=rise(fm,'zf'); C=[tcrane(-5.6,1.8,27,.3),tcrane(5.8,2.6,25,2.6)]; r=np.random.default_rng(5); top=101*K+BASE
    for q in P:
        z=(q['q'][2]-BASE)/(101*K); t0=62+z*62+r.uniform(-5,5); d=V(q['n']); a=V(q['q'])+V((d.x,d.y,0)).normalized()*r.uniform(5,9)+V((r.uniform(-2,2),r.uniform(-2,2),r.uniform(1.5,5))) if d.length>.1 else V(q['q'])+V((0,0,6)); rt=r.uniform(-1.6,1.6,3); L=17
        q.hide_render=True; q.keyframe_insert('hide_render',frame=int(t0)-1); q.hide_render=False; q.keyframe_insert('hide_render',frame=int(t0))
        for j in range(0,L+1,3 if L%3 else 1): u=min(1,j/15); k=1-(1-u)**3; q.location=a.lerp(V(q['q']),k); q.rotation_euler=[w*(1-k) for w in rt]; q.scale=(min(1,.25+u*1.2),)*3; q.keyframe_insert('location',frame=t0+j); q.keyframe_insert('rotation_euler',frame=t0+j); q.keyframe_insert('scale',frame=t0+j)
        q.location=q['q']; q.rotation_euler=(0,0,0); q.scale=(1,)*3; [q.keyframe_insert(p,frame=t0+16) for p in('location','rotation_euler','scale')]
    c=camera(26); c.data.clip_start=.05
    def fn(fr_,t):
        zc.default_value=BASE+(83*K)*E(min(1,max(0,(fr_-2)/44))); zc.keyframe_insert('default_value',frame=fr_); zf.default_value=BASE-.1+(top-BASE+.5)*E(min(1,max(0,(fr_-28)/52))); zf.keyframe_insert('default_value',frame=fr_)
        C[0].rotation_euler.z=.3+.012*fr_; C[1].rotation_euler.z=2.6-.010*fr_; [key(o,fr_) for o in C]; u=E(min(1,t*1.04)); a=math.radians(mx(-148,-72,u)); d=mx(25,36,u) if u<.6 else mx(25,36,u); look(c,(d*math.cos(a),d*math.sin(a),mx(6.5,10.5,u)),(0,0,mx(9.5,14.8,min(1,u*1.25))),mx(-3,2,t))
    return c,fn
if __name__=='__main__':
    a=sys.argv; out=a[1]; f0,f1,st,w,sp=map(int,a[2:7]); n=156; t=time.time(); c,fn=clip(n)
    for f in range(-1,n+1): fn(f,f/(n-1)); key(c,f)
    haze(d0=45,d1=700,mx=.72); render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.view_settings.exposure=.05; s.cycles.use_light_tree=False; s.cycles.sample_clamp_indirect=2; print('READY',round(time.time()-t,1),flush=True)
    for f in range(f0,f1+1,st):
        p=f'{out}/U_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t,1),flush=True)
