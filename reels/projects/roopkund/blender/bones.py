"""Old dry human bones: skull, long bones, pelvis (sculpted as distance fields) and whole scattered skeletons. Metres."""
import os
from core import *
from skimage.measure import marching_cubes
from heli import tube
CACHE=os.environ.get('BONE_CACHE','/tmp/bones'); os.makedirs(CACHE,exist_ok=True)
def ell(P,c,r,rot=None):
    q=P-np.array(c,np.float32)
    if rot is not None: q=q@np.array(Euler([math.radians(a) for a in rot]).to_matrix(),np.float32)
    k0=np.linalg.norm(q/np.array(r,np.float32),axis=-1); k1=np.linalg.norm(q/np.array(r,np.float32)**2,axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.array(a,np.float32); b=np.array(b,np.float32); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sd(a,b,k): return -su(-a,b,k)
def field(lo,hi,st): ax=[np.arange(l,h,st,np.float32) for l,h in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing='ij'),-1)
def cached(n,fn):
    p=f'{CACHE}/{n}.npz'
    if not os.path.exists(p): V,F=fn(); np.savez(p,V=V,F=F)
    d=np.load(p); return d['V'],d['F']
def mc(D,lo,st): v,f,_,_=marching_cubes(D,0,spacing=(st,)*3); return (v+np.array(lo)).astype(np.float32),f[:,::-1]
def min_(L):
    d=L[0]
    for q in L[1:]: d=np.minimum(d,q)
    return d
def skull_v(jaw=True,st=.0017):
    lo,hi=(-.115,-.085,-.115),(.115,.085,.125); P=field(lo,hi,st); A=P.copy(); A[...,1]=np.abs(A[...,1])
    d=ell(P,(-.018,0,.040),(.092,.071,.072)); d=su(d,ell(P,(.030,0,.052),(.052,.058,.050)),.02); d=su(d,ell(P,(-.02,0,-.012),(.055,.045,.030)),.02)
    d=su(d,ell(P,(.050,0,-.008),(.036,.045,.042)),.014); d=su(d,ell(P,(.066,0,-.036),(.026,.029,.020)),.010)
    d=su(d,cap(A,(.079,.008,.020),(.060,.047,.016),.0085,.0075),.012); d=su(d,cap(A,(.062,.050,.012),(.058,.052,-.018),.0062),.008)
    d=su(d,cap(A,(.063,.046,-.022),(.022,.066,-.017),.0085,.0055),.008); d=su(d,cap(A,(.022,.066,-.017),(-.015,.064,-.010),.0052),.006); d=su(d,cap(A,(-.022,.057,-.018),(-.020,.052,-.045),.012,.006),.008)
    d=su(d,cap(P,(.082,0,.012),(.090,0,-.002),.0075,.0045),.006)
    d=sd(d,ell(A,(.022,.074,.010),(.032,.017,.030)),.010)
    d=sd(d,ell(A,(.082,.0275,-.002),(.036,.0195,.0175),(0,0,18)),.005); d=sd(d,ell(A,(.090,.0055,-.021),(.024,.0085,.0145),(12,0,0)),.004); d=sd(d,ell(P,(.02,0,-.056),(.034,.022,.020)),.006)
    arch=lambda z,r,R=.036,k=1.: min_([cap(P,(.049+R*math.cos(a),.0275*k*math.sin(a),z),(.049+R*math.cos(b),.0275*k*math.sin(b),z),r) for a,b in zip(np.linspace(-1.45,1.45,8)[:-1],np.linspace(-1.45,1.45,8)[1:])])
    d=su(d,arch(-.047,.0085),.010); T=[]
    for q in range(14): 
        t=(q-6.5)*.21; T.append(ell(P,(.050+.038*math.cos(t),.0275*math.sin(t)*1.02,-.0585),(.0046,.0037 if abs(q-6.5)<3 else .0050,.0088)))
    for t in T: d=su(d,t,.0018)
    if jaw:
        j=su(cap(A,(.080,.0,-.099),(.062,.028,-.095),.0115,.0095),cap(A,(.062,.028,-.095),(.004,.051,-.072),.0095,.0085),.006); j=su(j,cap(A,(.004,.051,-.072),(-.006,.056,-.022),.0095,.0055),.008); j=su(j,cap(A,(.012,.052,-.062),(.018,.056,-.022),.007,.004),.008); j=su(j,ell(P,(.082,0,-.103),(.009,.017,.008)),.006)
        j=su(j,arch(-.090,.0085,.034,.96),.012)
        for q in range(14): t=(q-6.5)*.205; j=su(j,ell(P,(.047+.037*math.cos(t),.0265*math.sin(t),-.0785),(.0042,.0033 if abs(q-6.5)<3 else .0046,.0085)),.0018)
        d=np.minimum(d,j)
    r=np.random.default_rng(1); n=sum(np.sin(P@r.normal(size=3).astype(np.float32)*f+r.uniform(0,6))*a for f,a in((60,.0008),(95,.0006),(150,.0004),(230,.00025))); return mc(d+n,lo,st)
def long_v(L=.44,r=.0125,kind='femur',st=.0019):
    lo,hi=(-.045,-.042,-.045),(L+.045,.042,.045); P=field(lo,hi,st); A=P.copy(); A[...,1]=np.abs(A[...,1])
    if kind=='femur':
        d=cap(P,(.045,.004,-.002),(L*.5,0,.010),r*1.10,r*.88); d=su(d,cap(P,(L*.5,0,.010),(L-.055,0,.001),r*.88,r*1.12),.01); d=su(d,cap(P,(L-.07,0,0),(L-.018,0,-.002),r*1.0,.0205),.018)
        d=su(d,cap(P,(.030,.006,.0),(.006,-.022,.004),r*.98,r*.88),.012); d=su(d,ell(P,(-.004,-.034 if False else -.030,.005),(.0215,)*3),.004); d=su(d,ell(P,(.012,.014,-.002),(.021,.013,.016)),.010); d=su(d,ell(P,(.058,-.010,-.008),(.012,.007,.007)),.008)
        d=su(d,ell(A,(L-.006,.0185,-.004),(.020,.0135,.0245)),.007); d=sd(d,ell(P,(L+.012,0,-.016),(.022,.0075,.020)),.006); d=sd(d,ell(P,(L+.004,0,.026),(.022,.010,.010)),.008)
    elif kind=='tibia':
        d=cap(P,(.05,0,.003),(L*.55,0,.002),r*1.15,r*.80); d=su(d,cap(P,(L*.55,0,.002),(L-.03,0,0),r*.80,r*1.15),.01); d=su(d,cap(P,(.055,0,.006),(L*.5,0,.010),r*.7,r*.5),.006); d=su(d,ell(P,(.010,0,-.002),(.017,.033,.022)),.022); d=sd(d,ell(A,(-.012,.017,-.002),(.010,.014,.016)),.005); d=su(d,ell(P,(.042,0,.016),(.014,.009,.007)),.010); d=su(d,ell(P,(L-.008,0,0),(.014,.020,.018)),.016); d=su(d,ell(P,(L+.004,.015,0),(.013,.006,.010)),.006)
    elif kind=='hum':
        d=cap(P,(.04,0,0),(L*.6,0,0),r*1.1,r*.88); d=su(d,cap(P,(L*.6,0,0),(L-.03,0,0),r*.88,r*.95),.01); d=su(d,ell(P,(.004,-.010,.004),(.020,.021,.021)),.014); d=su(d,ell(P,(.012,.013,-.002),(.017,.009,.013)),.008); d=su(d,ell(P,(L-.014,0,0),(.022,.027,.0095)),.016); d=su(d,cap(P,(L,-.018,.003),(L,.016,.003),.0095,.0075),.005); d=sd(d,ell(P,(L-.017,.0,-.012),(.012,.010,.008)),.005)
    else:
        d=cap(P,(.02,0,0),(L*.5,.005,0),r*.9,r*.95); d=su(d,cap(P,(L*.5,.005,0),(L-.02,0,0),r*.95,r*1.1),.008); d=su(d,ell(P,(.002,0,0),(.007,.0105,.0105)),.006); d=su(d,ell(P,(.036,-.006,0),(.010,.006,.006)),.006); d=su(d,ell(P,(L-.006,0,0),(.013,.0155,.010)),.014)
    q=np.random.default_rng(int(L*1000)); d=d+sum(np.sin(P@q.normal(size=3).astype(np.float32)*f+q.uniform(0,6))*a_ for f,a_ in((55,.0007),(120,.0005),(210,.0003))); return mc(d,lo,st)
def pelvis_v(st=.0030):
    lo,hi=(-.11,-.165,-.13),(.11,.165,.12); P=field(lo,hi,st); A=P.copy(); A[...,1]=np.abs(A[...,1])
    w=ell(A,(.0,.092,.035),(.075,.060,.075),(0,12,0)); w=np.maximum(w,-ell(A,(.012,.055,.055),(.085,.072,.085),(0,12,0))); w=np.maximum(w,-(A[...,2]+.02)); d=np.abs(w)*0+w
    d=su(d,cap(A,(-.015,.090,-.01),(.0,.082,-.055),.020,.022),.014); d=su(d,cap(A,(.02,.075,-.045),(.055,.006,-.062),.012,.012),.012); d=su(d,cap(A,(.055,.012,-.062),(.0,.062,-.108),.010,.012),.010); d=su(d,cap(A,(.0,.062,-.108),(-.022,.082,-.05),.013,.014),.012); d=sd(d,ell(A,(.012,.112,-.045),(.024,.024,.024)),.006)
    d=su(d,ell(P,(-.052,0,.020),(.022,.045,.052),(0,-14,0)),.012); d=su(d,cap(P,(-.062,0,-.02),(-.050,0,-.085),.018,.007),.010); return mc(d,lo,st)
def bone_mat(name='bone',lite=False):
    """sun-bleached on top, soil-stained underneath, hairline cracks, grey-green lichen. lite: brighter and simpler for the far view"""
    if name in MATS: return MATS[name]
    from land import nd,mixc,rmp,ns
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.86; b.inputs['Specular IOR Level'].default_value=.18; tc=N('ShaderNodeTexCoord'); oi=N('ShaderNodeObjectInfo'); ge=N('ShaderNodeNewGeometry')
    ad=N('ShaderNodeVectorMath'); ad.operation='ADD'; cb=N('ShaderNodeVectorMath'); cb.operation='SCALE'; cb.inputs[0].default_value=(13,7,5); L(oi.outputs['Random'],cb.inputs['Scale']); L(tc.outputs['Object'],ad.inputs[0]); L(cb.outputs[0],ad.inputs[1]); P=ad.outputs[0]
    n=ns(N,L,P,11,10,.70); base=rmp(N,L,n,[(.28,(.150,.098,.055)),(.42,(.36,.275,.175)),(.54,(.58,.50,.375)),(.70,(.74,.69,.58))]); isl=rmp(N,L,ge.outputs['Random Per Island'],[(0,(.62,.58,.52)),(.5,(.92,.90,.86)),(1,(1.12,1.10,1.06))]); base=mixc(N,L,1.,base,isl,'MULTIPLY')
    sp=N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'],sp.inputs[0]); up=N('ShaderNodeMapRange'); up.inputs[1].default_value=-.35; up.inputs[2].default_value=.75; L(nd(N,L,'ADD',sp.outputs[2],nd(N,L,'MULTIPLY',nd(N,L,'SUBTRACT',n,.5),1.2)),up.inputs[0]); c=mixc(N,L,up.outputs[0],mixc(N,L,1.,base,(.42,.33,.24),'MULTIPLY'),mixc(N,L,.35,base,(.76,.73,.65)))
    li=ns(N,L,P,26,6,.65); c=mixc(N,L,nd(N,L,'MULTIPLY',rmp(N,L,li,[(.60,(0,0,0)),(.70,(1,1,1))]),.0 if lite else .55),c,(.17,.185,.115))
    if not lite:
        ck=N('ShaderNodeTexVoronoi'); ck.feature='DISTANCE_TO_EDGE'; ck.inputs['Scale'].default_value=38; ms=N('ShaderNodeMapping'); ms.inputs['Scale'].default_value=(.35,1,1); L(P,ms.inputs[0]); nv=N('ShaderNodeVectorMath'); nv.operation='ADD'; nw=N('ShaderNodeTexNoise'); nw.inputs['Scale'].default_value=30; L(P,nw.inputs[0]); L(ms.outputs[0],nv.inputs[0]); L(nw.outputs[1],nv.inputs[1]); L(nv.outputs[0],ck.inputs['Vector']); k=rmp(N,L,ck.outputs[0],[(0,(.30,.22,.15)),(.022,(1,1,1))]); c=mixc(N,L,nd(N,L,'MULTIPLY',rmp(N,L,n,[(.40,(1,1,1)),(.56,(0,0,0))]),.8),c,mixc(N,L,1.,c,k,'MULTIPLY'))
        ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=6; c=mixc(N,L,.95,c,rmp(N,L,ao.outputs[1],[(.12,(.13,.085,.05)),(.50,(.60,.50,.39)),(.85,(1,1,1))]),'MULTIPLY')
    else: c=mixc(N,L,.45,c,(.86,.82,.72))
    L(c,b.inputs['Base Color']); f=ns(N,L,P,150,6,.7); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.0022; L(nd(N,L,'ADD',f,nd(N,L,'MULTIPLY',n,1.5)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m; return m
# ---------------------------------------------------------------- mesh assembly
def tb(pts,r,N=6):
    """tapered tube -> V,F ; r scalar or list"""
    pts=np.array(pts,float); r=np.broadcast_to(r,len(pts)); d=np.gradient(pts,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; up=np.cross(d[0],(0,0,1.)); up=np.array((1.,0,0)) if np.linalg.norm(up)<.1 else up; V=[]
    for p,t,q in zip(pts,d,r): up=up-t*up.dot(t); up/=np.linalg.norm(up); b=np.cross(t,up); V+=[p+(up*math.cos(a)+b*math.sin(a))*q for a in np.linspace(0,2*np.pi,N,endpoint=False)]
    F=[]; 
    for i in range(len(pts)-1):
        for j in range(N): a,b,c,e=i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j; F+=[(a,b,c),(a,c,e)]
    n=(len(pts)-1)*N; F+=[(0,j+1,j) for j in range(1,N-1)]+[(n,n+j,n+j+1) for j in range(1,N-1)]; return np.array(V),np.array(F)
class A:
    def __init__(s): s.V=[];s.F=[];s.n=0
    def add(s,VF,R=None,t=(0,0,0),k=1.):
        V,F=VF; V=V*k; V=V@np.array(R).T if R is not None else V; s.V.append(V+np.array(t)); s.F.append(np.asarray(F)+s.n); s.n+=len(V)
    def obj(s,name,m): return mesh(name,np.concatenate(s.V),np.concatenate(s.F),m)
def E(x=0,y=0,z=0): return Euler((math.radians(x),math.radians(y),math.radians(z))).to_matrix()
def thin(VF,k):
    """cheap decimation for distant copies"""
    if k>=1: return VF
    me=bpy.data.meshes.new('t'); me.from_pydata(VF[0].tolist(),[],VF[1].tolist()); o=bpy.data.objects.new('t',me); link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=k; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); e.calc_loop_triangles(); F=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',F); o_=(V.reshape(-1,3),F.reshape(-1,3)); bpy.data.objects.remove(o); return o_
def parts(q=1.):
    K={'skull':cached('skull',skull_v),'cran':cached('cran',lambda:skull_v(False)),'femur':cached('femur',long_v),'tibia':cached('tibia',lambda:long_v(.37,.0115,'tibia')),'hum':cached('hum',lambda:long_v(.31,.0105,'hum')),'rad':cached('rad',lambda:long_v(.245,.0062,'rad')),'pel':cached('pel',pelvis_v)}
    return {k:thin(v,q) for k,v in K.items()}
def cage(a,r,R,t,miss=.12,flat=.8):
    """rib cage: spine along +X, chest up +Z"""
    R=np.array(R); t=np.array(t)
    for i in range(12):
        x=.30-i*.0265; w=.060+.075*math.sin((i+1.5)/12.5*math.pi*.80); h=.115+.055*math.sin((i+2)/13*math.pi*.8)
        for s in(1,-1):
            if r.random()<miss: continue
            en=.93 if i<7 else .93-.12*(i-6); an=np.linspace(0,math.pi*en,16); P=np.stack([x-.055*np.sin(an/2)**1.5*(1+.2*i/12)+0*an,s*w*np.sin(an)**.8,flat*h*(1-np.cos(an))/1.0-.02],1); P+=r.normal(size=3)*.010; P=P[:max(6,int(16*r.uniform(.55,1.35)))]; V,F=tb(P,np.interp(np.linspace(0,1,len(P)),[0,.15,1],[.0062,.0050,.0038]),6); Rr=np.array(E(r.normal()*5,r.normal()*7,r.normal()*7)); a.add((V@Rr.T,F),R,t)
    P=[(x,0,flat*.225+z) for x,z in((.30,-.015),(.26,.0),(.19,.012),(.13,.012))]; a.add(tb(P,[.015,.012,.011,.005],8),R*np.array((1,1,1)),t)
    for i in range(22): spine_v(a,(.40-i*.0265,0,-.012+.012*math.sin(i/5)),R,t,1 if i>4 else .75)
    for s in(1,-1):
        a.add(tb([(.31,s*.015,flat*.20),(.325,s*.07,flat*.17),(.31,s*.14,flat*.10)],[.0075,.0055,.0065],7),R,t)
        V=np.array([(.30,s*.17,.03),(.27,s*.075,-.03),(.14,s*.085,-.035),(.24,s*.13,-.018)]); th=np.array((0,0,.006)); V=np.concatenate([V,V+th]); a.add((V,np.array([(0,1,3),(1,2,3),(2,0,3),(4,7,5),(5,7,6),(6,7,4),(0,4,1),(1,4,5),(1,5,2),(2,5,6),(2,6,0),(0,6,4)])),R,t)
def spine_v(a,c,R,t,k=1.):
    c=np.array(c); a.add(tb([c+(-.0105*k,0,0),c+(.0105*k,0,0)],[.0175*k,.0175*k],8),R,t); a.add(tb([c+(0,-.032*k,-.006),c+(0,0,-.012),c+(0,.032*k,-.006)],[.004,.006,.004],5),R,t); a.add(tb([c+(0,0,-.012),c+(-.012,0,-.040*k)],[.006,.0035],5),R,t)
def hand(a,r,p,yaw,foot=False):
    for i in range(5):
        b=yaw+(i-2)*.16+r.normal()*.05; L=(.065,.04,.025,.018) if not foot else (.07,.03,.015,.012); q=np.array(p,float)+(math.cos(yaw)*.03+math.cos(yaw+1.57)*(i-2)*.014,math.sin(yaw)*.03+math.sin(yaw+1.57)*(i-2)*.014,0)
        for l in L: e=q+(math.cos(b)*l,math.sin(b)*l,r.normal()*.003); a.add(tb([q,(q+e)/2,e],[.0052,.0034,.0046],5)); q=e+(math.cos(b)*.004,math.sin(b)*.004,0); b+=r.normal()*.12
def skeleton(seed,K,full=.9,m=None):
    """One skeleton lying on the ground (z=0), roughly 1.7 m along X, head at +X. Bones shift and go missing with age."""
    r=np.random.default_rng(seed); a=A(); side=r.choice([0,0,35,-35,70,-70]); bend=r.uniform(-12,12); R=np.array(E(side,0,bend)); t=np.array((0,0,.045+.05*abs(math.sin(math.radians(side)))))
    cage(a,r,R,t,1-full,r.uniform(.55,.85)); hp=t+R@np.array((-.27,0,.0)); a.add(K['pel'],R@np.array(E(0,90,0))@np.array(E(0,0,0)),hp+(0,0,.035))
    nk=t+R@np.array((.50,0,.02)); 
    if r.random()<full: a.add(K['skull' if r.random()<.7 else 'cran'],np.array(E(r.uniform(-60,60),-90+r.uniform(-25,40),r.uniform(-50,50)))@np.array(E(0,0,0)),(nk[0]+r.uniform(-.02,.10),nk[1]+r.normal()*.05,.075))
    for s in(1,-1):
        if r.random()<full:
            a0=math.radians(180+s*r.uniform(-14,28)+bend); p=hp+(-.03,s*.095,0); p[2]=.035; a.add(K['femur'],np.array(E(0,0,math.degrees(a0))),p); k=p+np.array((math.cos(a0),math.sin(a0),0))*.46; a1=a0+math.radians(-s*r.uniform(0,60)); k[2]=.028
            if r.random()<full: a.add(K['tibia'],np.array(E(0,0,math.degrees(a1))),k); a.add(tb([k+(0,.03,0),k+(.36*math.cos(a1),.36*math.sin(a1)+.02,-.004)],[.006,.005],6)); hand(a,r,k+np.array((math.cos(a1),math.sin(a1),-.3))*(.385,.385,.03),a1+r.uniform(-.5,.5),True)
        if r.random()<full:
            p=t+R@np.array((.29,s*.17,.02)); p[2]=.03; a0=math.radians(180+s*r.uniform(-75,15)*-1+bend); a.add(K['hum'],np.array(E(0,0,math.degrees(a0))),p); k=p+np.array((math.cos(a0),math.sin(a0),0))*.325; a1=a0+math.radians(s*r.uniform(-20,110)*-1)
            if r.random()<full: n=np.array((-math.sin(a1),math.cos(a1),0)); a.add(K['rad'],np.array(E(0,0,math.degrees(a1))),k+n*.013); a.add(K['rad'],np.array(E(0,0,math.degrees(a1)+3)),k-n*.013); hand(a,r,k+np.array((math.cos(a1),math.sin(a1),0))*.262,a1)
    return a.obj(f'skel{seed}',m or bone_mat())
def pile(seed,K,n=9,m=None,sp=.42):
    """loose bones"""
    r=np.random.default_rng(seed); a=A()
    for i in range(n):
        k=r.choice(['femur','tibia','hum','rad','skull','cran','pel','rib','rib'],p=[.17,.15,.13,.1,.12,.08,.07,.09,.09]); p=(*(r.normal(size=2)*sp),.03)
        if k=='rib': an=np.linspace(0,2.6,14); V=tb(np.stack([.11*np.cos(an),.11*np.sin(an),.01*np.sin(an)],1),.0048,6); a.add(V,np.array(E(r.uniform(-15,15),0,r.uniform(0,360))),p)
        elif k in('skull','cran'): a.add(K[k],np.array(E(r.uniform(-50,50),r.uniform(-50,30),r.uniform(0,360))),(p[0],p[1],.08))
        elif k=='pel': a.add(K[k],np.array(E(r.uniform(-30,30),r.uniform(30,90),r.uniform(0,360))),(p[0],p[1],.07))
        else: a.add(K[k],np.array(E(r.uniform(0,360),0,0))@np.eye(3) if False else np.array(E(0,r.uniform(-6,6),r.uniform(0,360))),p)
    return a.obj(f'pile{seed}',m or bone_mat())
