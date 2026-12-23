import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/user/work/wci3/refine.py').read())
L={}
for e in KEEP:
    k=KEEP[e][:].astype(int);
    for a,b,oa,ob,x in K[e]:k[a:b-4]=1     # scenes the reference moved elsewhere count as kept
    lo=min(a for a,*_ in K[e]);hi=max(b for _,b,*_ in K[e])
    if e==798:hi=31350
    if e in(796,797,798):lo=max(lo,5861 if e==796 else 7600)
    k[:lo]=-9;k[hi:]=-9
    # whole scenes dropped or not matched (over 25 s) are story choices, not pacing
    d=np.diff(np.r_[1,(k!=0).astype(int),1])
    for a,b in zip(np.flatnonzero(d==-1),np.flatnonzero(d==1)):
        if (b-a)*FD>25:k[a:b]=-9
    L[str(e)]=k.astype(np.int8)
np.savez_compressed('/home/user/work/wci3/op_labels.npz',**L);print({e:(int((v==1).sum()),int((v==0).sum())) for e,v in L.items()})
