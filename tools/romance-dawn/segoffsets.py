import subprocess, sys, numpy as np, json
sys.path.insert(0,'/home/user/work')
from segments import SEGS, E
SR=8000; HOP=16
def env(path,stream,t0,dur):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{max(t0,0):.3f}','-i',path,'-t',f'{dur:.3f}','-map',stream,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=len(a)//HOP; e=np.log(np.sqrt((a[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-4)
    o=np.maximum(0,e[3:]-e[:-3]); o=np.concatenate([np.zeros(3),o]); return (o-o.mean())/(o.std()+1e-9)
res={}
for i,(s,a,b,label,*_) in enumerate(SEGS):
    if s==878: continue
    p=E[s]; Ds=[]
    w=20.0; t=a
    while t+w<=b+0.01 or (t==a and b-a<w):
        ww=min(w,b-a); j=env(p,'0:a:0',t,ww); e=env(p,'0:a:1',t-0.8,ww+1.6)
        c=np.correlate(e,j,'valid')/len(j); k=int(np.argmax(c)); z=(c[k]-c.mean())/c.std()
        if 0<k<len(c)-1:
            y0,y1,y2=c[k-1],c[k],c[k+1]; kk=k+0.5*(y0-y2)/(y0-2*y1+y2)
        else: kk=k
        D=kk*2-800
        Ds.append((round(t,1),round(D,1),round(z,1)))
        t+=w
        if b-a<w: break
    good=[d for _,d,z in Ds if z>6]
    med=float(np.median(good)) if good else None
    res[i]=med
    print(f'seg{i:02d} {label:20} median D(eng-jpn)={med:+.1f} ms  windows: '+' '.join(f'{d:+.0f}{"" if z>6 else "?"}' for _,d,z in Ds))
json.dump(res,open('/home/user/work/seg_offsets.json','w'))
