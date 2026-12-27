"""Realistic Moon set. 1 unit = 1 m. Vikram: 2.0 x 2.0 x 1.17 m body, 4 legs, 4 throttled engines. +X = ramp side, Z up."""
import sys, os, math
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../../film/blender',R+'/../../chenab/blender']
from world import *
import world as W
TEX=R+'/../tex/'
# ------------------------------------------------------------------ surface
def craters(X,Y,Z,seed,n,r0,r1,ext,pw=1.9,fresh=.35,keep=None):
    """power-law crater field: parabolic bowl, raised rim, ejecta falling off as r^-3; big ones first"""
    r=np.random.default_rng(seed); u=r.uniform(0,1,n); D=np.sort((r0**-pw+u*(r1**-pw-r0**-pw))**(-1/pw))[::-1]
    for q in D:
        s=ext if q>r1*.08 or r1<5 else min(ext,q*140); cx,cy=r.uniform(-s,s,2); f=r.uniform(0,1); age=1 if f<fresh else r.uniform(.25,.7)
        if keep and math.hypot(cx-keep[0],cy-keep[1])<keep[2]+q*1.2: continue
        i=np.abs(X[:,0]-cx)<q*3.2; j=np.abs(Y[0]-cy)<q*3.2
        if not i.any() or not j.any(): continue
        ij=np.ix_(i,j); dx=X[ij]-cx; dy=Y[ij]-cy; th=np.arctan2(dy,dx); p=r.uniform(0,6.3,3); wob=1+.05*np.sin(2*th+p[0])+.035*np.sin(3*th+p[1])+.02*np.sin(7*th+p[2]); d=np.hypot(dx,dy)/q/wob
        dep=.36*q*age; rim=.075*q*age; k=.12+.25*(1-age); inn=dep*(d*d-1)+rim; out=rim*np.clip(d,1,None)**-3.2*np.clip((3.2-d)/1.2,0,1); h=np.where(d<1,np.maximum(inn,-dep*.86),out)
        b=np.exp(-((d-1)/k)**2)*.18*rim; Z[ij]+=h-b
    return Z
def regolith(name='reg',alb=.19,bs=1.,sc=1.):
    m,nt,b,N,L,tc=nodes(name,.97,.04); a=noise(N,L,tc,.05*sc,8,None,.6); f=noise(N,L,tc,14*sc,7,None,.58); g=noise(N,L,tc,55*sc,3,None,.6)
    c=ramp(N,L,a,[(.3,(alb*.72,alb*.70,alb*.665)),(.52,(alb,alb*.975,alb*.93)),(.72,(alb*1.28,alb*1.25,alb*1.2))]); L(mix(N,L,.55,c,ramp(N,L,f,[(.3,(.6,.6,.6)),(.7,(1.35,1.34,1.32))]),'MULTIPLY'),b.inputs['Base Color'])
    v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=3.2*sc; v.feature='SMOOTH_F1'; L(tc.outputs['Object'],v.inputs['Vector']); pit=ramp(N,L,v.outputs['Distance'],[(.0,(0,0,0)),(.20,(.75,)*3),(.27,(1,1,1)),(.42,(.8,)*3)])
    h=math_(N,L,'ADD',math_(N,L,'ADD',math_(N,L,'MULTIPLY',f,.9),math_(N,L,'MULTIPLY',g,.28)),math_(N,L,'MULTIPLY',pit,.30)); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6*bs; bp.inputs['Distance'].default_value=.055/sc; L(h,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
_H={}
def site(ext=900,n=1150,k=6.2,seed=4):
    """landing site: metre-scale detail at the origin, hills on the horizon"""
    s=np.sinh(np.linspace(-1,1,n)*k)/math.sinh(k)*ext; X,Y=np.meshgrid(s,s,indexing='ij'); d=np.hypot(X,Y)
    Z=7*(fbm(X/150,Y/150,seed,5)) +.55*fbm(X/16,Y/16,seed+1,6)+.05*fbm(X/1.6,Y/1.6,seed+2,5)
    Z=Z+np.interp(d,[250,900],[0,1])*70*np.maximum(0,fbm(X/330,Y/330,seed+7,5,True)-.25); Z=craters(X,Y,Z,seed,2600,.22,70,ext*.8,1.55,.35,(0,0,2.6)); Z=craters(X,Y,Z,seed+3,2400,.10,1.2,26,1.7,.4,(0,0,2.2))
    z0=Z[n//2,n//2]; Z=(Z-z0)*np.interp(d,[1.5,9],[.12,1]); _H['s']=s; _H['Z']=Z; return grid('site',X,Y,Z,regolith('reg'),None,True)
def hz(x,y):
    s,Z=_H['s'],_H['Z']; i=min(max(np.searchsorted(s,x)-1,0),len(s)-2); j=min(max(np.searchsorted(s,y)-1,0),len(s)-2); u=(x-s[i])/(s[i+1]-s[i]); v=(y-s[j])/(s[j+1]-s[j]); return float((Z[i,j]*(1-u)+Z[i+1,j]*u)*(1-v)+(Z[i,j+1]*(1-u)+Z[i+1,j+1]*u)*v)
def boulders(n=1500,seed=2,ext=130,clear=3.4):
    r=np.random.default_rng(seed); m,nt,b,N,L,tc=nodes('rock',.95,.05); f=noise(N,L,tc,3,8,None,.7); L(ramp(N,L,f,[(.3,(.10,.098,.093)),(.7,(.27,.262,.25))]),b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.12; L(f,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); P=[]
    for k in range(9):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; v=np.array([p.co for p in o.data.vertices]); v0=v.copy()
        for _ in range(15): q=r.normal(size=3); q/=np.linalg.norm(q); h=r.uniform(.45,.85); e=np.maximum(0,v@q-h); v-=e[:,None]*q*.93
        v*=1+.16*(fbm(v0[:,0]*1.4+k*9,v0[:,1]*1.4+v0[:,2]*1.9,k,5)[:,None]); v*=r.uniform((.8,.6,.42),(1.2,1,.8)); o.data.vertices.foreach_set('co',v.ravel()); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.hide_render=True; P.append(o.data)
    for _ in range(n):
        q=ext*r.uniform(0,1)**1.7; a=r.uniform(0,6.3); x,y=q*math.cos(a),q*math.sin(a); s=min(2.6,.028*r.uniform(.02,1)**-.75*(1+q/22))
        if q<clear+s: continue
        o=bpy.data.objects.new('bd',P[r.integers(9)]); link(o); o.location=(x,y,hz(x,y)+s*.18); o.scale=(s,)*3; o.rotation_euler=(r.uniform(-.4,.4),r.uniform(-.4,.4),r.uniform(0,6.3))
def orbit(ext=230,n=1300,seed=11):
    """1 unit = 1 km here: cratered highlands with the Moon's true curvature (R = 1,737 km)"""
    s=np.sinh(np.linspace(-1,1,n)*2.6)/math.sinh(2.6)*ext; X,Y=np.meshgrid(s,s,indexing='ij'); Z=2.6*fbm(X/70,Y/70,seed,6)+.55*fbm(X/9,Y/9,seed+1,7,True); Z=craters(X,Y,Z,seed+1,46,9,36,ext,1.2,.45); Z=craters(X,Y,Z,seed+2,900,2.2,9,ext,1.8,.45); Z=craters(X,Y,Z,seed,9000,.28,2.4,ext*.6,1.9,.5)*.8; Z-=(X**2+Y**2)/2/1737; return grid('orbit',X,Y,Z,regolith('rego',.19,.5),None,True)
def earth(d,r,rot=(0,0,0)):
    """real NASA picture of Earth on a sphere, lit by the same sun"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=d); o=bpy.context.object; bpy.ops.object.shade_smooth(); m=bpy.data.materials.new('earth'); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+'earth.jpg'); b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.65; N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=2.2/r; w.inputs['Detail'].default_value=10; w.inputs['Roughness'].default_value=.62; w.inputs['Distortion'].default_value=1.1; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.1); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],w.inputs['Vector']); cl=ramp(N,L,w.outputs[0],[(.47,(0,0,0)),(.66,(.95,)*3)]); hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.8; hs.inputs['Value'].default_value=.85; L(t.outputs[0],hs.inputs['Color']); q=mix(N,L,cl,hs.outputs[0],(.86,.88,.9)); fr=N('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.22; L(mix(N,L,math_(N,L,'MULTIPLY',fr.outputs[1],.7),q,(.30,.52,.95)),b.inputs['Base Color']); o.data.materials.append(m); o.rotation_euler=rot; return o
def space(sunrot=(74,0,112),power=8.,fill=.006):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.75,.85,1,1); b.inputs[1].default_value=fill
    lp=w.node_tree.nodes.new('ShaderNodeLightPath'); m=w.node_tree.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=-fill; m.inputs[2].default_value=fill; w.node_tree.links.new(lp.outputs[0],m.inputs[0]); w.node_tree.links.new(m.outputs[0],b.inputs[1]); return sun(sunrot,power,(1,.965,.91),.53)
# ------------------------------------------------------------------ Vikram
def foil(name='foil',c=(.93,.56,.17),ro=.24,sc=5.):
    if name in MATS: return MATS[name]
    m,nt,b,N,L,tc=nodes(name,ro,.5); b.inputs['Metallic'].default_value=1; n=noise(N,L,tc,sc*1.6,4,None,.6); L(ramp(N,L,n,[(.3,tuple(q*.62 for q in c)),(.6,c),(.8,tuple(min(1,q*1.1) for q in c))]),b.inputs['Base Color'])
    v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc*1.7; v.feature='F1'; v2=N('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value=sc*4.6; mp=N('ShaderNodeVectorMath'); mp.operation='ADD'; L(tc.outputs['Object'],mp.inputs[0]); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=sc*.9; w.inputs['Detail'].default_value=3; L(tc.outputs['Object'],w.inputs['Vector']); sl=N('ShaderNodeVectorMath'); sl.operation='SCALE'; sl.inputs['Scale'].default_value=.35; L(w.outputs[1],sl.inputs[0]); L(sl.outputs[0],mp.inputs[1]); L(mp.outputs[0],v.inputs['Vector']); L(mp.outputs[0],v2.inputs['Vector'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.045; L(math_(N,L,'ADD',math_(N,L,'ADD',v.outputs['Distance'],math_(N,L,'MULTIPLY',v2.outputs['Distance'],.42)),math_(N,L,'MULTIPLY',n,.35)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m; return m
def cells():
    """solar panel: dark blue cells, silver grid lines"""
    if 'cells' in MATS: return MATS['cells']
    m,nt,b,N,L,tc=nodes('cells',.16,.6); br=N('ShaderNodeTexBrick'); br.offset=0; br.inputs['Color1'].default_value=(.006,.013,.075,1); br.inputs['Color2'].default_value=(.011,.024,.115,1); br.inputs['Mortar'].default_value=(.30,.31,.33,1); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.0022; br.inputs['Brick Width'].default_value=.082; br.inputs['Row Height'].default_value=.125; L(tc.outputs['UV'],br.inputs['Vector']); L(br.outputs[0],b.inputs['Base Color']); b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.05; MATS['cells']=m; return m
def quad(name,P,m,par,uvs=None): return mesh(name,P,[(0,1,2,3)],m,par,False,uv=uvs)
def soft(name,c,s,m,par,n=16,amp=.012,seed=0):
    """foil-wrapped box: every face is a pillowy, wrinkled sheet"""
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=n); bpy.ops.object.mode_set(mode='OBJECT'); v=np.array([p.co for p in o.data.vertices]); s=np.array(s,float); e=v*2; w=v*s
    N_=np.sign(e)*(np.abs(e)>.999); puff=np.prod(np.where(np.abs(e)>.999,1,1-np.abs(e)**6),1); q=fbm(w[:,0]*3+w[:,2]*2.1+seed,w[:,1]*3-w[:,2]*1.7,seed,5)-.5+.6*(fbm(w[:,0]*8+w[:,2]*5+seed,w[:,1]*8-w[:,2]*6,seed+1,4,True)-.5); w=w+N_*((puff*.018+q*amp*2.4*puff)[:,None])
    o.data.vertices.foreach_set('co',(w+np.array(c)).ravel()); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.parent=par; o.name=name; return o
def bell(name,c,h,r0,r1,m,par,d=(0,0,-1)):
    t=np.linspace(0,1,16); ra=r0+(r1-r0)*t**.62; a=np.linspace(0,2*math.pi,41); X=np.cos(a)[None]*ra[:,None]; Y=np.sin(a)[None]*ra[:,None]; Z=-np.repeat(t[:,None]*h,41,1); o=grid(name,X,Y,Z,m,par); o.location=c; so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.006; return o
def vikram():
    e=empty('vikram'); g=foil(); g2=foil('foil2',(.80,.42,.11),.32,8.); sil=foil('silv',(.72,.72,.74),.30,7.); al=mat('alu',(.62,.63,.65),.33,1.); dk=mat('dark',(.018,.018,.02),.55); wh=mat('white',(.78,.78,.76),.5); bk=mat('nozz',(.16,.145,.135),.38,1.); B=.92; T=B+1.17
    soft('body',(0,0,B+.56),(1.86,1.86,1.12),g,e,18,.011,1); soft('skirt',(0,0,B-.02),(1.62,1.62,.16),g2,e,12,.012,5); box('deck',(0,0,T-.03),(1.98,1.98,.05),al,e,.01); soft('mli',(0,0,T+.012),(1.9,1.9,.04),sil,e,14,.006,8)
    # solar panels on three sides, flag side facing -Y
    for k,a in enumerate((90,180,-90)):
        p=empty('pan',e); p.rotation_euler=(0,0,math.radians(a)); h=1.10; zb=B+.05; x0=1.02; x1=.985; box('pf',((x0+x1)/2-.012,0,zb+h/2),(.03,1.92,h+.04),al,p,.004,None); quad('pv',[(x0+.012,-.93,zb),(x0+.012,.93,zb),(x0+.012,.93,zb+h),(x0+.012,-.93,zb+h)],cells(),p,[(0,0),(1.86,0),(1.86,h),(0,h)])
    # legs
    for i in range(4):
        a=math.radians(45+90*i); d=V((math.cos(a),math.sin(a),0)); s=V((-d.y,d.x,0)); foot=d*2.02+V((0,0,.05)); hip=d*1.22+V((0,0,B+.50)); kn=foot+(hip-foot)*.40
        cyl('lg',hip,kn,.052,.052,g2,e,18); cyl('lp',kn,foot+V((0,0,.05)),.034,.034,al,e,16); cyl('cl',kn+(hip-kn)*.02,kn-(hip-kn)*.03,.066,.066,al,e,18)
        for q in(-1,1): cyl('st',d*1.02+s*q*.42+V((0,0,B+.02)),kn+(hip-kn)*.05,.022,.022,al,e,12); cyl('su',d*1.10+s*q*.26+V((0,0,B+.92)),hip+(kn-hip)*.12,.018,.018,al,e,12)
        P=[(.0,.20),(.02,.235),(.05,.235),(.075,.17),(.10,.07)]; n=32; vv=[(r*math.cos(t),r*math.sin(t),z) for z,r in P for t in np.linspace(0,2*math.pi,n,endpoint=False)]; o=mesh('pad',vv,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(4) for k in range(n)]+[tuple(range(n))[::-1]],al,e); o.location=foot-V((0,0,.05))
    # engines, tanks
    E_=[]
    for x in(-1,1):
        for y in(-1,1): bell('eng',(x*.47,y*.47,B-.10),.40,.055,.185,bk,e); cyl('ch',(x*.47,y*.47,B),(x*.47,y*.47,B-.14),.075,.06,al,e,20); E_.append((x*.47,y*.47,B-.50))
    for x,y in((0,.55),(0,-.55)): bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.30,location=(x,y,B-.08)); o=bpy.context.object; o.data.materials.append(g2); o.parent=e; bpy.ops.object.shade_smooth()
    for x in(-1,1):
        for y in(-1,1): soft('rc',(x*.9,y*.9,B+.03),(.16,.16,.14),dk,e,3,.002); bell('rn',(x*.98,y*.98,B-.03),.07,.012,.032,bk,e)
    # top deck instruments: horn antenna, RAMBHA probe, ChaSTE box, cameras, star trackers
    soft('b1',(-.45,.40,T+.13),(.46,.40,.22),g,e,8,.01,11); soft('b2',(.38,-.45,T+.10),(.40,.36,.17),sil,e,8,.008,12); box('b3',(.45,.42,T+.09),(.30,.24,.14),wh,e,.015); cyl('ant',(-.42,-.45,T),(-.42,-.45,T+.34),.028,.028,al,e,14); cyl('ho',(-.42,-.45,T+.34),(-.42,-.45,T+.50),.03,.10,wh,e,28); cyl('pr',(.1,.72,T),(.1,.72,T+.55),.010,.008,al,e,10); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=.035,location=(.1,.72,T+.57)); o=bpy.context.object; o.data.materials.append(al); o.parent=e; bpy.ops.object.shade_smooth()
    for y in(-.16,.12): cyl('stt',(-.05,y,T),(-.10,y,T+.20),.05,.075,dk,e,24)
    b=MB(); [b.beam(V(p),V(q),.008) for p,q in(((-.8,-.8,T+.02),(-.42,-.45,T+.03)),((.8,.1,T+.02),(.45,.3,T+.03)),((-.2,.4,T+.04),(.3,.42,T+.04)))]; b.done('wires',wh,e)
    # tricolour on the ramp side, small hazard cameras
    for i,c in enumerate(((.62,.10,.004),(.50,.50,.49),(.006,.10,.018))): quad('fl',[(1.046,-.27,T-.36-.12*(i+1)),(1.046,.27,T-.36-.12*(i+1)),(1.046,.27,T-.36-.12*i),(1.046,-.27,T-.36-.12*i)],mat(f'vf{i}',c,.6),e)
    cyl('ck',(1.046,0,T-.54),(1.049,0,T-.54),.050,.050,mat('ckb',(.01,.02,.25),.6),e,24); cyl('ckw',(1.0465,0,T-.54),(1.050,0,T-.54),.041,.041,mat('vf1',(.50,.50,.49),.6),e,24)
    door=empty('door',e,(.99,0,B+.06)); box('dr',(.02,0,.50),(.035,1.0,1.0),al,door,.006); quad('df',[(.0415,-.46,.04),(.0415,.46,.04),(.0415,.46,.96),(.0415,-.46,.96)],g,door)
    e['eng']=[c for p in E_ for c in p]; return e,door,E_
if __name__=='__main__':
    K=sys.argv[1]; out=sys.argv[2]; sp=int(sys.argv[3]); w=int(sys.argv[4]); reset(); import time; t=time.time()
    c=camera(35)
    if K=='land': site(); boulders(); space(); e,d,_=vikram(); earth((-560,300,190),30,(.4,.3,1.2)); look(c,(6.4,-5.4,1.5),(0,.2,1.45)); c.data.lens=32
    if K=='close': site(); boulders(900); space(); e,d,_=vikram(); look(c,(3.0,-3.1,2.0),(0,0,1.35)); c.data.lens=38
    if K=='wide': site(); boulders(); space(); e,d,_=vikram(); earth((-560,300,170),24,(.4,.3,1.2)); look(c,(15,-13,3.2),(-2,1.5,3.6)); c.data.lens=34
    if K=='orb': orbit(); space((74,0,120)); earth((-900,900,150),62,(.4,.3,1.2)); look(c,(0,0,30),(-52,52,-4)); c.data.lens=24
    render_setup((w,w*16//9),sp,False); s=bpy.context.scene; s.cycles.diffuse_bounces=2; s.cycles.use_light_tree=False; s.view_settings.exposure=.25; s.render.filepath=out; print('READY',round(time.time()-t,1),flush=True); t=time.time(); bpy.ops.render.render(write_still=True); print('FR',K,round(time.time()-t,1))
