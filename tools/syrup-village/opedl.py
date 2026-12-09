"""Reconstruct One Pace's edit as runs of source time: each OP cue -> best episode line (any order)."""
import glob, difflib, json
src=open('optext.py').read(); ns={}
exec(src[:src.index('import bisect')], ns)
LINES=ns['LINES']; norm=ns['norm']; srt=ns['srt']
EP0={}   # offset so ep times are global-ish: ep*2000+t
def best(k, near):
    c=[]
    for li,L in enumerate(LINES):
        kk=L[5]
        if abs(len(kk)-len(k))>0.4*max(len(k),10): continue
        r=difflib.SequenceMatcher(None,k,kk).ratio()
        if r>=0.84: c.append((r,li))
    if not c: return None
    top=max(r for r,_ in c)
    c=[li for r,li in c if r>=top-0.04]
    # prefer the candidate closest to the expected source time
    g=lambda li: LINES[li][1]*2000+LINES[li][2]
    return min(c, key=lambda li: abs(g(li)-near)) if near is not None else (c[0] if len(c)==1 else None)
RUNS={}
for part in sorted(glob.glob('onepace/sv0*.srt')):
    P=part[-6:-4]; cues=[(u,norm(t)) for u,t in srt(part)]; near=None; seq=[]
    for u,k in cues:
        if len(k)<4: continue
        li=best(k, near)
        if li is None: continue
        L=LINES[li]; g=L[1]*2000+L[2]
        seq.append((u, L[1], L[2], L[3], L[4])); near=g+(0 if False else 2)
    # group into runs of constant offset (src - op) within the same episode
    runs=[]
    for u,ep,s,e,t in seq:
        off=s-u
        if runs and runs[-1]['ep']==ep and abs(off-runs[-1]['off'])<1.2 and s>=runs[-1]['s1']-0.5:
            r=runs[-1]; r['s1']=max(r['s1'],e); r['op1']=u+(e-s); r['n']+=1; r['last']=t
        else:
            runs.append(dict(ep=ep,s0=s,s1=e,op0=u,op1=u+(e-s),off=off,n=1,first=t,last=t))
    RUNS[P]=runs
json.dump(RUNS,open('opedl.json','w'))
for P,runs in RUNS.items():
    print('=== part',P)
    for r in runs:
        print(f"  OP {r['op0']:7.1f}-{r['op1']:7.1f}  ep{r['ep']} {r['s0']:7.1f}-{r['s1']:7.1f} n={r['n']:3d}  {r['first'][:28]!r} .. {r['last'][:28]!r}")
