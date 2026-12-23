"""Animated radar / display textures. Fictionalised UI: no real frequencies, coordinates or tactical data."""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
U='/usr/share/fonts/truetype/noto/'
def F(n,s):
    for c in (U+n+'.ttf',U.replace('truetype','opentype')+n+'.otf'):
        if os.path.exists(c): return ImageFont.truetype(c,s,layout_engine=ImageFont.Layout.RAQM)
    raise SystemExit('font '+n)
def ur(d,xy,t,s,c,a='mm'): d.text(xy,t,font=F('NotoNaskhArabic-Bold',s),fill=c,anchor=a,direction='rtl',language='ur')
def la(d,xy,t,s,c,a='mm',f='NotoSansMono-Bold'): d.text(xy,t,font=F(f,s),fill=c,anchor=a)
rng=np.random.default_rng(4)
SITES=[(.12,.10),(-.22,-.28),(.02,.42),(-.45,.12),(-.12,-.62),(-.62,-.34)]
def tracks(n,seed=2):
    r=np.random.default_rng(seed); T=[]
    for i in range(n): T.append((.86+.1*r.random()-.05*(i%3),-.55+1.1*i/max(1,n-1)+.05*r.standard_normal(),-(.030+.006*r.random()),.004*r.standard_normal()))
    return T
def ppi(t,S=900,mode='track',n=6,t0=0,state='amber',lang='ur'):
    g=(70,255,150) if state!='red' else (255,80,60); acc=(255,176,60) if state!='red' else (255,60,50)
    if lang=='hi': g=(90,200,255); acc=(255,90,60)
    im=np.zeros((S,S,3),np.float32); y,x=np.mgrid[0:S,0:S]; cx=S/2; X=(x-cx)/(S*.46); Y=-(y-cx)/(S*.46); R=np.hypot(X,Y); A=np.arctan2(Y,X)
    sw=-(t/4.0)*2*np.pi; d=((A-sw)%(2*np.pi)); fade=np.exp(-d*1.15)*(R<1)
    base=np.array(g)/255.
    im+=fade[...,None]*base*.36+(R<1)[...,None]*base*.035
    clut=np.random.default_rng(1).random((S//6,S//6))>.985; cl=np.kron(clut,np.ones((6,6)))[:S,:S]; cl=np.pad(cl,((0,S-cl.shape[0]),(0,S-cl.shape[1]))); im+=(cl*(R<.55)*fade)[...,None]*base*.5
    I=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); D=ImageDraw.Draw(I); gg=tuple(int(c*.42) for c in g)
    for k in(.25,.5,.75,1.): r=k*S*.46; D.ellipse([cx-r,cx-r,cx+r,cx+r],outline=gg if k<1 else g,width=2 if k<1 else 4)
    D.line([cx-S*.46,cx,cx+S*.46,cx],fill=gg,width=1); D.line([cx,cx-S*.46,cx,cx+S*.46],fill=gg,width=1)
    for q in range(72):
        a=q*math.pi/36; r0=S*.46; r1=r0-(16 if q%6==0 else 8); D.line([cx+r0*math.cos(a),cx+r0*math.sin(a),cx+r1*math.cos(a),cx+r1*math.sin(a)],fill=g,width=2)
    # abstract border line
    pts=[(cx+S*.46*(.42+.10*math.sin(v*5)+.05*math.sin(v*13+1)),cx-S*.46*v) for v in np.linspace(-.88,.88,60)]; D.line(pts,fill=tuple(int(c*.6) for c in acc),width=3)
    if mode in('track','sites'):
        for i,(x0,y0,vx,vy) in enumerate(tracks(n)):
            tt=t-t0-i*.35
            if tt<0: continue
            px,py=x0+vx*tt,y0+vy*tt
            if math.hypot(px,py)>.99: continue
            q=(math.atan2(py,px)-sw)%(2*math.pi); br=.45+.55*math.exp(-q*.8); c=tuple(int(v*br) for v in acc); X0,Y0=cx+px*S*.46,cx-py*S*.46
            for h in range(1,7): D.ellipse([X0-vx*h*14*S*.05-3,Y0+vy*h*14*S*.05-3,X0-vx*h*14*S*.05+3,Y0+vy*h*14*S*.05+3],fill=tuple(int(v*(1-h/7)*.7) for v in c))
            D.polygon([(X0,Y0-15),(X0+15,Y0),(X0,Y0+15),(X0-15,Y0)],outline=c,width=4); D.ellipse([X0-4,Y0-4,X0+4,Y0+4],fill=c); D.line([X0,Y0,X0+vx*S*1.3,Y0],fill=c,width=3)
            if i%2==0: (ur if lang=='ur' else (lambda d,p,tx,s,c,a:d.text(p,'अज्ञात',font=F('NotoSansDevanagari-Bold',s),fill=c,anchor=a)))(D,(X0+22,Y0-20),'نامعلوم',30,c,'lm')
    if mode=='sites':
        for i,(a,b) in enumerate(SITES):
            tt=t-t0-1.0-i*.32
            if tt<0: continue
            X0,Y0=cx+a*S*.46,cx-b*S*.46; e=min(1,tt/.25); r=S*.03*(1+2*(1-e)); c=(255,70,50)
            D.rectangle([X0-r,Y0-r,X0+r,Y0+r],outline=c,width=5); 
            for k in range(2):
                rr=S*.03+((tt*.6+k*.5)%1)*S*.10; cc=tuple(int(v*(1-((tt*.6+k*.5)%1))) for v in c); D.ellipse([X0-rr,Y0-rr,X0+rr,Y0+rr],outline=cc,width=3)
    b=I.filter(ImageFilter.GaussianBlur(7)); return Image.fromarray(np.clip(np.asarray(I,int)+np.asarray(b,int)*.7,0,255).astype(np.uint8))
def wall(t,state='amber',n=6,mode='track',t0=0,lang='ur'):
    """Main wall display 1400x1200: PPI + side data columns"""
    I=Image.new('RGB',(1400,1200),(2,7,9)); D=ImageDraw.Draw(I); c=(255,176,60) if state!='red' else (255,70,55); g=(80,220,150) if lang=='ur' else (90,190,255)
    I.paste(ppi(t,1000,mode,n,t0,state,lang),(200,140))
    ttl={'ur':'فضائی دفاع کی صورتحال','hi':'वायु रक्षा स्थिति'}[lang]
    if lang=='ur': ur(D,(700,62),ttl,62,g)
    else: D.text((700,62),ttl,font=F('NotoSansDevanagari-Bold',58),fill=g,anchor='mm')
    D.line([40,118,1360,118],fill=g,width=3)
    r=np.random.default_rng(int(t*3))
    for k in range(13):
        w=60+110*r.random(); D.rectangle([30,170+k*70,30+w,186+k*70],fill=tuple(int(v*.55) for v in g)); D.rectangle([30,194+k*70,30+w*.6,200+k*70],fill=tuple(int(v*.3) for v in g))
        h=20+120*abs(math.sin(k*1.7+t*.8)); D.rectangle([1370-h,170+k*70,1370,186+k*70],fill=tuple(int(v*.5) for v in g))
    if state!='calm' and int(t*2.5)%2==0:
        D.rectangle([470,1128,930,1190],outline=c,width=4); (ur(D,(700,1156),'نامعلوم اہداف',42,c) if lang=='ur' else D.text((700,1158),'हवाई खतरा',font=F('NotoSansDevanagari-Bold',40),fill=c,anchor='mm'))
    return I
def small(t,k,state,lang):
    r=np.random.default_rng(k); g=(80,220,150) if lang=='ur' else (90,190,255); 
    if k%3==0: return ppi(t+k,320,'track',4,-6,state,lang).resize((320,240))
    I=Image.new('RGB',(320,240),(3,9,12)); D=ImageDraw.Draw(I)
    if k%3==1:
        for q in range(3): D.line([(x,50+q*70+22*math.sin(x*.05*(q+1)+t*4+k)*math.exp(-((x-160)/90)**2)+3*r.standard_normal()) for x in range(0,320,4)],fill=g,width=3)
    else:
        for q in range(9): D.rectangle([14,14+q*25,14+40+r.random()*230,26+q*25],fill=tuple(int(v*(.25+.5*r.random())) for v in g))
    return I
def sign(txt,w,h,s,fg,bg,out,lang):
    I=Image.new('RGB',(w,h),bg); D=ImageDraw.Draw(I); L=txt.split('|'); D.rectangle([10,10,w-10,h-10],outline=fg,width=6)
    for i,l in enumerate(L):
        y=h*(i+.5)/len(L)*.86+h*.07; k=lang[i] if len(lang)>1 else lang
        if k=='u': ur(D,(w/2,y),l,s,fg)
        else: D.text((w/2,y),l,font=F('NotoSansDevanagari-Bold' if k=='h' else 'NotoSans-Bold',s),fill=fg,anchor='mm')
    I.save(out)
JOBS={ # name:(fn,seconds,args)
 'ppiA':(lambda t:ppi(t,900,'track',4,1.6),4,),'wallA':(lambda t:wall(t+4,'amber',5,t0=2),12),'wallB':(lambda t:wall(t+9,'amber',9,t0=1),8),'wallR':(lambda t:wall(t+14,'red',14,t0=-2),10),
 'ppiB':(lambda t:ppi(t+6,900,'track',9,1),4),'ppiC':(lambda t:ppi(t+14,900,'track',14,0,'red'),4),'sites':(lambda t:ppi(t+10,900,'sites',9,4.5,'amber'),5),'wallI':(lambda t:wall(t+6,'red',10,t0=-1,lang='hi'),5)}
if __name__=='__main__':
    O=sys.argv[1]; j=sys.argv[2]
    if j=='misc':
        for st,lg in(('amber','ur'),('red','ur'),('red','hi')):
            os.makedirs(f'{O}/sm_{st}_{lg}',exist_ok=True)
            for k in range(6): small(3.,k,st,lg).save(f'{O}/sm_{st}_{lg}/{k}.png')
        sign('فضائی دفاع کمانڈ سینٹر|AIR DEFENCE COMMAND CENTRE',1500,300,86,(220,230,225),(10,38,28),f'{O}/sg_cc.png','ue')
        sign('भारतीय वायु सेना|INDIAN AIR FORCE',1500,420,130,(245,245,245),(16,44,92),f'{O}/sg_iaf.png','he')
        sign('श्रीनगर  42|अनंतनाग  14|سری نگر  42|SRINAGAR  42',900,900,104,(245,245,245),(6,84,44),f'{O}/sg_road.png','hhue')
        sign('ممنوعہ علاقہ|RESTRICTED AREA',1000,420,120,(250,250,250),(150,18,14),f'{O}/sg_pk.png','ue')
        sign('راولپنڈی  6|RAWALPINDI  6',1000,420,120,(250,250,250),(8,74,40),f'{O}/sg_rwp.png','ue')
        sign('सावधान|प्रतिबंधित क्षेत्र',900,420,120,(250,250,250),(160,20,16),f'{O}/sg_in.png','h')
    else:
        fn,sec=JOBS[j][:2]; os.makedirs(f'{O}/{j}',exist_ok=True)
        for f in range(int(sec*24)): fn(f/24).save(f'{O}/{j}/{f:03d}.png',compress_level=1)
