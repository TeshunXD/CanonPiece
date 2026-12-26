"""snap.py: move every edge that is within 14 frames of a real shot change onto it, unless that clips speech or a subtitle line. Rewrites trims.txt and build_wn1.py."""
import re, sys, numpy as np
if sys.argv[1:] != ['go']: sys.exit('rewrites the edit list: run "snap.py go"')
import check as K
from build_wn1 import SEGS, W
F = 1001 / 24000; mv = {}
def spoken(e, a, b): v = K.V[e]; return (v[int((a + 1) * F / .032):int((b + 1) * F / .032) + 1] > .5).any()
def ok(e, f, k, side):
    """side 'e': f is the first frame removed; 's': f is the first frame kept"""
    shrink = (side == 'e' and k < f) or (side == 's' and k > f); lo, hi = min(f, k), max(f, k)
    if spoken(e, lo, hi): return False
    for p, q, s, t in K.L[e]:
        cut = max(0, min(q, hi) - max(p, lo))              # frames of the line inside the moved stretch
        if not cut: continue
        if shrink and cut > 6 and not (side == 'e' and p >= lo) : return False
        if not shrink and ((side == 'e' and p > lo) or (side == 's' and q < hi)): return False   # a scrap of another line would show
    return True
for i, s in enumerate(SEGS):
    for f, side in ((s[1], 's'), (s[2], 'e')):
        e = s[0]; c = K.C[e]; near = sorted([int(k) for k in c if 0 < abs(k - f) <= 14] , key=lambda k: abs(k - f))
        if f in c or not near: continue
        if s[3] in ('Opening', 'To Be Continued'): continue
        for k in near:
            if ok(e, f, k, side): mv[(e, f)] = k; break
t = open('trims.txt').read().split('\n'); n = 0
for i, l in enumerate(t):
    if l[:1].isdigit():
        e, a, b = map(int, l.split()[:3]); a2, b2 = mv.get((e, a), a), mv.get((e, b), b); n += (a2, b2) != (a, b); t[i] = f'{e} {a2} {b2}'
open('trims.txt', 'w').write('\n'.join(t))
o = open('build_wn1.py').read().split('\n')
for i, l in enumerate(o):
    m = re.match(r' \((\d+), ', l)
    if m:
        e = int(m[1]); h, x, r = l.partition(', '); o[i] = h + x + re.sub(r'\d{3,5}', lambda g: str(mv.get((e, int(g[0])), int(g[0]))), r)
open('build_wn1.py', 'w').write('\n'.join(o)); print(len(mv), 'edges moved')
