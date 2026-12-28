"""140 crore jump: crowd test clip. 1 unit = 1 m, everyone faces +Y. python jump.py OUT f0 f1 step width samples"""
import sys,os,math,time
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../../film/blender',R+'/../../chenab/blender',R+'/../../pamban/blender']
from world import *
import pamban as PB
mx=lambda a,b,t:a+(b-a)*t
FPS=24; END=150; CR,UP,DN=62,72,112      # crouch, take-off, landing
# ------------------------------------------------------------------ people: lofted limbs, same topology in every pose
def loft(C,A,B,n=10):
    """closed tube through centres C, half-widths A (x) and B (y/along bend)"""
    C=np.asarray(C,float); k=len(C); P=[]; t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    for i in range(k):
        x=np.array([1.,0,0]); x-=t[i]*(x@t[i]); x/=np.linalg.norm(x)+1e-9; y=np.cross(t[i],x)
        a=np.arange(n)*2*np.pi/n; P.append(C[i]+np.cos(a)[:,None]*x*A[i]+np.sin(a)[:,None]*y*B[i])
    P=np.concatenate(P+[C[:1],C[-1:]]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]; q=k*n
    F+=[(q,(j+1)%n,j) for j in range(n)]+[(q+1,(k-1)*n+j,(k-1)*n+(j+1)%n) for j in range(n)]; return P,F
def ball(c,r,cut=-1.,n=12,m=8):
    z=np.linspace(max(cut,-.995),.995,m); return loft([(c[0],c[1],c[2]+r[2]*q) for q in z],[r[0]*math.sqrt(1-q*q) for q in z],[r[1]*math.sqrt(1-q*q) for q in z],n)
def person(kind,pose,col,rng):
    """kind: shirt | kurta | saree | kid;  pose: st | cr | air"""
    parts=[]; low={'st':0,'cr':.24,'air':0}[pose]; lean={'st':0,'cr':.16,'air':-.03}[pose]; hz=.92-low; hy=-lean*.9 if pose=='cr' else 0
    skin,top,bot,hair=col; wide=1.0 if kind!='saree' else .92
    def add(k,c): parts.append((*k,c))
    for s in(-1,1):
        kn={'st':(s*.10,.02,.50),'cr':(s*.13,.20,.44),'air':(s*.12,.16,.56)}[pose]; an={'st':(s*.10,-.02,.09),'cr':(s*.12,-.02,.09),'air':(s*.11,-.13,.19)}[pose]; hp=(s*.09,hy,hz); mid=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
        add(loft([hp,mid(hp,kn,.5),kn,mid(kn,an,.45),an],[.092,.082,.066,.062,.046],[.095,.085,.068,.066,.05]),bot if kind!='kid' else skin)
        ft=an; dz=-.05 if pose!='air' else -.09; add(loft([(ft[0],ft[1]-.05,ft[2]-.04),(ft[0],ft[1]+.05,ft[2]-.045+dz*.2),(ft[0],ft[1]+.17,ft[2]-.06+dz*.3)],[.04,.05,.035],[.035,.036,.022],8),(.05,.04,.035))
    y=lambda z:hy+(z-.92)*lean*.9
    T=[(.86,.150,.105),(.95,.155,.11),(1.08,.145,.105),(1.25,.180,.115),(1.38,.195,.105),(1.44,.135,.085),(1.47,.06,.06)]
    if kind=='kurta': T=[(.52,.185,.15),(.70,.175,.135)]+T
    if kind=='saree': T=[(.05,.215,.20),(.30,.19,.175),(.60,.175,.155),(.80,.175,.14)]+T
    if kind=='kid': T=[(.70,.165,.13)]+T
    def tz(z): return z-low if z>.8 else .05+(z-.05)*(.87-low)/.87 if kind=='saree' else z-low
    kick=.10 if pose=='air' else 0
    add(loft([(0,y(z)-(kick if z<.4 else 0),tz(z)+(.10 if pose=='air' and z<.2 else 0)) for z,_,_ in T],[a*wide for _,a,_ in T],[b for _,_,b in T],14),top)
    ny=y(1.5); add(loft([(0,ny,1.44-low),(0,ny+.01,1.56-low)],[.052,.05],[.052,.05],8),skin)
    add(ball((0,ny+.015,1.655-low),(.078,.095,.118)),skin); add(ball((0,ny-.006,1.675-low),(.090,.106,.120),-.35 if kind!='saree' else -.75),hair)
    if kind=='saree': add(ball((0,ny-.09,1.62-low),(.055,.05,.055)),hair)
    for s in(-1,1): add(ball((s*.080,ny+.01,1.65-low),(.014,.022,.03),n=6,m=4),skin)
    w=1. if rng<.5 else .8
    for s in(-1,1):
        sh=(s*.185*wide,y(1.40),1.395-low)
        el={'st':(s*.235,y(1.1)-.03,1.12),'cr':(s*.27,y(1.1)-.20,1.20-low),'air':(s*(.34 if w==1 else .30),.05,1.62 if w==1 else 1.42)}[pose]; wr={'st':(s*.235,y(.9)+.05,.88),'cr':(s*.27,y(1.0)-.36,1.02-low),'air':(s*(.30 if w==1 else .42),.08,1.90 if w==1 else 1.70)}[pose]
        el2=tuple(sh[i]+(el[i]-sh[i])*.72 for i in range(3)); add(loft([sh,el2],[.062,.056],[.064,.058],8),top); add(loft([el2,el,wr],[.043,.041,.029],[.044,.042,.031],8),skin); d=np.subtract(wr,el); d=d/np.linalg.norm(d); add(loft([wr,tuple(np.add(wr,d*.07)),tuple(np.add(wr,d*.16))],[.028,.040,.016],[.020,.022,.012],8),skin)
    V_=[];F_=[];C_=[];o=0
    for P,F,c in parts: V_.append(P); F_+=[tuple(i+o for i in f) for f in F]; C_.append(np.tile((*c,1.),(len(P),1))); o+=len(P)
    return np.concatenate(V_),F_,np.concatenate(C_)
def cloth():
    m,nt,b,N,L,tc=nodes('people',.75,.25); a=N('ShaderNodeAttribute'); a.attribute_name='col'; L(a.outputs['Color'],b.inputs['Base Color']); return m
BR=[(.62,.06,.05),(.85,.33,.03),(.80,.56,.05),(.05,.30,.16),(.03,.20,.46),(.42,.05,.30),(.72,.70,.66),(.78,.75,.70),(.10,.38,.45),(.70,.12,.26),(.14,.14,.18),(.36,.48,.62)]
def protos(n=44):
    m=cloth(); r=np.random.default_rng(7); P=[]
    for i in range(n):
        kind=['shirt','kurta','saree','kid','shirt','saree'][i%6]; s=r.uniform(.93,1.06)*(.66 if kind=='kid' else .93 if kind=='saree' else 1); top=np.array(BR[(i*5+i//6)%len(BR)])*r.uniform(.8,1.1); sk=np.array((.36,.19,.105))*r.uniform(.55,1.25)
        bot=top*r.uniform(.8,1) if kind=='saree' else np.array([(.05,.07,.13),(.10,.09,.08),(.62,.59,.53),(.03,.03,.04)][r.integers(4)]); hair=(.012,.010,.010) if r.random()<.88 or kind=='kid' else (.33,.32,.31); a=r.uniform(-.35,.35); w=r.random(); c,sn=math.cos(a),math.sin(a); RZ=np.array([[c,-sn,0],[sn,c,0],[0,0,1]])*s; X={}
        for p in('st','cr','air'): v,F,C=person(kind,p,(tuple(sk),tuple(top),tuple(bot),hair),w); X[p]=v@RZ.T
        o=mesh('per',X['st'],F,m); at=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',C.astype(np.float32).ravel()); o.shape_key_add(name='st')
        for p,v in(('cr',X['cr']),('air',X['air']),('up',X['st']+(0,0,1))): k=o.shape_key_add(name=p); k.data.foreach_set('co',v.astype(np.float32).ravel()); k.value=0
        o['d']=int(r.integers(-1,2)); o['h']=float(r.uniform(.40,.62)*(1.05 if kind=='kid' else 1)); o['kind']=kind; P.append(o)
    return P
CAM0,CAM1=(0,-4.0),(1.1,.6)
def crowd(P):
    r=np.random.default_rng(2); X=[]
    for y0,y1,g in((-14,70,.98),(70,190,1.25),(190,620,2.3)):
        w=26+.62*y1; x,y=np.meshgrid(np.arange(-w,w,g),np.arange(y0,y1,g)); x=x.ravel()+r.uniform(-.3,.3,x.size)*g; y=y.ravel()+r.uniform(-.3,.3,y.size)*g; k=np.abs(x)<24+.62*np.maximum(y,0); X.append(np.stack([x[k],y[k]],1))
    X=np.concatenate(X); a=np.array(CAM0); d=np.array(CAM1)-a; t=np.clip(((X-a)@d)/(d@d),-1.2,1.35); q=np.linalg.norm(X-a-t[:,None]*d,axis=1); X=X[q>1.15]; ahead=((np.abs(X[:,0]-1.0)<.55+.10*(X[:,1]-.6))&(X[:,1]>.6)&(X[:,1]<4.7))|(np.hypot(X[:,0]-1.30,X[:,1]-5.0)<.62); X=X[~ahead]
    kid=[i for i,o in enumerate(P) if o['kind']=='kid']; pick=r.integers(0,len(P),len(X))
    for i,o in enumerate(P):
        p=X[pick==i]; 
        if i==kid[1]: p=np.concatenate([p,[(.42,3.0)]])
        me=bpy.data.meshes.new('pts'); me.vertices.add(len(p)); me.vertices.foreach_set('co',np.c_[p,np.zeros(len(p))].astype(np.float32).ravel()); me.update(); e=link(bpy.data.objects.new('ins',me)); e.instance_type='VERTS'; o.parent=e; e.show_instancer_for_render=False
    print('people',len(X),flush=True)
def E(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def pose(P):
    for o in P:
        K=o.data.shape_keys.key_blocks; d=o['d']
        for f in range(-1,END+2):
            g=f-d; T=(g-UP)/(DN-UP); cr=E((g-CR)/8)*(1-E((g-UP+2)/4)); cr=max(cr,.9*E((g-DN+1)/3)*(1-E((g-DN-4)/14))); air=E((g-UP+2)/9)*(1-E((g-DN+9)/10)); up=4*T*(1-T)*o['h'] if 0<T<1 else 0
            for n,v in(('cr',cr),('air',air),('up',up)): K[n].value=v; K[n].keyframe_insert('value',frame=f)
def stars(L=None,cheer=False,big=1.):
    """four named people in the front row: stylised figures seen from behind, name tag above, same jump as everyone"""
    m=bpy.data.materials['people']; wh=mat('tagtxt',(.95,.95,.95),.6); wh.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1); wh.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9; rd=mat('tagred',(.80,.02,.02),.6); rd.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.85,.02,.02,1); rd.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.30
    sk=(.36,.20,.115); bk=(.012,.01,.01); fnt=bpy.data.fonts.load(FONT); O=[]
    def txt(s_,size,mt,loc,par=None):
        c=bpy.data.curves.new('t','FONT'); c.body=s_; c.font=fnt; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.86; c.extrude=.002; c.materials.append(mt); o=link(bpy.data.objects.new('t',c),par); o.location=loc; o.rotation_euler=(math.pi/2,0,0); return o
    for name,x,y,kind,top,bot,hair,size,d,rr in (L or STARS):
        X={q:person(kind,q,(sk,top,bot,hair),rr) for q in('st','cr','air')}; o=mesh('star',X['st'][0]*size,X['st'][1],m); at=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',X['st'][2].astype(np.float32).ravel()); o.location=(x,y,0); o.shape_key_add(name='st')
        for q,v in(('cr',X['cr'][0]*size),('air',X['air'][0]*size),('up',X['st'][0]*size+(0,0,1))): k=o.shape_key_add(name=q); k.data.foreach_set('co',v.astype(np.float32).ravel()); k.value=0
        o['d']=d; o['h']=.55; o['kind']=kind; O.append(o)
        e=empty('tag',None,(x,y,0)); t=txt(name,.175,wh,(0,-.012,0),e); bpy.context.view_layer.update(); w,h=t.dimensions.x/2+.055,t.dimensions.y/2+.050; R_=.05; P=[]
        for cx,cz,a0 in((w-R_,h-R_,0),(-w+R_,h-R_,90),(-w+R_,-h+R_,180),(w-R_,-h+R_,270)): P+=[(cx+R_*math.cos(math.radians(a0+q)),0,cz+R_*math.sin(math.radians(a0+q))) for q in range(0,91,15)]
        mesh('pill',P,[tuple(range(len(P)))[::-1]],rd,e,False); mesh('pt',[(-.06,.001,-h+.01),(.06,.001,-h+.01),(0,.001,-h-.09)],[(0,1,2)],rd,e,False); num=txt('18',.27,wh,(0,-.135,1.20),empty('bk',None,(x,y,0))) if name=='KOHLI' else None
        for f in range(-1,END+2):
            g=f-d; T=(g-UP)/(DN-UP); up=4*T*(1-T)*.55 if 0<T<1 else 0; cr=max(E((g-CR)/8)*(1-E((g-UP+2)/4)),.9*E((g-DN+1)/3)*(1-E((g-DN-4)/14))); air=E((g-UP+2)/9)*(1-E((g-DN+9)/10)); s0=E((f-44)/9); e.location.z=2.0*size+h+.06+up-.2*cr+.27*air; e.scale=(max(.001,s0*(1+.25*math.sin(math.pi*s0))),)*3; 
            if cheer: q=.10*max(0,math.sin(f*.5+x)); e.location.z=2.12*size+h*big+.1+q; e.scale=(big,)*3; K=o.data.shape_keys.key_blocks; K['air'].value=.8+.2*math.sin(f*.5+x); K['up'].value=q; K['air'].keyframe_insert('value',frame=f); K['up'].keyframe_insert('value',frame=f); up=q; cr=0
            e.keyframe_insert('location',frame=f); e.keyframe_insert('scale',frame=f)
            if num: num.parent.location.z=up-.24*cr; num.location.y=-.135-.10*cr; num.parent.keyframe_insert('location',frame=f); num.keyframe_insert('location',frame=f)
    return O
FONT=R+'/../../film/remotion/public/fonts/NotoSans-Bold.ttf'
SAMAY=lambda x,y:('SAMAY\nRAINA',x,y,'shirt',(.035,.035,.045),(.05,.07,.13),(.012,.01,.01),1.0,0,.2)
KOHLI=lambda x,y:('KOHLI',x,y,'shirt',(.02,.12,.50),(.02,.10,.42),(.012,.01,.01),1.03,0,.3)
MODI=lambda x,y:('MODI JI',x,y,'kurta',(.86,.42,.10),(.72,.70,.66),(.80,.79,.77),1.0,0,.7)
DEEPAK=lambda x,y:('DEEPAK\nKALAL',x,y,'shirt',(.90,.10,.38),(.62,.59,.53),(.012,.01,.01),.98,0,.25)
STARS=[KOHLI(1.30,5.0)]
def ground_():
    m,nt,b,N,L,tc=nodes('dirt',.95,.1); f=noise(N,L,tc,.6,8,None,.65); g=noise(N,L,tc,9,6,None,.7); c=ramp(N,L,f,[(.3,(.20,.125,.070)),(.5,(.33,.215,.125)),(.7,(.44,.31,.19))]); c=mix(N,L,.5,c,ramp(N,L,g,[(.3,(.6,)*3),(.7,(1.25,)*3)]),'MULTIPLY')
    v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=.42; L(tc.outputs['Object'],v.inputs['Vector']); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.75; hs.inputs['Value'].default_value=.45; L(v.outputs['Color'],hs.inputs['Color']); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=520; mr.inputs[2].default_value=620; L(sp.outputs[1],mr.inputs[0]); L(mix(N,L,mr.outputs[0],c,hs.outputs[0]),b.inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.05; L(g,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); mesh('g',[(-4000,-300,0),(4000,-300,0),(4000,7000,0),(-4000,7000,0)],[(0,1,2,3)],m)
def city(Y=1500,S=1.):
    r=np.random.default_rng(9); q=MB()
    for _ in range(150):
        x=r.normal(0,520); h=r.uniform(40,120)*(1+1.6*math.exp(-(x/260)**2)*r.random()); w=r.uniform(16,38); q.box((x*S,Y+r.uniform(0,600),h*S/2),(w*S,w*S,h*S))
    q.done('city',mat('tower',(.38,.36,.36),.6))
def flags(P=((-13,34,17),(15,52,20),(-26,95,24),(34,120,24),(4,170,28),(-60,210,30),(70,240,30))):
    O=[]
    for x,y,h in P:
        cyl('pole',(x,y,0),(x,y,h),.12,.07,mat('pole',(.6,.6,.6),.3,.7),None,10); w=h*.36; hh=w*.66; nx,nz=30,18; U,Z=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,nz)); 
        for k,cl in enumerate(((.02,.20,.05),(.80,.80,.78),(.90,.26,.03))):
            s=slice(k*6,k*6+6+(k<2)); u,z=U[s],Z[s]; rr=u.shape[0]; F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(rr-1) for i in range(nx-1)]; o=mesh('fl',np.stack([x+u*w,y+0*u,h-hh+z*hh],-1).reshape(-1,3),F,mat(f'fl{k}',cl,.8)); o['u']=1; O.append((o,u.ravel().copy(),y,w))
        cy=h-hh/2; bpy.ops.mesh.primitive_torus_add(major_radius=hh*.14,minor_radius=hh*.018,location=(x+w/2,y-.35,cy),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(mat('chk',(.02,.05,.35),.7))
    for o,u,y,w in O:
        o.shape_key_add(name='b'); b=np.empty(len(u)*3,np.float32); o.data.vertices.foreach_get('co',b); b=b.reshape(-1,3)
        for n,fn in(('s',np.sin),('c',np.cos)): k=o.shape_key_add(name=n,from_mix=False); v=b.copy(); v[:,1]+=.12*w*u*fn(u*9); k.data.foreach_set('co',v.ravel()); k.slider_min=-1; [(setattr(k,'value',(math.cos if n=='s' else lambda q:-math.sin(q))(f*.33+y)),k.keyframe_insert('value',frame=f)) for f in range(-1,END+2)]
def dust():
    m,nt,b,N,L,tc=nodes('dust',1.,0.); b.inputs['Base Color'].default_value=(.80,.58,.38,1); b.inputs['Emission Color'].default_value=(1.,.62,.33,1); b.inputs['Emission Strength'].default_value=.30; g=N('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=N('ShaderNodeMapping'); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],g.inputs[0]); oi=N('ShaderNodeObjectInfo'); n=N('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n.inputs['Vector']); L(math_(N,L,'MULTIPLY',oi.outputs['Random'],40.),n.inputs['W'])
    al=math_(N,L,'MULTIPLY',math_(N,L,'MULTIPLY',g.outputs[0],ramp(N,L,n.outputs[0],[(.36,(0,)*3),(.68,(1,)*3)])),oi.outputs['Alpha']); L(al,b.inputs['Alpha']); r=np.random.default_rng(6); O=[]
    for i in range(170):
        y=1.6+45*r.random()**1.8; x=1+r.uniform(-1,1)*(2+.6*y); o=mesh('ds',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m,None,False,(x,y,.1)); o.visible_shadow=False; o['s']=float(r.uniform(.6,1.25)*(1+y*.03)); o['v']=float(r.uniform(.3,1.)); o['w']=float(r.uniform(-.5,.5)); O.append((o,x,y))
    for f in range(DN-1,END+2):
        t=max(0,(f-DN)/24); g_=1-math.exp(-t*4.5)
        for o,x,y in O: s=o['s']*(.14+.62*g_+.16*t); o.location=(x+o['w']*g_,y,.05+s*.45+o['v']*.35*g_); o.scale=(s*1.35,1,s); o.color=(1,1,1,(0 if f<DN else .80*math.exp(-t*1.15))); o.hide_render=f<DN; [o.keyframe_insert(p,frame=f) for p in('location','scale','color','hide_render')]
def clip():
    reset(); ground_(); P=protos(); crowd(P); pose(P+stars()); city(); dust(); PB.sky2(15,68,5.2,.8,.14); c=camera(30); c.data.clip_start=.03
    for f in range(-1,END+2):
        u=min(1,max(0,f/70)); k=1-(1-u)**2.6; t=max(0,f-70)/80
        x=mx(-9,CAM1[0]-.25,k)+.30*t; y=mx(-46,CAM1[1]-.75,k)+.55*t; z=mx(40,.62,k**.93)+.10*t; tz=mx(0,1.28,k)+.25*E((f-66)/20)-.12*E((f-DN)/8); ty=mx(58,8,k)
        a=max(0,f-DN); sh=.055*math.exp(-a/7)*(f>=DN); look(c,V((x+sh*math.sin(a*2.7),y,max(.45,z)+sh*math.cos(a*3.3))),(mx(2,1.15,k),ty,tz+sh*math.sin(a*2.1)*2),mx(-7,0,k)+sh*20*math.sin(a*2.3)); key(c,f)
    return c
if __name__=='__main__':
    a=sys.argv; out=a[1]; f0,f1,st,w,sp=map(int,a[2:7]); t=time.time(); clip(); haze((.78,.56,.40),60,1900,.80); render_setup((w,w*16//9),sp,True); s=bpy.context.scene; s.view_settings.exposure=.45; s.cycles.use_light_tree=False; s.cycles.transparent_max_bounces=80; s.cycles.min_transparent_bounces=8; print('READY',round(time.time()-t,1),flush=True)
    for f in range(f0,f1+1,st):
        p=f'{out}/J_{f:04d}.png'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.cycles.seed=f; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t,1),flush=True)
