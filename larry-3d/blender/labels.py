"""Fictional product packaging, drawn with PIL. -> tex/*.png"""
import os,random,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.abspath(__file__)); O=R+'/../tex/'; os.makedirs(O,exist_ok=True); F=lambda s:ImageFont.truetype(R+'/../fonts/NotoSans-Bold.ttf',s)
def fit(d,t,x,y,w,c,mx=90,st=None):
    s=mx
    while d.textlength(t,font=F(s))>w and s>8: s-=2
    d.text((x,y),t,font=F(s),fill=c,anchor='mm',stroke_width=3 if st else 0,stroke_fill=st); return s
def pack(n,w,h,bg,ac,name,sub,kind,seed):
    r=random.Random(seed); im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    for i in range(h): k=.82+.3*(1-i/h); d.line((0,i,w,i),tuple(min(255,int(c*k)) for c in bg))
    st=seed%4; cx=w/2
    if st==0: d.ellipse((-w*.2,h*.42,w*1.2,h*1.3),fill=ac)
    elif st==1: d.polygon([(0,h*.5),(w,h*.34),(w,h*.8),(0,h*.94)],fill=ac)
    elif st==2: d.rectangle((0,h*.08,w,h*.40),fill=ac)
    else: [d.polygon([(cx,h*.62),(cx+w*math.cos(a),h*.62+w*math.sin(a)),(cx+w*math.cos(a+.2),h*.62+w*math.sin(a+.2))],fill=ac) for a in [j*math.pi/8 for j in range(16)]]
    col={'bowl':(246,240,225),'fruit':(210,40,35),'bean':(110,55,30),'leaf':(60,140,50),'milk':(250,250,250)}[kind]; x0,y0,q=cx,h*.67,w*.30
    if kind=='bowl':
        d.ellipse((x0-q,y0-q*.35,x0+q,y0+q*.35),fill=(250,250,248)); d.pieslice((x0-q,y0-q*.9,x0+q,y0+q*.9),0,180,fill=(225,228,235)); [d.ellipse((x-9,y-7,x+9,y+7),fill=(214+r.randint(-20,20),150+r.randint(-20,20),60)) for x,y in[(x0+r.uniform(-.8,.8)*q,y0+r.uniform(-.2,.2)*q) for _ in range(45)]]
    else:
        for _ in range(7): x,y=x0+r.uniform(-.6,.6)*q,y0+r.uniform(-.6,.6)*q; e=q*.38; d.ellipse((x-e,y-e*(.6 if kind in('bean','leaf') else 1),x+e,y+e*(.6 if kind in('bean','leaf') else 1)),fill=tuple(max(0,min(255,c+r.randint(-22,22))) for c in col)); d.ellipse((x-e*.5,y-e*.5,x-e*.15,y-e*.2),fill=(255,255,255) if kind=='fruit' else col)
    fit(d,name,cx,h*.24,w*.88,(255,255,255),int(h*.2),(30,20,20)); fit(d,sub,cx,h*.40,w*.7,(255,255,255) if sum(bg)<420 or st==2 else (40,30,30),int(h*.07)); fit(d,'NET WT %d OZ'%r.choice((8,12,16,18,24)),cx,h*.95,w*.5,(255,255,255) if sum(ac if st!=2 else bg)<420 else (40,40,40),int(h*.035)); im.save(O+n+'.png')
B=[((196,30,38),(250,196,40)),((28,78,160),(240,240,245)),((245,178,30),(200,50,30)),((35,125,62),(245,225,90)),((118,40,120),(250,160,190)),((238,236,228),(30,110,170)),((230,98,28),(255,230,150)),((20,130,140),(250,245,230)),((90,50,30),(225,180,110)),((222,60,110),(255,240,245))]
N=[('GOLDEN CRISP','CORN FLAKES','bowl'),('OAT HILL','WHOLE GRAIN','bowl'),('SUNNY O\'S','HONEY CEREAL','bowl'),('FARMSTEAD','GRANOLA','bowl'),('BERRY POP','FRUIT RINGS','fruit'),('MORNING CO.','BRAN FLAKES','bowl'),('RED BARN','TOMATO SOUP','fruit'),('GREEN FORK','SWEET PEAS','leaf'),('OLD MILL','COFFEE','bean'),('PINK LADY','COOKIES','bean')]
for i,((b,a),(n,s,k)) in enumerate(zip(B,N)): pack(f'box{i}',384,540,b,a,n,s,k,i)
for i in range(8): b,a=B[(i*3+1)%10]; n,s,k=N[(i+6)%10] if i<4 else N[i]; pack(f'can{i}',512,420,b,a,n,s,k,i+11)
for i,(c,n) in enumerate((((40,95,190),'2% MILK'),((200,35,40),'WHOLE MILK'),((70,150,70),'1% MILK'),((240,140,20),'ORANGE JUICE'))):
    im=Image.new('RGB',(512,300),(250,250,250)); d=ImageDraw.Draw(im); d.rectangle((0,0,512,70),fill=c); d.rectangle((0,235,512,300),fill=c); fit(d,'PRAIRIE FARM',256,36,420,(255,255,255),52); fit(d,n,256,150,400,c,80); im.save(O+f'milk{i}.png')
im=Image.new('RGB',(1600,64),(246,246,242)); d=ImageDraw.Draw(im); r=random.Random(1)
for i in range(10): x=i*160+14; c=(250,210,30) if r.random()<.3 else (255,255,255); d.rectangle((x,6,x+112,58),fill=c,outline=(150,150,150)); d.text((x+56,32),'$%d.%02d'%(r.randint(1,6),r.choice((29,49,79,99))),font=F(30),fill=(190,20,20),anchor='mm')
im.save(O+'tags.png')
