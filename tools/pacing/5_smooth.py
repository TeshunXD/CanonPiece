import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/user/work/wci3/recut.py').read().split("extra=[(")[0])
N=json.load(open('seg4.json'));DLG={e:[(p,q) for p,q,t in subs2(e) if not t.isupper()] for e in range(792,799)}
def bd(e,f0,f1):
    y=au(e,f0,f1);n=8192;k=range(0,len(y)-n,2048)
    Z=np.array([np.abs(np.fft.rfft(y[i:i+n]*np.hanning(n)))[15:850] for i in k])/n*4;m=np.median(Z,0)
    t=np.maximum(m-1.5*np.median(m),0);return 10*np.log10((t**2).sum()/2+1e-9),t
def free(e,f,d):  # seconds without speech after (d=1) / before (d=-1) frame f
    r=1.
    for p,q in DLG[e]:
        if d>0 and q>f+2: r=min(r,max(0,(p-f)*FD-.05))
        if d<0 and p<f-2 and q>f-24: r=min(r,max(0,(f-q)*FD-.05))
    return r
drop=0
while 1:
    ch=False
    for i in range(1,len(N)):
        s,t=N[i-1],N[i]
        if s[0]!=t[0] or t[1]<s[2]:continue
        (bs,ts),(bt,tt)=bd(s[0],s[2]-31,s[2]-2),bd(t[0],t[1]+2,t[1]+31)
        same=float((ts*tt).sum()/(np.sqrt((ts**2).sum()*(tt**2).sum())+1e-12));g=(t[1]-s[2])*FD
        ls,lt=lv(au(s[0],s[2]-12,s[2])),lv(au(t[0],t[1],t[1]+12))
        hard=(max(bs,bt)>-40 and same<.5)*1+(min(bs,bt)>-38 and same<.5)*1+(abs(ls-lt)>14 and max(ls,lt)>-28)*1
        if hard and g<(2.6 if hard==1 else 4.2):   # not worth an audible jump
            N[i-1]=[s[0],s[1],t[2],s[3],s[4],t[5],s[6],t[7]];del N[i];drop+=1;ch=True;break
    if not ch:break
for i in range(1,len(N)):
    s,t=N[i-1],N[i]
    if s[3]=='Opening' or (s[5]>.35 or s[7] or t[6]):continue
    s[5]=round(max(.03,min(.5,free(s[0],s[2],1))),2);t[4]=round(max(.02,min(.4,free(t[0],t[1],-1))),2)
json.dump(N,open('seg5.json','w'));T=sum(s[2]-s[1] for s in N)*FD;print('restored',drop,'segs',len(N),f'{int(T//60)}:{T%60:04.1f}')
