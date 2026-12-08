"""Final audio vs the picture-locked reference track of each source (English track for eps 1-3, Japanese for 878).
Result = how late the final's audio is versus where the picture says it belongs (0 = perfect)."""
import subprocess, sys, json, numpy as np
sys.path.insert(0,'/home/user/work')
from segments import SEGS, E
FD=1001/24000; SR=8000; HOP=16
FINAL=sys.argv[1]
def env(path,stream,t0,dur):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.4f}','-i',path,'-t',f'{dur:.4f}','-map',stream,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=len(a)//HOP; e=np.log(np.sqrt((a[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-4)
    o=np.maximum(0,e[3:]-e[:-3]); o=np.concatenate([np.zeros(3),o]); return (o-o.mean())/(o.std()+1e-9)
def cnt(f): return int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def first_frame(src,a):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-read_intervals',f'{max(a-3,0)}%{a+1}','-show_entries','frame=pts_time','-of','csv=p=0',src],capture_output=True,text=True).stdout.split()
    return min(p for p in (float(x.strip(',')) for x in o if x.strip(',')) if p>=a-1e-6)
n=[cnt(f'/home/user/work/seg/{i:02d}.mkv') for i in range(len(SEGS))]
starts=np.concatenate([[0],np.cumsum(n)])*FD
worst=0
for i,(s,a,b,label,*_) in enumerate(SEGS):
    ff=first_frame(E[s],a); L=n[i]*FD; ref='0:a:0' if s==878 else '0:a:1'
    row=[]
    for x in np.linspace(1.0,L-11,(14 if i==3 else 6) if L>60 else 2):
        f=env(FINAL,'0:a:0',starts[i]+x,10); r=env(E[s],ref,ff+x-0.6,11.2)
        c=np.correlate(r,f,'valid')/len(f); k=int(np.argmax(c)); z=(c[k]-c.mean())/c.std()
        if 0<k<len(c)-1:
            y0,y1,y2=c[k-1],c[k],c[k+1]; k=k+0.5*(y0-y2)/(y0-2*y1+y2)
        err=-(k*2-600)   # + = final audio late
        row.append((err,z))
        if z>6: worst=max(worst,abs(err))
    print(f'seg{i:02d} {label:22} '+'  '.join(f'{e:+6.1f}{"" if z>6 else "?"}' for e,z in row))
print(f'worst (confident checkpoints): {worst:.1f} ms')
