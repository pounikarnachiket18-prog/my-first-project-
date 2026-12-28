"""Closing photos: slow zoom, 3+ s each, small credit. python photos.py OUTDIR W H FPS"""
import sys,os; from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O,W,H,F=sys.argv[1],*map(int,sys.argv[2:5]); os.makedirs(O,exist_ok=True)
FT=next(p for p in('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(p))
PH=[('6a_lake',3.35,(.50,.52),(.56,.60),1.,1.14,'Photo: Schwiki / Wikimedia Commons, CC BY-SA 4.0'),('6b_skeletons',3.35,(.52,.50),(.49,.47),1.14,1.,'Photo: Schwiki / Wikimedia Commons, CC BY-SA 4.0'),('6c_bones_in_snow',3.3,(.50,.5),(.50,.60),1.,1.16,'Photo: Ashokyadav739 / Wikimedia Commons, CC BY-SA 4.0')]
k=0
for n,d,c0,c1,z0,z1,cr in PH:
    im=Image.open(f'{R}/assets/photos/{n}.jpg').convert('RGB'); w,h=im.size; m=round(d*F); ft=ImageFont.truetype(FT,round(H*.0125))
    for i in range(m):
        u=i/max(1,m-1); z=z0+(z1-z0)*u; ch=h/z; cw=ch*W/H; cx=(c0[0]+(c1[0]-c0[0])*u)*w; cy=(c0[1]+(c1[1]-c0[1])*u)*h; x=min(max(cx-cw/2,0),w-cw); y=min(max(cy-ch/2,0),h-ch)
        q=im.resize((W,H),Image.LANCZOS if ch>H else Image.BICUBIC,box=(x,y,x+cw,y+ch)); L=Image.new('L',(W,H),0); D=ImageDraw.Draw(L); D.text((W*.045,H*.905),cr,font=ft,fill=255); q.paste((0,0,0),(1,1),L.point(lambda v:v*6//10)); q.paste((255,255,255),(0,0),L.point(lambda v:v*9//10)); k+=1; q.save(f'{O}/P_{k:04d}.jpg',quality=95)
print(k,k/F)
