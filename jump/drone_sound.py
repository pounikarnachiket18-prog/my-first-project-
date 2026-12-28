"""sound for the drone shot: cheering crowd that dips for a voice line, whooshes, low rise on the climb.  python drone_sound.py LINE_AUDIO OUT.wav"""
import sys,subprocess,tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile
SR=48000; D=197/24; N=int(SR*D); t=np.arange(N)/SR; LINE=(9.17,10.50); AT=44/24   # part of the line file, start in the shot
bp=lambda x,a,b:signal.sosfilt(signal.butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f:signal.sosfilt(signal.butter(2,f,'low',fs=SR,output='sos'),x)
tmp=tempfile.mktemp('.wav'); subprocess.run(['ffmpeg','-v','error','-y','-ss',str(LINE[0]),'-to',str(LINE[1]),'-i',sys.argv[1],'-ac','1','-ar',str(SR),tmp],check=True); m=wavfile.read(tmp)[1]/32768.; m=m*np.minimum(1,np.arange(len(m))/(.01*SR))*np.minimum(1,np.arange(len(m))[::-1]/(.08*SR)); m*=.80/np.abs(m).max()
def ch(k):
    q=np.random.default_rng(k); n=lambda:q.normal(size=N); y=sum(bp(n(),f*.88,f*1.14)*(.6+.4*np.sin(2*np.pi*q.uniform(2,6)*t+q.uniform(0,6))) for f in(300,480,700,1000,1450,2300))*.42
    e=np.interp(t,[0,AT-.15,AT,AT+1.33,AT+1.6,5.2,D],[.75,.8,.13,.13,.95,.85,.55]); y*=e
    for c,g in((.25,.5),(1.55,.6),(3.45,.9),(4.75,.9)): z=(t-c)/.28; y+=bp(n(),300,2600)*np.exp(-z*z)*g*.55
    y+=lp(n(),260)*np.interp(t,[0,5,6.4,D],[.25,.3,1.3,.5])*.9; return y
y=np.stack([ch(1),ch(2)],1)*.5; y=np.tanh(y)*.62; i=int(AT*SR); y[i:i+len(m)]+=m[:,None]; y*=np.interp(t,[0,.04,D-.35,D],[0,1,1,0])[:,None]; y=np.clip(y*.92/max(.92,np.abs(y).max()),-1,1); wavfile.write(sys.argv[2],SR,(y*32767).astype(np.int16))
