import io,contextlib,numpy as np,json
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/user/work/wci3/refine.py').read())
import build_wci03 as Bd
from build_wci03 import LATE,SPF
def subs2(e):
    o=[]
    for l in open(f'/home/user/work/wci3/s{e}_cr.ass',encoding='utf8'):
        if l.startswith('Dialogue'):
            q=l.rstrip('\n').split(',',9);t=[(lambda h,m,s:int(h)*3600+int(m)*60+float(s))(*x.split(':')) for x in q[1:3]]
            o.append((t[0]/FD-1,t[1]/FD-1,re.sub(r'{.*?}','',q[9]).replace('\\N',' ')))
    return sorted(o)
A_={e:np.memmap(f'a{e}.f32',np.float32,'r') for e in KEEP}
def au(e,f0,f1):
    s=f0*SPF+int(LATE[e]*48000);return A_[e][max(s,0):f1*SPF+int(LATE[e]*48000)]
W_=np.hanning(4096)
def spec(x):
    if len(x)<4096:return np.full(24,-60.)
    P=np.mean([np.abs(np.fft.rfft(x[i:i+4096]*W_))**2 for i in range(0,len(x)-4095,2048)],0)
    ed=np.geomspace(60,8000,25)/48000*4096
    return np.array([10*np.log10(P[int(a):max(int(b),int(a)+1)].mean()/4e5+1e-7) for a,b in zip(ed,ed[1:])])
lv=lambda x:10*np.log10(np.mean(x**2)+1e-7) if len(x) else -70
extra=[(792,19038,19038)]
D={}
for e,a,b in OUT:
    if e==792 and 19000<=a<23445:continue
    D.setdefault(e,[]).append([a,b])

if __name__=='__main__' :
    new=[];log=[];tot=0
    for s in SEGS:
        e,sa,sb,lab,pre,post,fi,fo=s
        if lab=='Opening' or lab=='Germa':
            if lab=='Opening':new.append(s)
            continue
        if lab.startswith('Yonji'):sa=23440
        S=subs2(e);cur=sa;pcs=[]
        ds=sorted(d for d in D.get(e,[]) if d[1]>sa and d[0]<sb)
        m=[]
        for d in ds:
            d=[max(d[0],sa),min(d[1],sb)]
            if m and d[0]-m[-1][1]<20:m[-1][1]=d[1]
            else:m.append(d)
        end=sb;first=True;P=[pre,post,fi,fo]
        for a,b in m:
            if a<=sa+4: # head
                c=[x for x in C[e] if b-20<=x<=b+30] or [b];cur=int(min(c,key=lambda x:abs(x-b)));sa=cur;log.append((e,'HEAD',cur));continue
            if b>=sb-4:
                c=[x for x in C[e] if a-20<=x<=a+30] or [a];end=int(min(c,key=lambda x:abs(x-a)));log.append((e,'TAIL',end));continue
            L=b-a
            co=sorted({a,*[int(x) for x in C[e] if a-36<=x<=a+min(36,L//2)]});ci=sorted({b,*[int(x) for x in C[e] if b-min(36,L//2)<=x<=b+36]})
            best=None
            cuts=set(int(x) for x in C[e])
            for x in co:
                if x<=cur+20:continue
                so=spec(au(e,x-10,x));lo=lv(au(e,x-6,x))
                for y in ci:
                    if y-x<16 or y>=sb-20:continue
                    si=spec(au(e,y,y+10));li=lv(au(e,y,y+6));c=0
                    c+=np.abs(so-si).mean()*.25*max(0,min(1,(max(lo,li)+45)/20))+max(0,min(lo,li)+35)*.08
                    c+=(0 if x in cuts else 4)+(0 if y in cuts else 4)+(abs(x-a)+abs(y-b))*.02
                    for p,q,t in S:
                        if q-p<6 or t.isupper():continue
                        ko=max(0,min(q,x)-max(p,cur));ki=max(0,q-max(p,y)) if q>y else 0
                        if p<x<q-5 and p<x-4: c+=min(6,(q-x)*.25)
                        elif p<x<q-5: c+=.5
                        if p+5<y<q-4: c+=min(8,(y-p)*.3)
                        if x<=p and q<=y and not(a-8<=p and q<=b+8):c+=5
                    if best is None or c<best[0]:best=(c,x,y,lo,li)
            if best is None:continue
            c,x,y,lo,li=best;dur=(y-x)*FD
            if dur<1.6 or (c>5 and dur<3.5) or c>8+dur*.35:
                log.append((e,'SKIP',a,b,f'{dur:.1f}s',f'cost {c:.1f}'));continue
            loud=min(lo,li)>-24
            pcs.append([cur,x,P[0],.18 if loud else .12,P[2],0]);P=[.18 if loud else .10,post,0,fo];cur=y;log.append((e,'CUT',x,y,f'{dur:.1f}s',f'cost {c:.1f} lv {lo:.0f} {li:.0f}'))
        pcs.append([cur,end,P[0],post if end==sb else .15,P[2],fo if end==sb else 0])
        for a,b,*r in pcs:new.append((e,int(a),int(b),lab,*r))
    for l in log:print(*l)
    json.dump(new,open('newsegs.json','w'));T=sum(s[2]-s[1] for s in new);print(len(new),'pieces',T*FD,f'{T*FD//60:.0f}:{T*FD%60:02.0f}')
