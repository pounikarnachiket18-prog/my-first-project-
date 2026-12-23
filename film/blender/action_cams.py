"""Action-movie camera overrides for the reel. fn(f,t,x) -> (lens, pos, target, roll). x: z0 = ground/base height, m = tracked missile."""
import math
from mathutils import Vector as V
from core import smooth
L=lambda a,b,u: V(a).lerp(V(b),max(0,min(1,u)))
E=lambda a,b,u: L(a,b,smooth(0,1,u))
mix=lambda a,b,u: a+(b-a)*max(0,min(1,u))
def hand(f,a=.02): return V((a*math.sin(f*.9)+a*.6*math.sin(f*2.1+1),a*.8*math.sin(f*1.1+2),a*math.sin(f*.8+4)+a*.5*math.sin(f*2.6)))
def d7(f,t,x):
    s=f/24+.65; X=-330+62*s+5.5*s*s; rot=11.5*smooth(1.,2.,s); h=0 if s<1.75 else 3.6*(s-1.75)**2; z=2.05+2*math.sin(math.radians(rot))*.95+h; q=smooth(.1,.95,t)
    return 24,V((X+mix(-20,3,q),mix(-3.2,-15,q),mix(.9,1.6,q)))+hand(f,.05),V((X+mix(2,1,q),0,z+mix(.2,.6,q))),mix(-7,9,q)
def d5(f,t,x): X=-26+9*f/24; return 26,V((8.8,92.0,.38))+hand(f,.012),V((X+7,95,2.7)),6
def d6(f,t,x): s=f/24; X=-620+46*s+9*s*s; return 22,V((X+2.6,-3.1,.32))+hand(f,.03),V((X-1.4,0,1.0)),mix(-3,6,t)
def b5(f,t,x): X=-250+210*t; return 26,V((-72,-3.4,-3.6))+hand(f,.03),V((min(X,-92),0,.6)),mix(-10,8,t)
def e4(f,t,x): s=f/24; X=x['m'].x; z=x['m'].z; return 20,V((X-10.5+2*t,-2.3,z+1.9))+hand(f,.05),V((X+7,0,z-.2)),10*math.sin(s*3)
def c3(f,t,x):
    q=smooth(.05,.55,t); a=math.radians(mix(-4,-50,q)-13*t); R=mix(17,7.3,smooth(0,.6,t))-.7*t; return 33,V((R*math.cos(a)+mix(.2,1.0,q),R*math.sin(a),mix(-.4,-1.55,q)+.5*t))+hand(f,.008),V((mix(.25,1.55,q),0,.1)),mix(-14,7,q)
def f2(f,t,x): s=f/24; return 19,V((3.4+1.2*s,-7.6,x['z0']-.85))+hand(f,.04),V((-1.8+3.0*s,-1,x['z0']+2.3)),mix(9,4,t)
def g3(f,t,x): return 19,V((8.5,-14.5,.5))+hand(f,.02+.06*smooth(26,30,f)),V((0,0,8)).lerp(x['m'],smooth(10,40,f)*.95),mix(-9,6,t)
def g5(f,t,x): return 20,V((-7.5,-9.5,x['z0']-.95))+hand(f,.02+.09*smooth(8,12,f)),V((0,0,x['z0']+2.6)).lerp(x['m'],smooth(12,34,f)*.9),mix(8,-6,t)
A=dict(
A2=lambda f,t,x:(20,E((-5.6,1.1,1.1),(-1.3,.75,1.9),t),V((12,0,3.6)),mix(-10,3,t)),
A4=lambda f,t,x:(44,L((1.7,2.75,1.02),(1.5,2.5,1.1),t),V((.45,1.5,1.2)),-9),
A5=lambda f,t,x:(20,E((-1.4,-3.2,.7),(-6.4,-.8,6.2),t),L((8,-.5,2.6),(9,0,2.6),t),mix(12,0,t)),
B3=lambda f,t,x:(62,V((0,0,2))+hand(f,.03),V((0,.52,.85)).normalized()*430+V((0,-8+16*t,0)),mix(16,-4,t)),
B5=b5,
B6=lambda f,t,x:(19,L((8.2,-15.2,.4),(7.0,-16.2,.6),t),L((14,-9.5,3.6),(14.5,-9,5.6),t),mix(-10,-3,t)),
B7=lambda f,t,x:(26,E((-47,7,8),(-33,-6,2.5),t)+hand(f,.05),V((9,0,.4)),mix(14,-12,t)),
C1=lambda f,t,x:(21,E((-3.6,-1.1,1.75),(-1.2,-.3,1.6),t),V((12,0,3.3)),mix(13,-5,t)),
C3=c3,
C4=lambda f,t,x:(30,E((4.3,-2.6,.75),(-1.9,-3.1,1.7),t)+hand(f,.006),E((1.9,0,.0),(-.7,0,.2),t),mix(-9,8,t)),
D4=lambda f,t,x:(24,E((27.3,209.8,.55),(26.1,208.6,.9),t)+hand(f,.012),V((23.9,202,3.0)),mix(9,3,t)),
D2=lambda f,t,x:(20,E((27.4,177.4,.5),(26.2,178.9,.85),t)+hand(f,.006),V((24,186,2.7)),mix(-11,-4,t)),
D3=lambda f,t,x:(18,E((23.5,200.4,.28),(23.8,198.9,.4),t)+hand(f,.012),V((24.1,205,2.0)),mix(6,0,t)),
D5=d5,D6=d6,D7=d7,
D8=lambda f,t,x:(None,None,None,mix(-6,14,t)),
E1=lambda f,t,x:(20,E((16,-6,-2.6),(3,-12.5,4.2),t)+hand(f,.03),V((-1,3,.6)),mix(16,-12,t)),
E5=lambda f,t,x:(22,E((-26,-104,x['z0']-24),(-18,-90,x['z0']-21),t)+hand(f,.06),V((-2,0,x['z0']-8)),mix(-6,4,t)),
E4b=lambda f,t,x:(20,E((-1.2,-43.2,x['z0']-.45),(-1.6,-45.6,x['z0']-.2),t)+hand(f,.05),V((-1.6,-26,x['z0']+5.0)),mix(9,-4,t)),
E6=lambda f,t,x:(20,E((-92,-88,x['z0']-22),(-66,-74,x['z0']-12),t),V((0,0,x['z0']-10)),mix(-12,-3,t)),
F1=lambda f,t,x:(28,V((3,-2,398.6))+hand(f,.08),V((40,0,402)),mix(-12,8,t)),
F2=f2,
F3=lambda f,t,x:(25,E((-3.6,-1.1,1.75),(-1.4,-.5,1.5),t),V((12,0,3.3)),mix(-14,6,t)),
F4=lambda f,t,x:(31,E((-640,-90,175),(-450,-70,140),t),V((900,40,470)),mix(-9,6,t)),
G1=lambda f,t,x:(18,E((9.5,-10.,.42),(7.6,-11.2,.55),t)+hand(f,.008),V((-.5,1,6.3)),mix(-11,-3,t)),
G2=lambda f,t,x:(19,L((-24.5,-7.2,.5),(-25.6,-8.2,.7),t),V((-33.6,1,6.)),9),
G3=g3,
G4=lambda f,t,x:(18,E((8.2,-6.4,x['z0']-.35),(6.6,-7.8,x['z0']),t),V((0,0,x['z0']+3.4)),mix(-10,-2,t)),
G5=g5,
G6=lambda f,t,x:(52,None,V((1000,60,1010)),mix(-10,6,t)),
H1=lambda f,t,x:(20,E((4.5,-24,.6),(1.5,-21.5,.8),t)+hand(f,.008),V((-5,-8,5.6)),-9),
H2=lambda f,t,x:(19,L((11,-37,.7),(8.5,-34.5,.9),t)+hand(f,.05),V((0,0,16)),mix(-7,5,t)),
H3=lambda f,t,x:(19,E((8,-25,.45),(4,-21,.7),t)+hand(f,.02),V((-4,0,8.2)),mix(9,0,t)),
E2=lambda f,t,x:(None,None,None,mix(10,-7,t)),
E3=lambda f,t,x:(21,E((9.5,-2.3,-1.2),(-11,-2.6,1.5),t)+hand(f,.03),V((-.4,0,0)),mix(-14,10,t)),
E4=e4,
I1=lambda f,t,x:(22,E((-300,-60,80),(-90,100,20),t),V((10,225,10)),mix(-18,4,t)),
I2=lambda f,t,x:(20,L((-22,132,2.2),(-15,142,2.6),t)+hand(f,.08),V((2,226,40)),mix(-5,5,t)),
I3=lambda f,t,x:(22,E((-46,80,3),(-120,0,72),t),V((4,216,66)),mix(6,0,t)))
A['F3b']=lambda f,t,x:(24,E((-1.2,1.3,1.5),(-3.4,.5,2.3),t),V((12,0,3.0)),mix(9,-3,t))
