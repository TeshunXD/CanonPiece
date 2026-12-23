import json,re,sys
import numpy as np
exec(open('gapl.py').read().split("T=0;G=[]")[0])
rd=lambda f:np.fromfile(f,np.uint8).reshape(-1,768).astype(np.float32)
def nz(x):x=x-x.mean(1,keepdims=True);s=np.linalg.norm(x,axis=1,keepdims=True);return x/np.maximum(s,40)
SR={};OP={k:nz(rd(f'/home/user/work/op/op{k}.raw')) for k in '5678'}
C={e:np.load(f'cuts{e}.npy').astype(int).ravel() for e in range(792,799)}
KEEP={}
for e in sorted(K):
    X=nz(rd(f'src{e}.raw'));kept=np.zeros(len(X)+50,bool)
    byk={}
    for a,b,oa,ob,k in K[e]:byk.setdefault(k,[]).append((a,b-5,oa,ob))
    for k,v in byk.items():
        v.sort(key=lambda r:r[2]);Q=OP[k]
        sc=[];pr=[]
        for i,r in enumerate(v):
            b0,p0=0,-1
            for j in range(i):
                if v[j][1]-8<=r[0] and v[j][3]<=r[2] and (r[0]-v[j][1])-(r[2]-v[j][3])>-40 and sc[j]>b0:b0,p0=sc[j],j
            sc.append(b0+r[1]-r[0]+6);pr.append(p0)
        i=int(np.argmax(sc));w=[]
        while i>=0:w.append(v[i]);i=pr[i]
        w=w[::-1]
        for r in w:kept[r[0]:r[1]+1]=1
        for L,N in zip(w,w[1:]):
            o0,o1=L[3],N[2];s0,s1=L[1],N[0];g=o1-o0;D=s1-s0
            if g<=0 or D<=0:continue
            if D-g<6 or g>3000 or D>5000:
                if abs(D-g)<6 or 0<=g-D<30:kept[s0:s1]=1
                continue
            n=D-g+1;t=np.arange(g);best=None
            M=Q[o0:o1]@X[s0:s1+1].T   # g x D+1
            # dp over offset d=0..n-1 (src = s0+t+d), monotone, penalty per jump
            S=np.full((g,n),-9.);
            for i in t:S[i]=M[i,i:i+n]
            dp=S[0].copy();dp[1:]-=.8;bk=np.zeros((g,n),np.int32)
            for i in range(1,g):
                c=np.maximum.accumulate(dp);ix=np.where(dp>=c,np.arange(n),0);ix=np.maximum.accumulate(ix)
                j=c-.8;stay=dp>=j;bk[i]=np.where(stay,np.arange(n),ix);dp=np.where(stay,dp,j)+S[i]
            dp[:-1]-=.8;d=int(dp.argmax())
            for i in range(g-1,-1,-1):
                if S[i,d]>.6:kept[s0+i+d]=1
                d=bk[i,d]
    # close holes <10
    k=kept.copy();i=0
    KEEP[e]=k
T=0;OUT=[]
for e in sorted(KEEP):
    k=KEEP[e];S=subs(e)
    for s in SEGS:
        if s[0]!=e or s[3]=='Opening':continue
        z=np.r_[1,k[s[1]:s[2]],1].astype(int);d=np.diff(z);A=np.flatnonzero(d==-1)+s[1];B=np.flatnonzero(d==1)+s[1]
        for a,b in zip(A,B):
            if b-a<16 or a>=33080 or (e==798 and a>31200):continue
            sn=lambda f:min(C[e],key=lambda c:abs(c-f));ca,cb=sn(a),sn(b)
            T+=b-a;OUT.append((e,int(a),int(b)))
            tx=[('' if p>=a-6 and q<=b+6 else '~')+t for p,q,t in S if min(q,b)-max(p,a)>8]
            print(e,a,b,f'{(b-a)*FD:.1f}s cut{ca-a:+d}{cb-b:+d} |',' / '.join(tx)[:260])
print(T*FD,len(OUT));json.dump(OUT,open('drops.json','w'))
