"""near.py: a kept piece under 2.9 s between two trims reads as a flicker: put back the smaller trim beside it when it is 7.5 s or less. Repeats until nothing changes."""
import importlib; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
F = 1001 / 24000; k = 0
while True:
    S = B.SEGS; add = set()
    for a, s, b in zip(S[1:], S[2:], S[3:-1]):
        if (s[2] - s[1]) * F >= 2.9: continue
        g = [((q[1] - p[2]) * F, (p[0], p[2], q[1])) for p, q in ((a, s), (s, b)) if p[0] == q[0] and 0 < q[1] - p[2] <= 7.5 / F and not p[7]]
        if g and not add & {x[1] for x in g}: add.add(min(g)[1])
    if not add: break
    k += len(add); open('restore.txt', 'a').write(''.join('%d %d %d\n' % x for x in sorted(add))); importlib.reload(B)
t = B.FR * F; print('put back', k, '; pieces', len(B.SEGS), f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}')
