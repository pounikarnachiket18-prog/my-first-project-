"""Skeleton in the same clothes: bones placed on the character's own rig, procedural skull."""
from people import *
def bone_mat(): return mat('bone',(.56,.47,.33),.62,bump=.35,scale=90,var=.3)
def skull():
    """Signed-distance skull, metres; face -Y, origin at the skull base. Jaw slightly open."""
    from skimage.measure import marching_cubes
    h=.0016; X,Y,Z=np.meshgrid(np.arange(-.095,.095,h),np.arange(-.125,.115,h),np.arange(-.105,.155,h),indexing='ij')
    E=lambda c,r:(np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
    def smin(a,b,k): q=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-q)+a*q-k*q*(1-q)
    def cap(a,b,r0,r1=None):
        r1=r0 if r1 is None else r1; a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); return np.sqrt((X-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(r0+(r1-r0)*t)
    A=np.abs(X); s=E((0,.012,.072),(.072,.088,.070)); s=smin(s,E((0,-.045,.070),(.054,.040,.046)),.022); s=smin(s,E((0,-.062,.004),(.034,.034,.040)),.020)
    X0=X; X=A
    s=smin(s,cap((.016,-.084,.060),(.048,-.066,.058),.0085,.007),.012); s=smin(s,cap((.030,-.078,.012),(.058,-.045,.012),.012,.008),.014); s=np.minimum(s,cap((.056,-.050,.012),(.069,.010,.020),.0055)); s=smin(s,cap((.053,-.060,.056),(.056,-.052,.014),.0062),.008)
    j=cap((.0,-.078,-.066),(.030,-.058,-.062),.013,.011); j=smin(j,cap((.030,-.058,-.062),(.058,.000,-.046),.011,.010),.01); j=smin(j,cap((.058,.000,-.046),(.063,.008,.010),.010,.007),.01); s=np.minimum(s,j)
    cut=E((.030,-.086,.036),(.0205,.034,.0185)); s=-smin(-s,cut,.006); s=-smin(-s,E((.0,-.099,.010),(.0115,.030,.0165)),.004); s=-smin(-s,E((.066,-.022,.040),(.014,.030,.030)),.01)
    th=np.arctan2(X0,-(Y+.030)); rad=np.sqrt(X0**2*1.25+(Y+.030)**2); saw=np.abs(np.sin(th*17)); 
    for z0,sg in((-.030,1),(-.047,-1)): t=np.maximum(np.abs(rad-.060)-.0038*(.55+.45*saw**.5),np.abs(Z-z0)-.0072); t=np.maximum(t,(.16-saw)*.01); t=np.maximum(t,np.abs(th)-1.15); s=np.minimum(s,t)
    v,f,_,_=marching_cubes(s,0,spacing=(h,)*3); v+=(-.095,-.125,-.105); return v,f[:,::-1]
def skeletonize(P):
    """Hide the living body of Person P, sag the clothes, put bones on the rig."""
    bm_=bone_mat(); hid=('skin','eyes','eyebrows','eyelashes','hair'); 
    for o in P.arm.children:
        if o.name.startswith(hid): o.hide_render=o.hide_viewport=True
        elif o.name.startswith('outfit'):
            d=o.modifiers.new('sag','DISPLACE'); d.strength=-.030; d.mid_level=0; t=bpy.data.textures.new('sag','CLOUDS'); t.noise_scale=.10; w=o.modifiers.new('crumple','DISPLACE'); w.texture=t; w.strength=.035; w.mid_level=.5; w.texture_coords='LOCAL'; m=o.modifiers.new('sm','SMOOTH'); m.iterations=2; [o.modifiers.move(len(o.modifiers)-1,0) for _ in range(3)]
            for m in o.data.materials:   # ten years of dust
                nt=m.node_tree; b=bsdf(m); l=b.inputs['Base Color'].links[0].from_socket; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=(.20,.17,.13,1); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=8; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.7; r.inputs[3].default_value=.15; r.inputs[4].default_value=.75; nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(l,x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    bpy.context.view_layer.update(); MW=P.arm.matrix_world; B=P.arm.pose.bones; O=[]
    def bone(a,b,r,k=1.7):
        a,b=MW@V(a),MW@V(b); d=b-a; L=d.length
        if L<.004: return
        pr=[(0,0,0),(r*k*.8,L*.01,0),(r*k,L*.05,0),(r*1.1,L*.16,0),(r*.9,L*.5,0),(r*1.05,L*.84,0),(r*k*.95,L*.95,0),(r*k*.7,L*.99,0),(0,L,0)]; o=lathe(a,pr,[bm_],12); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V((0,0,1)).rotation_difference(d); O.append(o)
    for q in 'LR':
        h=lambda n:B[f'{n}.{q}'].head
        bone(h('upperarm01'),h('lowerarm01'),.011); w=h('wrist'); e=h('lowerarm01'); off=V((0,.011,0)); bone(e+off,w+off*.9,.0065); bone(e-off,w-off*.9,.0065); bone(h('upperleg01'),h('lowerleg01'),.014); bone(h('lowerleg01'),h('foot'),.012); bone(h('lowerleg01')+V((.018,.01,0)),h('foot')+V((.018,.01,0)),.006)
        for f in range(1,6):
            a=h(f'finger{f}-1'); f>1 and bone(w.lerp(a,.18),a.lerp(w,.04),.0042); pts=[a,h(f'finger{f}-2'),h(f'finger{f}-3'),B[f'finger{f}-3.{q}'].tail]; [bone(x.lerp(y,.04),y.lerp(x,.04),r_,1.55) for x,y,r_ in zip(pts,pts[1:],(.0040,.0034,.0028))]
            t=h(f'toe{f}-1'); bone(h('foot').lerp(t,.25),t,.0055); ks=(1,2) if f==1 else (1,2,3); [bone(B[f'toe{f}-{k}.{q}'].head,B[f'toe{f}-{k}.{q}'].tail,.0038,1.5) for k in ks]
        for i in range(8): a=w.lerp(h(f'finger{2+i%4}-1'),.10+.10*(i//4)); O.append(lathe(MW@a,[(0,-.006,0),(.006,-.002,0),(.0062,.002,0),(0,.006,0)],[bm_],8))
        O.append(lathe(MW@h('foot').lerp(h('toe3-1'),-.12),[(0,-.02,0),(.018,-.008,0),(.02,.006,0),(0,.02,0)],[bm_],10))
    n0,n1=B['spine01'].head,B['head'].head.lerp(B['head'].tail,.30)
    for i in range(13): a=n0.lerp(n1,i/12); O.append(lathe(MW@a,[(0,-.008,0),(.016,-.006,0),(.013,0,0),(.016,.006,0),(0,.008,0)],[bm_],10))
    v,f=skull(); k=obj(None); s=mesh(v.tolist(),[tuple(map(int,t)) for t in f],bm_,True,None,'skull'); M=s.modifiers.new('s','SMOOTH'); M.iterations=3; hb=B['head']; rest=P.arm.data.bones['head'].matrix_local; s.matrix_world=MW@hb.matrix@rest.inverted()@Matrix.Translation(P.arm.data.bones['head'].head_local+V((0,-.004,.012)))@Matrix.Scale(1.08,4); O.append(s)
    for o in O: bpy.context.view_layer.update(); mw=o.matrix_world.copy(); o.parent=P.root; o.matrix_world=mw
    return O
