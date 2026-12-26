"""deflash2.py: wano-act1/deflash.py for plan.txt and trims.txt"""
import sys; sys.path.insert(0,'../wano-act1'); from deflash import end,start
import os
n=0; O=[]
for l in open('plan.txt').read().split('\n'):
    if l[:1].isdigit():
        p=l.split('|'); e=int(p[0]); A=p[1].rstrip('D'); B=p[2].rstrip('D'); a,b=start(e,int(A)),end(e,int(B)); n+=(a!=int(A))+(b!=int(B)); p[1]=p[1].replace(A,str(a)); p[2]=p[2].replace(B,str(b)); o=[]
        for c in p[4].split(): x,y=map(int,c.rstrip('d').split('-')); X,Y=end(e,x),start(e,y); n+=(X!=x)+(Y!=y); o.append(f'{X}-{Y}'+'d'*(c[-1]=='d'))
        p[4]=' '.join(o); l='|'.join(p)
    O.append(l)
open('plan.txt','w').write('\n'.join(O))
if os.path.exists('trims.txt'):
    O=[]
    for l in open('trims.txt').read().split('\n'):
        if l[:1].isdigit(): t=l.split(); e,x,y=map(int,t[:3]); X,Y=end(e,x),start(e,y); n+=(X!=x)+(Y!=y); l=' '.join([str(e),str(X),str(Y),*t[3:]])
        O.append(l)
    open('trims.txt','w').write('\n'.join(O))
print(n,'edges moved')
