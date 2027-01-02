"""Shot-for-shot rebuild of the reference with new characters, 24 fps. ref_shots.py ID OUT [--still n..] [--frames a b] [--pct] [--samples]"""
import argparse; from ref_sets import *
S={}; LAST=[None]
def shot(i,n):
    def d(f): S[i]=(n,f); return f
    return d
FALL=dict(armL=((.75,-.35,.60),(.45,-.35,.85)),armR=((-.50,-.55,.55),(-.15,-.75,.65)),legL=((.08,-.12,-1),(.02,.25,-1),(.1,-1,-.7)),legR=((-.05,-.42,-1),(-.02,.55,-1),(-.1,-1,-.7)),neck=(-10,0,0),curl=.25,jaw=12)
def larry(**k): return cast('larry')
@shot('A1',33)
def a1():
    sky((.012,.016,.025),1); cooler_outside(); wall(-1.5); top_clutter(); floor(); L=cast('larry'); L.pose(**FALL); c=camera()
    light('SPOT',(-2.2,-.6,7.2),900,(.72,.84,1),.25,(.1,2.2,3.6)).data.spot_size=1.1; light('AREA',(.2,1.9,.7),22,(1,.55,.22),.3,(.3,1.9,3)); light('AREA',(-2,-1.5,5.5),25,(.6,.75,1),1,(0,1,3.7))
    def fr(f):
        t=f/24; z=4.95-.35*t-2.1*t*t; a=-132-52*ss(0,.7,t); L.root.location=(.22+.30*(1-ss(0,.5,t)),2.0-.15*t,z+.25); L.root.rotation_euler=(0,math.radians(a),math.radians(18*(1-ss(0,.6,t))))
        L.root.location+=V((math.sin(math.radians(a))*-.1,0,0)); u=ss(0,1.3,t); aim(c,V((-.42,.10,5.45)).lerp(V((-.10,.55,5.25)),u),V((.02,2.0,4.15)).lerp(V((.10,1.75,2.6)),u),27,(.2,1.9,max(z,2)),5.6,roll=7)
    return fr
@shot('A2',78)
def a2():
    sky((.010,.013,.02),1); cooler_outside(); wall(-.9); floor(); L=cast('larry'); LAST[0]=L; L.pose(armL=((.30,-.50,.30),(.10,-.55,.85),(0,-.4,.9)),armR=((-.10,-.45,.70),(.05,-.55,.85),(0,-.9,.35)),legL=((.06,-.10,-1),(.02,.22,-1),(.1,-1,-.6)),legR=((-.02,-.30,-1),(-.02,.45,-1),(-.1,-1,-.6)),neck=(8,0,0),curl=.25,jaw=17); c=camera()
    light('AREA',(.22,1.5,5.6),150,(.62,.80,1),.45,(.22,1.2,0)); w=light('AREA',(-.10,.30,.72),9,(1,.55,.24),.28,(.25,-.1,.35)); light('AREA',(.12,-.72,.75),5.5,(1,.72,.48),.25,(.22,.3,.45)); light('AREA',(.02,3.2,1.4),16,(.55,.75,1),.3,(.3,1,1.2))
    def fr(f):
        t=f/24; u=min(t/.62,1); z=6.4-(6.4-1.93)*u*u+(0 if u<1 else .05*math.exp(-(t-.62)*7)*math.sin((t-.62)*26)); L.root.location=(.215,.42,z); L.root.rotation_euler=(0,math.radians(180+2.0*math.sin(t*1.6)*(u>=1)),math.radians(4))
        k=ss(.5,3.25,t); sh=.012*math.exp(-abs(t-.66)*9)*math.sin(f*2.4) if t>.6 else 0; aim(c,V((.20,-1.02,.30+sh)).lerp(V((.235,-.80,.27)),k),V((.21,.42,1.02)).lerp(V((.21,.42,.66)),k),25,(.215,.25,.42 if t>.45 else 1.5),4,roll=-3)
    return fr
@shot('A3',46)
def a3():
    sky((.008,.014,.032),1); cooler_outside(False); wall(.0); floor(); cooler_inside(); racks(); L=cast('larry'); L.pose(armL=((.30,-.50,.30),(.10,-.55,.85),(0,-.4,.9)),armR=((-.10,-.45,.70),(.05,-.55,.85),(0,-.9,.35)),legL=((.06,-.10,-1),(.02,.12,-1),(.1,-1,-.6)),legR=((-.06,-.12,-1),(-.02,.2,-1),(-.1,-1,-.6)),neck=(8,0,0),curl=.25); L.root.location=(.22,.35,1.93); L.root.rotation_euler=(0,math.pi,0)
    a=cast('staff').place((-2.05,.42,H-.36),12); b=cast('shopA').place((-1.05,.42,H-.36),-14); c=camera()
    light('AREA',(-1.2,-2.6,6.4),150,(1,.90,.78),1.2,(-1.5,.3,H+.4)); light('AREA',(.9,-1.8,5.9),32,(.85,.90,1),.5,(.3,.6,2.2)); light('AREA',(.35,-1.3,1.2),7,(.85,.9,1),.4,(.22,.4,.9))
    def fr(f):
        t=f/24; a.pose(armR=((-.25,-.35,-1),(.30,-.9,.12+.10*math.sin(t*3))),armL=((.22,-.3,-1),(-.25,-.9,-.05)),neck=(4,0,24+3*math.sin(t*2)),spine=8,**SIT); b.pose(armR=((-.22,-.35,-1),(.1,-.85,.35+.15*math.sin(t*4+1))),armL=((.25,-.35,-1),(-.1,-.9,.15+.1*math.sin(t*4))),neck=(2,3*math.sin(t*2.4),-22),spine=6,**SIT)
        u=ss(-.25,1.15,t); aim(c,V((-.25,-3.1,1.45)).lerp(V((-.55,-8.0,2.45)),u),V((-.15,.3,1.5)).lerp(V((-1.05,.3,1.95)),u),38,None)
    return fr
@shot('Z1',72)
def z1():
    """Ending: same frame as the hook, ten years later. Only the skeleton is left."""
    from skeleton import skeletonize
    fr=a2(); c=bpy.context.scene.camera; L=next(o for o in bpy.data.objects if o.name=='larry'); P=LAST[0]; fr(77); P.pose(armL=((.30,-.50,.30),(.10,-.55,.85),(0,-.4,.9)),armR=((.06,-.52,.66),(.10,-.50,.85),(.05,-.6,.8)),legL=((.06,-.10,-1),(.02,.22,-1),(.1,-1,-.6)),legR=((-.02,-.30,-1),(-.02,.45,-1),(-.1,-1,-.6)),neck=(2,7,10),curl=.3); bpy.context.view_layer.update(); skeletonize(P); light('AREA',(.10,-.62,.20),2.2,(.75,.85,1),.3,(.21,.3,.35))
    def g(f): u=ss(0,70,f); aim(c,V((.235,-.72,.25)).lerp(V((.235,-.95,.36)),u),V((.21,.42,.42)).lerp(V((.21,.42,.72)),u),25,(.215,.25,.40),4,roll=-3)
    return g
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('id'); p.add_argument('out'); p.add_argument('--still',type=int,nargs='*'); p.add_argument('--frames',type=int,nargs=2); p.add_argument('--pct',type=int,default=75); p.add_argument('--samples',type=int,default=24); p.add_argument('--step',type=int,default=1); a=p.parse_args(); reset(); n,f=S[a.id]; fr=f(); setup(samples=a.samples,pct=a.pct); os.makedirs(a.out,exist_ok=True); sc=bpy.context.scene
    for i in (a.still if a.still is not None else range(*(a.frames or (0,n)),a.step)):
        q=f'{a.out}/{a.id}_{i:04d}.png'
        if a.still is None and os.path.exists(q): continue
        fr(i); sc.cycles.seed=i; sc.render.filepath=q; bpy.ops.render.render(write_still=True)
