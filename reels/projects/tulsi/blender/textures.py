"""Draws the hand-made Indian artwork: mehndi, a Warli painting."""
import math,random,os
from PIL import Image,ImageDraw
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
def mehndi():
    S=2048;im=Image.new('L',(S,S),0);d=ImageDraw.Draw(im)
    def dot(x,y,r):d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    def petal(x,y,a,l,w):
        p=[(x+math.cos(a)*l*t-math.sin(a)*w*math.sin(math.pi*t)*s,y+math.sin(a)*l*t+math.cos(a)*w*math.sin(math.pi*t)*s) for s in (1,-1) for t in ([i/12 for i in range(13)] if s==1 else [1-i/12 for i in range(13)])];d.line(p+[p[0]],fill=255,width=9);d.line([(x+math.cos(a)*l*.25,y+math.sin(a)*l*.25),(x+math.cos(a)*l*.72,y+math.sin(a)*l*.72)],fill=255,width=8)
    def man(cx,cy,R):
        dot(cx,cy,R*.13)
        for r in (.22,.52,1.):d.ellipse((cx-R*r,cy-R*r*1.0,cx+R*r,cy+R*r*1.0),outline=255,width=10)
        for k in range(8):petal(cx+math.cos(k*math.pi/4)*R*.22,cy+math.sin(k*math.pi/4)*R*.22,k*math.pi/4,R*.3,R*.09)
        for k in range(16):petal(cx+math.cos(k*math.pi/8)*R*.54,cy+math.sin(k*math.pi/8)*R*.54,k*math.pi/8,R*.45,R*.085);dot(cx+math.cos((k+.5)*math.pi/8)*R*1.1,cy+math.sin((k+.5)*math.pi/8)*R*1.1,R*.045)
    for x in (40,70,300,330):d.line((x,0,x,S),fill=255,width=12)
    for y in range(0,S,90):d.line([(90,y),(185,y+45),(90,y+90)],fill=255,width=10);d.line([(285,y),(190,y+45),(285,y+90)],fill=255,width=10);dot(120,y+45,12);dot(250,y+45,12);dot(365,y+45,14)
    man(760,1024,300)
    for s in (-1,1):
        for i in range(7):petal(470+i*95,1024+s*(430+30*math.sin(i)),s*.9 if i%2 else -s*.3,110,26)
    for x in range(1130,1960,118):
        d.line((x,0,x,S),fill=255,width=13);d.line((x+24,0,x+24,S),fill=255,width=7)
        for y in range(0,S,52):dot(x+70,y+(26 if (x//118)%2 else 0),12)
    d.rectangle((1900,0,2048,S),fill=255);im.save(D+'/mehndi.png')
def warli():
    W,H=850,1100;im=Image.new('RGB',(W,H),(104,42,22));d=ImageDraw.Draw(im);rn=random.Random(1);w=(236,224,200)
    for _ in range(9000):x,y=rn.random()*W,rn.random()*H;c=rn.randint(-9,9);d.point((x,y),fill=(104+c,42+c,22+c))
    def man(x,y,s,a=0,sk=False):
        def P(u,v):return(x+s*(u*math.cos(a)-v*math.sin(a)),y+s*(u*math.sin(a)+v*math.cos(a)))
        d.polygon([P(-.45,-1),P(.45,-1),P(0,0)],fill=w);d.polygon([P(-.4,.8),P(.4,.8),P(0,0)],fill=w);c=P(0,-1.35);r=s*.24;d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=w)
        for q in ((-.45,-1,-1,-.5),(.45,-1,1,-.5),(-.3,.8,-.5,1.7),(.3,.8,.45,1.7)):d.line([P(*q[:2]),P(*q[2:])],fill=w,width=max(3,int(s*.11)))
    for k in range(21):a=k*.42;r=62+k*9.6;man(425+r*math.cos(a),560+r*math.sin(a),27,a+math.pi/2)
    man(425,560,34)
    for hx in (165,690):
        d.polygon([(hx-95,250),(hx,140),(hx+95,250)],outline=w,width=7);d.rectangle((hx-70,250,hx+70,350),outline=w,width=7)
        for i in range(-60,70,18):d.line((hx+i,250,hx+i*.2,160),fill=w,width=3)
        for i in range(-54,60,18):d.line((hx+i,255,hx+i,345),fill=w,width=3)
    d.ellipse((385,110,465,190),outline=w,width=7)
    for k in range(16):a=k*math.pi/8;d.line((425+48*math.cos(a),150+48*math.sin(a),425+66*math.cos(a),150+66*math.sin(a)),fill=w,width=5)
    for tx in (110,425,740):
        d.line((tx,1030,tx,880),fill=w,width=8)
        for i in range(8):
            for s in (-1,1):d.line((tx,890+i*14,tx+s*(58-i*4),862+i*14),fill=w,width=4)
    for b in (28,):
        d.rectangle((b,b,W-b,H-b),outline=w,width=6);d.rectangle((b+30,b+30,W-b-30,H-b-30),outline=w,width=4)
        for x in range(b+8,W-b-20,26):
            for y in (b+4,H-b-30):d.polygon([(x,y+24),(x+12,y+2),(x+24,y+24)],fill=w)
    im.save(D+'/warli.png')
if __name__=='__main__':mehndi();warli()
