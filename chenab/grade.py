"""still/frame grade: bloom, soft S-curve, warm highlights, vignette, fine grain, upscale to 1080x1920"""
import sys, numpy as np, cv2
def grade(im,seed=0):
    x=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255; x=np.clip(x,0,1); b=cv2.GaussianBlur(x,(0,0),1.6); x=np.clip(x+.45*(x-b),0,1)
    l=x@np.float32([.114,.587,.299]); g=cv2.GaussianBlur(x*np.clip((l-.72)/.28,0,1)[...,None],(0,0),26); x=1-(1-x)*(1-.30*g)
    x=np.clip(x*1.10,0,1); x=x+.16*(x*x*(3-2*x)-x)*2; l=(x@np.float32([.114,.587,.299]))[...,None]; x=l+(x-l)*1.16; x*=1+(np.float32([-.05,.0,.045])*l+np.float32([.03,0,-.02])*(1-l))
    yy,xx=np.mgrid[-1:1:1920j,-1:1:1080j]; x*=(1-.20*np.clip((xx**2+yy**2)-.55,0,2))[...,None]; x+=np.random.default_rng(seed).normal(0,.006,x.shape[:2])[...,None]; return (np.clip(x,0,1)*255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],grade(cv2.imread(sys.argv[1])))
