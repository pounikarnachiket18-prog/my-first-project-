"""Cloud wisps, star map, moon and camouflage textures."""
import numpy as np, cv2, sys; sys.path.insert(0,'.')
from core import fbm
import os
O=sys.argv[1]; os.makedirs(O,exist_ok=True)
for s in range(4):
    y,x=np.mgrid[0:512,0:768]; n=fbm(x/150.,y/95.,s+3,7); r=np.hypot((x-384)/384,(y-256)/256); a=np.clip((n*1.3+.62-r**1.5*1.05),0,1)**1.3
    n2=fbm(x/150.-.08,y/95.-.10,s+3,7); lit=np.clip(.55+(n-n2)*2.6,.12,1.2); im=np.dstack([lit*.95,lit*.97,lit*1.0,a]); cv2.imwrite(f'{O}/wisp{s}.png',(np.clip(im[...,[2,1,0,3]],0,1)*255).astype(np.uint8))
y,x=np.mgrid[0:512,0:512]; r=np.hypot(x-256,y-256)/250; n=fbm(x/90.,y/90.,9,7); m=np.clip(.86+.45*n,.35,1)*np.clip(1-r**6*.35,0,1); a=np.clip((1-r)*60,0,1); cv2.imwrite(f'{O}/moon.png',(np.dstack([m*.92,m*.97,m,a])*255).clip(0,255).astype(np.uint8))
def camo(cols,name,px):
    y,x=np.mgrid[0:256,0:256]; im=np.zeros((256,256,3)); im[:]=cols[0]
    for i,c in enumerate(cols[1:]):
        k=fbm(x/38.+i*7,y/26.+i*3,20+i,5); im[k>(.06+.05*i)]=c
    im=cv2.resize(im[::px,::px],(1024,1024),interpolation=cv2.INTER_NEAREST); cv2.imwrite(f'{O}/{name}.png',(im[...,::-1]*255).astype(np.uint8))
camo([(.36,.37,.24),(.22,.27,.15),(.45,.42,.30),(.15,.14,.10)],'camo_in',3)
camo([(.62,.55,.40),(.42,.36,.24),(.30,.30,.20)],'camo_pk',1)
