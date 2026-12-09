import sys
sys.path.insert(0,'/home/user/CanonPiece/tools/arc-kit'); import arckit as K
from cuts import OFF
for q in sys.argv[1:]:
    ep,lo,hi,side=q.split(':'); ep=int(ep); lo=float(lo); hi=float(hi)
    mid=(lo+hi)/2
    r,_=K.rank_cuts(f'src/One Piece - {ep:03d}.mkv',mid,(hi-lo)/2,[f'subs/e{ep}.s4.ass',f'subs/e{ep}.s3.ass'],side,off_ms=OFF[ep])
    print(f'== ep{ep} {side} {lo}-{hi}')
    for pen,c,n in sorted((p-abs(c-mid)*1.5,c,n) for p,c,n in r)[:5]: print(f'   {c:9.3f} {pen:5.1f} {"; ".join(n)}')
