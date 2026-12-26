"""frames -> graded, end card -> video.  python assemble.py FRAMES GRADED OUT.mp4 [step] [height]"""
import sys,os,json,subprocess,cv2,numpy as np; R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R); from grade import grade; from multiprocessing import Pool
src,dst,out=sys.argv[1:4]; step=int(sys.argv[4]) if len(sys.argv)>4 else 1; H=int(sys.argv[5]) if len(sys.argv)>5 else 1920; cv2.setNumThreads(1)
L=[]; t=0
for k,n,o in json.load(open(R+'/timing.json')): L+=[(t+i,f'{src}/{k}_{o+i-(o+i)%step:04d}.png') for i in range(n)]; t+=n
L=L[::step]; CARD=t-76; C=cv2.imread(R+'/card.png',-1).astype(np.float32)
def f(a):
    t_,p=a; o=f'{dst}/{t_:05d}.jpg'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p): return
    x=grade(cv2.imread(p),t_)
    if t_>=CARD:
        q=min(1,(t_-CARD+1)/9); s=1+.45*(1-q)**3; c=cv2.resize(C,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; y0,x0=1330-h//2,540-w//2; al=c[...,3:]/255*q
        m=np.zeros(x.shape[:2],np.float32); m[y0+14:y0+14+h,x0:x0+w]=al[...,0]; x=x*(1-.55*cv2.GaussianBlur(m,(0,0),28)[...,None]); z=x[y0:y0+h,x0:x0+w]; x[y0:y0+h,x0:x0+w]=z*(1-al)+c[...,:3]*al; x=np.clip(x,0,255).astype(np.uint8)
    if H!=1920: x=cv2.resize(x,(H*9//16,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(o,x,[1,96])
if __name__=='__main__':
    miss=[p for _,p in L if not os.path.exists(p)]; print('frames',len(L),'missing',len(miss),miss[:3]); 
    if miss: sys.exit(1)
    os.makedirs(dst,exist_ok=True)
    with Pool(4) as q: q.map(f,L,chunksize=8)
    open(dst+'/l.txt','w').writelines(f"file '{a:05d}.jpg'\nduration {step/24:.6f}\n" for a,_ in L); T=os.path.splitext(out)[0]+'.tmp.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',dst+'/l.txt','-i',R+'/out/mix.wav','-r','24','-c:v','libx264','-preset','slow','-crf','17' if step==1 else '23','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','pcm_s16le','-f','mov','-t',str(t/24),T],check=True)
    subprocess.run(['bash',R+'/../film/reel/master.sh',T,out],check=True); os.remove(T)
