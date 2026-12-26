"""thin.py [go]: too many tiny trims chop the music and the rhythm. Puts back a trim inside a scene when it gains little for the risk:
under 3 s always; under 5 s if the sound does not match across it; under 7 s if the shot jumps on itself."""
import re, sys, numpy as np; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
F = 1001 / 24000; S = [list(s) for s in B.SEGS]; M = {}
for l in open(f'{B.W}/mix.txt'):
    m = re.search(r'#(\d+) (\d+) (\d+) \| (\d+) (\d+) (\w+) .*level (-?\d+) > (-?\d+) alike (\S+) bad ([\d.]+)', l); M[tuple(map(int, m.groups()[1:5]))] = (m[6], int(m[7]), int(m[8]), np.nan_to_num(float(m[9]), nan=1.), float(m[10]))
R = {}
def fr(e, f): x = R.setdefault(e, np.memmap(f'{B.W}/src{e}.raw', np.uint8, 'r').reshape(-1, 768)); return np.asarray(x[min(f, len(x) - 1)], np.float32)
def near(p, q): u, v = p - p.mean(), q - q.mean(); return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-6))
def why(a, b, back, ahead):
    if a[0] != b[0] or b[1] < a[2] or a[7] or b[6] or a[1] == 0: return None
    g = (b[1] - a[2]) * F; k = M.get((a[0], a[2], b[0], b[1]), ('x', 0, 0, 1, 0)); same = near(fr(a[0], a[2] - 1), fr(b[0], b[1])); d = np.abs(fr(a[0], a[2] - 1) - fr(b[0], b[1])).mean()
    if g < 3: return 'tiny'
    if g < 7 and k[4] > 0: return 'word'
    if g < 7 and .75 < same < .995 and d > 2: return 'jump'
    if g < 5 and (k[3] < .35 or abs(k[1] - k[2]) > 9): return 'sound'
    if .75 < same < .99 and d > 2: return 'LOOK'
def run():
    N = [S[0]]; c = {}; look = []
    for i in range(1, len(S)):
        a, b = N[-1], S[i]; w = why(a, b, (a[2] - a[1]) * F, (b[2] - b[1]) * F) if len(N) > 1 else None
        if w: c[w] = c.get(w, 0) + 1
        if w and w != 'LOOK': c['s_' + w] = c.get('s_' + w, 0) + (b[1] - a[2]) * F; a[2], a[5], a[7] = b[2], b[5], b[7]
        else:
            if w: look.append((len(N), a[0], a[2], b[1], round((b[1] - a[2]) * F, 1)))
            N.append(list(b))
    return N, c, look
N, c, look = run(); t = (sum(s[2] - s[1] for s in N) + B.HOLD) * F; print({k: round(v) for k, v in c.items()}); print(len(S), '->', len(N), 'pieces', f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:04.1f}'); print('big gaps where the shot meets itself', look)
if 'go' in sys.argv:   # the removed ranges to put back; build_wn1.py reads this file
    kept = {(a[0], a[2], b[1]) for a, b in zip(N, N[1:]) if a[0] == b[0]}
    open('restore.txt', 'a').write(''.join(f'{a[0]} {a[2]} {b[1]}\n' for a, b in zip(S, S[1:]) if a[0] == b[0] and b[1] >= a[2] and (a[0], a[2], b[1]) not in kept))
