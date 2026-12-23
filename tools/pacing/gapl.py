import json,sys,re
sys.path.insert(0,'/home/user/CanonPiece/tools/whole-cake-island')
from build_wci03 import SEGS,FD
R=json.load(open('/home/user/work/wci3/opm.json'))
body={'5':20480,'6':2430,'7':0,'8':2430}
K={}
for k,rs in R.items():
    rs=[r for r in rs if r[4]>=body[k] and r[0]>=792]
    p=None
    for r in rs:
        pass
        if k=='7' and 1290<r[4]<3795: continue
        K.setdefault(r[0],[]).append((r[1],r[2]+5,r[4],r[5],k))
def subs(e):
    o=[]
    for l in open(f'/home/user/work/wci3/sub{e}.ass',encoding='utf8'):
        if l.startswith('Dialogue'):
            q=l.rstrip('\n').split(',',9);t=[(lambda h,m,s:int(h)*3600+int(m)*60+float(s))(*x.split(':')) for x in q[1:3]]
            o.append((t[0]/FD-1,t[1]/FD-1,re.sub(r'{.*?}','',q[9]).replace('\\N',' ')))
    return sorted(o)
T=0;G=[]
for e in sorted(K):
    v=sorted(K[e]);S=subs(e)
    # merge pieces continuous in op time
    m=[list(v[0])]
    for a,b,oa,ob,k in v[1:]:
        L=m[-1]
        if a<=L[1]: L[1]=max(L[1],b);L[3]=ob;continue
        if k==L[4] and 0<=oa-L[3] and (a-L[1])-(oa-L[3])<14: L[1]=b;L[3]=ob
        else:m.append([a,b,oa,ob,k])
    prev=0
    for a,b,oa,ob,k in m+[[33200,33200,0,0,0]]:
        for s in SEGS:
            if s[0]==e:
                x,y=max(prev,s[1]),min(a,s[2])
                if y-x>24 and s[3]!='Opening':
                    T+=y-x;tx=[t for p,q,t in S if q>x+6 and p<y-6];G.append((e,x,y));print(e,x,y,f'{(y-x)*FD:.1f}s |',' / '.join(tx)[:330])
        prev=b
print(T*FD,len(G));json.dump(G,open('/home/user/work/wci3/gaps.json','w'))
