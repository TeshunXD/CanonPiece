"""Moves any edge that leaves a few stray frames of the neighbouring shot onto the real shot change. snap.py [write]"""
import sys, re, numpy as np
import build_rd as B
R = {}
def raw(e): return R.setdefault(e, np.fromfile(f'{B.W}/src{e}.raw', np.uint8).reshape(-1, 768).astype(np.float32)) if e not in R else R[e]
S = [list(s) for s in B.SEGS]; n = 0
for i, s in enumerate(S):
    x = raw(s[0]); d = lambda f: np.abs(x[f] - x[f - 1]).mean()
    for side in (1, 2):
        if (side == 1 and i < 2) or s[2] == 32991 and side == 2: continue
        e = s[side]; r = range(e + 1, e + 13) if side == 1 else range(e - 12, e)
        c = [f for f in r if d(f) > 30 and d(f) > 2.4 * max(d(k) for k in (f - 3, f - 2, f + 2, f + 3)) and np.abs(x[max(f - 2, 0)] - x[f + 1]).mean() > 11]
        near = [f'{k:+d}:{d(e+k):.0f}' for k in range(-6, 12) if d(e + k) > 7]
        if c: t = c[-1] if side == 1 else c[0]; print(i, s[:4], 'start' if side == 1 else 'end', '->', t, near); s[side] = t; n += 1
if 'write' in sys.argv:
    t = open('build_rd.py').read(); i = t.index('SEGS = [\n'); j = t.index('\n]\n', i) + 3
    open('build_rd.py', 'w').write(t[:i] + 'SEGS = [\n' + ''.join(f"    ({s[0]}, {s[1]}, {s[2]}, {s[3]!r}, {', '.join(f'{v:g}' for v in s[4:])}),\n" for s in S) + ']\n' + t[j:])
print(n, 'edges moved')
