import subprocess, sys, numpy as np
path=sys.argv[1]
SR=8000; HOP=16  # 2 ms
def env(stream,t0,dur):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',path,'-t',str(dur),'-map',stream,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=len(a)//HOP; e=np.log(np.sqrt((a[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-4)
    o=np.maximum(0,e[3:]-e[:-3]); o=np.concatenate([np.zeros(3),o])
    return (o-o.mean())/(o.std()+1e-9)
for t0 in map(float,sys.argv[2:]):
    j=env('0:a:0',t0,60); e=env('0:a:1',t0-3,66)
    c=np.correlate(e,j,'valid')/len(j); lags=(np.arange(len(c))*2-3000)
    k=int(np.argmax(c)); z=(c[k]-c.mean())/c.std()
    top=np.argsort(c)[-3:][::-1]
    print(f'{path.split("/")[-1][:16]} t={t0:6.0f}: eng vs jpn {lags[k]:+5d} ms (z={z:.1f}; next {[int(lags[i]) for i in top[1:]]})')
