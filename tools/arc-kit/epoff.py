import numpy as np,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
SR=48000;F=1001/24000
def lag(a,b,w):
    N=1<<int(np.ceil(np.log2(len(b)+1)));B=np.fft.rfft(b,N)*np.conj(np.fft.rfft(a,N));f=np.fft.rfftfreq(N,1/SR);B[f<100]=0;c=np.fft.irfft(B,N)[:int(2*w*SR)];i=int(c.argmax());k=b[i:i+len(a)];return round((i/SR-w)*1000,1),round(float(c[i]/np.sqrt((a**2).sum()*(k**2).sum()+1e-9)),2)
def run(W,eps,ref,cards,get):
    R={e:np.memmap(f'{W}/src{e}.raw',np.uint8,'r') for e in eps};R={e:r[:len(r)//768*768].reshape(-1,768) for e,r in R.items()}
    for name,f0,n,area in cards:
        T=np.asarray(R[ref][f0:f0+n:6],np.int16);o=[]
        a=get(ref,(f0+1)*F,n*F)
        for e in eps:
            lo,hi=area;best=min(((np.abs(np.asarray(R[e][f:f+n:6],np.int16)-T).mean(),f) for f in range(lo,min(hi,len(R[e])-n),1)))
            if best[0]>14: o.append((e,'no match',round(best[0],1)));continue
            f=best[1];b=get(e,(f+1)*F-.3,n*F+.6);o.append((e,f-f0,*lag(a,b,.3)))
        print(name,o,flush=True)
C={}
def rv(e,t,d,L='jpn'): return np.asarray(np.load(f'rv/s_{L}{e}.npy',mmap_mode='r')[int(t*SR):int((t+d)*SR)],np.float32).mean(1)
def rs(e,t,d): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t-5:.4f}' if t>5 else '0','-i',f'rs/src/{e}.mkv','-ss','5' if t>5 else f'{t:.4f}','-t',f'{d:.4f}','-map','0:a:m:language:jpn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
if sys.argv[1]=='rv': run('rv',range(878,890),889,[('opening',3000,300,(2800,3300)),('TBC card',33089,115,(32800,33600)),('eyecatch',int(sys.argv[2]),100,(14000,26000))] if len(sys.argv)>2 else [('opening',3000,300,(2800,3300)),('TBC card',33089,115,(32800,33600))],rv)
else: run('rs',range(517,523),522,[('op a',2000,300,(300,8000)),('op b',3000,300,(300,8000)),('op c',3600,200,(300,8000))],rs)
