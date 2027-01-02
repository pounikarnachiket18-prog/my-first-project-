"""Assemble the opening + skeleton ending preview. preview.py FRAMES_DIR VOICE_DIR OUT.mp4 (frames rendered with --step 2 -> 12 fps)"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
F,VO,OUT=sys.argv[1:4]; R=os.path.dirname(os.path.abspath(__file__)); W,H=720,1280; SR=48000
SH=[('A1',33),('A2',78),('A3',46),('Z1',72)]; HOLD=14
seq=[f'{F}/{s}_{i//2*2:04d}.png' for s,n in SH for i in range(n)]; seq+=[seq[-1]]*HOLD; N=len(seq); T=N/24
CAP=[(.05,1.3,'Ye aadmi supermarket ke'),(1.3,2.82,'fridge ke peeche gira...'),(2.86,3.85,'aur 10 saal tak'),(3.85,4.96,'wahin daba raha'),(5.0,5.6,'Kisi ne use'),(5.6,6.5,'dekha tak nahi'),(6.95,7.75,'Aakhir mein sirf'),(7.75,8.6,'uska kankaal'),(8.6,9.6,'bacha tha')]
ft=ImageFont.truetype(R+'/../fonts/NotoSans-Bold.ttf',50); wav='/tmp/_pv.wav'
n=int(T*SR); a=np.zeros(n); t=np.arange(n)/SR; r=np.random.default_rng(1)
def put(x,at,g=1): i=int(at*SR); x=x[:n-i]; a[i:i+len(x)]+=x*g
lp=lambda x,k:np.convolve(x,np.ones(k)/k,'same')
a+=.05*np.sin(2*np.pi*43*t)+.035*np.sin(2*np.pi*64.6*t+np.sin(t*.7))+.06*lp(r.normal(size=n),180)
w=np.arange(int(1.9*SR))/SR; put(lp(r.normal(size=len(w)),24)*np.sin(np.pi*np.clip(w/1.9,0,1))**2,.1,1.1)
th=np.arange(int(1.2*SR))/SR; boom=np.sin(2*np.pi*(38*th+22*(1-np.exp(-th*9))/9*2))*np.exp(-th*5); put(boom,33/24+.60,.8); put(lp(r.normal(size=len(th)),8)*np.exp(-th*22),33/24+.60,.5); put(boom,157/24,.75)
d=np.arange(int(3*SR))/SR; put((np.sin(2*np.pi*98*d)+.7*np.sin(2*np.pi*103.8*d)+.4*np.sin(2*np.pi*196*d))*np.exp(-d*1.1)*np.minimum(d*30,1),157/24,.09)
b=a*.9
for i,at in((0,.05),(1,2.86),(2,5.0),(19,6.95)):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{VO}/L{i}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); k=int(at*SR); x=x[:n-k]; b[k:k+len(x)]*=.55; b[k:k+len(x)]+=x*1.1
f=np.ones(n); m=int(.3*SR); f[-m:]=np.linspace(1,0,m); b=np.tanh(b*f*.95); from wave import open as wo
with wo(wav,'wb') as q: q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((b*32000).astype('<i2').tobytes())
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',wav,'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE); last=None
for i,s in enumerate(seq):
    if s!=last: im=Image.open(s).convert('RGB').resize((W,H),Image.LANCZOS); last=s
    fr=im.copy(); u=i/24; c=next((c for c in CAP if c[0]<=u<c[1]),None)
    if c: ImageDraw.Draw(fr).text((W/2,995),c[2],font=ft,fill='white',anchor='mm',stroke_width=5,stroke_fill='black')
    p.stdin.write(fr.tobytes())
p.stdin.close(); sys.exit(p.wait())
