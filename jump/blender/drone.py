"""fast FPV drone shot over the crowd: skims the heads, threads the flags, then rockets up and the crowd never ends. python drone.py OUT f0 f1 step width samples"""
import sys,os,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import jump as J
from jump import *
PX=lambda y:4.5*math.sin(y/21.)*min(1,max(0,(215-y)/40)); PZ=lambda y:3.0+(74*E((y-196)/200)**1.25)
YS=[(22,1.35),(88,-1.35),(154,1.35)]      # named people: y, side of the flight line
def flight():
    y=-34.; L=[]
    while y<392:
        L.append(y); v=3.3
        for s,_ in YS: q=s-y; v=min(v,3.3-(3.175 if s==88 else 2.85)*E((q-2.5)/2.5)*E((12-q)/3.5))
        if y>200: v=3.3-1.7*E((y-250)/140)
        y+=v
    return L
FL=flight(); END=J.END=len(FL)-1
POLES=[(0,3,13),(-13,52,15),(1,110,15),(15,150,17),(-10,190,16),(9,232,18),(-40,120,22),(42,95,22),(-60,260,28),(55,300,28),(-25,420,30),(38,520,34),(-110,640,40),(90,760,44),(-40,900,48),(180,1050,52),(-210,1100,52)]
def path(P,t):
    n=len(P)-1; u=min(max(t,0),1)*n; i=min(int(u),n-1); u-=i; p=[V(P[min(max(i+k,0),n)]) for k in(-1,0,1,2)]
    return .5*((2*p[1])+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(-p[0]+3*p[1]-3*p[2]+p[3])*u**3)
def crowd2(P):
    r=np.random.default_rng(2); X=[]
    for y0,y1,g,w0,w1 in((-34,215,1.12,20,42),(215,480,1.25,60,100),(480,760,1.4,100,230),(760,1250,2.3,230,430),(1250,2700,6.2,480,1900)):
        x,y=np.meshgrid(np.arange(-w1,w1,g),np.arange(y0,y1,g)); x=x.ravel()+r.uniform(-.34,.34,x.size)*g; y=y.ravel()+r.uniform(-.34,.34,y.size)*g; k=np.abs(x)<w0+(w1-w0)*(y-y0)/(y1-y0); X.append(np.stack([x[k],y[k]],1))
    X=np.concatenate(X); X=X[np.all([np.hypot(X[:,0]-x,X[:,1]-y)>.62 for x,y in SP]+[~((np.abs(X[:,0]-x)<.5)&(X[:,1]<y)&(X[:,1]>y-1.6)) for x,y in SP],0)]; pick=r.integers(0,len(P),len(X))
    # beyond the low flight the crowd thins smoothly with distance: no bands, no visible edge
    k=X[:,1]<215; X,pick=X[k],pick[k]; rows=[]; y=215.
    while y<2700:
        g=1.25*(1+(y-215)/450); w=44+.68*(y-215); x=np.arange(-w,w,g); rows.append(np.stack([x+r.uniform(-.45,.45,len(x))*g,y+r.uniform(-.5,.5,len(x))*g],1)); y+=g
    X2=np.concatenate(rows); X=np.concatenate([X,X2]); pick=np.concatenate([pick,r.integers(0,len(P),len(X2))])
    for i,o in enumerate(P):
        p=X[pick==i]; me=bpy.data.meshes.new('pts'); me.vertices.add(len(p)); me.vertices.foreach_set('co',np.c_[p,np.zeros(len(p))].astype(np.float32).ravel()); me.update(); e=link(bpy.data.objects.new('ins',me)); e.instance_type='VERTS'; o.parent=e; e.show_instancer_for_render=False
    print('people',len(X),flush=True)
def far_ground():
    '''shade between people: far away the ground reads as a packed crowd, not bare earth'''
    nt=bpy.data.materials['dirt'].node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; mxr=b.inputs['Base Color'].links[0].from_node; src=next(i for i in mxr.inputs if i.type=='RGBA' and i.links and i.links[0].from_node.type!='HUE_SAT').links[0].from_socket; g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=210; mr.inputs[2].default_value=420; L(sp.outputs[1],mr.inputs[0]); L(mix(N,L,mr.outputs[0],src,(.15,.095,.08)),b.inputs['Base Color'])
def cheer(P):
    r=np.random.default_rng(3)
    for o in P:
        K=o.data.shape_keys.key_blocks; a,w,h=r.uniform(0,6.28),r.uniform(.42,.60),r.uniform(.05,.20); arm=1 if r.random()<.62 else .12
        for f in range(-1,END+2):
            s=math.sin(f*w+a)
            for n,v in(('air',arm*(.72+.25*s)),('up',h*max(0,s)-.02)): K[n].value=v; K[n].keyframe_insert('value',frame=f)
SP=[(PX(y-5)+k,y) for y,k in YS]
def scene():
    reset(); ground_(); far_ground(); P=protos(56); crowd2(P); cheer(P); stars([SAMAY(*SP[0]),MODI(*SP[1]),DEEPAK(*SP[2])],True,1.9); city(3000,1.9); PB.sky2(15,68,5.2,.8,.14); c=camera(19); c.data.clip_start=.05
    n=END; g=lambda f:FL[min(max(f,0),n)]
    for f in range(-1,n+2):
        y=g(f); p=V((PX(y),y,PZ(y))); u=E((y-215)/150); dx=(PX(y+9)-PX(y))/9; cv=PX(y+8)-2*PX(y)+PX(y-8); near=max([E((s-y+1)/4)*E((17-(s-y))/7) for s,_ in YS]); k=max(range(3),key=lambda i:-abs(YS[i][0]-y-7)); sx,sy=SP[k]
        d=V((dx*.8,1,-.10)).lerp(V((0,1,-.40)),u); ds=(V((sx,sy,2.25))-p); ds=ds.normalized() if ds.length>.1 else d; d=d.normalized().lerp(ds,.62*near); roll=max(-26,min(26,cv*9))*(1-u)*(1-.75*near); j=.02*(1-u); look(c,p+V((j*math.sin(f*2.3),0,j*math.sin(f*1.7+1))),p+d*30,-roll+.5*math.sin(f*.9)*(1-u)); key(c,f)
if __name__=='__main__':
    a=sys.argv; out=a[1]; f0,f1,st,w,sp=map(int,a[2:7]); t=time.time(); scene(); haze((.80,.55,.38),200,4300,.78); render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.view_settings.exposure=.45; s.cycles.use_light_tree=False; s.render.motion_blur_shutter=.28; print('END',END,[next(i for i,q in enumerate(FL) if q>y-7) for y,_ in YS]); print('READY',round(time.time()-t,1),flush=True)
    for f in range(f0,f1+1,st):
        p=f'{out}/D_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t,1),flush=True)
