import os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
Y=(255,214,40);W=(255,255,255);N={'A':92,'B':88,'C':84}
F=lambda s:ImageFont.truetype('cap.ttf',s)
B=92/24;C=B+88/24
# (start,end,[(text,colour)],italic)
CAP=[(B+.3,B+1.45,[('Andar',Y),('gayi thi…',W)]),(B+2.0,B+3.6,[('bahar',Y),('kaise aayi?',W)]),(C+.4,C+1.05,[('Anu?',Y)]),(C+1.4,C+2.85,[('Chup',Y),('kyun ho gayi?',W)])]
os.makedirs('out',exist_ok=True);i=0
def line(d,parts,y,s,cx=540):
    f=F(s);sp=d.textlength(' ',f);w=sum(d.textlength(p,f) for p,_ in parts)+sp*(len(parts)-1);x=cx-w/2
    for p,c in parts:
        d.text((x,y),p,font=f,fill=c,stroke_width=max(2,s//11),stroke_fill=(0,0,0),anchor='lm');x+=d.textlength(p,f)+sp
for s in 'ABC':
    for k in range(N[s]):
        t=i/24;im=Image.open(f'fr/{s}{k:04d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS)
        ov=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(ov)
        d.text((540,96),'JUST KNOW IT',font=F(26),fill=(255,255,255,150),anchor='mm')
        if s=='A' and t>.35:
            a=int(255*min(1,(t-.35)*4));txt='Pune, 2:47 AM'[:int((t-.35)*20)];d.text((540,1400),txt,font=F(60),fill=(255,255,255,a),stroke_width=5,stroke_fill=(0,0,0,a),anchor='mm')
        for a,b,p in CAP:
            if a<=t<b: line(d,p,1400,int(66*(.86+.14*min(1,(t-a)*9))))
        im.paste(ov,(0,0),ov);im.save(f'out/{i:04d}.jpg',quality=95);i+=1
subprocess.run('ffmpeg -v error -y -framerate 24 -i out/%04d.jpg -i mix.wav -vf "eq=contrast=1.04:saturation=1.05,noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart look-test.mp4',shell=True,check=True)
