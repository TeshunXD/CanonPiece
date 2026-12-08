import subprocess, sys, json, numpy as np, glob
path=glob.glob('/home/user/work/src/One Piece - 001*')[0]; a,b=153.654,765.973
SR=8000;HOP=16
def load(st):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{a-1:.3f}','-i',path,'-t',f'{b-a+2:.3f}','-map',st,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=len(x)//HOP; e=np.log(np.sqrt((x[:n*HOP].reshape(n,HOP)**2).mean(1))+1e-4)
    o=np.maximum(0,e[3:]-e[:-3]); return np.concatenate([np.zeros(3),o])
J=load('0:a:0'); En=load('0:a:1')
W=2000; out=[]
for st in range(500, len(J)-W-500, 250):     # 4 s windows every 0.5 s
    j=J[st:st+W]; j=(j-j.mean())/(j.std()+1e-9)
    best=None
    lags=range(-10,60)                        # D from -20 to +118 ms in 2 ms steps
    cs=[]
    for k in lags:
        e=En[st+k:st+k+W]; e=(e-e.mean())/(e.std()+1e-9); cs.append(float((j*e).mean()))
    cs=np.array(cs); m=int(np.argmax(cs)); z=(cs[m]-cs.mean())/(cs.std()+1e-9)
    out.append((a-1+st*0.002+2.0, list(lags)[m]*2, round(z,1), round(cs[m],2)))
json.dump(out,open('/home/user/work/seg03_dmap.json','w'))
for t,d,z,c in out[::4]: print(f'{t:7.1f} {d:+4d} z={z:4.1f} r={c:.2f}')
