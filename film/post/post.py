"""Grade + finish one shot: post.py ID framesdir out.mp4 [--test n out.jpg]. Upscale, bloom, contrast/colour, vignette, grain."""
import sys,json,os,subprocess,numpy as np,cv2
cv2.setNumThreads(2)
H=os.path.dirname(os.path.abspath(__file__)); E={s['id']:s for s in json.load(open(os.environ.get('EDL',H+'/../edl.json')))['shots']}
W,HH=1080,1920
GAIN={**{k:1.22 for k in('A1','A2','A3','A4','A5','B2','B4','C5')},**{k:1.35 for k in('C1','C6','F3','F3b')},**dict(B1=.92,B5=.90,B7=.88,B6=1.05,E4=1.05,E4b=1.1,E5=1.15,E6=1.2,E3=.86,E2=.92,E1=.94,G1=1.08,G2=1.08)}
def _look(k):
    if k in('A1','A2','A3','A4','A5','B2','B4','C5'): return 'green'
    if k in('C1','C2','C6','F3','F3b'): return 'red'
    if k[0] in 'FG': return 'day'
    if k in('C3','C4','E1','E2','E3') or k[0] in 'DHI': return 'dawn'
    return 'night'
LOOK={k:_look(k) for k in E}
CON=dict(night=.62,dawn=.52,day=.50,green=.38,red=.38); BLK=dict(night=.035,dawn=.03,day=.025,green=.0,red=.0)
# engine heat shimmer: (centre x, y, radius x, y, strength px) in frame fractions
HAZE=dict(D4=(.16,.45,.26,.09,3.5),D5=(-.04,.56,.13,.05,3),D5b=(.5,.485,.45,.035,2.5),D7=(-.05,.60,.17,.05,4))
if 'EDL' in os.environ: HAZE={}   # regions are framed for the long cut only
_hz=np.random.default_rng(3).standard_normal((2,240,96)).astype(np.float32); _hz=np.stack([cv2.GaussianBlur(np.tile(q,(3,1)),(0,0),1.6)[240:480]*4.2 for q in _hz])
def shimmer(im,k,f):
    cx,cy,rx,ry,a=HAZE[k]; m=np.exp(-(((xx/W-cx)/rx)**2+((yy/HH-cy)/ry)**2)*1.4)*a; d=[]
    for q,sp in zip(_hz,(3.1,4.3)): t=np.roll(q,-int(round(f*sp)),0)[:120]; d.append(cv2.resize(t,(W,HH),interpolation=cv2.INTER_CUBIC))
    return cv2.remap(im,xx+d[0]*m,yy+d[1]*m*.8,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
yy,xx=np.mgrid[0:HH,0:W].astype(np.float32); VG=1-.42*np.clip(((xx/W-.5)**2*1.5+(yy/HH-.5)**2*1.7),0,1)[...,None]*1.35
def grade(p,k,f):
    im=cv2.imread(p).astype(np.float32)/255.; im=cv2.resize(im,(W,HH),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(im,(0,0),1.3); im=np.clip(im+(im-b)*.55,0,1)
    if k in HAZE: im=shimmer(im,k,f)
    x=im**2.2*GAIN.get(k,1.)
    q=cv2.resize(np.clip(x-.42,0,2),(W//4,HH//4),interpolation=cv2.INTER_AREA); gl=cv2.GaussianBlur(q,(0,0),5)*.5+cv2.GaussianBlur(q,(0,0),18)*.45; x+=cv2.resize(gl,(W,HH))*np.array([.75,.9,1.1],np.float32)*(.55 if LOOK[k] in('green','red') else .75)
    x*=VG; x=np.clip(x,0,None); x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x)**(1/2.2)
    b0=BLK[LOOK[k]]; x=np.clip((x-b0)/(1-b0),0,1); l=x.mean(2,keepdims=True); s=l*l*(3-2*l); c=x+(s-l)*CON[LOOK[k]]
    sh=np.clip(1-l*2.2,0,1); hi=np.clip(l*1.8-.7,0,1)
    T={'night':((.012,.004,-.006),(-.020,.004,.022)),'dawn':((.018,.002,-.008),(-.030,.004,.026)),'day':((.010,.004,-.006),(-.016,.002,.016)),'green':((.006,.006,-.004),(-.01,.008,0)),'red':((.004,-.002,.004),(-.01,0,.012))}[LOOK[k]]
    c=c+sh*np.array(T[0],np.float32)+hi*np.array(T[1],np.float32); l=c.mean(2,keepdims=True); c=l+(c-l)*dict(green=1.02,red=1.06,night=1.08,dawn=1.16,day=1.16)[LOOK[k]]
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
