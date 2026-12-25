"""truesync.py MODULE_DIR MODULE FILE LANG: sound against the episodes at the pictures' REAL timestamps"""
import sys,subprocess,numpy as np; sys.path.insert(0,sys.argv[1]); B=__import__(sys.argv[2]); f,l=sys.argv[3:5]; F=1001/24000;SR=48000
def au(p,m,t,d): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t-3:.6f}' if t>3 else '0','-i',p,'-ss','3' if t>3 else f'{t}','-t',str(d),'-map',m,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
LATE=getattr(B,"LATE",0); p=0;R=[]
for s in B.SEGS:
    n=s[2]-s[1]
    if n*F>9:
        t=(p+n/2)*F-2; a=au(f,'0:a',t,4); b=au(B.SRCS[s[0]],f'0:a:m:language:{l}',(s[1]+n/2+LATE)*F-2-.25,4.5); N=1<<19
        c=np.fft.irfft(np.fft.rfft(b,N)*np.conj(np.fft.rfft(a,N)),N)[:int(.5*SR)]; R.append(round(.25*1000-int(c.argmax())/48,1))
    p+=n
print(f.split('/')[-1],'ms (+ = sound late):',R)
