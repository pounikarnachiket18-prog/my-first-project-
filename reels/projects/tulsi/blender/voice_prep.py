# trim, cap long pauses, write wav + 24 fps mouth data
import subprocess,glob,json,wave,numpy as np,os
D='/home/user/my-first-project-/reels/projects/tulsi/blender/voice'; CAP={'v08':.95,'v10':.55,'v12':.6,'v14':.65,'v13':.7,'v06':.5}
for p in sorted(glob.glob('vo/v*.mp3')):
    n=os.path.basename(p)[:-4]; raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ar','48000','-ac','1','-f','s16le','-'],capture_output=True).stdout; x=np.frombuffer(raw,'<i2')/32768; k=480; m=len(x)//k
    e=np.sqrt((x[:m*k].reshape(m,k)**2).mean(1)); on=e>e.max()*.03; i0,i1=np.argmax(on),m-np.argmax(on[::-1]); e=e[i0:i1];on=on[i0:i1];x=x[i0*k:i1*k]
    keep=np.ones(len(on),bool); i=0; cap=int(CAP.get(n,.45)*100); seg=[]
    while i<len(on):
        if not on[i]:
            j=i
            while j<len(on) and not on[j]: j+=1
            if j-i>cap: keep[i+cap//2:j-(cap-cap//2)]=False
            i=j
        else: i+=1
    x=x.reshape(-1,k)[keep].ravel(); on=on[keep]
    f=np.sqrt(np.convolve(x**2,np.ones(2000)/2000,'same'))[::2000]; f=np.minimum(1.1,f/np.percentile(f,92)); f=np.convolve(f,[.2,.6,.2],'same'); f[f<.06]=0
    json.dump([round(float(v),3) for v in f],open(f'{D}/{n}.json','w')); w=wave.open(f'vo/{n}.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((x/np.abs(x).max()*.9*32767).astype('<i2').tobytes());w.close()
    s=[];i=0
    while i<len(on):
        if on[i]:
            j=i;g=0
            while j<len(on) and g<22: g=0 if on[j] else g+1; j+=1
            s.append((round(i/100,2),round((j-g)/100,2)));i=j
        else:i+=1
    print(n,round(len(x)/48000,2),s)
