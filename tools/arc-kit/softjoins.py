"""Second go at rough joins, sound only (no picture edge moves): softjoins.py WORK BUILD_MODULE
Takes the joins pace.py marked rough, tries longer tails, earlier lead-ins and gentler fades that never bring in or bury a spoken line,
and prints new (pre, post, fade-in, fade-out) values for the ones that improve."""
import importlib, itertools, json, os, sys, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
import pace as P
W, mod = sys.argv[1:3]; B = importlib.import_module(mod); J = json.load(open(f'{W}/joins.json')); A = {}; LN = {}; R = {}
def snd(ep): return A.setdefault(ep, np.memmap(f'{W}/a{ep}.f32', np.float32, 'r')) if ep not in A else A[ep]
def free(ep, f, d):
    r = 1.2
    for p, q, _ in LN.setdefault(ep, P.lines(W, ep)):
        if d > 0 and q > f + 2: r = min(r, max(0, (p - f) * P.FD - .05))
        if d < 0 and p < f - 2: r = min(r, max(0, (f - q) * P.FD - .05))
    return r
def mix(s, t, post, fo, pre, fi):
    H = 48000 * 2; o = np.zeros(2 * H, np.float32); x, y = snd(s[0]), snd(t[0]); a = s[2] * 2002 + int(B.LATE[s[0]] * 48000); b = t[1] * 2002 + int(B.LATE[t[0]] * 48000)
    L = int(post * 48000); u = np.array(x[a - H:a + L]); F = min(max(int((post + fo) * 48000), 240), len(u)); u[-F:] *= np.cos(np.linspace(0, np.pi / 2, F)); u = u[:2 * H]; o[:len(u)] += u
    L = int(pre * 48000); v = np.array(y[b - L:b + H]); F = max(int((pre + fi) * 48000), 240); v[:F] *= np.sin(np.linspace(0, np.pi / 2, F)); o[H - L:H - L + len(v)] += v; return o, H
i = 1
for t, *_, m in J:
    s, n = B.SEGS[i - 1], B.SEGS[i]
    if m > .95 and s[3] != 'Opening':
        now = P.rough(*mix(s, n, s[5], s[7], n[4], n[6])); val = lambda r: r[0] + .25 * r[1] + max(0, r[2] - 3); best = (val(now), s[5], s[7], n[4], n[6], now)
        a, b, c, d = free(s[0], s[2], 1), free(n[0], n[1], -1), free(s[0], s[2], -1), free(n[0], n[1], 1)
        for po, fo, pr, fi in itertools.product((s[5], .3, .6, 1.), (s[7], .3, .6), (n[4], .2, .5, .8), (n[6], .25, .5)):
            if (po > a and po != s[5]) or (pr > b and pr != n[4]) or (fo > c and fo != s[7]) or (fi > d and fi != n[6]): continue
            r = P.rough(*mix(s, n, po, fo, pr, fi)); v = val(r) + .8 * (fo + fi)
            if v < best[0] - .4: best = (v, po, fo, pr, fi, r)
        print(f'{t:8.1f} join {i}: {now[0]:.1f}/{now[1]:.1f} -> {best[5][0]:.1f}/{best[5][1]:.1f}', best[1:5]); R[i] = best[1:5]
    i += 1
json.dump(R, open(f'{W}/soft.json', 'w'))
