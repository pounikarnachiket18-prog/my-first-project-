"""Sets and props: the Pune wada bedroom, Aaji's room in Nashik, lights, camera."""
from chars import *
def wood(name,dark=(.035,.014,.006),light=(.16,.07,.028),axis=0,rough=.42,scale=1):
    m,nt,b=node_mat(name); L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); sc=[14*scale]*3; sc[axis]=.9*scale; mp.inputs['Scale'].default_value=sc
    oi=nt.nodes.new('ShaderNodeObjectInfo'); ad=nt.nodes.new('ShaderNodeVectorMath'); L(tc.outputs['Object'],ad.inputs[0]); L(oi.outputs['Location'],ad.inputs[1]); L(ad.outputs[0],mp.inputs[0])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=7; n.inputs['Distortion'].default_value=1.2; L(mp.outputs[0],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(*dark,1); r.color_ramp.elements[1].color=(*light,1)
    L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.004; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def plaster(name,c1,c2,rough=.85):
    """Old lime plaster: blotches and hairline unevenness."""
    m,nt,b=node_mat(name); L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65; L(tc.outputs['Object'],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.66; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.3; bu.inputs['Distance'].default_value=.01; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=rough; return m
def tiles(name,c1,c2,size=.45,rough=.22):
    """Polished Shahabad stone floor."""
    m,nt,b=node_mat(name); L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); k=nt.nodes.new('ShaderNodeTexBrick'); k.offset=0; k.inputs['Scale'].default_value=1/size; k.inputs['Brick Width'].default_value=1; k.inputs['Row Height'].default_value=1; k.inputs['Mortar Size'].default_value=.012
    k.inputs['Color1'].default_value=(*c1,1); k.inputs['Color2'].default_value=(*c2,1); k.inputs['Mortar'].default_value=(.008,.008,.008,1); L(tc.outputs['Object'],k.inputs['Vector'])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n.inputs['Vector'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='OVERLAY'; mx.inputs[0].default_value=.6; L(k.outputs[0],mx.inputs[6]); L(n.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=rough; mr.inputs[4].default_value=rough+.3; L(n.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness']); return m
def box(name,loc,size,mat,bevel=.006,rotz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rotz)); o=bpy.context.object; o.name=name; o.data.transform(Matrix.Diagonal((*size,1))); o.data.materials.append(mat)
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2
    return o
def lathe(name,loc,prof,mat,seg=28):
    """Turned object from [(radius,z)]."""
    V=[(r*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),z) for r,z in prof for k in range(seg)]; F=[[i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k] for i in range(len(prof)-1) for k in range(seg)]
    o=mesh_obj(name,V,F,mat); o.location=loc; return o
def area(loc,tgt,e,col,size,sy=None):
    l=bpy.data.lights.new('area','AREA'); l.energy=e; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('area',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(loc,e,col,r=.02):
    l=bpy.data.lights.new('pt','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('pt',l); bpy.context.collection.objects.link(o); o.location=loc; return o
def spot(loc,tgt,e,col,ang,blend=.4,r=.02):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.color=col; l.spot_size=math.radians(ang); l.spot_blend=blend; l.shadow_soft_size=r; o=bpy.data.objects.new('sp',l); bpy.context.collection.objects.link(o); aim(o,loc,tgt); return o
def aim(o,loc,tgt,roll=0):
    o.location=loc; o.rotation_euler=((Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))).to_euler()
def camera(lens=50,f=2.8):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=f; return o
def text(s,loc,size,mat,rot=(math.pi/2,0,0),ext=.001,font=None):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'
    if font: c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(mat); return o
def phone(name='phone',case=(.03,.05,.16)):
    b=box(name,(0,0,0),(.072,.0085,.15),simple_mat('case'+name,case,.35),.004); s=box(name+'scr',(0,-.0046,0),(.066,.0008,.142),simple_mat('scr'+name,(.05,.16,.3),.1,emit=1.2),0); s.parent=b; return b
def torch():
    st=simple_mat('steel',(.45,.43,.4),.25,1); g=simple_mat('glass',(1,.9,.7),.1,emit=30)
    o=lathe('torch',(0,0,0),[(0,0),(.016,0),(.018,.004),(.018,.13),(.021,.135),(.03,.165),(.03,.185),(.027,.185),(.026,.18)],st); q=lathe('torchglass',(0,0,0),[(.027,.18),(.0,.181)],g); q.parent=o; return o
def diya(loc,e=5):
    br=simple_mat('brass',(.6,.34,.09),.28,1); lathe('diya',loc,[(0,0),(.03,0),(.02,.012),(.034,.022),(.045,.035),(.042,.036),(.03,.028),(0,.026)],br)
    f=lathe('flame',(loc[0],loc[1],loc[2]+.036),[(0,0),(.006,.008),(.0075,.016),(.004,.03),(0,.042)],simple_mat('flame',(1,.5,.12),.5,emit=40)); return f,point((loc[0],loc[1]-.03,loc[2]+.07),e,(1,.5,.18),.025)
def frame(loc,w,h,pic,mat,garland=False):
    """Framed picture on a wall that faces -Y."""
    x,y,z=loc; t=.025
    for dx,dz,sx,sz in ((0,h/2,w+t,t),(0,-h/2,w+t,t),(w/2,0,t,h),(-w/2,0,t,h)): box('fr',(x+dx,y-.012,z+dz),(sx,.024,sz),mat,.004)
    box('pic',(x,y-.004,z),(w,.004,h),pic,0)
    if garland:
        g=simple_mat('marigold',(.9,.28,.02),.8)
        for i in range(34):
            a=math.pi*i/33; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.011,location=(x-math.cos(a)*w*.52,y-.03,z+h*.5-math.sin(a)*h*.72)); bpy.context.object.data.materials.append(g)
def clock(loc,r=.15):
    x,y,z=loc; w=simple_mat('cface',(.72,.68,.58),.5); k=simple_mat('cblk',(.02,.012,.01),.35)
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.02,location=loc,rotation=(math.pi/2,0,0),vertices=64); bpy.context.object.data.materials.append(w)
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.012,location=(x,y-.01,z),rotation=(math.pi/2,0,0),major_segments=64); bpy.context.object.data.materials.append(k)
    for i in range(1,13):
        a=math.pi/2-i*math.pi/6; text(str(i),(x+math.cos(a)*r*.78,y-.013,z+math.sin(a)*r*.78),r*.2,k)
    text('JUST KNOW IT',(x,y-.013,z-r*.36),r*.12,k)
    for mins,ln,wd in ((2.78*5,.5,.008),(47,.74,.005)):   # 2:47
        a=math.pi/2-mins*math.pi/30; o=box('hand',(x+math.cos(a)*r*ln/2,y-.016,z+math.sin(a)*r*ln/2),(r*ln,.002,wd),k,0); o.rotation_euler=(0,-a,0)
def world(c,s=1):
    w=bpy.data.worlds.new('w'); w.use_nodes=True; bpy.context.scene.world=w; n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); n.inputs[0].default_value=(*c,1); n.inputs[1].default_value=s
def palang(x,y,w=1.15,l=1.95,h=.52):
    """Old teak bed seen from its long side; (x,y) is the middle of the front edge."""
    wd=wood('teak'); 
    for sx in (-1,1):
        for yy in (y+.03,y+w-.03): lathe('leg',(x+sx*(l/2-.05),yy,0),[(0,0),(.03,0),(.036,.03),(.024,.06),(.042,.14),(.046,.19),(.026,.25),(.03,.28),(.045,.33),(.045,h+.1),(.03,h+.14),(.035,h+.17),(0,h+.2)],wd)
    for yy in (y,y+w): box('rail',(x,yy,h-.06),(l,.045,.15),wd,.008)
    for sx in (-1,1): box('erail',(x+sx*l/2,y+w/2,h-.06),(.045,w,.15),wd,.008)
    for i in range(12): box('slat',(x-l/2+.08+i*(l-.16)/11,y+w/2,h-.1),(.1,w,.02),wd,.003)
    text('JUST KNOW IT',(x,y-.0235,h-.06),.06,simple_mat('carve',(.012,.005,.002),.8))
    box('mattress',(x,y+w/2,h+.06),(l-.1,w-.05,.13),simple_mat('matt',(.3,.25,.2),.9),.04)
    sh=cloth_mat('sheet',(.28,.05,.04),(.7,.55,.3),scale=11); v=[];f=[];N=90
    for i in range(N):
        for j in range(8):
            u=i/(N-1); q=j/7; v.append((x-l/2+.04+u*(l-.08), y-.03-.012*math.sin(u*46)*(q)-.006*math.sin(u*17), h+.13-q*.17-.018*q*math.sin(u*9+1)))
    for i in range(N-1):
        for j in range(7): f.append([i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1])
    o=mesh_obj('sheetdrop',v,f,sh); set_rest(o,v); o.modifiers.new('s','SOLIDIFY').thickness=.003
def wada_room():
    """Bedroom: teal lime wash, teak, stone floor. Back wall at y=2, window light comes from the left."""
    wa=plaster('lime',(.035,.1,.095),(.075,.17,.155)); wd=wood('teakH',axis=0); wv=wood('teakV',axis=2)
    bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0)); bpy.context.object.data.materials.append(tiles('shahabad',(.05,.052,.05),(.075,.07,.06)))
    box('wall',(0,2.05,1.5),(8,.1,3),wa,0); box('wallL',(-2.3,0,1.5),(.1,6,3),wa,0); box('dado',(0,1.99,.45),(8,.04,.05),wd)
    for i in range(7): box('beam',(-2.4+i*.8,0.4,2.72),(.14,4,.16),wv)
    for sx in (-.42,.42): box('post',(1.25+sx,1.96,1.05),(.1,.12,2.1),wv)
    box('lintel',(1.25,1.95,2.12),(1.1,.16,.14),wd); 
    for sx in (-.19,.19):
        box('leaf',(1.25+sx,1.985,1.03),(.36,.05,2.05),wv)
        for z in (.35,.85,1.35,1.8): box('panel',(1.25+sx,1.955,z),(.25,.03,.36),wv,.012)
    box('bolt',(1.25,1.93,1.25),(.2,.02,.025),simple_mat('brass2',(.5,.3,.1),.35,1))

def picture(name):
    m,nt,b=node_mat('pic_'+name); t=img(nt,os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex',name+'.png')); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ'); L=nt.links.new
    L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],cb.inputs[0]); L(mp.outputs[2],cb.inputs[1]); L(cb.outputs[0],t.inputs[0]); L(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.45; return m
def toran(x0,x1,y,z,sag=.06,n=9):
    """Door garland: marigolds with mango leaves."""
    import random; rn=random.Random(2); mg=[simple_mat('mg1',(.85,.22,.01),.8),simple_mat('mg2',(.85,.42,.02),.8)]; lf=simple_mat('aam',(.03,.14,.025),.4); N=52; balls=([],[]); leaves=[]
    def zz(u): return z-sag*4*(u%1)*(1-u%1)
    for i in range(N):
        u=i/(N-1)*3; x=x0+(x1-x0)*u/3; balls[i%2].append((x,y-.015,zz(u) if u<3 else z))
    for k in range(n*2):
        u=(k+.5)/(n*2)*3; x=x0+(x1-x0)*u/3; zt=zz(u)-.008
        if k%2:
            for q in range(4): balls[q%2].append((x,y-.018,zt-.022*(q+1)))
        else:
            L=rn.uniform(.11,.13); a=rn.uniform(-.12,.12); pts=[(0,0),(.016,.25),(.02,.5),(.013,.78),(0,1)]
            V=[];F=[]
            for w,t in pts: V+=[Vector((x+math.sin(a)*L*t-w,y-.008-.01*t,zt-L*t)),Vector((x+math.sin(a)*L*t,y-.014-.014*t,zt-L*t)),Vector((x+math.sin(a)*L*t+w,y-.008-.01*t,zt-L*t))]
            for i in range(4): F+=[[i*3,i*3+1,i*3+4,i*3+3],[i*3+1,i*3+2,i*3+5,i*3+4]]
            leaves.append((V,F))
    mesh_obj('leaves',*merge(leaves),lf)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.0135); s=bpy.context.object; me=s.data; bpy.data.objects.remove(s)
    for v in me.vertices: v.co*=1+.16*math.sin(v.co.x*1900)*math.sin(v.co.y*1700+v.co.z*1500)
    for i in (0,1):
        m=me.copy(); m.materials.append(mg[i])
        for p in balls[i]: o=bpy.data.objects.new('mgold',m); o.location=p; o.rotation_euler=(rn.random()*6,rn.random()*6,0); bpy.context.collection.objects.link(o)
def niche(loc,e):
    """Arched wall niche (deoli) with a lit diya and a little brass bell."""
    x,y,z=loc; wd=wood('deoli',light=(.24,.1,.04)); W=.13; H=.2; path=[(-W,0)]+[(-W,H*.5)]+[(-W*math.cos(a),H*.5+W*math.sin(a)*1.1+(.02 if abs(a-math.pi/2)<.1 else 0)) for a in (math.pi*k/12 for k in range(1,12))]+[(W,H*.5),(W,0)]
    V=[Vector((x+px,y-.008,z+pz)) for px,pz in path]; mesh_obj('hollow',V,[list(range(len(V)))],plaster('nich',(.16,.07,.025),(.3,.14,.05)),False)
    mesh_obj('arch',*tube([Vector((x+px,y-.02,z+pz)) for px,pz in path],.014,8),wd); box('sill',(x,y-.07,z-.012),(W*2+.07,.16,.026),wd); br=simple_mat('bell',(.65,.38,.1),.25,1)
    mesh_obj('chain',*tube([(x,y-.045,z+.255),(x,y-.045,z+.19)],.0015,6),br); lathe('ghanti',(x,y-.045,z+.15),[(.024,0),(.021,.006),(.016,.022),(.012,.034),(.004,.042),(0,.043)],br); return diya((x,y-.08,z),e)
def lota(loc):
    br=simple_mat('lotab',(.62,.33,.1),.24,1); return lathe('lota',loc,[(0,0),(.034,0),(.036,.006),(.05,.022),(.06,.045),(.058,.066),(.042,.086),(.031,.098),(.031,.106),(.045,.12),(.047,.124),(.042,.124),(.028,.108),(.028,.09),(0,.08)],br,40)
def chappals(x,y,rot):
    """A pair of Kolhapuri chappals kicked off by the bed."""
    le=simple_mat('leather',(.2,.075,.025),.5); dk=simple_mat('leatherd',(.07,.02,.008),.45); rd=simple_mat('pompom',(.45,.02,.02),.8)
    for s in (-1,1):
        M=Matrix.Translation((x+s*.058,y+(.03 if s>0 else 0),0))@Matrix.Rotation(math.radians(rot*s*.8+6),4,'Z'); ol=[]
        for k in range(40):
            a=2*math.pi*k/40; yy=-.118*math.cos(a); wd=.043 if yy<0 else .034; ol.append(Vector((wd*math.sin(a)*(1+.1*math.cos(2*a)),yy,0)))
        n=len(ol); V=[M@(p+Vector((0,0,h))) for h in (0,.011) for p in ol]; mesh_obj('sole',V,[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],le,False)
        st=[]
        for q in (-.035,-.018,0): st.append(tube([M@Vector((.041*math.cos(a),q+.012*math.sin(a),.011+.034*math.sin(a))) for a in (math.pi*i/12 for i in range(13))],.0052,6))
        st.append(tube([M@Vector(p) for p in ((0,-.085,.011),(0,-.066,.028),(0,-.035,.045))],.0042,6)); mesh_obj('strap',*merge(st),dk); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.009,location=M@Vector((0,-.03,.052))); bpy.context.object.data.materials.append(rd)
def trunk(loc):
    """Painted steel trunk pushed to the back under the bed."""
    x,y,z=loc; g=simple_mat('trunk',(.02,.1,.07),.35,.4); e=simple_mat('trunke',(.3,.24,.12),.35,.9); box('trunk',(x,y,z+.15),(.8,.36,.3),g,.01)
    for sx in (-.4,.4): box('te',(x+sx,y-.18,z+.15),(.03,.012,.3),e,.003)
    box('tl',(x,y-.182,z+.24),(.8,.01,.014),e,.002); rd=simple_mat('tflower',(.5,.04,.03),.5)
    for cx in (-.2,.2):
        for k in range(6): a=math.pi*k/3; bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.022,location=(x+cx+math.cos(a)*.03,y-.181,z+.13+math.sin(a)*.03)); o=bpy.context.object; o.scale=(1,.1,1); o.data.materials.append(rd)
def samai(loc):
    """Tall standing brass lamp."""
    br=simple_mat('samai',(.68,.4,.11),.22,1); x,y,z=loc; lathe('samai',loc,[(0,0),(.05,0),(.05,.008),(.02,.02),(.009,.04),(.014,.055),(.008,.07),(.008,.16),(.014,.17),(.008,.185),(.008,.27),(.02,.285),(.045,.3),(.05,.308),(.045,.308),(.02,.296),(.006,.298),(.006,.34),(.011,.35),(.004,.37),(0,.385)],br,36)
    for a in (-2.5,-1.57,-.6): lathe('fl',(x+math.cos(a)*.04,y+math.sin(a)*.04,z+.308),[(0,0),(.005,.007),(.006,.013),(.003,.024),(0,.034)],simple_mat('flame2',(1,.5,.12),.5,emit=35))
    point((x,y-.09,z+.36),1.6,(1,.5,.18),.03)
