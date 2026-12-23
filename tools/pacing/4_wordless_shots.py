import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/user/work/wci3/recut.py').read().split("extra=[(")[0])
from PIL import Image,ImageDraw
N=json.load(open('newsegs.json'));X=[];tot=0
VETO=set(map(tuple,json.load(open('veto.json')))) if __import__('os').path.exists('veto.json') else set()
SRC={}
def fr(e):
    if e not in SRC:SRC[e]=nz(rd(f'src{e}.raw'))
    return SRC[e]
for s in N:
    e,a,b=s[:3]
    if s[3]=='Opening':continue
    S=[(p,q,t) for p,q,t in subs2(e) if q>a and p<b];cur=a
    for p,q,t in S+[(b,b,'')]:
        g=p-cur
        if g*FD>4.4:
            cs=[int(c) for c in C[e] if max(cur+6,a+30)<=c<=min(p-3,b-24)];best=None
            for i,x in enumerate(cs):
                so=spec(au(e,x-10,x));lo=lv(au(e,x-6,x))
                for y in cs[i+1:]:
                    d=y-x
                    if d*FD<1.7 or d>g*.62:continue
                    si=spec(au(e,y,y+10));li=lv(au(e,y,y+6))
                    c=np.abs(so-si).mean()*.25*max(0,min(1,(max(lo,li)+45)/20))+max(0,min(lo,li)+35)*.04
                    # don't jump-cut to a near-identical shot
                    if (fr(e)[x-1]*fr(e)[y]).sum()>.93:c+=1.5
                    v=c-d*FD*.55
                    if (e,x,y) in VETO:continue
                    if c<=3.4 and (best is None or v<best[0]):best=(v,x,y,c)
            if best:X.append([e,best[1],best[2],round(best[3],1)]);tot+=(best[2]-best[1])*FD
        if q>cur:cur=q
json.dump([x[:3] for x in X],open('trim2.json','w'));print(len(X),tot)
W,H=128,72;T={e:np.memmap(f'th{e}.rgb',np.uint8,'r') for e in range(792,799)};print({e:(t.size) for e,t in T.items()})
