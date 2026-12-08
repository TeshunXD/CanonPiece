"""Check the final file: at each checkpoint, the picture must be the right source frame and the sound must be the
source's Japanese audio shifted by exactly the chosen offset. Prints the error from that target (0 = exact)."""
import subprocess, sys, numpy as np, importlib.util
sys.path.insert(0,'/home/user/work')
from segments import SEGS, E
spec=importlib.util.spec_from_file_location('ra','/home/user/work/rebuild_audio.py')
src_txt=open('/home/user/work/rebuild_audio.py').read()
OFF=eval(src_txt[src_txt.index('OFFSETS = ')+10:].split('\n')[0])
FD=1001/24000; SR=8000; FINAL=sys.argv[1]
def run(c): return subprocess.run(c,capture_output=True,check=True).stdout
def audio(p,t,d,m): return np.frombuffer(run(['ffmpeg','-v','error','-ss',f'{max(t,0):.6f}','-i',p,'-t',f'{d:.6f}','-map',m,'-ac','1','-ar',str(SR),'-f','f32le','-']),np.float32)
def frames(p,t,n,crop): return np.frombuffer(run(['ffmpeg','-v','error','-ss',f'{t:.6f}','-i',p,'-frames:v',str(n),'-map','0:v:0','-vf',f'{crop}scale=96:72,format=gray','-f','rawvideo','-']),np.uint8).reshape(-1,72,96)[:,:50].astype(np.float32)
def first_frame(src,a):
    o=run(['ffprobe','-v','error','-select_streams','v:0','-read_intervals',f'{max(a-3,0)}%{a+1}','-show_entries','frame=pts_time','-of','csv=p=0',src]).decode().split()
    return min(p for p in (float(x.strip(',')) for x in o if x.strip(',')) if p>=a-1e-6)
n=[int(run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'/home/user/work/seg/{i:02d}.mkv'])) for i in range(len(SEGS))]
starts=np.concatenate([[0],np.cumsum(n)])*FD; worst=0
for i,(s,a,b,label,*_) in enumerate(SEGS):
    ff=first_frame(E[s],a); L=n[i]*FD; crop='' if s==878 else 'crop=960:720:160:0,'; D=OFF[i]/1000; row=[]
    for x in (2.0,L*0.25,L*0.5,L*0.75,L-5.0):
        x=round(x/FD)*FD; T=starts[i]+x
        fin=frames(FINAL,T,72,crop); sv=frames(E[s],ff+x-6*FD,84,'')
        fd=np.abs(np.diff(fin,axis=0)).mean(axis=(1,2))
        errs=[np.mean((fin-sv[k:k+72])**2)+50*np.mean((fd-np.abs(np.diff(sv[k:k+72],axis=0)).mean(axis=(1,2)))**2) for k in range(13)]
        vsh=(int(np.argmin(errs))-6)*FD
        fa=audio(FINAL,T,3.0,'0:a:0'); want=ff+x-D; sa=audio(E[s],want-0.25,3.5,'0:m:language:jpn')
        if want-0.25<0: sa=np.concatenate([np.zeros(int(round(-(want-0.25)*SR)),np.float32),sa])
        fa=(fa-fa.mean())/(fa.std()+1e-9); c=np.correlate(sa-sa.mean(),fa,'valid')
        en=np.sqrt(np.convolve((sa-sa.mean())**2,np.ones(len(fa)),'valid'))+1e-9; c=c/en; k=int(np.argmax(c))
        if 0<k<len(c)-1: y0,y1,y2=c[k-1],c[k],c[k+1]; k=k+0.5*(y0-y2)/(y0-2*y1+y2)
        ash=k/SR-0.25; err=(vsh-ash)*1000; row.append(err); worst=max(worst,abs(err))
    print(f'{i:02d} {label:22} offset {OFF[i]:+6.0f} ms   errors: '+'  '.join(f'{e:+5.1f}' for e in row))
print(f'worst error vs chosen timing: {worst:.1f} ms')
