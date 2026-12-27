"""Bold shot ideas. python concepts.py ID OUT SAMPLES WIDTH"""
from pamban import *
import time
def night():
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); c=ramp(N,L,sp.outputs[2],[(0,(.10,.085,.13)),(.10,(.030,.045,.105)),(.4,(.006,.014,.045)),(1,(.002,.004,.016))]); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=190; L(tc.outputs['Generated'],v.inputs['Vector']); st=ramp(N,L,v.outputs['Distance'],[(0,(1,1,1)),(.055,(.5,.5,.5)),(.085,(0,0,0))]); hi=N('ShaderNodeMapRange'); hi.inputs[1].default_value=.12; hi.inputs[2].default_value=.5; L(sp.outputs[2],hi.inputs[0]); L(mix(N,L,math_(N,L,'MULTIPLY',st,hi.outputs[0]),c,(.9,.95,1.1)),b.inputs[0]); k=sun((0,0,0),.35,(.45,.62,1.),1); k.rotation_mode='QUATERNION'; k.rotation_quaternion=V((-.6,.5,.6)).to_track_quat('Z','Y')
def neon(TT,S_):
    """x-ray look: weights burn orange, ropes run cyan, span outlined"""
    o_=emis('sigo',(1.,.30,.03),7.); c_=emis('sigc',(.05,.75,1.),9.); w_=emis('sigw',(1.,.72,.38),5.)
    for r,sh,ro,cw in TT:
        for o in cw.children: o.data.materials.clear(); o.data.materials.append(o_ if o.name.startswith('cwb') else mat('cwk',(.02,.02,.02),.5))
        for o in ro: o.data.materials.clear(); o.data.materials.append(c_); o.scale.x=o.scale.y=2.0
        for o in bpy.data.objects:
            if o.name.startswith('ra') and o.type=='CURVE': o.data.materials.clear(); o.data.materials.append(c_); o.data.bevel_depth=.09
        for e in sh:
            for o in e.children:
                if o.name.startswith('rim'): o.data.materials.clear(); o.data.materials.append(c_)
    q=MB(); [q.beam((-HL,y*4.08,ZG+.15),(HL,y*4.08,ZG+.15),.10) for y in(-1,1)]; P=[V((x,0,ZG+8.0+4.0*(1-(x/HL)**2))) for x in np.linspace(-HL,HL,13)[1:-1]]; [q.beam(a+V((0,y*4.05,0)),b+V((0,y*4.05,0)),.10) for a,b in zip(P,P[1:]) for y in(-1,1)]; q.done('neon',w_,S_)
def scales():
    """giant golden balance: the 660 t span on one pan, the counterweights on the other"""
    m=mat('brass',(.78,.46,.12),.20,1.); e=empty('sc'); H=62; A=44; t=[(0,5.2),(1.2,5.4),(1.8,3.2),(4,1.9),(9,1.25),(30,1.0),(H-6,.9),(H-3,1.7),(H-1.4,1.2),(H+2,.9),(H+4,1.6),(H+5.6,1.2),(H+6.6,.05)]; n=48; a=np.linspace(0,2*math.pi,n); X=np.array([[r*math.cos(q) for q in a] for z,r in t]); Y=np.array([[r*math.sin(q) for q in a] for z,r in t]); Z=np.array([[z]*n for z,r in t]); grid('colm',X,Y,Z,m,e)
    for s in(-1,1):
        P=[V((s*u*A,0,H+3.0*math.sin(u*math.pi)*(1-.35*u))) for u in np.linspace(0,1,30)]
        for i,(p,q) in enumerate(zip(P,P[1:])): cyl('arm',p,q,1.15*(1-.6*i/29),1.15*(1-.6*(i+1)/29),m,e,20)
        x=s*A; cyl('hk',(x,0,H+1),(x,0,H-3),.35,.35,m,e,14); zp=22.
        for k in range(4):
            g=k*math.pi/2+math.pi/4; f=V((x+19*math.cos(g),19*math.sin(g)*.62,zp)); d=(f-V((x,0,H-3)))
            for j in range(34): c=V((x,0,H-3))+d*((j+.5)/34); bpy.ops.mesh.primitive_torus_add(major_radius=.62,minor_radius=.17,major_segments=14,minor_segments=6,location=c) if j==0 and k==0 and s==-1 else None; o=bpy.data.objects.get('lk0') or bpy.context.object; o.name='lk0' if o.name!='lk0' else o.name; z=bpy.data.objects.new('lk',o.data); link(z,e); z.location=c; z.rotation_mode='QUATERNION'; z.rotation_quaternion=d.to_track_quat('X','Y')@Matrix.Rotation(j%2*math.pi/2,3,'X').to_quaternion()
        o.data.materials.clear(); o.data.materials.append(m)
        T_=np.linspace(0,1,14); R_=20.5*T_; a=np.linspace(0,2*math.pi,72); grid('pan',x+np.outer(R_,np.cos(a)),.62*np.outer(R_,np.sin(a)),zp-2.6+3.0*np.repeat((T_**2.6)[:,None],72,1),m,e)
    return e
def run(K,c):
    cam=lambda p,t,l,roll=0:(look(c,p,t,roll),setattr(c.data,'lens',l)); hz_=None; GOLD=dict(col=(.80,.50,.30),d0=150,d1=1500,mx=.8); ex=-.15
    if K=='bow': bridge(12,17.); bed(420); ocean(60,10,.9,1.3); farsea(); sky2(12,80,4.6); s=ship(); s.location=(1.5,-14,.4); s.rotation_euler=(.05,.05,math.pi+.10); sea_tint(.2); cam((-5.2,-49,1.1),(3.2,-20,12.5),15,-9); hz_=GOLD
    if K=='wheel': bridge(12,6.); bed(420); ocean(); farsea(); sky2(9,142,5.); sea_tint(.2); cam((HL+4.6,-8.3,38.3),(HL-1.2,-1.9,40.0),16,8); hz_=GOLD; c.data.dof.use_dof=True; c.data.dof.focus_distance=3.4; c.data.dof.aperture_fstop=.20
    if K=='deep': bridge(6,0.); bed(300); reef(700,60,60); ocean(60,8,.5); sky2(58,120,7.,.5); s=ship(); s.location=(8,-6,0); s.rotation_euler=(0,0,.5); sea_tint(.030,.020,(.03,.50,.52),(.003,.07,.13)); cam((HL+16,-13,-8.2),(HL-4,2,2.2),16,10); ex=.35
    if K=='xray': S_,TT=bridge(14,13.); bed(420); ocean(70,9,.35); farsea(); night(); s=ship(); s.location=(0,-10,0); s.rotation_euler=(0,0,.05); neon(TT,S_); sea_tint(.25,0,(.004,.03,.05),(.001,.006,.015),.5); cam((HL-24,-40,3.0),(HL-3,0,22.),20,7); ex=.55
    if K=='scale':
        slab(66,24); studio(); scales(); S_=span(); S_.location=(-44,0,17.2); S_.scale=(.54,)*3; S_.rotation_euler=(0,0,.10); cm=mat('cwm',(.34,.33,.31),.8,0,bump=.25,nscale=2.); y_=paint_('cwp',(.62,.36,.05),.4)
        for x,y,z in((-6,-3.2,0),(3.4,-3.6,0),(-1.2,3.6,0),(-1.4,0,6.4)): box('w',(44+x,y,z+23),(7.6,5.6,6.),cm,None,.12); [box('wf',(44+x+k*3.6,y,z+23),(.5,5.8,6.2),y_) for k in(-1,1)]
        sea_tint(.055); [light('AREA',p,e_,col,z_,(0,0,44)) for p,e_,col,z_ in(((-70,-90,95),260000,(1,.72,.38),60),((90,-60,60),150000,(1,.80,.55),50),((0,-120,20),60000,(.4,.85,1.),70))]; cam((-46,-222,58),(0,0,30),36)
    if K=='pov': S_,TT=bridge(20,0.); bed(420); ocean(); farsea(); sky2(7,4,4.6); sea_tint(.2); cam((-HL+4,0.0,RAIL+2.0),(HL,0,RAIL+4.3),13,5); hz_=GOLD
    if hz_: haze(**hz_)
    return ex
if __name__=='__main__':
    K=sys.argv[1]; out=sys.argv[2]; sp=int(sys.argv[3]); w=int(sys.argv[4]); reset(); c=camera(28); c.data.clip_start=.1; ex=run(K,c)
    render_setup((w,w*16//9),sp,False); s=bpy.context.scene; s.cycles.max_bounces=6; s.cycles.use_light_tree=False; s.view_settings.exposure=ex; s.render.filepath=out; s.frame_set(1); t=time.time(); bpy.ops.render.render(write_still=True); print('FR',K,round(time.time()-t,1))
