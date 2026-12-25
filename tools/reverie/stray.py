"""stray.py: a shot change hiding in the last/first 14 frames of a piece = a flash of the wrong shot"""
import numpy as np, build_rv as B
W=B.W; c={}
for s in B.SEGS:
    e,a,b=s[:3]
    if e not in c: n=len(np.load(f'{W}/cuts{e}.npy')); r=np.memmap(f'{W}/src{e}.raw',np.uint8); c[e]=r[:len(r)//768*768].reshape(-1,768).astype(np.int16)
    X=c[e]; d=lambda k: np.abs(X[k]-X[k-1]).mean()
    for k in list(range(a+1,a+14))+list(range(b-14,b)):
        if 0<k<len(X) and d(k)>9: print(e,a,b,'jump at',k,round(d(k),1),'start+' if k<b-14 else 'end-',min(k-a,b-k))
