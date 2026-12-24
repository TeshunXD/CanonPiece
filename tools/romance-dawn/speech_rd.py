import numpy as np,sys
exec(open('sy.py').read().split("R=100")[0])
from faster_whisper.vad import get_vad_model
M=get_vad_model();P={}
def pr(l,e):
    x=np.fromfile(f'{l}{e}.f32',np.float32);x=x[:len(x)//3*3].reshape(-1,3).mean(1).astype(np.float32);x=x[:len(x)//512*512]
    return np.asarray(M(x)).ravel()
H=.032
for e in(1,2,3,878):
    L=ln(S[e]);j,g=pr('jpn',e),pr('eng',e);np.save(f'vj{e}.npy',j);np.save(f've{e}.npy',g)
    A=PARTS.get(e,[('flash',180,885)])
    for n,a,b in A+([('late',b-(b-a)/2,b) for n,a,b in A if b-a>300]):
        o=[]
        for v in(j,g):
            i0,i1=int(a/H),int(b/H);m=np.zeros(i1-i0)
            for p,q,s,t in L:
                if t.isupper():continue
                m[max(int(p/H)-i0,0):max(int(q/H)-i0,0)]=1
            ks=range(-60,100);c=[np.corrcoef(m,v[max(i0-k,0):i1-k])[0,1] if i0-k>=0 and i1-k<=len(v) else -1 for k in ks];z=int(np.argmax(c));o.append(f'{(z-60)*32:5d} ms (r {c[z]:.2f}, at 0 {c[60]:.2f}, at 1.2s {c[97]:.2f})')
        print(e,n,'jpn',o[0],'| eng',o[1])
