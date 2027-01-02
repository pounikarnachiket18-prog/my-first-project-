"""Realistic people from CC0 MakeHuman data (npm ara3d-data). Full skeleton, own body/age/skin/hair/clothes each. Face -Y at yaw 0."""
import gzip,json,struct
from kit import *
A=os.environ.get('HUMANS',R+'/../assets/human/').rstrip('/')+'/'; TY={'Uint32Array':np.uint32,'Uint16Array':np.uint16,'Uint8Array':np.uint8,'Float32Array':np.float32}; _P={}
def rd(n):
    if n not in _P:
        b=gzip.decompress(open(A+n+'.pack','rb').read()); L=struct.unpack('<I',b[4:8])[0]; j=json.loads(b[8:8+L]); o=(8+L+3)//4*4; _P[n]=(j['meta'],{a['name']:np.frombuffer(b,TY[a['type']],a['length'],o+a['offset']) for a in j['arrays']})
    return _P[n]
cv=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],-1)*.1
def body(mix):
    M,B=rd('base'); T,D=rd('targets'); X=B['positions'].reshape(-1,3).astype(float)
    for n,w in mix.items():
        a,l,s=T['targets'][n]; q=slice(a,a+l); i=D['idx'][q]
        for k,c in enumerate('xyz'): X[i,k]+=w*s*(D[c+'lo'][q].astype(np.int32)+256*D[c+'hi'][q].astype(np.int8).astype(np.int32))
    P=B['positions'].reshape(-1,3); nb=[6757,6,1,4848]; X[0]=P[0]+(X[nb]-P[nb]).mean(0)   # vertex 0 is corrupt in the packed morphs
    return X
def macro(sex,young,race,muscle='averagemuscle',weight='averageweight',ht=0,extra=None):
    m={}
    for ag,w in(('young',young),('old',1-young)):
        for r,x in race.items(): m[f'macrodetails/{r}-{sex}-{ag}']=w*x
        m[f'macrodetails/universal-{sex}-{ag}-{muscle}-{weight}']=w; m[f'macrodetails/proportions/{sex}-{ag}-{muscle}-{weight}-idealproportions']=w*.5
        if ht: m[f'macrodetails/height/{sex}-{ag}-{muscle}-{weight}-'+('max' if ht>0 else 'min')+'height']=abs(ht)*w
    m.update(extra or {}); return m
def face(race,**k):
    """Expression units, e.g. brow_in=.8 (worried), frown=.6, lids=.3"""
    N=dict(brow_in=('eyebrows-left-inner-up','eyebrows-right-inner-up'),brow_down=('eyebrows-left-down','eyebrows-right-down'),brow_up=('eyebrows-left-up','eyebrows-right-up'),frown=('mouth-depression',),lids=('eye-left-closure','eye-right-closure'),wide=('eye-left-opened-up','eye-right-opened-up'),open=('mouth-open',),press=('mouth-compression',)); return {f'expression/units/{race}/{u}':w for n,w in k.items() for u in N[n]}
def tmat(key,diff,tint=(1,1,1),rough=.7,normal=None,alpha=False,sss=0,grey=False,spec=.3,sheen=0,bump=0,nk=1.,bs=350):
    if key in MATS: return MATS[key]
    m=bpy.data.materials.new(key); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=bsdf(m); I=b.inputs; t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(A+'textures/'+diff,check_existing=True); src=t.outputs[0]
    if grey:
        h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=0; L(src,h.inputs['Color']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=grey[0]; r.inputs[2].default_value=grey[1]; r.inputs[3].default_value=.55; r.inputs[4].default_value=1.1; L(h.outputs[0],r.inputs[0]); src=r.outputs[0]
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(src,x.inputs[6]); x.inputs[7].default_value=(*tint,1); L(x.outputs[2],I['Base Color']); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec; I['Sheen Weight'].default_value=sheen
    if alpha: L(t.outputs[1],I['Alpha'])
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.010,.004,.002); I['Subsurface Scale'].default_value=1
    nn=None
    if normal: i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(A+'textures/'+normal,check_existing=True); i.image.colorspace_settings.name='Non-Color'; q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=nk; L(i.outputs[0],q.inputs[1]); nn=q.outputs[0]; L(nn,I['Normal'])
    if bump:
        c=N('ShaderNodeTexCoord'); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=bs; L(c.outputs['Object'],w.inputs[0]); p=N('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.002; L(w.outputs[0],p.inputs['Height']); nn and L(nn,p.inputs['Normal']); L(p.outputs[0],I['Normal'])
    MATS[key]=m; return m
class Person:
    def __init__(s,name,mix,skin,outfit,top,bottom,hair=None,hairc=(.05,.035,.025),shoes='shoes_shoes02',shoec=(.3,.25,.22),brow='eyebrows_eyebrow006',skint=(1,1,1),eyes='eyes_brown.png',solid=False,wool=.25):
        M,B=rd('base'); s.X=body(mix); Y=cv(s.X); off=B['wOff']; n=len(Y); bones=M['bones']; bn=[b['name'] for b in bones]; vi=np.repeat(np.arange(n),np.diff(off)); W=np.zeros((n,len(bn))); np.add.at(W,(vi,B['wBone'][:len(vi)]),B['wVal'][:len(vi)]); z0=Y[B['regions']<255][:,2].min(); s.z0=z0
        s.root=obj(None,name); ad=bpy.data.armatures.new(name); s.arm=obj(ad,name+'_rig',s.root); s.arm.location=(0,0,-z0); bpy.context.view_layer.objects.active=s.arm; bpy.ops.object.mode_set(mode='EDIT'); J=lambda k:V(Y[M['joints'][k]].mean(0))
        for b in bones: e=ad.edit_bones.new(b['name']); e.head=J(b['head']); e.tail=J(b['tail']); 
        for b in bones:
            e=ad.edit_bones[b['name']]; p=b.get('parent')
            if (e.tail-e.head).length<1e-4: e.tail=e.head+V((0,0,.01))
            if p: e.parent=ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); s.arm.hide_render=True; s.bn=bn; s.W=W; s.Y=Y
        hide=np.zeros(n,bool); hide[B['regions']==255]=True; base=B['positions'].reshape(-1,3); s.parts={}
        def proxy(k,mats):
            m,P=rd('proxies/'+k); r=P['refs'].reshape(-1,3).astype(int); w=P['weights'].reshape(-1,3); sc=np.array([abs(s.X[int(a),i]-s.X[int(b),i])/c for i,(a,b,c) in enumerate(m['scale'])]); Q=cv((s.X[r]*w[...,None]).sum(1)+P['offsets'].reshape(-1,3)*sc); pw=np.clip((W[r]*w[...,None]).sum(1),0,None); pw/=pw.sum(1,keepdims=True)+1e-9; fv,fu=P['faceVerts'],P['faceUVs']; uv=P['uvs'].reshape(-1,2); F=[];U=[]; st=4 if len(fv)==4*len(P['faceSizes']) else 0; i=0
            for z in P['faceSizes'].tolist():
                f=fv[i:i+z]; u=fu[i:i+z]; i+=st or z
                if len(f)==4 and f[3]==f[0]: f,u=f[:3],u[:3]
                F.append(f); U.append(uv[u])
            s.U=U; hide[P['deleteVerts'].astype(int)]=True; o=s.skinmesh(k,Q,F,U,pw,mats(m.get('material',{}))); s.parts[k]=(o,Q,F); return o
        if outfit:
            def om(m): d=m['diffuse']; nm=m.get('normal'); return [tmat(name+'_top',d.replace('.jpg','_solid.jpg') if solid else d,top,.85,nm,grey=(.02,.35),sheen=.25,bump=wool,bs=260),tmat(name+'_bot',d,bottom,.8,nm,grey=(.02,.5),bump=.15,bs=500)]
            o=proxy(outfit,om); _,Q,F=s.parts[outfit]; par=list(range(len(Q)))
            def fd(a):
                while par[a]!=a: par[a]=par[par[a]]; a=par[a]
                return a
            for f in F:
                for a in f[1:]: par[fd(int(a))]=fd(int(f[0]))
            g={}; [g.setdefault(fd(i),[]).append(i) for i in range(len(Q))]; hip=J('upperleg01.L____head').z; low={k for k,v in g.items() if Q[v][:,2].min()<hip-.25}; o.data.polygons.foreach_set('material_index',[int((.355<u[:,0].mean()<.735) if outfit.endswith('male_casualsuit01') and 'female' not in outfit else fd(int(f[0])) in low) for f,u in zip(F,s.U)])
        if shoes: proxy(shoes,lambda m:[tmat(name+'_shoe',m['diffuse'],shoec,.5,m.get('normal'))])
        if hair: proxy(hair,lambda m:[tmat(name+'_hair',(m['diffuse'].rsplit('.',1)[0]+'_dye.'+m['diffuse'].rsplit('.',1)[1]),hairc,.42,m.get('normal'),alpha=True,spec=.4)])
        proxy(brow,lambda m:[tmat(name+'_brow',m['diffuse'],tuple(min(1,c*3) for c in hairc),.6,None,alpha=True)]); proxy('eyelashes_eyelashes02',lambda m:[tmat(name+'_lash',m['diffuse'],(.1,.1,.1),.6,None,alpha=True)]); proxy('eyes_high-poly',lambda m:[tmat(name+'_eye',eyes,(.9,.9,.9),.08,None,alpha=True,spec=.7)])
        q=B['faceVerts'].reshape(-1,4).astype(int); fu=B['faceUVs'].reshape(-1,4).astype(int); uv=B['uvs'].reshape(-1,2); ok=~hide[q].any(1); ids=np.unique(q[ok]); mp=np.full(n,-1); mp[ids]=np.arange(len(ids)); F=[];U=[]
        for f,u in zip(q[ok],fu[ok]): k=3 if f[3]==f[0] else 4; F.append(mp[f[:k]]); U.append(uv[u[:k]])
        s.skinmesh('skin',Y[ids],F,U,W[ids],[tmat(name+'_skin',skin,skint,.5,None,sss=.15,spec=.35,bump=.12,bs=700)])
    def skinmesh(s,k,Q,F,U,w,mats):
        o=mesh(Q.tolist(),[tuple(int(i) for i in f) for f in F],None,True,np.concatenate(U),k); [o.data.materials.append(m) for m in mats]; o.parent=s.arm
        for j in np.flatnonzero(w.max(0)>.004):
            g=o.vertex_groups.new(name=s.bn[j]); c=np.round(w[:,j],2)
            for v in np.unique(c): 
                if v>0: g.add(np.flatnonzero(c==v).tolist(),float(v),'REPLACE')
        a=o.modifiers.new('a','ARMATURE'); a.object=s.arm; a.use_deform_preserve_volume=True; d=o.modifiers.new('s','SUBSURF'); d.levels=0; d.render_levels=1; return o
    def place(s,p,yaw=0): s.root.location=p; s.root.rotation_euler=(0,0,math.radians(yaw)); return s
    def rot(s,b,M):
        """Rotate bone b by M (3x3, body space) about its head, children follow."""
        pb=s.arm.pose.bones[b]; h=pb.head.copy(); pb.matrix=Matrix.Translation(h)@M.to_4x4()@Matrix.Translation(-h)@pb.matrix; bpy.context.view_layer.update()
    def turn(s,b,x=0,y=0,z=0): s.rot(b,Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(x),3,'X')@Matrix.Rotation(math.radians(y),3,'Y'))
    def point(s,a,b,d): P=s.arm.pose.bones; s.rot(a,(P[b].head-P[a].head).rotation_difference(V(d)).to_matrix())
    def pose(s,armL=None,armR=None,legL=None,legR=None,spine=0,neck=(0,0,0),curl=.35,hips=(0,0,0),twist=0,jaw=0):
        """arm/leg = (upper dir, lower dir) in body space; L is the person's left (+X). neck=(pitch down, tilt, yaw)."""
        for b in s.arm.pose.bones: b.matrix_basis=Matrix()
        bpy.context.view_layer.update(); 
        if any(hips): s.arm.pose.bones['root'].matrix=Matrix.Translation(V(hips))@s.arm.pose.bones['root'].matrix; bpy.context.view_layer.update()
        for b in('spine04','spine03','spine02'): s.turn(b,x=spine/3,z=twist/3)
        for q,a,l,sg in(('L',armL or ((.13,.02,-1),(.05,-.16,-1)),legL or ((.03,-.02,-1),(.01,.03,-1)),1),('R',armR or ((-.13,.02,-1),(-.05,-.16,-1)),legR or ((-.03,-.02,-1),(-.01,.03,-1)),-1)):
            s.turn('clavicle.'+q,y=sg*6); s.point('upperarm01.'+q,'lowerarm01.'+q,a[0]); s.point('lowerarm01.'+q,'wrist.'+q,a[1])
            s.point('upperleg01.'+q,'lowerleg01.'+q,l[0]); s.point('lowerleg01.'+q,'foot.'+q,l[1])
            if len(a)>2: P=s.arm.pose.bones; s.rot('wrist.'+q,(P['finger3-1.'+q].head-P['wrist.'+q].head).rotation_difference(V(a[2])).to_matrix())
            if len(l)<3: P=s.arm.pose.bones; s.rot('foot.'+q,(P['toe2-1.'+q].head-P['foot.'+q].head).rotation_difference(V((sg*.12,-1,-.42))).to_matrix())
            else: P=s.arm.pose.bones; s.rot('foot.'+q,(P['toe2-1.'+q].head-P['foot.'+q].head).rotation_difference(V(l[2])).to_matrix())
            P=s.arm.pose.bones; lat=(P['finger5-1.'+q].head-P['finger2-1.'+q].head).normalized()
            for f in range(2,6):
                for k in(1,2,3): s.rot(f'finger{f}-{k}.{q}',Matrix.Rotation(-sg*curl*(.7+.12*f),3,lat))
        for b,w in(('neck01',.3),('neck02',.3),('head',.4)): s.turn(b,x=neck[0]*w,y=neck[1]*w,z=neck[2]*w)
        if jaw: s.turn('jaw',x=jaw)
        return s
    def plant(s,z=0):
        """Shift root so the lowest foot touches height z."""
        bpy.context.view_layer.update(); M=s.arm.matrix_world; P=s.arm.pose.bones; lo=min((M@p).z for q in'LR' for p in(P['foot.'+q].head+V((0,0,-.075)),P['toe2-3.'+q].tail,P['toe2-1.'+q].head+V((0,0,-.02)))); s.root.location.z+=z-lo+.004; return s
    def show(s,on):
        for o in s.arm.children: o.hide_render=not on
def cast(who):
    C=dict(caucasian=1)
    if who=='mother': return Person('mother',macro('female',0,dict(caucasian=.75,asian=.25),ht=-.3,extra=face('caucasian',brow_in=.9,frown=.5)),'skin_old_caucasian_female.jpg','outfit_female_elegantsuit01',(.33,.06,.06),(.07,.07,.09),'hair_rehmanpolanski_hair_bun_brown',(.35,.32,.30),skint=(.93,.82,.74),solid=True,brow='eyebrows_eyebrow001',wool=.6)
    if who=='larry': return Person('larry',macro('male',.9,dict(caucasian=.6,asian=.2,african=.2),muscle='maxmuscle',ht=-.1,extra=face('caucasian',brow_in=1,wide=1,open=.9)),'skin_young_caucasian_male2.jpg','outfit_male_casualsuit01',(.85,.42,.04),(.10,.13,.20),'hair_short04',(.05,.04,.035),shoes=None,skint=(.86,.70,.60),eyes='eyes_darkbrown.png')
    if who=='shopA': return Person('shopA',macro('female',.85,dict(african=1)),'skin_young_african_female.jpg','outfit_female_casualsuit01',(.75,.72,.62),(.10,.14,.24),'hair_bob02',(.03,.025,.02),shoes='shoes_shoes04',eyes='eyes_darkbrown.png',brow='eyebrows_eyebrow001')
    if who=='shopB': return Person('shopB',macro('male',.45,C,muscle='maxmuscle',ht=.15),'skin_middleage_caucasian_male.jpg','outfit_male_casualsuit03',(.10,.16,.13),(.22,.19,.14),'hair_short04',(.20,.16,.13))
    if who=='father': return Person('father',macro('male',.1,dict(caucasian=.8,asian=.2),muscle='maxmuscle',extra=face('caucasian',brow_in=.7,frown=.4)),'skin_old_caucasian_male.jpg','outfit_male_casualsuit03',(.16,.18,.13),(.10,.09,.08),'hair_short04',(.30,.28,.27),solid=True,skint=(.9,.78,.68))
    if who=='friend': return Person('friend',macro('male',.95,dict(asian=.6,african=.4),muscle='maxmuscle',extra=face('asian',brow_in=.7)),'skin_young_asian_male.jpg','outfit_male_casualsuit01',(.10,.22,.14),(.08,.08,.09),'hair_short02',(.03,.025,.02),skint=(.8,.65,.55),eyes='eyes_darkbrown.png')
    if who=='lab1': return Person('lab1',macro('male',.4,C,muscle='maxmuscle',extra=face('caucasian',brow_up=.9,wide=1)),'skin_middleage_caucasian_male.jpg','outfit_male_worksuit01',(.80,.22,.03),(.80,.22,.03),None,(.2,.15,.1))
    if who=='lab2': return Person('lab2',macro('male',.85,dict(african=1),muscle='maxmuscle',ht=.15,extra=face('african',brow_up=.9,wide=1)),'skin_young_african_male.jpg','outfit_male_worksuit01',(.80,.22,.03),(.80,.22,.03),None,(.03,.02,.02),eyes='eyes_darkbrown.png')
    if who=='staff': return Person('staff',macro('male',.9,dict(asian=.7,caucasian=.3),muscle='maxmuscle'),'skin_young_asian_male.jpg','outfit_male_casualsuit01',(.45,.03,.03),(.05,.05,.06),'hair_short02',(.03,.025,.02),eyes='eyes_darkbrown.png')
