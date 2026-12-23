import numpy as np,json,sys
sys.path.insert(0,'/home/user/CanonPiece/tools/whole-cake-island')
rd=lambda f:np.fromfile(f,np.uint8).reshape(-1,768).astype(np.float32)
def nz(x):x=x-x.mean(1,keepdims=True);s=np.linalg.norm(x,axis=1,keepdims=True);return x/np.maximum(s,60)
R={};
S={e:nz(rd(f'/home/user/work/wci3/src{e}.raw')) for e in range(791,799)}
for k in (5,6,7,8):
    O=nz(rd(f'/home/user/work/op/op{k}.raw'));q=np.arange(0,len(O),6);Q=O[q]
    best=np.full(len(q),-1.);bi=np.zeros((len(q),2),int)
    for e,X in S.items():
        for a in range(0,len(X),8000):
            M=Q@X[a:a+8000].T;j=M.argmax(1);v=M[np.arange(len(q)),j];w=v>best+1e-4;best[w]=v[w];bi[w]=np.c_[np.full(w.sum(),e),a+j[w]]
    runs=[]
    for i in range(len(q)):
        if best[i]<.97:continue
        e,f=bi[i];off=f-q[i]
        if runs and runs[-1][0]==e and abs(off-runs[-1][3])<=3 : runs[-1][2]=f;runs[-1][5]=q[i];runs[-1][6]+=1
        elif runs and runs[-1][0]==e and i+1<len(q) and False:pass
        else:runs.append([e,f,f,off,q[i],q[i],1])
    # merge same-offset runs split by static-shot jumps
    out=[]
    for r in runs:
        if r[6]<3:continue
        if out and out[-1][0]==r[0] and abs(out[-1][3]-r[3])<=4:out[-1][2]=r[2];out[-1][5]=r[5];out[-1][6]+=r[6]
        else:out.append(r)
    R[k]=[[int(x) for x in r] for r in out]
    print('OP',k,len(O),'frames');
    for r in R[k]:print('  ',r[0],r[1],r[2],'op',r[4],r[5])
json.dump(R,open('/home/user/work/wci3/opm.json','w'))
