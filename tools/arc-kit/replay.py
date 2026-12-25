import numpy as np,sys,subprocess
F=1001/24000;W,a0,a1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);H=16000
def load(e):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{W}/src/{e}.mkv','-map','0:a:m:language:jpn','-ac','1','-ar',str(H),'-f','f32le','-'],capture_output=True).stdout,np.float32); r=np.memmap(f'{W}/src{e}.raw',np.uint8,'r'); r=r[:len(r)//768*768].reshape(-1,768); return x,r
P=load(a0)
for e in range(a0+1,a1+1):
    Q=load(e); o=[]; X=Q[1][3600:15000].astype(np.int16)[:,::6]
    # picture first: find where a frame of the old episode returns in the first part of the new one
    for f in range(int(sys.argv[4]) if len(sys.argv)>4 else 4000,33000,131):
        T=P[1][f].astype(np.int16)
        if T.std()<18: continue
        d=np.abs(X-T[::6]).mean(1); g=int(d.argmin())+3600
        if d.min()>2.5: continue
        n=72; A=P[1][f:f+n:4].astype(np.int16)
        if len(A)<18 or np.abs(np.diff(A,axis=0)).mean()<1: continue
        E=[np.abs(Q[1][g+k:g+k+n:4].astype(np.int16)-A).mean() for k in range(-4,5)]; k=int(np.argmin(E)); 
        if E[k]>3 or np.sort(E)[1]<E[k]+.2: continue
        g+=k-4; t,u=(f+1)*F,(g+1)*F; a=P[0][int(t*H):int((t+3)*H)]; b=Q[0][int((u-.4)*H):int((u+3.4)*H)]; N=1<<17
        c=np.fft.irfft(np.fft.rfft(b,N)*np.conj(np.fft.rfft(a,N)),N)[:int(.8*H)]; i=int(c.argmax()); z=b[i:i+len(a)]; q=c[i]/np.sqrt((a**2).sum()*(z**2).sum()+1e-9)
        if q>.5: o.append((round(t),round(u),round((i/H-.4)*1000,1),round(float(q),2)))
    print(W,e-1,'->',e,'median',np.median([v[2] for v in o]) if o else None,len(o),o[:10],flush=True); P=Q
