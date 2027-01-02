"""Posing helpers. Everything works in the armature's own space: +Z up, character faces -Y, .L is +X."""
from chars import *
def upd(): bpy.context.view_layer.update()
def reset(ch):
    for p in ch['rig'].pose.bones: p.rotation_mode='QUATERNION'; p.rotation_quaternion=(1,0,0,0); p.location=(0,0,0)
def turn(ch, **deg):
    """turn(a, head=(x,y,z), spine01=...) in degrees; '.' in bone names written as '__'."""
    for b,(x,y,z) in deg.items(): rot(ch,b.replace('__','.'),x,y,z)
def _set(pb,R,head):
    pb.matrix=Matrix.Translation(head)@(R@pb.bone.matrix_local.to_3x3()).to_4x4(); upd()
def basis(f,n):
    f=f.normalized(); n=(n-f*n.dot(f)).normalized(); return Matrix((f,n,f.cross(n))).transposed()
def hand_rest(ch,s):
    B=ch['rig'].data.bones; w=B['wrist.'+s].head_local; f=B['finger3-1.'+s].head_local-w; a=B['finger2-1.'+s].head_local-B['finger5-1.'+s].head_local
    n=f.cross(a) if s=='L' else a.cross(f)
    return basis(f,n if n.dot(Vector((-1 if s=='L' else 1,0,-.4)))>0 else -n)
def arm(ch,s,target,pole,fingers=None,palm=None):
    """Two-bone IK: put the wrist on target with the elbow towards pole; fingers/palm orient the hand."""
    r=ch['rig']; P=r.pose.bones; B=r.data.bones; upd(); target=Vector(target)
    S=P['upperarm01.'+s].head.copy(); s0,e0,w0=(B[n+s].head_local for n in ('upperarm01.','lowerarm01.','wrist.')); u0=e0-s0; f0=w0-e0
    d=target-S; L=min(d.length,(u0.length+f0.length)*.995); dn=d.normalized(); a=(u0.length**2-f0.length**2+L*L)/(2*L); hgt=max(u0.length**2-a*a,0)**.5
    p=Vector(pole); p=(p-dn*p.dot(dn)).normalized(); E=S+dn*a+p*hgt; W=S+dn*L
    R1=u0.rotation_difference(E-S).to_matrix(); _set(P['upperarm01.'+s],R1,S)
    fd=R1@f0; R2=fd.rotation_difference(W-E).to_matrix()@R1; _set(P['lowerarm01.'+s],R2,P['lowerarm01.'+s].head.copy())
    if fingers is not None:
        RH=basis(Vector(fingers),Vector(palm))@hand_rest(ch,s).transposed(); ax=(W-E).normalized(); q=(RH@R2.transposed()).to_quaternion(); tw=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
        _set(P['lowerarm02.'+s],Matrix.Rotation(tw*.55,3,ax)@R2,P['lowerarm02.'+s].head.copy()); _set(P['wrist.'+s],RH,P['wrist.'+s].head.copy())
def curl(ch,s,amts,thumb=10):
    """Bend fingers towards the palm; amts = degrees per joint for index..little."""
    H=hand_rest(ch,s); f,n=H.col[0],H.col[1]; ax=f.cross(n)
    for k in range(4):
        for j in (1,2,3):
            pb=ch['rig'].pose.bones[f'finger{k+2}-{j}.{s}']; rest=pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion=(rest.inverted()@Matrix.Rotation(math.radians(amts[k]*(1.1 if j<3 else .8)),3,ax)@rest).to_quaternion()
    for j in (2,3):
        pb=ch['rig'].pose.bones[f'finger1-{j}.{s}']; rest=pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion=(rest.inverted()@Matrix.Rotation(math.radians(thumb),3,ax)@rest).to_quaternion()
def attach(ch,bone,ob,rest):
    """Carry ob along with a bone, given ob's matrix in the rest pose."""
    upd(); pb=ch['rig'].pose.bones[bone]; ob.matrix_world=ch['rig'].matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rest
def eyes(ch,yaw=0,pitch=0):
    for s in 'LR': rot(ch,'eye.'+s,pitch,0,yaw)
def blink(t,times,d=.16):
    return max([max(0,1-abs(t-k)/(d/2)) for k in times]+[0])
def talk(t,words):
    """Mouth opening from word timings [(start,end,syllables)]; swapped for the voice's loudness once there is a recording."""
    for a,b,n in words:
        if a<=t<=b: f=(t-a)/(b-a); return abs(math.sin(math.pi*n*f))**.8*(.75+.25*math.sin(7*f+a*5))
    return 0.
def voice(name,start):
    """Mouth opening per 1/24 s measured from a recording's loudness (voice/<name>.json)."""
    import json; e=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice',name+'.json')))
    def f(t):
        x=(t-start)*24; i=int(x//1); return 0. if x<0 or i+1>=len(e) else e[i]+(e[i+1]-e[i])*(x-i)
    return f
def ease(t,a,b):
    f=min(1,max(0,(t-a)/(b-a))); return f*f*(3-2*f)
def express(ch,mouth=0,blinkv=0,fear=0,wide=0,frown=0,smile=0,part=0):
    face(ch,mouth_open=.27*mouth,mouth_parling=.5*mouth+part,mouth_part_later=.2*mouth,mouth_corner_puller=smile,mouth_depression=.25*fear,eye_left_closure=blinkv,eye_right_closure=blinkv,
      eye_left_opened_up=wide*(1-blinkv),eye_right_opened_up=wide*(1-blinkv),eyebrows_left_inner_up=fear,eyebrows_right_inner_up=fear,eyebrows_left_up=fear*.3,eyebrows_right_up=fear*.3,eyebrows_left_down=frown,eyebrows_right_down=frown)
# ---------- hands that really hold things
def sdf_box(M,half):
    """Distance to a box with world/armature matrix M and half sizes."""
    I=np.array(M.inverted()); h=np.array(half)
    def f(P): q=np.abs(P@I[:3,:3].T+I[:3,3])-h; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)
    return f
def sdf_rod(a,b,r):
    a,b=np.array(a),np.array(b); d=b-a; L=d@d
    def f(P): t=np.clip((P-a)@d/L,0,1)[:,None]; return np.linalg.norm(P-a-t*d,axis=1)-r
    return f
def sdf_plane(p,n):
    p,n=np.array(p),np.array(n); return lambda P:(P-p)@n
def union(*fs): return lambda P: np.min([f(P) for f in fs],axis=0)
FR={1:.0095,2:.0078,3:.0082,4:.0076,5:.0066}
def grip(ch,s,sdf,limits=((72,88,52),(74,90,54),(76,92,56),(78,94,58)),thumb=(30,34,40),opp=18,spread=(5,1,-3,-8),loose=(0,0,0,0)):
    """Close every finger joint by joint until its skin meets the object, so no two fingers bend alike.
    Solved once per shot, then held, so the fingers stay still on the object."""
    key='grip'+s
    if key in ch:
        for n,q in ch[key].items(): ch['rig'].pose.bones[n].rotation_quaternion=q
        return upd()
    ch[key]={}
    upd(); r=ch['rig']; B=r.data.bones; P=r.pose.bones; H=hand_rest(ch,s); n=H.col[1]; W=P['wrist.'+s].matrix@B['wrist.'+s].matrix_local.inverted()
    sg=1 if s=='L' else -1
    for k in (2,3,4,5,1):
        nm=[f'finger{k}-{j}.{s}' for j in (1,2,3)]; hd=[B[x].head_local for x in nm]; tip=B[nm[2]].tail_local; d=(tip-hd[0]).normalized(); ax=d.cross(n).normalized(); lim=thumb if k==1 else limits[k-2]; lim=[l*(1-(loose[k-2] if k>1 else 0)) for l in lim]
        nodes=hd+[tip]; D=W.copy(); rad=FR[k]
        for j in range(3):
            pre=Matrix()
            if j==0: pre=Matrix.Rotation(math.radians(opp),4,(hd[1]-hd[0]).normalized()*-sg) if k==1 else Matrix.Rotation(math.radians(spread[k-2]*sg),4,n)
            pts=np.array([nodes[i].lerp(nodes[i+1],u) for i in range(j,3) for u in (.35,.7,1.)]); last=None
            for a in range(-8 if j==0 else 4,int(lim[j])+1,4):
                R=Matrix.Rotation(math.radians(a),4,ax)@pre; X=D@Matrix.Translation(hd[j])@R@Matrix.Translation(-hd[j]); N=np.array(X); q=pts@N[:3,:3].T+N[:3,3]
                if last is not None and sdf(q).min()<rad: break
                last=(R,X)
            R,X=last; D=X; pb=P[nm[j]]; rest=pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion=(rest.inverted()@R.to_3x3()@rest).to_quaternion(); ch[key][nm[j]]=pb.rotation_quaternion.copy()
    upd()
def elbow(ch,s,target,out=.06,drop=2.5,fwd=.12):
    """Most natural elbow direction for a raised hand: hanging low, a little outside the shoulder, not poking at the camera."""
    upd(); B=ch['rig'].data.bones; sg=1 if s=='L' else -1; S=ch['rig'].pose.bones['upperarm01.'+s].head.copy(); u=(B['lowerarm01.'+s].head_local-B['upperarm01.'+s].head_local).length; f=(B['wrist.'+s].head_local-B['lowerarm01.'+s].head_local).length
    d=Vector(target)-S; L=min(d.length,(u+f)*.995); n=d.normalized(); a=(u*u-f*f+L*L)/(2*L); h=max(u*u-a*a,0)**.5; e1=n.orthogonal().normalized(); e2=n.cross(e1); best=None
    for k in range(1440):
        v=e1*math.cos(k*math.pi/720)+e2*math.sin(k*math.pi/720); E=S+n*a+v*h; c=drop*E.z+1.6*abs(E.x-S.x-sg*out)+.9*max(0,S.y-fwd-E.y)+2*max(0,E.y-S.y)
        if best is None or c<best[0]: best=(c,v)
    return best[1]
def leg(ch,s,ankle,pole=(0,-1,0),pitch=0,yaw=0):
    """Two-bone IK for a leg; pitch>0 points the toes down."""
    r=ch['rig']; P=r.pose.bones; B=r.data.bones; upd(); S=P['upperleg01.'+s].head.copy(); s0,e0,w0=(B[n+s].head_local for n in ('upperleg01.','lowerleg01.','foot.')); u0=e0-s0; f0=w0-e0; d=Vector(ankle)-S; L=min(d.length,(u0.length+f0.length)*.998); dn=d.normalized(); a=(u0.length**2-f0.length**2+L*L)/(2*L); h=max(u0.length**2-a*a,0)**.5
    p=Vector(pole); p=(p-dn*p.dot(dn)).normalized(); E=S+dn*a+p*h; W=S+dn*L; R1=u0.rotation_difference(E-S).to_matrix(); _set(P['upperleg01.'+s],R1,S); fd=R1@f0; R2=fd.rotation_difference(W-E).to_matrix()@R1; _set(P['lowerleg01.'+s],R2,P['lowerleg01.'+s].head.copy())
    _set(P['foot.'+s],Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'X'),P['foot.'+s].head.copy())
def ankle_rest(ch,s): return ch['rig'].data.bones['foot.'+s].head_local.copy()
