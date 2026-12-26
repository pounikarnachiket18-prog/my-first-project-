"""Chenab Bridge miniature world. 1 unit = 10 m. X along the bridge, Y along the river, Z up from the river surface.
Real figures used: deck 359 m above the river bed, 1,315 m long, 467 m arch span, crane pylons 915 m apart."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'film', 'blender'))
import bpy, numpy as np
from mathutils import Vector as V, Matrix
import core
from core import *
DECK=35.9; X0,X1=-37.,94.5; SPAN=23.35; PYL=45.75
# ------------------------------------------------------------------ terrain
def rc(y): return 7*np.sin(np.asarray(y,float)/38)*np.minimum(1,np.abs(y)/30.)
LP=([0,3.4,4.6,7,23,31,37,60,100,200,500],[-1.2,-.7,.25,4,20.2,30,35.3,41,52,75,110])
RP=([0,3.4,4.6,7,23,31,50,75,95,125,200,500],[-1.2,-.7,.25,4,20.2,25.5,29.5,33,35.3,43,66,105])
CUT=[1.6,5.]
def height(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); d=x-rc(y); a=np.abs(d)
    n=fbm(x/26,y/26,3,6,True)-.45; n2=fbm(x/7,y/7,5,5)
    w=np.interp(a,[0,4.5,9,30],[0,.05,.55,1]); near=np.interp(np.abs(y),[4,22],[.22,1])
    ax=a+(fbm(x/14,y/14,9,4)*7)*np.interp(a,[4,12,60],[0,.6,1])*near
    z=np.where(d<0,np.interp(ax,*LP),np.interp(ax,*RP))+(n*9*near+n2*1.5)*w
    far=np.interp(np.abs(y),[60,260],[0,1]); z=z+far*np.interp(a,[10,70],[0,1])*(24+80*np.maximum(0,fbm(x/150,y/150,21,3,True)-.30))
    z=z+np.interp(z,[48,85],[0,1])*(15*(fbm(x/52,y/52,41,7,True)-.5)+2.2*(fbm(x/9,y/9,43,5,True)-.5))
    k=np.interp(np.abs(y),CUT,[1,0])*np.where(x<X0+1,np.interp(-x,[-(X0+1),-(X0-1)],[0,1]),np.interp(x,[X1-1,X1+1],[0,1]))
    k=np.where((x<-66)|(x>124),k*0,k)
    return z*(1-k)+k*(DECK-.42)
def nodes(name,rough=.9,spec=.2):
    MATS.pop(name,None); m=mat(name,(.5,.5,.5),rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=spec
    N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); return m,nt,b,N,L,tc
def ramp(N,L,src,st):
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=st[0][0],(*st[0][1],1); e[1].position,e[1].color=st[-1][0],(*st[-1][1],1)
    for p,c in st[1:-1]: q=e.new(p); q.color=(*c,1)
    L(src,r.inputs[0]); return r.outputs[0]
def noise(N,L,tc,s,d=5,sc=None,ro=.55):
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=ro
    if sc: mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector'])
    else: L(tc.outputs['Object'],n.inputs['Vector'])
    return n.outputs[0]
def mix(N,L,f,a,b,mode='MIX'):
    m=N('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    if hasattr(f,'node'): L(f,m.inputs[0])
    else: m.inputs[0].default_value=f
    for i,c in ((6,a),(7,b)):
        if hasattr(c,'node'): L(c,m.inputs[i])
        else: m.inputs[i].default_value=(*c,1)
    return m.outputs[2]
def math_(N,L,op,a,b=0.):
    m=N('ShaderNodeMath'); m.operation=op
    for i,c in ((0,a),(1,b)):
        if hasattr(c,'node'): L(c,m.inputs[i])
        else: m.inputs[i].default_value=c
    return m.outputs[0]
def haze(col=(.36,.53,.78),d0=60,d1=820,mx=.78):
    """aerial perspective baked in every material (no volumes = fast)"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('hz'): continue
        nt=m.node_tree; o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        N=nt.nodes.new; L=nt.links.new; s=o.inputs[0].links[0].from_socket; cd=N('ShaderNodeCameraData'); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=d0; mr.inputs[2].default_value=d1; mr.inputs[3].default_value=0; mr.inputs[4].default_value=1
        L(cd.outputs['View Distance'],mr.inputs[0]); p=math_(N,L,'POWER',mr.outputs[0],.80); p=math_(N,L,'MULTIPLY',p,mx); lp=N('ShaderNodeLightPath'); p=math_(N,L,'MULTIPLY',p,lp.outputs[0])
        e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); x=N('ShaderNodeMixShader'); L(p,x.inputs[0]); L(s,x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m['hz']=1
def terrain():
    s=lambda n,k,a: np.sinh(np.linspace(-1,1,n)*k)/math.sinh(k)*a
    X=s(760,2.9,620)+14; Y=np.concatenate([np.linspace(-420,-62,60),np.linspace(-60,130,420),130+np.cumsum(np.linspace(.6,3.6,330))]); X,Y=np.meshgrid(X,Y,indexing='ij'); Z=height(X,Y)
    m,nt,b,N,L,tc=nodes('ground',.95,.1); g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); up=sp.outputs[2]
    ps=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],ps.inputs[0])
    big=noise(N,L,tc,.35,6); fine=noise(N,L,tc,2.6,8,None,.7); strat=noise(N,L,tc,.9,6,(.25,.25,2.4),.65)
    rock=ramp(N,L,strat,[(.28,(.085,.078,.068)),(.45,(.24,.215,.18)),(.6,(.36,.33,.28)),(.75,(.19,.175,.155))])
    rock=mix(N,L,.75,rock,ramp(N,L,fine,[(.3,(.35,.35,.35)),(.7,(1.25,1.22,1.18))]),'MULTIPLY')
    grass=ramp(N,L,big,[(.32,(.045,.085,.016)),(.5,(.085,.135,.024)),(.68,(.17,.175,.045))]); grass=mix(N,L,.6,grass,ramp(N,L,fine,[(.3,(.5,.5,.5)),(.7,(1.35,1.35,1.3))]),'MULTIPLY')
    f=math_(N,L,'ADD',up,math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',big,.5),.55)); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.60; mr.inputs[2].default_value=.76; L(f,mr.inputs[0])
    lo=N('ShaderNodeMapRange'); lo.inputs[1].default_value=2.; lo.inputs[2].default_value=5.; L(ps.outputs[2],lo.inputs[0]); c=mix(N,L,math_(N,L,'MULTIPLY',mr.outputs[0],lo.outputs[0]),rock,grass); sn=N('ShaderNodeMapRange'); sn.inputs[1].default_value=118.; sn.inputs[2].default_value=126.; L(math_(N,L,'ADD',ps.outputs[2],math_(N,L,'MULTIPLY',math_(N,L,'ADD',up,math_(N,L,'MULTIPLY',strat,.6)),46.)),sn.inputs[0]); c=mix(N,L,sn.outputs[0],c,(.40,.47,.60)); L(c,b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.35; L(math_(N,L,'ADD',strat,math_(N,L,'MULTIPLY',fine,.6)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return grid('ground',X,Y,Z,m,None,True)
def water():
    m,nt,b,N,L,tc=nodes('water',.09,.5); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=2.3; v.feature='SMOOTH_F1'; L(tc.outputs['Object'],v.inputs['Vector'])
    mp=N('ShaderNodeMapping'); L(tc.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1.,.55,1.); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.7; n.inputs['Detail'].default_value=5; L(mp.outputs[0],n.inputs['Vector']); n.noise_dimensions='4D'
    c=ramp(N,L,v.outputs[0],[(.0,(.030,.27,.275)),(.4,(.016,.19,.215)),(.8,(.008,.125,.155))]); foam=ramp(N,L,n.outputs[0],[(.66,(0,0,0)),(.80,(.40,.47,.46))]); L(mix(N,L,1.,c,foam,'ADD'),b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.12; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    y=np.linspace(-500,700,240); c0=rc(y); X=np.stack([c0+k for k in np.linspace(-9,9,7)],0); Y=np.repeat(y[None],7,0); o=grid('water',X,Y,X*0,m,None,True)
    d=mp.inputs['Location'].driver_add('default_value',1).driver; d.expression='frame*0.035'; n.inputs['W'].driver_add('default_value').driver.expression='frame*0.02'; return o
# ------------------------------------------------------------------ scatter
def rock_protos(k=6):
    P=[]; m,nt,b,N,L,tc=nodes('rock',.9,.15); f=noise(N,L,tc,1.6,8,None,.68); oi=N('ShaderNodeObjectInfo'); c=ramp(N,L,f,[(.3,(.13,.12,.105)),(.5,(.33,.31,.275)),(.72,(.50,.475,.43))]); t=ramp(N,L,oi.outputs['Random'],[(0,(.72,.70,.68)),(1,(1.15,1.1,1.02))]); c=mix(N,L,1.,c,t,'MULTIPLY')
    g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=1.05; mr.inputs[2].default_value=1.3; L(math_(N,L,'ADD',sp.outputs[2],math_(N,L,'MULTIPLY',f,.6)),mr.inputs[0]); L(mix(N,L,mr.outputs[0],c,(.12,.17,.035)),b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.12; L(f,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    for i in range(k):
        r=np.random.default_rng(50+i); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        for _ in range(15):
            n=r.normal(size=3); n/=np.linalg.norm(n); d=r.uniform(.55,.85); e=co@n-d; co-=np.outer(np.maximum(e,0)*.93,n)
        co*=(1,r.uniform(.7,1),r.uniform(.6,1.1)); co+=.03*np.sin(co[:,[1,2,0]]*5+i); me.vertices.foreach_set('co',co.ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.5); me.materials.append(m)
        e=empty(f'rk{i}'); o.parent=e; P.append(to_collection(e,f'rk{i}'))
    return P
def leaf_mat(name,a,b_):
    m,nt,b,N,L,tc=nodes(name,.6,.25); oi=N('ShaderNodeObjectInfo'); g=N('ShaderNodeNewGeometry'); c=ramp(N,L,g.outputs['Random Per Island'],[(0,a),(1,b_)]); t=ramp(N,L,oi.outputs['Random'],[(0,(.75,.85,.7)),(.6,(1.1,1.05,.9)),(1,(1.45,1.2,.7))]); L(mix(N,L,1.,c,t,'MULTIPLY'),b.inputs['Base Color']); return m
def trees_protos():
    P=[]; tk=mat('trunk',(.075,.05,.032),.9); lf=leaf_mat('leafA',(.035,.085,.010),(.105,.20,.022)); pn=leaf_mat('leafP',(.012,.045,.014),(.04,.10,.026))
    def quads(C,Nn,s,r,asp=1.6):
        n=len(C); t=r.normal(size=(n,3)); t-=(t*Nn).sum(1)[:,None]*Nn; t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(Nn,t); s=np.asarray(s).reshape(-1,1)
        return np.stack([C-t*s*asp/2,C+u*s*.45,C+t*s*asp/2,C-u*s*.45],1).reshape(-1,3)
    for i in range(4):
        r=np.random.default_rng(i); e=empty(f'tr{i}'); cyl('t',(0,0,-.3),(0,0,1.1),.10,.05,tk,e,8); Q=[]
        B=[(0,0,1.35,.62)]+[(math.cos(a)*q,math.sin(a)*q,z,s) for a,q,z,s in zip(r.uniform(0,6.28,9),r.uniform(.35,.75,9),r.uniform(.75,1.55,9),r.uniform(.32,.5,9))]
        core_=[]
        for bx,by,bz,s in B:
            k=int(620*s); d=r.normal(size=(k,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.where(d[:,2]<-.4,-d[:,2],d[:,2]); C=np.array([bx,by,bz])+d*s*r.uniform(.86,1.06,(k,1)); nn=d+r.normal(size=(k,3))*.45; nn/=np.linalg.norm(nn,axis=1)[:,None]; Q.append(quads(C,nn,r.uniform(.085,.14,k),r))
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=s*.86,location=(bx,by,bz)); o=bpy.context.object; o.data.materials.append(mat('leafcore',(.018,.04,.008),.95)); o.parent=e
        Q=np.concatenate(Q); mesh('lv',Q,np.arange(len(Q)).reshape(-1,4),lf,e,False); P.append(to_collection(e,f'tr{i}'))
    for i in range(2):
        r=np.random.default_rng(20+i); e=empty(f'pn{i}'); cyl('t',(0,0,-.3),(0,0,2.5),.075,.02,tk,e,7); Q=[]
        for z in np.linspace(.45,2.6,15):
            R=(2.75-z)*.30; k=int(40+150*R); a=r.uniform(0,6.28,k); q=np.sqrt(r.uniform(.05,1,k))*R; C=np.stack([np.cos(a)*q,np.sin(a)*q,z-q*.45+r.normal(size=k)*.03],1); nn=np.stack([np.cos(a)*.5,np.sin(a)*.5,np.ones(k)],1)+r.normal(size=(k,3))*.3; nn/=np.linalg.norm(nn,axis=1)[:,None]; Q.append(quads(C,nn,r.uniform(.1,.16,k),r,2.))
        Q=np.concatenate(Q); mesh('lv',Q,np.arange(len(Q)).reshape(-1,4),pn,e,False); P.append(to_collection(e,f'pn{i}'))
    return P
def slope(x,y): e=.6; return np.hypot(height(x+e,y)-height(x-e,y),height(x,y+e)-height(x,y-e))/(2*e)
def scatter(nt=9000,nr=3600):
    T=trees_protos(); R=rock_protos(); r=np.random.default_rng(4)
    x=np.concatenate([r.uniform(-75,125,nt*3),r.uniform(-260,280,nt*2)]); y=np.concatenate([r.uniform(-45,110,nt*3),r.uniform(90,420,nt*2)]); s=slope(x,y); z=height(x,y); dn=fbm(x/16,y/16,33,4)
    ok=(s<1.35)&(z>5)&(dn+r.normal(size=len(x))*.12>-.24)&~((np.abs(y)<4.2)&(x>-68)&(x<126))&~((np.abs(np.abs(x)-SPAN)<4)&(np.abs(y)<6)); x,y,z=x[ok][:nt],y[ok][:nt],z[ok][:nt]
    for i in range(len(x)):
        k=r.integers(4) if r.random()<.72 else 4+r.integers(2); sc=r.uniform(.75,1.35)*(1 if abs(y[i])<100 else 2.1); instance(T[k],'tree',(x[i],y[i],z[i]-.1),(0,0,r.uniform(0,6.28)),sc)
    # boulders on the banks, crags on the slopes
    y=r.uniform(-40,170,nr); sd=np.where(r.random(nr)<.5,-1,1); a=np.where(r.random(nr)<.55,r.uniform(3.9,6.5,nr),r.uniform(6,45,nr)); x=rc(y)+sd*a; z=height(x,y); sl=slope(x,y); keep=((a<6.6)|(sl>.55))&(np.abs(np.abs(x)-SPAN)+np.abs(y)*.3>3.2)&(z<DECK-3)
    for i in np.where(keep)[0]: instance(R[r.integers(6)],'rock',(x[i],y[i],z[i]),tuple(r.uniform(-.5,.5,2))+(r.uniform(0,6.28),),float(r.uniform(.14,.6) if a[i]<6.6 else r.uniform(.3,1.25)))
def sky():
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; bg=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0])
    c=ramp(N,L,sp.outputs[2],[(0,(.80,.76,.72)),(.07,(.60,.71,.84)),(.22,(.28,.49,.80)),(.5,(.10,.28,.64)),(1,(.04,.14,.42))])
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,4.6); L(tc.outputs['Generated'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.56; L(mp.outputs[0],n.inputs['Vector'])
    f=ramp(N,L,n.outputs[0],[(.53,(0,0,0)),(.70,(.92,.92,.92))]); L(mix(N,L,f,c,(1.0,.96,.91)),bg.inputs[0]); bg.inputs[1].default_value=.85; return sun((55,0,-38),7.0,(1,.84,.62),1.0)
# ------------------------------------------------------------------ steelwork
class MB:
    """fast box-beam mesh builder"""
    def __init__(s): s.v=[]; s.f=[]
    def beam(s,a,b,w,h=None):
        a,b=V(a),V(b); h=h or w; d=(b-a); 
        if d.length<1e-5: return
        d.normalize(); up=V((0,0,1)) if abs(d.z)<.97 else V((1,0,0)); r=d.cross(up).normalized()*w/2; u=r.cross(d).normalized()*h/2; i=len(s.v)
        for p in (a,b): s.v+= [p-r-u,p+r-u,p+r+u,p-r+u]
        s.f+=[(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7)]+[(i+k,i+(k+1)%4,i+4+(k+1)%4,i+4+k) for k in range(4)]
    def box(s,c,d): s.beam((c[0]-d[0]/2,c[1],c[2]),(c[0]+d[0]/2,c[1],c[2]),d[1],d[2])
    def done(s,name,m,parent=None,loc=(0,0,0)): return mesh(name,[tuple(p) for p in s.v],s.f,m,parent,False,loc)
def steel(name='steel',c=(.50,.53,.55)):
    if name in MATS: return MATS[name]
    m,nt,b,N,L,tc=nodes(name,.45,.4); f=noise(N,L,tc,1.4,6,(1,1,.4)); L(ramp(N,L,f,[(.3,tuple(q*.78 for q in c)),(.6,c),(.8,tuple(min(1,q*1.12) for q in c))]),b.inputs['Base Color']); b.inputs['Metallic'].default_value=.15; return m
def concrete():
    if 'conc' in MATS: return MATS['conc']
    m,nt,b,N,L,tc=nodes('conc',.85,.2); f=noise(N,L,tc,1.8,8,(1,1,.35),.65); L(ramp(N,L,f,[(.25,(.30,.295,.28)),(.55,(.50,.49,.465)),(.8,(.60,.59,.56))]),b.inputs['Base Color']); return m
def arch_pt(u,top,side): x=SPAN*u; z=(33.95-11.4*u*u) if top else (32.95-12.9*u*u); return V((x,side*(.62+.95*u*u+(0 if top else .06*u*u)),z))
NS=22
def arch_segment(i,side):
    """one lifted steel segment: both ribs + bracing. i=0 at the springing, NS-1 at the crown"""
    u0=side*(1-i/NS); u1=side*(1-(i+1)/NS); um=(u0+u1)/2; b=MB(); c=arch_pt(um,True,0)
    for s in (-1,1):
        T0,T1,B0,B1=[arch_pt(u,t,s) for t in (True,False) for u in (u0,u1)]
        b.beam(T0,T1,.19,.24); b.beam(B0,B1,.19,.24); b.beam(T1,B1,.09); b.beam(T0,B1,.085) if i%2 else b.beam(B0,T1,.085)
    for t in (True,False):
        A0,A1=arch_pt(u0,t,-1),arch_pt(u1,t,1); b.beam(arch_pt(u1,t,-1),A1,.08); b.beam(A0,A1,.055); b.beam(arch_pt(u0,t,1),arch_pt(u1,t,-1),.055)
    b.beam(arch_pt(u1,True,-1),arch_pt(u1,False,1),.05); b.beam(arch_pt(u1,True,1),arch_pt(u1,False,-1),.05)
    b.v=[p-c for p in b.v]; o=b.done(f'arch_{"L" if side<0 else "R"}{i:02d}',steel()); o.location=c; o['home']=tuple(c); return o
def pier(x,zb,w0=None,name='pier',m=None,zt=DECK-.5,lx=.42):
    """braced steel trestle"""
    b=MB(); H=zt-zb; w1=.52; w0=w0 or w1+H*.075; l0=lx/2+H*.012; l1=lx/2; n=max(1,round(H/1.25)); t=.12+.004*H
    P=lambda k,sx,sy:V((x+sx*(l0+(l1-l0)*k),sy*(w0+(w1-w0)*k),zb+H*k))
    for sx in(-1,1):
        for sy in(-1,1): b.beam(P(0,sx,sy),P(1,sx,sy),t)
    for j in range(n+1):
        k=j/n; 
        for s in(-1,1): b.beam(P(k,s,-1),P(k,s,1),.07); b.beam(P(k,-1,s),P(k,1,s),.06)
        if j<n:
            q=(j+1)/n
            for s in(-1,1): b.beam(P(k,s,-1),P(q,s,1),.05); b.beam(P(k,s,1),P(q,s,-1),.05); b.beam(P(k,-1 if j%2 else 1,s),P(q,1 if j%2 else -1,s),.05)
    b.box((x,0,zt+.05),(lx*1.5,1.3,.14)); return b.done(name,m or steel())
PX=[-34.,-28.6]+[SPAN*k/5 for k in range(-5,6)]+list(np.linspace(29.2,92.5,12))
def piers():
    O=[]
    for x in PX:
        if abs(x)<SPAN-.1: zb=float(arch_pt(x/SPAN,True,0).z)+.1; w=.62+.95*(x/SPAN)**2; o=pier(x,zb,w,'spandrel') if DECK-.5-zb>.8 else pier(x,zb,w,'spandrel')
        else:
            g=float(min(height(x,-1.5),height(x,0),height(x,1.5))); big=abs(abs(x)-SPAN)<.1; cz=(20.4 if big else g+.7); w=1.72 if big else None; o=pier(x,cz,w,'pier'); H=DECK-.5-cz; hw=(w or .52+H*.075)
            for s in(-1,1): box('foot',(x+(.0),s*hw,cz-(2.2 if big else 1.)),(1.7 if big else .75,1.5 if big else .8,4.4 if big else 2.),concrete(),None,.05)
            if big: box('found',(x+math.copysign(1.5,x),0,cz-1.6),(4.6,5.6,2.6),concrete(),None,.08); 
        o['x']=x; O.append(o)
    return O
SEG=(X1-X0)/93
def deck_segment():
    e=empty('deckseg'); b=MB(); s=SEG
    for y in(-.42,.42): b.box((0,y,-.31),(s,.10,.30))
    for k in range(3): b.box(((k-1)*s/3,0,-.33),(.05,.84,.20))
    b.box((0,0,-.14),(s,1.36,.06)); 
    for y in(-.66,.66):
        b.box((0,y,.10),(s,.022,.022)); b.box((0,y,.02),(s,.016,.016))
        for k in range(4): b.box(((k-1.5)*s/4,y,-.01),(.022,.022,.23))
    b.done('dk',steel(),e); b=MB(); b.box((0,0,-.085),(s,1.0,.06)); b.done('bal',mat('ballast',(.23,.215,.20),.95,noise=.55,nscale=22),e)
    b=MB(); [b.box(((k-6.5)*s/14,y,-.05),(.026,.27,.02)) for k in range(14) for y in(-.24,.24)]; b.done('slp',concrete(),e)
    b=MB(); [b.box((0,y+q,-.028),(s,.012,.022)) for y in(-.24,.24) for q in(-.0838,.0838)]; b.done('rail',mat('rail',(.55,.55,.56),.25,.9),e)
    return to_collection(e,'deckseg')
def mast_col():
    e=empty('ohe'); b=MB()
    for s in(-1,1): b.beam((0,.70*s,-.15),(0,.70*s,.80),.035); b.beam((0,.70*s,.66),(0,.24*s,.70),.016); b.beam((0,.70*s,.76),(0,.30*s,.72),.012)
    b.done('m',mat('ohe',(.42,.44,.45),.5,.4),e); return to_collection(e,'ohe')
def deck():
    C=deck_segment(); M=mast_col(); L=empty('deckL'); R=empty('deckR')
    for i in range(93):
        x=X0+(i+.5)*SEG; p=L if x<0 else R; instance(C,'dseg',(x,0,DECK),parent=p)
        if i%4==1: instance(M,'mast',(x,0,DECK),parent=p)
    b=MB()
    for s in(-1,1): b.beam((X0-26,.24*s,DECK+.66),(X1+28,.24*s,DECK+.66),.007); b.beam((X0-26,.24*s,DECK+.735),(X1+28,.24*s,DECK+.735),.007)
    w=b.done('wire',mat('wire',(.05,.05,.05),.5)); 
    for a,c in((X0-30,X0),(X1,X1+32)):   # track on the ground at both ends
        n=int((c-a)/SEG)
        for i in range(n): instance(bpy.data.collections['deckseg'],'gseg',(a+(i+.5)*(c-a)/n,0,DECK),scale=(1,1,1) if False else 1)
    return L,R,w
def portal(x,side):
    b=MB(); N=20; m=concrete(); P=[]; 
    for r,xx in((1.0,0),(1.35,0),(1.35,2.4),(1.0,6)):
        P+=[(x+side*xx,math.cos(a)*r*.95,DECK-.45+max(0,math.sin(a))*r*1.25+.35) for a in np.linspace(0,math.pi,N)]
    F=[(k*N+j,k*N+j+1,((k+1)%4)*N+j+1,((k+1)%4)*N+j) for k in range(4) for j in range(N-1)]; mesh('portal',P,F,m); box('pw',(x+side*1.2,0,DECK+1.95),(1.0,3.6,.7),m,None,.05)
    for s in(-1,1): box('pw',(x+side*1.2,s*2.0,DECK+.2),(1.6,1.3,2.6),m,None,.05)
    mesh('dark',[(x+side*3,-1.2,DECK-.4),(x+side*3,1.2,DECK-.4),(x+side*3,1.2,DECK+1.6),(x+side*3,-1.2,DECK+1.6)],[(0,1,2,3)],emis('void',(0.004,.004,.005),1.))
# ------------------------------------------------------------------ cable crane + stays
def crane():
    y=mat('craneY',(.72,.36,.03),.45,.1); top=52.; O=[]
    for s in(-1,1):
        x=s*PYL; g=float(height(x,0))-.5; b=MB(); H=top-g; n=round(H/1.3)
        for sy in(-1,1):
            P=lambda k,a,c:V((x+a*.32,sy*(2.5-1.3*k)+c*.32,g+H*k))
            for a in(-1,1):
                for c in(-1,1): b.beam(P(0,a,c),P(1,a,c),.10)
            for j in range(n):
                k,q=j/n,(j+1)/n; z=1 if j%2 else -1
                for c in(-1,1): b.beam(P(k,-z,c),P(q,z,c),.045); b.beam(P(k,c,-z),P(q,c,z),.045); b.beam(P(q,-1,c),P(q,1,c),.045)
            box('pf',(x,sy*2.5,g),(1.3,1.3,1.4),concrete(),None,.05)
        for k in(.55,.8,1.): b.beam((x,-(2.5-1.3*k),g+H*k),(x,2.5-1.3*k,g+H*k),.2)
        O.append(b.done('pylon',y))
    cb=mat('cable',(.10,.10,.11),.4,.6); b=MB()
    for yy in(-.55,.55):
        Q=[V((x,yy,crane_z(x))) for x in np.linspace(-PYL,PYL,61)]; [b.beam(p,q,.035) for p,q in zip(Q,Q[1:])]
        for s in(-1,1): b.beam((s*PYL,yy,top),(s*(PYL+22),yy*4,float(height(s*(PYL+22),yy*4))),.035)
    O.append(b.done('cables',cb)); return O
def crane_z(x): return 52-3.4*(1-(x/PYL)**2)
def trolley():
    e=empty('trolley'); y=mat('craneY'); b=MB(); b.box((0,0,-.12),(.8,1.3,.16)); [b.box((q,yy,0),(.12,.12,.2)) for q in(-.3,.3) for yy in(-.55,.55)]; b.done('tb',y,e)
    h=empty('hook',e); b=MB(); b.box((0,0,.55),(.3,.3,.28)); b.done('hk',y,h)
    b=MB(); [b.beam((q,w,0),(q*.4,w*.3,1),.03) for q in(-.2,.2) for w in(-.35,.35)]; r=b.done('rope',mat('cable'),e); return e,h,r
def set_trolley(T,x,zload):
    e,h,r=T; zt=crane_z(x); e.location=(x,0,zt); h.location=(0,0,zload-zt); r.location=(0,0,zload-zt+.6); r.scale=(1,1,max(.1,zt-zload-.7))
def stays(n,side):
    """temporary stay cables from the mast over the springing pier to the arch tips already placed"""
    b=MB(); x=side*SPAN; top=V((x,0,DECK+6.5))
    for yy in(-.6,.6):
        b.beam((x,yy*1.2,DECK-.4),(x,yy*.8,top.z),.16)
        for i in range(2,n,4): p=arch_pt(side*(1-(i+1)/NS),True,1 if yy>0 else -1); b.beam((x,yy*.8,top.z-.12*(i/4)),p,.028); b.beam((x,yy*.8,top.z-.12*(i/4)),(side*(SPAN+17-i*.3),yy*2.5,float(height(side*(SPAN+17-i*.3),yy*2.5))),.028)
    for z in(.35,.7,1.): b.beam((x,-.7,DECK+6.4*z),(x,.7,DECK+6.4*z),.08)
    return b.done('stays',mat('cable',(.10,.10,.11),.4,.6))
# ------------------------------------------------------------------ Vande Bharat (Kashmir orange/grey)
def coach(cab,name):
    W,H,Ln=.165,.40,2.36; e=empty(name); K=28
    def sec(x):
        t=0. if not cab else max(0,(x-(Ln/2-.62))/.62); w=W*(1-.50*t**2.6); top=.075+(H-.075)*(1-.72*t**2.1); bot=.075-.01*t
        a=np.linspace(0,2*math.pi,K,endpoint=False)+math.pi/K; n=3.6-1.2*t; c,s=np.cos(a),np.sin(a); return [(x,w*np.sign(q)*abs(q)**(2/n),(top+bot)/2+(top-bot)/2*np.sign(r)*abs(r)**(2/n)) for q,r in zip(c,s)]
    xs=np.concatenate([np.linspace(-Ln/2,Ln/2-.62,14),Ln/2-.62+.62*np.sin(np.linspace(0,math.pi/2,18))[1:]]) if cab else np.linspace(-Ln/2,Ln/2,22)
    P=[p for x in xs for p in sec(x)]; F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(len(xs)-1) for j in range(K)]+[tuple(range(K))[::-1],tuple((len(xs)-1)*K+j for j in range(K))]
    m,nt,b,N,L,tc=nodes('vbA' if cab else 'vbB',.22,.5); b.inputs['Coat Weight'].default_value=.6; sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); z,x=sp.outputs[2],sp.outputs[0]
    def band(v,a,q): return math_(N,L,'MULTIPLY',math_(N,L,'GREATER_THAN',v,a),math_(N,L,'LESS_THAN',v,q))
    org,gry,blk,wh=(.86,.17,.012),(.16,.17,.19),(.008,.010,.014),(.74,.74,.72)
    c=mix(N,L,band(z,0,.115),org,gry); c=mix(N,L,band(z,.118,.128),c,wh); c=mix(N,L,math_(N,L,'GREATER_THAN',z,.355),c,gry); c=mix(N,L,band(z,.350,.356),c,wh)
    fr=math_(N,L,'FRACT',math_(N,L,'MULTIPLY',math_(N,L,'ADD',x,10.),6.6)); g=N('ShaderNodeNewGeometry'); wb=band(z,.205,.305); body=math_(N,L,'LESS_THAN',x,Ln/2-.62 if cab else 9)
    c=mix(N,L,math_(N,L,'MULTIPLY',wb,body),c,(.045,.047,.053)); win=math_(N,L,'MULTIPLY',math_(N,L,'MULTIPLY',band(z,.215,.295),band(fr,.1,.9)),body); c=mix(N,L,win,c,blk)
    dr=math_(N,L,'LESS_THAN',math_(N,L,'ABSOLUTE',math_(N,L,'SUBTRACT',math_(N,L,'ABSOLUTE',x),.86 if not cab else .98)),.055); 
    if cab: dr=math_(N,L,'MULTIPLY',dr,math_(N,L,'LESS_THAN',x,0))
    c=mix(N,L,math_(N,L,'MULTIPLY',dr,band(z,.10,.33)),c,gry)
    if cab:   # wrap-round black windscreen
        ny=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Normal'],ny.inputs[0]); ws=math_(N,L,'MULTIPLY',band(x,Ln/2-.50,Ln/2-.13),band(z,.20,.352)); c=mix(N,L,ws,c,blk)
    L(c,b.inputs['Base Color']); em=math_(N,L,'MULTIPLY',win,.18); b.inputs['Emission Color'].default_value=(1,.75,.42,1); L(em,b.inputs['Emission Strength'])
    mesh(name+'_b',P,F,m,e,True); d=mat('under',(.03,.032,.035),.7); b=MB(); b.box((-.05 if cab else 0,0,.06),(Ln*.82,.24,.07)); 
    for q in(-.78,.62 if cab else .78): b.box((q,0,.045),(.40,.22,.05))
    b.done('u',d,e); w=mat('whl',(.25,.25,.26),.35,.8)
    for q in(-.78,.62 if cab else .78):
        for dx in(-.13,.13):
            for s in(-1,1): cyl('w',(q+dx,s*.075,.042),(q+dx,s*.095,.042),.045,.045,w,e,14)
    if cab:
        lm=emis('head',(1,.93,.78),9.); 
        for s in(-1,1): o=mesh('hl',[(Ln/2-.085,s*.082,.135),(Ln/2-.055,s*.050,.135),(Ln/2-.062,s*.050,.160),(Ln/2-.092,s*.080,.160)],[(0,1,2,3)],lm,e,False); o.location=(.012,0,0)
    else: b=MB(); b.box((-.4,0,.405),(.5,.2,.03)); b.box((.4,0,.405),(.5,.2,.03)); b.done('ac',d,e)
    return to_collection(e,name)
def train(n=8,scale=1.3,y=-.24):
    A,B=coach(True,'vbcab'),coach(False,'vbcar'); T=empty('train'); p=2.42
    for i in range(n): c=A if i in(0,n-1) else B; instance(c,'car',(-i*p-1.2,0,0),(0,0,math.pi if i==n-1 else 0),1,T)
    T.scale=(scale,)*3; T.location=(0,y,DECK-.017); return T
def build(tree=9000,rock=3600):
    reset(); terrain(); water(); scatter(tree,rock); sky(); P=piers(); D=deck(); portal(-66,-1); portal(123,1); A={(s,i):arch_segment(i,s) for s in(-1,1) for i in range(NS)}; return P,D,A
