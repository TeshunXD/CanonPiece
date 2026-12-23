import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/user/work/wci3/smooth.py').read().split("drop=0")[0])
N=json.load(open('seg5.json'))
J={};L=[l for l in open('js.txt')]
for i,l in enumerate(L):J[i+1]=l
for i in range(1,len(N)):
    s,t=N[i-1],N[i];l=J[i]
    if s[3]=='Opening' or s[7] or s[5]>1:continue
    if 'MUSIC CUT' in l:s[5]=round(max(s[5],min(1.0,free(s[0],s[2],1))),2)
    if 'BURSTS' in l or 'JUMP' in l:
        t[4]=round(max(t[4],min(.8,free(t[0],t[1],-1))),2);t[6]=round(max(t[6],min(.3,free(t[0],t[1],1))),2)
json.dump(N,open('seg6.json','w'))
for i,s in enumerate(N):
    if s[3]=='Opening':continue
    for p,q,t in subs2(s[0]):
        if t.isupper():continue
        o=0
        for u in N:
            if u[0]==s[0]:o+=max(0,min(q,u[2])-max(p,u[1]))
        if (s[1]<=p<s[2] or s[1]<q<=s[2]) and o<(q-p)*.8 and (q-p-o)>9 and o>4:print(s[0],s[1],s[2],f'{int(p)}-{int(q)} kept {o/(q-p):.2f} {t}')
