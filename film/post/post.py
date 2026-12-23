"""Grade + finish one shot: post.py ID framesdir out.mp4 [--test n out.jpg]. Upscale, bloom, contrast/colour, vignette, grain."""
import sys,json,os,subprocess,numpy as np,cv2
cv2.setNumThreads(2)
H=os.path.dirname(os.path.abspath(__file__)); E={s['id']:s for s in json.load(open(os.environ.get('EDL',H+'/../edl.json')))['shots']}
W,HH=1080,1920
GAIN=dict(A2=1.35,A4=1.5,B4=1.35,E4=1.7,E5=1.35,E6=1.3,F1=1.6,F2=1.6,F4=1.6,G6=1.5,H1=1.55,H2=1.2,G5=1.25,I1=1.35,I2=1.15,B5=1.15,D1=1.12,D6=1.3,G4=1.2,G2=1.15)
LOOK={**{k:'night' for k in E},**{k:'dawn' for k in E if k[0] in 'DI'},**{k:'green' for k in('A1','A2','A3','A4','A5','B2','B4','C5')},**{k:'red' for k in('C1','C2','C6','F3')}}
yy,xx=np.mgrid[0:HH,0:W].astype(np.float32); VG=1-.42*np.clip(((xx/W-.5)**2*1.5+(yy/HH-.5)**2*1.7),0,1)[...,None]*1.35
def grade(p,k,f):
    im=cv2.imread(p).astype(np.float32)/255.; im=cv2.resize(im,(W,HH),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(im,(0,0),1.3); im=np.clip(im+(im-b)*.55,0,1)
    x=im**2.2*GAIN.get(k,1.)
    q=cv2.resize(np.clip(x-.42,0,2),(W//4,HH//4),interpolation=cv2.INTER_AREA); gl=cv2.GaussianBlur(q,(0,0),5)*.5+cv2.GaussianBlur(q,(0,0),18)*.45; x+=cv2.resize(gl,(W,HH))*np.array([.75,.9,1.1],np.float32)*(.55 if LOOK[k] in('green','red') else .75)
    x*=VG; x=np.clip(x,0,None); x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x)**(1/2.2)
    l=x.mean(2,keepdims=True); s=l*l*(3-2*l); c=x+(s-l)*.38
    sh=np.clip(1-l*2.2,0,1); hi=np.clip(l*1.8-.7,0,1)
    T={'night':((.012,.004,-.006),(-.020,.004,.022)),'dawn':((.018,.002,-.008),(-.030,.004,.026)),'green':((.006,.006,-.004),(-.01,.008,0)),'red':((.004,-.002,.004),(-.01,0,.012))}[LOOK[k]]
    c=c+sh*np.array(T[0],np.float32)+hi*np.array(T[1],np.float32); l=c.mean(2,keepdims=True); c=l+(c-l)*(1.10 if LOOK[k]!='green' else 1.02)
    r=np.random.default_rng(f*7+hash(k)%1000 if False else f*7+sum(map(ord,k))); g=cv2.GaussianBlur(r.standard_normal((HH//2+8,W//2+8)).astype(np.float32),(0,0),.55); g=cv2.resize(g,(W+16,HH+16))[8:8+HH,8:8+W,None]
    c+=g*.021*(.35+.65*(1-np.abs(2*l-1)))
    return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    k,d=sys.argv[1:3]
    if sys.argv[3]=='--test': f=int(sys.argv[4]); cv2.imwrite(sys.argv[5],grade(f'{d}/{k}_{f:04d}.png',k,f),[1,92]); sys.exit()
    out=sys.argv[3]; n=E[k]['frames']; assert all(os.path.exists(f'{d}/{k}_{i:04d}.png') for i in range(n)),'missing frames '+k
    pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{HH} -r 24 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 12 -threads 2 {out}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
    for f in range(n): pr.stdin.write(grade(f'{d}/{k}_{f:04d}.png',k,f).tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.replace(out+'.tmp.mp4',out); print(k,n)
