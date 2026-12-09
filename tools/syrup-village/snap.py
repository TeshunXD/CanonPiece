import sys, json
sys.path.insert(0,'/home/user/CanonPiece/tools/arc-kit'); import arckit as K
from cuts import CUTS, OFF
SRC=lambda e: f'/home/user/work/sv/src/One Piece - {e:03d}.mkv'
SUBS=lambda e: [f'/home/user/work/sv/subs/e{e}.s4.ass', f'/home/user/work/sv/subs/e{e}.s3.ass']
def cands(ep, lo, hi, side):
    mid=(lo+hi)/2; win=(hi-lo)/2+0.05
    r,_=K.rank_cuts(SRC(ep), mid, win, SUBS(ep), side, off_ms=OFF[ep])
    out=[(pen-abs(c-mid)*1.5, c, n) for pen,c,n in r if lo-0.02<=c<=hi+0.02 and not n[0].startswith('requested')]
    if not out: out=[(pen-abs(c-mid)*1.5, c, n) for pen,c,n in r if lo-0.02<=c<=hi+0.02]
    return out
res=[]
for ep,a0,a1,b0,b1,R,note in CUTS:
    O=cands(ep,a0,a1,'out'); I=cands(ep,b0,b1,'in')
    best=None
    for po,co,no in O:
        for pi,ci,ni in I:
            if ci-co<1: continue
            # without a target, remove as much as the windows allow (out early, in late)
            s=po+pi+(0.3*abs((ci-co)-R) if R else -0.05*(ci-co))
            if best is None or s<best[0]: best=(s,co,ci,no,ni)
    s,co,ci,no,ni=best
    print(f'ep{ep} cut {co:8.3f} -> {ci:8.3f} ({ci-co:5.1f}s) {note}\n   out: {"; ".join(no)}\n   in:  {"; ".join(ni)}', flush=True)
    res.append((ep,round(co,3),round(ci,3),note))
json.dump(res,open('snapped.json','w'))
