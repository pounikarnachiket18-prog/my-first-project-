"""Realistic people from CC0 MakeHuman data. person() keeps the joint interface of the old figures (root, hip, chest, neck, sh/el/hp/kn L/R) and adds wr*, an*."""
import os
from core import *
H=os.path.dirname(os.path.abspath(__file__))+'/../assets/human/'; _C={}
def Z(n):
    if n not in _C:
        _C[n]=dict(np.load(H+n+'.npz'))
        if n=='base': repair(_C[n])
    return _C[n]
def repair(B):
    """a few head vertices on the right side of the source mesh are displaced: rebuild them from their neighbours"""
    from scipy.spatial import cKDTree
    q=B['faceVerts'].reshape(-1,4).astype(int); r=B['regions']; I=np.flatnonzero(r==0); nb={}
    for k in'ab':
        X=B[k].astype(float); d,_=cKDTree(X).query(X[I]*(-1,1,1)); bad=[int(i) for i in I[d>.012] if X[i,0]<0]; m=np.isin(q,bad).any(1); nb={i:set() for i in bad}
        for f in q[m]:
            f=list(dict.fromkeys(f.tolist()))
            for a in range(len(f)):
                if f[a] in nb: nb[f[a]]|={f[a-1],f[(a+1)%len(f)]}
        left=set(I[X[I,0]>0].tolist())-set(I[(d<=.012)&(X[I,0]>0)].tolist()); T=[X[i]*(-1,1,1) for i in left]
        for _ in range(60):
            for i in bad: X[i]=np.mean([X[j] for j in nb[i]],0)
        for i in bad:
            if T: e=[np.linalg.norm(X[i]-t) for t in T]; j=int(np.argmin(e)); X[i]=T[j] if e[j]<.12 else X[i]
        B[k]=X.astype(np.float32)
SC=.104; ax=lambda p:np.stack([p[...,2],p[...,0],p[...,1]],-1)*SC   # MakeHuman (dm, y up, z front) -> x front, y left, z up
def grp(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''; n=b[:-2] if s else b
    if n.startswith('upperarm'): return [('sh'+s,1)]
    if n.startswith('lowerarm'): return [('el'+s,1)]
    if n.startswith(('wrist','metacarpal','finger')): return [('wr'+s,1)]
    if n.startswith('upperleg'): return [('hp'+s,1)]
    if n.startswith('lowerleg'): return [('kn'+s,1)]
    if n.startswith(('foot','toe')): return [('an'+s,1)]
    if n.startswith(('root','pelvis','spine05')): return [('hip',1)]
    if n=='spine04': return [('hip',.6),('chest',.4)]
    if n=='spine03': return [('hip',.15),('chest',.85)]
    if n.startswith(('spine','clavicle','shoulder','breast')): return [('chest',1)]
    if n=='neck01': return [('chest',.5),('neck',.5)]
    return [('neck',1)]
G=['hip','chest','neck']+[a+s for s in'LR' for a in('sh','el','wr','hp','kn','an')]
def rotm(v,a): return np.array(Matrix.Rotation(a,3,Vector(v)))
def between(a,b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def build(k):
    """Rest body k: arms hanging, legs straight, hands relaxed. -> verts, group weights, joint positions."""
    if ('b',k) in _C: return _C['b',k]
    B=Z('base'); X=ax(B[k].astype(float)); bones=[str(b) for b in B['bones']]; hd=dict(zip(bones,ax(B['heads'][0 if k=='a' else 1].astype(float)))); n=len(X)
    off=B['wOff']; vi=np.repeat(np.arange(n),np.diff(off)); W=np.zeros((n,len(G))); BW=np.zeros((n,len(bones))); np.add.at(BW,(vi,B['wBone'][:len(vi)]),B['wVal'][:len(vi)])
    for i,b in enumerate(bones):
        for g,w in grp(b): W[:,G.index(g)]+=BW[:,i]*w
    s=W.sum(1); W[s==0,0]=1; W/=W.sum(1,keepdims=True)
    J={g:hd[b] for g,b in(('hip','root'),('chest','spine03'),('neck','neck02'))}
    for q in'LR':
        for g,b in(('sh','upperarm01'),('el','lowerarm01'),('wr','wrist'),('hp','upperleg01'),('kn','lowerleg01'),('an','foot')): J[g+q]=hd[f'{b}.{q}']
    # transforms per group: rigid (R,t) in world, chained
    I=np.eye(3); TR={g:(I,np.zeros(3)) for g in G}; NJ=dict(J)
    fingers=np.zeros(n)
    for q,sg in(('L',1),('R',-1)):
        for ch,D in((('sh','el','wr'),((0,sg*.10,-1),(.17,sg*.02,-1),None)),(('hp','kn','an'),((.0,sg*.02,-1),(-.02,sg*.0,-1),None))):
            pos=J[ch[0]+q].copy(); prevR=I
            for i,c in enumerate(ch):
                if D[i] is not None: d=J[ch[i+1]+q]-J[c+q]; R=between(d,D[i])
                else: R=prevR if ch[0]=='sh' else between((J['an'+q]*0+(1,0,0)),(1,0,0))
                if c=='an': R=rotm((0,0,1),-sg*.06)
                if c=='wr': R=R@rotm(J['wr'+q]-J['el'+q],sg*.0)
                TR[c+q]=(R,pos-R@J[c+q]); NJ[c+q]=pos.copy()
                if i<2: pos=pos+R@(J[ch[i+1]+q]-J[c+q])
                prevR=R
    # curl fingers before skinning
    for q,sg in(('L',1),('R',-1)):
        w0=J['wr'+q]
        for f in range(1,6):
            for s in(1,2,3):
                b=f'finger{f}-{s}.{q}'; piv=hd[b]; nx=hd.get(f'finger{f}-{s+1}.{q}') if s<3 else None; ids=[i for i,x in enumerate(bones) if x.startswith(f'finger{f}-') and x.endswith(q) and int(x[8])>=s]; w=BW[:,ids].sum(1)
                fd=hd[f'finger{f}-2.{q}']-hd[f'finger{f}-1.{q}']; lat=hd[f'finger5-1.{q}']-hd[f'finger2-1.{q}']; a=np.cross(np.cross(fd,lat),fd) if f>1 else lat; a=a/np.linalg.norm(a)*sg
                R=rotm(a,(.32 if f>1 else .12)*(1+.1*f)*1.0); m=w>1e-3; X[m]+=w[m,None]*(((X[m]-piv)@R.T+piv)-X[m])
    Y=np.zeros_like(X)
    for i,g in enumerate(G): R,t=TR[g]; Y+=W[:,i:i+1]*(X@R.T+t)
    f=B['regions']; bm=f<255; dz=Y[bm][:,2].min(); Y[:,2]-=dz; NJ={g:p-(0,0,dz) for g,p in NJ.items()}; cx=(NJ['hpL'][0]+NJ['hpR'][0])/2; Y[:,0]-=cx;  NJ={g:p-(cx,0,0) for g,p in NJ.items()}
    Y=slope(Y,NJ,W); _C['b',k]=(X,Y,W,NJ,TR,dz,cx); return _C['b',k]
def slope(V,J,W):
    V=V.copy(); zs=J['shL'][2]; ys=abs(J['shL'][1]); y=np.abs(V[:,1]); t=np.clip((y-ys*.42)/(ys*.62),0,1); t=t*t*(3-2*t); hi=V[:,2]-(zs-.055); m=hi>0; arm=1-W[:,2]
    V[m,2]-=(hi*.62*t*arm)[m]; k=(W[:,3]+W[:,9])*np.exp(-((V[:,2]-zs)/.10)**2); V[:,1]-=np.sign(V[:,1])*.016*k; return V
def quads(fv): q=fv.reshape(-1,4); return q
def mk(name,V,F,U,W,m,rootE,arm,smooth=True):
    """mesh with uv + vertex groups + armature"""
    me=bpy.data.meshes.new(name); F=[tuple(int(x) for x in f) for f in F]; me.from_pydata(V.tolist(),[],F); 
    if U is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(U).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.materials.append(m); o=bpy.data.objects.new(name,me); link(o,rootE)
    for i,g in enumerate(G):
        w=W[:,i]; vg=o.vertex_groups.new(name=g); r=np.round(w,2)
        for v in np.unique(r):
            if v>0: vg.add(np.flatnonzero(r==v).tolist(),float(v),'REPLACE')
    md=o.modifiers.new('arm','ARMATURE'); md.object=arm; return o
def tex_mat(n,diff,normal=None,rough=.6,tint=(1,1,1),alpha=False,sss=0.,spec=.35,nstr=1.):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(H+diff,check_existing=True); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1)
    nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if alpha: nt.links.new(t.outputs[1],b.inputs['Alpha'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.005,.003); b.inputs['Subsurface Scale'].default_value=1
    if normal: nmap(nt,b,normal,nstr)
    MATS[n]=m; return m
def skin_mat(i,sk):
    n=f'skin{i%4}'
    if n in MATS: return MATS[n]
    m=tex_mat(n,('skin_young_asian_male.jpg','skin_middleage_caucasian_male.jpg')[i%2],None,.48,sk,sss=.12); nt=m.node_tree; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='beard'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; nt.links.new(src,x.inputs[6]); nt.links.new(a.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs['Base Color']); return m
def nmap(nt,b,normal,k=1.):
    i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(H+normal,check_existing=True); i.image.colorspace_settings.name='Non-Color'; q=nt.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value=k; nt.links.new(i.outputs[0],q.inputs[1]); nt.links.new(q.outputs[0],b.inputs['Normal'])
def cloth(n,color=None,camo=None,normal=None,folds=.6,seed=0.):
    """Fabric: plain colour or world-scale camouflage, weave + fold bump + the garment's own normal map."""
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.88; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Sheen Weight'].default_value=.12; tc=N('ShaderNodeTexCoord')
    if camo:
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.environ.get('TEX') or __import__('sets').TEX,camo+'.png'),check_existing=True); t.projection='BOX'; t.projection_blend=.15; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,)*3; nt.links.new(tc.outputs['Generated'] if False else tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); src=t.outputs[0]
    else: r=N('ShaderNodeRGB'); r.outputs[0].default_value=(*color,1); src=r.outputs[0]
    no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=7; no.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],no.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.72; mr.inputs[4].default_value=1.12; nt.links.new(no.outputs[0],mr.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; nt.links.new(src,x.inputs[6]); nt.links.new(mr.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    nn=None
    if normal: i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(H+normal,check_existing=True); i.image.colorspace_settings.name='Non-Color'; q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=1.3; nt.links.new(i.outputs[0],q.inputs[1]); nn=q.outputs[0]
    fo=N('ShaderNodeTexNoise'); fo.inputs['Scale'].default_value=9; fo.inputs['Detail'].default_value=2; fo.inputs['Distortion'].default_value=1.4; nt.links.new(tc.outputs['Object'],fo.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=folds; bp.inputs['Distance'].default_value=.02; nt.links.new(fo.outputs[0],bp.inputs['Height']); 
    if nn: nt.links.new(nn,bp.inputs['Normal'])
    nt.links.new(bp.outputs[0],b.inputs['Normal']); MATS[n]=m; return m
def proxy(n,k):
    """Garment fitted to body k in rest pose -> verts, faces, uvs, weights, hidden body verts"""
    if (n,k) in _C: return _C[n,k]
    P=Z(n); base=Z('base')[k].astype(float); X,Y,W,J,TR,dz,cx=build(k); r=P['refs'].reshape(-1,3).astype(int); w=P['weights'].reshape(-1,3); s=P['scale']; sc=np.array([abs(base[int(s[a,0]),a]-base[int(s[a,1]),a])/s[a,2] for a in range(3)]); o=P['offsets'].reshape(-1,3)*sc
    pw=(W[r]*w[...,None]).sum(1); pw=np.clip(pw,0,None); pw/=pw.sum(1,keepdims=True); base2=(X/SC); base2=np.stack([base2[:,1],base2[:,2],base2[:,0]],-1); V=ax((base2[r]*w[...,None]).sum(1)+o); Q=np.zeros_like(V)
    for i,g in enumerate(G): R,t=TR[g]; Q+=pw[:,i:i+1]*(V@R.T+t)
    Q[:,2]-=dz; Q[:,0]-=cx; Q=slope(Q,J,pw); F=[];U=[];i=0; fv=P['faceVerts']; fu=P['faceUVs']; uv=P['uvs'].reshape(-1,2)
    st=4 if len(fv)==4*len(P['faceSizes']) else 0
    for z in P['faceSizes'].tolist():
        f=fv[i:i+z]; u=fu[i:i+z]; i+=st or z
        if len(f)==4 and f[3]==f[0]: f,u=f[:3],u[:3]
        F.append(f); U.append(uv[u])
    _C[n,k]=(Q,F,U,pw,P['deleteVerts'].astype(int),str(P['diffuse']),str(P['normal'])); return _C[n,k]
def shell(name,V,W,F,keep,push,m,rootE,arm,planes=()):
    """Offset copy of a garment region: vests, collars."""
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],[tuple(map(int,f)) for f in F]); nr=np.zeros(len(V)*3); me.vertices.foreach_get('normal',nr); bpy.data.meshes.remove(me); nr=nr.reshape(-1,3); use=[f for f in F if all(keep[i] for i in f)]
    if not use: return
    ids=sorted({int(i) for f in use for i in f}); mp={a:b for b,a in enumerate(ids)}; o=mk(name,V[ids]+nr[ids]*push,[[mp[int(i)] for i in f] for f in use],None,W[ids],m,rootE,arm)
    import bmesh as bm
    b=bm.new(); b.from_mesh(o.data)
    for co,no in planes: bm.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    b.to_mesh(o.data); b.free(); s=o.modifiers.new('sol','SOLIDIFY'); s.thickness=.022; s.offset=1; b=o.modifiers.new('sm','SMOOTH'); b.iterations=6; b.factor=.5; o.modifiers.move(1,0); o.modifiers.move(2,0); return o
_n=[0]
def person(uniform=None,skin=None,head='helmet',vest=None,name='P',boots=None,camo=None,color=None,outfit='outfit_male_casualsuit01',beard=False):
    i=_n[0]; _n[0]+=1; k='ab'[i%2]; X,Y,W,JP,TR,dz,cx=build(k); root=empty(name); J={'root':root}
    HP=np.array([0,0,.93]); par={'chest':'hip','neck':'chest'}; [par.update({'sh'+s:'chest','el'+s:'sh'+s,'wr'+s:'el'+s,'hp'+s:'hip','kn'+s:'hp'+s,'an'+s:'kn'+s}) for s in'LR']; hipz=(JP['hpL'][2]+JP['hpR'][2])/2; P0={'hip':np.array([0,0,hipz]),**{g:JP[g] for g in G if g!='hip'}}
    J['hip']=empty('hip',root,(0,0,.93))
    lift=.93-hipz   # callers place the hip at .93 standing
    for g in G[1:]: J[g]=empty(g,J[par[g]],tuple(P0[g]-P0[par[g]]-((0,0,lift) if g in('hpL','hpR','chest') else (0,0,0))))
    a=bpy.data.armatures.new('rig'); arm=bpy.data.objects.new('rig',a); link(arm,root); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for g in G: b=a.edit_bones.new(g); p=P0[g]+(0,0,lift if g=='hip' else 0); b.head=p; b.tail=p+(0,.1,0); b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT'); arm.hide_render=True
    for g in G: c=arm.pose.bones[g].constraints.new('COPY_TRANSFORMS'); c.target=J[g]
    B=Z('base'); hide=np.zeros(len(Y),bool); hide[B['regions']==255]=True; parts=[]; fit=head
    col=color or (.09,.11,.05); nm=str(Z(outfit)['normal']); m=cloth('cl_'+(camo or '%.3f%.3f%.3f'%tuple(col))+outfit[-2:],col,camo,nm or None) if (camo or color or uniform is None or True) else uniform
    offV=lambda V:V+np.array([0,0,0.])
    vo=None
    for n,mm in((outfit,m),('shoes_shoes02',tex_mat('boots','outfit_shoes02.jpg',None,.5,(.16,.13,.11)))):
        V,F,U,w,dv,_,_=proxy(n,k); hide[dv]=True; o=mk(n[-8:],offV(V),F,U,w,mm,root,arm); parts.append(o)
        if n==outfit: vo=(V,F,w)
    q=B['faceVerts'].reshape(-1,4).astype(int); fu=B['faceUVs'].reshape(-1,4).astype(int); uv=B['uvs'].reshape(-1,2); hide[(B['regions']==0)]=False; ok=~hide[q].any(1); ids=np.unique(q[ok]); mp=np.full(len(Y),-1); mp[ids]=np.arange(len(ids)); sk=((.60,.44,.36),(.50,.35,.27),(.68,.52,.43),(.44,.30,.23))[i%4]
    F=[];U=[]
    for f,u in zip(q[ok],fu[ok]): F.append(mp[f] if f[3]!=f[0] else mp[f[:3]]); U.append(uv[u] if f[3]!=f[0] else uv[u[:3]])
    bo=mk('body',offV(Y[ids]),F,U,W[ids],skin_mat(i,sk),root,arm); ca=bo.data.color_attributes.new('beard','FLOAT_COLOR','POINT'); hv0=Y[ids]-P0['neck']; hz=Y[(B['regions']==0)][:,2].max()-P0['neck'][2]; g=lambda a,b,x:np.clip((x-a)/(b-a),0,1); zz=hv0[:,2]-hz; face=(W[ids][:,2]>.6)*g(.035,.075,hv0[:,0]); mus=face*g(-.178,-.170,zz)*(1-g(-.160,-.153,zz))*(1-g(.018,.030,np.abs(hv0[:,1]))); jaw=(W[ids][:,2]>.6)*g(.0,.03,hv0[:,0])*g(-.25,-.235,zz)*(1-g(-.185,-.155,zz)); amt=np.clip(mus*((.42,.55,.0,.48)[i%4])+jaw*(.16,.30,.10,.42)[i%4],0,.9); ca.data.foreach_set('color',np.stack([1-amt]*3+[np.ones_like(amt)],-1).astype(np.float32).ravel())
    hs=('hair_short02','hair_short04')[i%2]
    for n in('eyes_high-poly','eyebrows_eyebrow001' if i%2 else 'eyebrows_eyebrow006')+(() if head in('helmet','pilot') else (hs,)):
        V,Fp,Up,w,dv,df,_=proxy(n,k); eye=n[0:4]=='eyes'; mk(n[:6],offV(V),Fp,Up,w,tex_mat('t_'+n,'eyes_hazel.png' if eye else df,None,.12 if eye else .5,(1,1,1) if eye else (.10,.085,.08),alpha=True,spec=.6 if eye else .25),root,arm)
    J['_i']=(k,bo,ids,i)
    # ---- fitted headgear and vest, in neck space
    nk=J['neck']; hb=(B['regions']==0)&(W[:,G.index('neck')]>.9); hv=Y[hb]-P0['neck']; lo,hi=hv.min(0),hv.max(0); cz=hi[2]; cxh=(np.percentile(hv[:,0],2)+np.percentile(hv[hv[:,2]>cz-.09][:,0],99))/2; rx=(hv[hv[:,2]>cz-.09][:,0].max()-hv[:,0].min())/2; ry=hv[hv[:,2]>cz-.12][:,1].max()
    def dome(nm,a,b,h,z0,mt,drop=(0,0),p=2.2,rim=.012,rows=12,ox=0.,cut=None):
        V=[];F=[];N=36
        for r in range(rows+1):
            t=r/rows; zz=t; rr=(1-t**p)**(1/p)
            for j in range(N):
                an=2*math.pi*j/N; x=math.cos(an); y=math.sin(an); d=(drop[0]*max(0,-x)+drop[1]*abs(y))*(1-t)**2; V.append((cxh+ox+a*rr*x,b*rr*y,z0+h*zz-d))
        for r in range(rows):
            for j in range(N): F.append((r*N+j,r*N+(j+1)%N,(r+1)*N+(j+1)%N,(r+1)*N+j))
        o=mesh(nm,V,F,mt,nk); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=rim; s.offset=0; return o
    if head=='helmet':
        hm=cloth('helm_'+(camo or 'g'),(.10,.115,.06),camo,None,.25); dome('hel',rx+.026,ry+.030,.122,cz-.088,hm,(.062,.050),2.4); [cyl('strap',(cxh+.0,s*(ry+.012),cz-.13),(cxh+.045,s*.035,lo[2]+.058),.006,.006,mat('strap',(.05,.05,.03),.9),nk,6) for s in(1,-1)]
        g=mat('gog',(.012,.012,.012),.25); dome('band',rx+.031,ry+.035,.02,cz-.050,mat('strap',(.05,.05,.03),.9),(0,0),2.2,.004,2)
    elif head=='pilot':
        w=mat('pil_hel',(.62,.63,.62),.32,coat=.4); dome('hel',rx+.034,ry+.036,.205,cz-.175,w,(.05,.03),2.5); v=dome('vis',rx+.040,ry+.030,.120,cz-.150,mat('visor',(.01,.012,.016),.04,.2),(0,0),2.9,.004,10,.006); me=v.data
        import bmesh as bm; b=bm.new(); b.from_mesh(me); bm.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().x<cxh+.03 or f.calc_center_median().z>cz-.045],context='FACES'); b.to_mesh(me); b.free()
        mk_=mat('mask',(.045,.05,.045),.55); cyl('msk',(cxh+rx-.01,0,cz-.185),(cxh+rx+.050,0,cz-.205),.043,.030,mk_,nk,16); pts=[(cxh+rx+.045,0,cz-.21),(cxh+rx+.05,.02,cz-.27),(cxh+rx+.02,.06,cz-.33),(cxh+rx-.01,.10,cz-.40)]; [cyl('hose',a,b,.014,.014,mk_,nk,10) for a,b in zip(pts,pts[1:])]
    if head in('cap','cap_hs'):
        cm=m if not camo else m; dome('cap',rx+.012,ry+.014,.085,cz-.078,cm,(0,0),3.4,.006); pk=dome('peak',.085,ry-.004,.004,cz-.076,cm,(0,0),2,.006,1,rx-.012)
    if head=='beret': dome('ber',rx+.022,ry+.030,.062,cz-.062,mat('beret_m',(.012,.03,.018),.95),(0,.018),2.6,.008)
    if head in('headset','cap_hs','defender'):
        hm=mat('hset',(.015,.015,.017),.35) if head!='defender' else mat('defr',(.55,.30,.02),.45); eary=ry+.004; ez=cz-.135; ex=cxh-.005
        for s in(1,-1): cyl('cup',(ex,s*(eary-.004),ez),(ex,s*(eary+.030),ez),.040,.034,hm,nk,20); cyl('pad',(ex,s*(eary-.010),ez),(ex,s*(eary+.004),ez),.043,.043,mat('pad',(.01,.01,.01),.9),nk,20)
        pts=[(ex,(eary+.018)*math.cos(t),ez+(cz-ez+.018)*math.sin(t)) for t in np.linspace(0,math.pi,18)]; [cyl('bnd',p,q,.007,.007,mat('hset',(.015,.015,.017),.35),nk,8) for p,q in zip(pts,pts[1:])]
        if head!='defender': pts=[(ex,eary+.02,ez-.02),(ex+.05,eary+.01,ez-.055),(cxh+rx+.01,.03,ez-.055)]; [cyl('mic',p,q,.0035,.0035,mat('hset',(.015,.015,.017),.35),nk,6) for p,q in zip(pts,pts[1:])]; cyl('mf',(cxh+rx+.004,.035,ez-.055),(cxh+rx+.018,.018,ez-.055),.009,.009,mat('pad',(.01,.01,.01),.9),nk,10)
    if vest is not None:
        V,F,w=vo; c=P0['chest'][2]; sy=P0['shL'][1]; zs=P0['shL'][2]; keep=(V[:,2]>c-.16)&(w[:,[G.index(x) for x in('shL','shR','elL','elR')]].sum(1)<.75); shell('vest',V,w,F,keep,.012,vest,root,arm,(((0,0,c-.075),(0,0,-1)),((0,sy-.025,0),(0,1,0)),((0,-sy+.025,0),(0,-1,0)),((0,.075,zs+.03),(0,-.75,1.0)),((0,-.075,zs+.03),(0,.75,1.0))) if False else (((0,0,c-.075),(0,0,-1)),((0,sy-.022,0),(0,1,0)),((0,-sy+.022,0),(0,-1,0)),((0,0,zs+.055),(0,0,1))))
        ch=J['chest']; vf=V[keep]; fx=vf[(np.abs(vf[:,1])<.12)&(vf[:,2]<c+.12)][:,0].max()-P0['chest'][0]+.042
        if head!='defender':
            for y in(-.10,-.033,.033,.10): box('pch',(fx-(.018 if abs(y)>.05 else 0),y,.045),(.042,.058,.13),vest,ch,.01); box('flap',(fx+.004-(.018 if abs(y)>.05 else 0),y,.095),(.046,.06,.035),vest,ch,.008)
            box('rad',(fx-.045,.125,.22),(.035,.05,.10),mat('gun',(.012,.012,.013),.45,.4),ch,.006)
        else:
            rf=mat('hiviz',(.78,.80,.74),.35,emit=(.8,.82,.75),estr=.18); m0=shell('strip',V,w,F,keep,.031,rf,root,arm,(((0,0,c+.03),(0,0,-1)),((0,0,c+.078),(0,0,1)))); m1=shell('strip',V,w,F,keep&(np.abs(V[:,1])>.03),.031,rf,root,arm,(((0,0,c+.135),(0,0,-1)),((0,0,c+.183),(0,0,1))))
    return J
