import numpy as np,wave
R=48000;D=11.0;n=int(R*D);rg=np.random.default_rng(4);t=np.arange(n)/R
def band(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);return np.fft.irfft(f,len(x))
def nz(k):return rg.standard_normal(k)
def nrm(x):return x/np.abs(x).max()
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
B0=92/24;C0=B0+88/24
rain=nrm(band(nz(n),400,5000))*.10+nrm(band(nz(n),90,350))*.06
g=np.ones(n);g[t>C0]=.35   # quieter, drier room in Nashik
drone=(np.sin(2*np.pi*49*t)+.6*np.sin(2*np.pi*51.9*t)+.35*np.sin(2*np.pi*98.6*t))*.05*(.5+.5*t/D)
m=rain*g+drone
def add(x,at,v=1):
    i=int(at*R);k=min(len(x),n-i);m[i:i+k]+=x[:k]*v
def thunder(d):
    k=int(d*R);tt=np.arange(k)/R;return nrm(band(nz(k),25,160)*np.exp(-tt*1.5)*np.minimum(1,tt/.05)*(1+.6*np.sin(tt*9)))
add(thunder(3),.05,.3);add(thunder(3.5),5.6,.22)
k=int(1.9*R);tt=np.arange(k)/R;sc=band(nz(k),900,3800)*(.5+.5*np.abs(np.sin(2*np.pi*13*tt+3*np.sin(tt*5))))*np.sin(np.pi*tt/1.9)**.8+.25*np.sin(2*np.pi*1830*tt+2*np.sin(tt*40))*np.sin(np.pi*tt/1.9)**3*band(nz(k),5,30)*.5
add(nrm(sc),.65,.2)
k=int(1.2*R);tt=np.arange(k)/R;add(np.sin(2*np.pi*(46*tt+9*(1-np.exp(-tt*9))))*np.exp(-tt*3.2),2.75,.5)   # low hit as his eyes find the lens
for bt in (4.9,5.0):pass
add(nrm(rd('u_b.wav')),B0+.35,.62)
c=nrm(band(rd('u_c.wav'),350,3300));add(c,C0+.45,.6)
m*=np.minimum(1,t/.15)*np.minimum(1,(D-t)/.5);m=np.tanh(m*1.15)
w=wave.open('mix.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((m*.9*32767).astype('<i2').tobytes());w.close()
