"""sound for the test clip: crowd murmur, breath of silence in the air, landing boom.  python test_sound.py OUT.wav"""
import sys,os; R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../film/audio']
import numpy as np
from scipy import signal
from scipy.io import wavfile
SR=48000; D=6.0; N=int(SR*D); t=np.arange(N)/SR; r=np.random.default_rng(1); UP,DN=72/24,112/24
bp=lambda x,a,b:signal.sosfilt(signal.butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f:signal.sosfilt(signal.butter(2,f,'low',fs=SR,output='sos'),x)
def ch(k):
    q=np.random.default_rng(k); n=q.normal(size=N); m=sum(bp(q.normal(size=N),f*.85,f*1.18)*(.6+.4*np.sin(2*np.pi*q.uniform(1.5,4.5)*t+q.uniform(0,6))) for f in(260,420,640,900,1300,2100)); e=np.interp(t,[0,.2,2.5,UP-.12,UP+.12,DN-.05,DN+.6,D],[0,.5,.75,1,.05,.03,.25,.45]); y=m*e*.55
    cheer=sum(bp(q.normal(size=N),f*.94,f*1.06) for f in(520,780,1150,1700))*np.interp(t,[UP-.35,UP-.05,UP+.25,UP+.6],[0,1,.5,0])*1.6; w=lp(n,400)*np.interp(t,[UP,UP+.5,DN-.2,DN],[0,.5,.9,0]); s=t-DN; on=s>0; z=np.where(on,s,0)
    b=np.where(on,np.tanh(3*np.sin(2*np.pi*np.cumsum(26+70*np.exp(-z*9))/SR)*np.exp(-z*2.6)),0)*1.1+lp(q.normal(size=N),900)*np.where(on,np.exp(-z*3.2),0)*1.6+bp(q.normal(size=N),900,5000)*np.where(on,np.exp(-z*9),0)*1.1; tail=lp(q.normal(size=N),220)*np.where(on,np.exp(-z*1.1),0)*1.4
    return y+cheer+w+b+tail
y=np.stack([ch(1),ch(2)],1); y*=np.interp(t,[0,.05,D-.4,D],[0,1,1,0])[:,None]; y=np.tanh(y*1.1); y*=.85/np.abs(y).max(); wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16))
