import subprocess, sys, numpy as np, glob
SR=8000; HOP=16
def env(p,st,t0,dur):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{max(t0,0):.3f}','-i',p,'-t',f'{dur:.3f}','-map',st,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=len(a)//HOP; e=np.log(np.sqrt((a[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-4)
    o=np.maximum(0,e[3:]-e[:-3]); o=np.concatenate([np.zeros(3),o]); return (o-o.mean())/(o.std()+1e-9)
n=sys.argv[1]; p=glob.glob(f'/home/user/work/ot/src/One Piece - 00{n}.mkv')[0]
out=[]
for t in np.arange(5,1440,20.0):
    j=env(p,'0:a:0',t,20); e=env(p,'0:a:1',t-1.6,23.2)
    c=np.correlate(e,j,'valid')/len(j); k=int(np.argmax(c)); z=(c[k]-c.mean())/c.std()
    if 0<k<len(c)-1:
        y0,y1,y2=c[k-1],c[k],c[k+1]; k=k+0.5*(y0-y2)/(y0-2*y1+y2)
    out.append((t,k*2-1600,z))
print(f'ep{n}: '+' '.join(f'{int(t)}:{d:+.0f}{"" if z>6 else "?"}' for t,d,z in out))
