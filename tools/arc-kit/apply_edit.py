"""Write chosen changes into a build module: apply_edit.py WORK MODULE trims 1,2,5 (numbers from trims.jpg)  |  apply_edit.py WORK MODULE soft"""
import importlib, json, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
import pace as P
W, mod, what = sys.argv[1:4]; B = importlib.import_module(mod); S = [list(s) for s in B.SEGS]; LN = {}
def quiet(ep, f, d, top):
    r = top
    for p, q, _ in LN.setdefault(ep, P.lines(W, ep)):
        if d > 0 and q > f + 2: r = min(r, max(.03, (p - f) * P.FD - .05))
        if d < 0 and p < f - 2: r = min(r, max(.02, (f - q) * P.FD - .05))
    return round(r, 2)
if what == 'soft':
    for i, (po, fo, pr, fi) in json.load(open(f'{W}/soft.json')).items(): i = int(i); S[i-1][5], S[i-1][7], S[i][4], S[i][6] = po, fo, pr, fi
else:
    T = json.load(open(f'{W}/trims.json'))
    for k in map(int, sys.argv[4].split(',')):
        ep, a, b = T[k]; i = next(i for i, s in enumerate(S) if s[0] == ep and s[1] < a and b < s[2]); s = S[i]
        S[i:i+1] = [[ep, s[1], a, s[3], s[4], quiet(ep, a, 1, .5), s[6], 0], [ep, b, s[2], s[3], quiet(ep, b, -1, .4), s[5], 0, s[7]]]
p = f'{mod}.py'; t = open(p).read(); i = t.index('SEGS = [\n'); j = t.index('\n]\n', i) + 3
open(p, 'w').write(t[:i] + 'SEGS = [\n' + ''.join(f"    ({s[0]}, {s[1]}, {s[2]}, {s[3]!r}, {', '.join(f'{v:g}' for v in s[4:])}),\n" for s in S) + ']\n' + t[j:])
n = sum(s[2] - s[1] for s in S) * P.FD; print(len(S), 'pieces', f'{int(n//3600)}:{int(n%3600//60):02d}:{n%60:04.1f}')
