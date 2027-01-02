"""Character builder: MakeHuman body + Indian face, hair and clothes, rigged for Blender."""
import bpy, os, importlib, gzip, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
MH = os.environ.get('MH_DATA')
bpy.ops.preferences.addon_enable(module='cycles')
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
_s = 'bl_ext.user_default.mpfb.services.'
HS = importlib.import_module(_s+'humanservice').HumanService
TS = importlib.import_module(_s+'targetservice').TargetService
LS = importlib.import_module(_s+'locationservice').LocationService
TR = LS.get_mpfb_data('targets')
UNITS = ['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eyebrows-left-down','eyebrows-right-down',
 'eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up','mouth-corner-puller','mouth-depression','mouth-open','mouth-parling',
 'mouth-part-later','mouth-pursing','mouth-retraction','mouth-compression','mouth-elevation','mouth-eversion','mouth-protusion','nose-compression']

# ---------- materials
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, b
def img(nt, path, noncolor=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True)
    if noncolor: n.image.colorspace_settings.name = 'Non-Color'
    return n
def noise_bump(nt, b, scale, strength, dist=0.001, coord='Object', stretch=None):
    tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale
    no.inputs['Detail'].default_value = 4
    src = tc.outputs[coord]
    if stretch:
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(src, mp.inputs[0]); src = mp.outputs[0]
    nt.links.new(src, no.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = strength; bu.inputs['Distance'].default_value = dist
    nt.links.new(no.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
    return no
def skin_mat(tex, tint=(1,1,1)):
    m, nt, b = node_mat('skin_'+tex)
    t = img(nt, f'{MH}/skins/textures/{tex}.png')
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint,1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .46; b.inputs['Specular IOR Level'].default_value = .42
    b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.012,.005,.003); b.inputs['Subsurface Scale'].default_value = .6
    noise_bump(nt, b, 900, .12, .0006)
    return m
def hair_mat(path, color=(.55,.5,.48), rough=.38, grey=0.):
    m, nt, b = node_mat('hair')
    t = img(nt, path)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value = 1
    mx.inputs[7].default_value = (*color,1); nt.links.new(t.outputs[0], mx.inputs[6]); out = mx.outputs[2]
    if grey:
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .1; hs.inputs['Value'].default_value = grey
        nt.links.new(t.outputs[0], hs.inputs['Color']); out = hs.outputs[0]
    nt.links.new(out, b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .55
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.002
    nt.links.new(t.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
    return m
def alpha_mat(path, color=None):
    m, nt, b = node_mat('alpha'); t = img(nt, path)
    nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if color: b.inputs['Base Color'].default_value = (*color,1)
    else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .7
    return m
def eye_mat():
    m, nt, b = node_mat('eye'); t = img(nt, f'{MH}/eyes/materials/brown_eye.png')
    hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.72; hs.inputs['Value'].default_value=1.7
    nt.links.new(t.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .02
    return m
def cloth_mat(name, color, motif=None, scale=26, rough=.85, thr=.16, neck=None, trim=None, hem=None, placket=None, opening=None, folds=.35, stripes=None, zmin=None):
    """Woven cloth. neck=(z0,halfwidth,depth) cuts a neckline, hem=(z,width) tints a border, opening=(halfwidth,z0,z1) leaves a waistcoat front open.
    All of it is driven by the 'rest' attribute (rest-pose position)."""
    m, nt, b = node_mat(name); L = nt.links.new
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = .2; b.inputs['Specular IOR Level'].default_value=.2
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; P=at.outputs['Vector']
    def M(op,a,bv=None,c=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i,v in enumerate((a,bv,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def mix(f,a,bc):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'
        if isinstance(f,(int,float)): n.inputs[0].default_value=f
        else: L(f,n.inputs[0])
        for k,v in ((6,a),(7,bc)):
            if isinstance(v,tuple): n.inputs[k].default_value=(*v,1)
            else: L(v,n.inputs[k])
        return n.outputs[2]
    no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=11; no.inputs['Detail'].default_value=3
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.55); L(P,mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value=420; L(P,wv.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=folds; bu.inputs['Distance'].default_value=.02; L(no.outputs[0],bu.inputs['Height'])
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.25; b2.inputs['Distance'].default_value=.001; L(wv.outputs[0],b2.inputs['Height']); L(bu.outputs[0],b2.inputs['Normal'])
    L(b2.outputs[0],b.inputs['Normal'])
    out = mix(no.outputs[0], tuple(c*.72 for c in color), tuple(min(1,c*1.2) for c in color))
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(P, sep.inputs[0]); X,Y,Z = sep.outputs
    if motif:
        u = M('MULTIPLY', M('ADD', X, M('MULTIPLY',Y,.6)), scale); v = M('MULTIPLY', Z, scale)
        row = M('FLOOR', v); u2 = M('ADD', M('ADD',u,100), M('MULTIPLY', M('FLOORED_MODULO', row, 2), .5))
        fu = M('ABSOLUTE', M('SUBTRACT', M('FRACT', u2), .5)); fv = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD',v,100)), .5))
        d = M('ADD', fu, fv); ring = M('ABSOLUTE', M('SUBTRACT', d, thr)); mask = M('MAXIMUM', M('LESS_THAN', ring, .035), M('LESS_THAN', d, .05))
        out = mix(mask, out, motif)
    if stripes:
        out = mix(M('MULTIPLY',M('LESS_THAN', M('FRACT', M('MULTIPLY', M('ADD',X,10), stripes[1])), .12),.6), out, stripes[0])
    al=None
    if neck:
        z0,hw,dp = neck[:3]
        # scoop that narrows to a V; only on the front, a shallow one behind
        ex = M('ABSOLUTE', M('DIVIDE', X, hw)); front = M('LESS_THAN', Y, neck[3] if len(neck)>3 else -.02)
        depth = M('ADD', M('MULTIPLY', front, dp), .004)
        f = M('SUBTRACT', M('DIVIDE', M('SUBTRACT', Z, z0), depth), M('SUBTRACT', M('POWER', ex, 1.6), 1))  # >0 is open
        al = M('LESS_THAN', f, 0)
        if trim: out = mix(M('GREATER_THAN', f, -.22), out, trim)
    if placket: # small button line
        zt,zb = placket[:2]; on = M('MULTIPLY', M('MULTIPLY', M('LESS_THAN',Z,zt), M('GREATER_THAN',Z,zb)), M('LESS_THAN',Y,0))
        out = mix(M('MULTIPLY', on, M('COMPARE', M('ABSOLUTE',X), .014, .0013)), out, tuple(c*.35 for c in color))
        dy = M('SUBTRACT', M('FRACT', M('MULTIPLY', Z, 18)), .5); r = M('ADD', M('POWER', M('MULTIPLY',dy,.0555),2), M('POWER',X,2))
        out = mix(M('MULTIPLY', on, M('LESS_THAN', r, .000022)), out, (.12,.07,.04))
    if hem: out = mix(M('LESS_THAN', Z, hem[0]+hem[1]), out, hem[2])
    if opening:
        hw,z0,z1 = opening; t = M('DIVIDE', M('SUBTRACT', Z, z0), z1-z0); w = M('ADD', .004, M('MULTIPLY', M('MAXIMUM', t, 0), hw))
        o = M('MAXIMUM', M('GREATER_THAN', M('ABSOLUTE',X), w), M('GREATER_THAN',Y,0)); al = o if al is None else M('MULTIPLY', al, o)
        edge = M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE',X), M('ADD', w, .008)), M('LESS_THAN',Y,0)); out = mix(M('MULTIPLY',edge,.6), out, tuple(c*.3 for c in color))
    if zmin: q=M('GREATER_THAN',Z,zmin); al = q if al is None else M('MULTIPLY',al,q)
    if al is not None: L(al, b.inputs['Alpha'])
    L(out, b.inputs['Base Color'])
    return m
def simple_mat(name, color, rough=.5, metal=0., emit=0.):
    m, nt, b = node_mat(name); b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*color,1); b.inputs['Emission Strength'].default_value=emit
    return m

# ---------- mesh helpers
def parse_mhclo(path):
    """vertex -> (3 body verts, 3 weights); used to carry body shape keys over to fitted assets."""
    out=[]; on=False
    for l in open(path, errors='ignore'):
        w=l.split()
        if not w: continue
        if w[0]=='verts': on=True; continue
        if on:
            try: nums=[float(x) for x in w]
            except ValueError:
                if out: break
                continue
            if len(nums)>=6: out.append((int(nums[0]),int(nums[1]),int(nums[2]),*nums[3:6]))
            elif len(nums)==1: out.append((int(nums[0]),)*3+(1.,0.,0.))
    return out
def keys_np(kb):
    a=np.empty(len(kb.data)*3); kb.data.foreach_get('co',a); return a.reshape(-1,3)
def carry_keys(body, asset, mapping):
    A=np.array([m[:3] for m in mapping],int); W=np.array([m[3:] for m in mapping])
    sk=body.data.shape_keys; base=keys_np(sk.key_blocks[0])
    if len(A)!=len(asset.data.vertices): print('map mismatch',asset.name,len(A),len(asset.data.vertices)); return
    if not asset.data.shape_keys: asset.shape_key_add(name='Basis')
    b0=keys_np(asset.data.shape_keys.key_blocks[0])
    for kb in sk.key_blocks[1:]:
        if not kb.name.startswith('x_'): continue
        d=keys_np(kb)-base; da=(d[A]*W[...,None]).sum(1)
        k=asset.shape_key_add(name=kb.name); k.data.foreach_set('co',(b0+da).ravel())
def set_rest(ob, pts):
    a=ob.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(pts,float).ravel())
def extract(body, name, pred, mat, rig, offset=.004, thick=.0025, smooth=0, wrinkle=0., sub=1):
    """Cut a garment out of the body/helper mesh so it inherits the rig weights."""
    me=body.data; co=keys_np(me.shape_keys.key_blocks[0])
    vg={g.index:g.name for g in body.vertex_groups}
    groups=[{vg[g.group] for g in v.groups if g.weight>0} for v in me.vertices]
    faces=[p for p in me.polygons if all(pred(groups[i],co[i]) for i in p.vertices)]
    ids=sorted({i for p in faces for i in p.vertices}); rm={o:n for n,o in enumerate(ids)}
    nm=bpy.data.meshes.new(name); nm.from_pydata([tuple(co[i]) for i in ids],[],[[rm[i] for i in p.vertices] for p in faces]); nm.update()
    ob=bpy.data.objects.new(name,nm); bpy.context.collection.objects.link(ob)
    bones={b.name for b in rig.data.bones}
    for g in body.vertex_groups:
        if g.name in bones: ob.vertex_groups.new(name=g.name)
    for i in ids:
        for g in me.vertices[i].groups:
            n=vg[g.group]
            if n in bones: ob.vertex_groups[n].add([rm[i]],g.weight,'REPLACE')
    for p in nm.polygons: p.use_smooth=True
    set_rest(ob,co[ids]); nm.materials.append(mat); ob.parent=rig
    if smooth: q=ob.modifiers.new('sm','SMOOTH'); q.factor=.5; q.iterations=smooth
    d=ob.modifiers.new('off','DISPLACE'); d.strength=offset; d.mid_level=0
    if wrinkle:
        tx=bpy.data.textures.new('w','CLOUDS'); tx.noise_scale=.09; tx.noise_depth=1
        w=ob.modifiers.new('wr','DISPLACE'); w.texture=tx; w.strength=wrinkle; w.mid_level=.3
    a=ob.modifiers.new('arm','ARMATURE'); a.object=rig; a.use_deform_preserve_volume=True
    s=ob.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=sub
    t=ob.modifiers.new('sol','SOLIDIFY'); t.thickness=thick; t.offset=1
    return ob
def bind(ob, body, rig, bone=None, skip=()):
    """Attach loose geometry to the rig: to one bone, or with weights from the nearest body vertex."""
    from mathutils.kdtree import KDTree
    bones={b.name for b in rig.data.bones}; n=len(ob.data.vertices)
    if bone: ob.vertex_groups.new(name=bone).add(list(range(n)),1,'REPLACE')
    else:
        co=keys_np(body.data.shape_keys.key_blocks[0]); vg={g.index:g.name for g in body.vertex_groups}
        bi=next(g.index for g in body.vertex_groups if g.name=='body'); use=[v.index for v in body.data.vertices if any(g.group==bi for g in v.groups)]
        kd=KDTree(len(use)); [kd.insert(co[i],i) for i in use]; kd.balance()
        for v in ob.data.vertices:
            acc={}
            for _,i,dist in kd.find_n(v.co,6):
                for g in body.data.vertices[i].groups:
                    nme=vg[g.group]
                    if nme in bones and not nme.startswith(tuple(skip)): acc[nme]=acc.get(nme,0)+g.weight/(dist+.01)
            if not acc: acc={'spine01':1.}
            t=sum(acc.values())
            for k,w in acc.items():
                (ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k)).add([v.index],w/t,'REPLACE')
    ob.parent=rig; a=ob.modifiers.new('arm','ARMATURE'); a.object=rig
def mesh_obj(name, verts, faces, mat, smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.update(); me.materials.append(mat)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=smooth
    return ob
def tube(pts, r, seg=8):
    """verts/faces of a tube along pts; r is a radius or a list of them."""
    pts=[Vector(p) for p in pts]; V=[];F=[]; up=Vector((0,0,1)); n=len(pts)
    t0=(pts[1]-pts[0]).normalized(); u=t0.orthogonal().normalized()
    for i,p in enumerate(pts):
        t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); u=(u-t*u.dot(t)).normalized(); w=t.cross(u); rr=r[i] if hasattr(r,'__len__') else r
        V+=[p+(u*math.cos(a)+w*math.sin(a))*rr for a in (2*math.pi*k/seg for k in range(seg))]
        if i: F+=[[(i-1)*seg+k,(i-1)*seg+(k+1)%seg,i*seg+(k+1)%seg,i*seg+k] for k in range(seg)]
    F+=[list(range(seg))[::-1],[(n-1)*seg+k for k in range(seg)]]
    return V,F
def merge(parts):
    V=[];F=[]
    for v,f in parts: F+=[[i+len(V) for i in q] for q in f]; V+=v
    return V,F
def spline(ctrl, n):
    """Catmull-Rom through control points."""
    c=[Vector(p) for p in ctrl]; c=[c[0]*2-c[1]]+c+[c[-1]*2-c[-2]]; out=[]
    for i in range(n):
        t=i/(n-1)*(len(c)-3); k=min(int(t),len(c)-4); f=t-k; a,b,d,e=c[k:k+4]
        out.append(.5*((2*b)+(d-a)*f+(2*a-5*b+4*d-e)*f*f+(3*b-a-3*d+e)*f**3))
    return out
def surf(ch):
    """BVH of the dressed rest-pose torso; shared by drapes and face details."""
    from mathutils.bvhtree import BVHTree
    b=ch['body']; co=keys_np(b.data.shape_keys.key_blocks[0]); vg={g.index:g.name for g in b.vertex_groups}
    bi=next(g.index for g in b.vertex_groups if g.name=='body'); ok={v.index for v in b.data.vertices if any(g.group==bi for g in v.groups)}
    return BVHTree.FromPolygons([tuple(c) for c in co],[list(p.vertices) for p in b.data.polygons if all(i in ok for i in p.vertices)])
def drape(ch, name, ctrl, width, mat, off=.02, pleats=5, amp=.008, n=46, m=40, free=()):
    """Cloth band following ctrl=[(x,y,z,widthscale)], laid on the body with pleats running lengthwise."""
    bvh=surf(ch); path=spline([c[:3] for c in ctrl],n); ws=[c[3] if len(c)>3 else 1 for c in ctrl]; V=[]; R=[]; prev=None
    for i,p in enumerate(path):
        t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized(); hit,nr,_,d=bvh.find_nearest(p)
        out=(p-hit).normalized() if d>.03 else nr
        if prev: out=(out*.35+prev*.65).normalized()
        prev=out; side=t.cross(out).normalized(); k=i/(n-1)*(len(ws)-1); w=(ws[int(k)]*(1-k%1)+ws[min(int(k)+1,len(ws)-1)]*(k%1))*width
        for j in range(m):
            s=j/(m-1)-.5; q=p+side*s*w; h,nn,_,dd=bvh.find_nearest(q)
            inside=(q-h).dot(nn)<0; fold=math.sin(s*pleats*2*math.pi+.6*math.sin(i*.22)+i*.02)
            if inside or dd<.05: q=h+nn*off
            V.append(q+nn*(amp*(1+fold)) ); R.append((s*width,0,i*.022))
    F=[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(n-1) for j in range(m-1)]
    ob=mesh_obj(name,V,F,mat); set_rest(ob,R)
    bind(ob,ch['body'],ch['rig'],skip=('upperarm','lowerarm','shoulder'))
    q=ob.modifiers.new('sm','SMOOTH'); q.factor=.5; q.iterations=3
    s=ob.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1
    z=ob.modifiers.new('sol','SOLIDIFY'); z.thickness=.0018
    return ob
def border_mat(name,color,border,width,bw=.02,motif=None,scale=30,rough=.55):
    """Saree / dupatta cloth: rest.x runs across the band, so the two edges get a zari border."""
    m=cloth_mat(name,color,motif,scale,rough,thr=.12,folds=.1); nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    src=b.inputs['Base Color'].links[0].from_socket; at=next(n for n in nt.nodes if n.type=='ATTRIBUTE')
    sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'],sp.inputs[0])
    ab=nt.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; nt.links.new(sp.outputs[0],ab.inputs[0])
    gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=width/2-bw; nt.links.new(ab.outputs[0],gt.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(gt.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*border,1)
    nt.links.new(mx.outputs[2],b.inputs['Base Color']); return m
def braid(ctrl, r, mat, name='braid', n=150, turns=8):
    path=spline(ctrl,n); parts=[]
    for k in range(3):
        pts=[];rad=[]
        for i,p in enumerate(path):
            t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized(); s=t.cross(Vector((0,-1,.3))).normalized(); o=s.cross(t); f=i/(n-1); a=2*math.pi*(f*turns+k/3); tp=1-.45*f
            pts.append(p+s*math.sin(a)*r*.95*tp+o*math.sin(2*a)*r*.5*tp); rad.append(r*.72*tp*(.35 if i>n-3 else 1))
        parts.append(tube(pts,rad,10))
    return mesh_obj(name,*merge(parts),mat)
def hair_solid(color,rough=.35,scale=(90,90,6)):
    m,nt,b=node_mat('hairsolid'); b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough
    noise_bump(nt,b,3,.9,.006,stretch=scale); return m
def marks(ch):
    """Face landmarks read off the front profile: eye height, nose tip, the hollow above the lip."""
    e=ch['rig'].data.bones['eye.L'].head_local; bvh=surf(ch); prof=[]
    for i in range(140):
        z=e.z+.01-i*.0007; h,_,_,_=bvh.ray_cast(Vector((0,-1,z)),Vector((0,1,0)))
        if h: prof.append((z,h.y))
    tip=min((p for p in prof if p[0]>e.z-.055),key=lambda p:p[1]); below=[p for p in prof if tip[0]-.022<p[0]<tip[0]-.004]; lip=max(below,key=lambda p:p[1])
    return dict(eye=e.copy(),nose=Vector((0,tip[1],tip[0])),philtrum=Vector((0,lip[1],lip[0])))
def dot(ch, x, z, r, mat, name='bindi', flat=.35):
    """A bindi / nose stud sitting on the skin, fired onto the face from the front."""
    hit,nr,_,_=surf(ch).ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=r); o=bpy.context.object; o.name=name
    M=Matrix.Translation(hit)@nr.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,flat,1)); o.data.transform(M); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    bind(o,ch['body'],ch['rig'],'head'); return o
def bangles(ch, side, mats, count=5, r=.031, start=.045, gap=.008, thick=.0026):
    w=ch['rig'].data.bones['wrist.'+side].head_local; e=ch['rig'].data.bones['lowerarm01.'+side].head_local; ax=(e-w).normalized(); q=ax.to_track_quat('Z','Y')
    for i in range(count):
        bpy.ops.mesh.primitive_torus_add(major_radius=r*(1+.012*i),minor_radius=thick,major_segments=40,minor_segments=8); o=bpy.context.object; o.name=f'bangle{i}{side}'
        o.data.transform(Matrix.Translation(w+ax*(start+gap*i))@q.to_matrix().to_4x4()); o.data.materials.append(mats[i%len(mats)])
        for p in o.data.polygons: p.use_smooth=True
        bind(o,ch['body'],ch['rig'],'lowerarm02.'+side)

# ---------- character
def make(name, macro, targets, skin, hair, brow='eyebrow001', lash='eyelashes02', hair_args={}, tint=(1,1,1)):
    """macro: gender/age/muscle/weight/height + race; targets: {'nose/nose-hump-incr': .4}; lr-targets use 'eyes/*-eye-...'"""
    md=TS.get_default_macro_info_dict(); race=macro.pop('race',None); md.update(macro)
    if race: md['race'].update(race)
    body=HS.create_human(mask_helpers=True, macro_detail_dict=md); body.name=name
    for t,w in targets.items():
        for side in (('l','r') if '*' in t else ('',)):
            TS.load_target(body, f"{TR}/{t.replace('*',side)}.target.gz", weight=w)
    TS.bake_targets(body)
    rig=HS.add_builtin_rig(body,'default'); rig.name=name+'.rig'
    parts={}
    for kind,path,typ in [('eyes',f'{MH}/eyes/high-poly/high-poly.mhclo','Eyes'),('hair',f'{MH}/hair/{hair}/{hair}.mhclo','Hair'),
                      ('brow',f'{MH}/eyebrows/{brow}/{brow}.mhclo','Eyebrows'),('lash',f'{MH}/eyelashes/{lash}/{lash}.mhclo','Eyelashes'),
                      ('teeth',f'{MH}/teeth/teeth_base/teeth_base.mhclo','Teeth')]:
        if kind=='hair' and not hair: continue
        o=HS.add_mhclo_asset(path,body,asset_type=typ,subdiv_levels=1,material_type='NONE'); o['mhclo']=path; parts[kind]=o
    for u in UNITS:
        TS.load_target(body, f'{TR}/expression/units/caucasian/{u}.target.gz', weight=0., name='x_'+u)
    for kind in ('brow','lash','teeth'): carry_keys(body,parts[kind],parse_mhclo(parts[kind]['mhclo']))
    def setm(o,m): o.data.materials.clear(); o.data.materials.append(m)
    setm(body,skin_mat(skin,tint)); setm(parts['eyes'],eye_mat()); setm(parts['brow'],alpha_mat(f'{MH}/eyebrows/{brow}/{brow}.png',hair_args.get('brow',(.012,.008,.006))))
    hair_args={k:v for k,v in hair_args.items() if k!='brow'}
    setm(parts['lash'],alpha_mat(f'{MH}/eyelashes/{lash}/{lash}.png',(.004,.003,.003))); tm=alpha_mat(f'{MH}/teeth/materials/teeth.png'); nt=tm.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=.45; nt.links.new(next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.25; setm(parts['teeth'],tm)
    if hair: setm(parts['hair'],hair_mat(f'{MH}/hair/{hair}/'+next(f for f in os.listdir(f'{MH}/hair/{hair}') if f.endswith('_diffuse.png')),**hair_args))
    return dict(body=body,rig=rig,**parts)
def face(ch, frame=None, **kw):
    """Set expression units on every mesh that has them, e.g. face(a, eye_left_closure=.3)."""
    for o in (ch['body'],ch['brow'],ch['lash'],ch['teeth']):
        sk=o.data.shape_keys
        if not sk: continue
        for k,v in kw.items():
            kb=sk.key_blocks.get('x_'+k.replace('_','-'))
            if kb:
                kb.slider_max=2; kb.value=v
                if frame is not None: kb.keyframe_insert('value',frame=frame)
def rot(ch, bone, x=0,y=0,z=0, frame=None):
    """Rotate a pose bone about world axes, in degrees, relative to the rest pose."""
    pb=ch['rig'].pose.bones[bone]; rest=pb.bone.matrix_local.to_3x3()
    w=(Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X'))
    pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(rest.inverted()@w@rest).to_quaternion()
    if frame is not None: pb.keyframe_insert('rotation_quaternion',frame=frame)
