"""tight.py OUT.txt [strength]: small trims in the wordless stretches of the edit. In every stretch nobody speaks in, it looks for the piece whose loss is least noticeable:
one side always sits on a shot change, sound and picture on both sides must fit, a breath stays after each line, and footage the pacing model calls slow goes first.
Writes EP FIRST LAST ROUGH SLOW lines; every one of them is then looked at (look.py) before it goes into trims.txt."""
import sys, json, numpy as np
sys.path[:0] = [".", "../arc-kit"]; import pace as P; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
from sheet import lines
W, F, SPF = B.W, 1001 / 24000, 2002; M = json.load(open(P.MODEL)); G = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; out = []
KEEP, MIN, MAX = 26, 14, int(sys.argv[3]) if len(sys.argv) > 3 else 9999   # quiet frames that stay in a stretch, shortest removal
def main():
    for e in B.EPS:
        E = P.Ep(W, e); p = P.score(M, P.features(E)); slow = np.zeros(E.n)
        for s, v in zip(E.shots, p): slow[s[0]:s[1]] = v
        C = np.array(sorted(set(map(int, np.load(f'{W}/cuts{e}.npy'))))); a = np.memmap(f'{W}/a{e}.f32', np.float32, 'r'); v = np.load(f'{W}/vj{e}.npy')
        t = v[np.minimum(((np.arange(E.n) + 1) * F / .032).astype(int), len(v) - 1)] > .5
        for x, y, s, l in lines(e):
            if s != 'On Top' or True: t[max(int(x), 0):int(y) + 2] = 1
        side = {}; sd = lambda f, k: side.setdefault((f, k), P.side(a[(f + 1) * SPF - 24500:(f + 1) * SPF - 500] if k == 0 else a[(f + 1) * SPF + 500:(f + 1) * SPF + 24500]))
        def rough(x, y):
            s0, s1 = sd(x, 0), sd(y, 1); g = np.clip((np.maximum(s0[0], s1[0]) + 62) / 25, 0, 1); return float((np.abs(s0[0] - s1[0]) * g).mean()) + .15 * abs(s0[1] - s1[1])
        def best(u, w, keep, first, last):
            """quiet stretch u..w: the best single removal inside it"""
            c = [int(k) for k in C if u <= k <= w]; mid = list(range(u + 8, w - 4, 8)); O = None
            for y in c + [None]:
                for x in (c + mid if y is not None else c):
                    ys = [y] if y is not None else [k for k in mid if k > x + MIN]
                    for z in ys:
                        n = z - x
                        if n < MIN or n > MAX or (w - u) - n < keep: continue
                        i = np.searchsorted(C, x, 'right') - 1; j = np.searchsorted(C, z, 'right')
                        if x != C[i] and x - max(C[i], first) < 12 or j < len(C) and z != C[j - 1] and C[j] - z < 14: continue   # no flashes left behind
                        if x - first < 12 or last - z < 12: continue
                        cc = float(E.z[x - 1] @ E.z[z])
                        if cc > .88: continue
                        q = slow[x:z].mean(); val = n * F * (.45 + 1.1 * q)   # slow footage is worth more
                        r = rough(x, z); s = val * G - max(0, r - 3.5) * .28 - (.25 if z not in c else 0)
                        if r < 9.5 and s > .35 and (O is None or s > O[0]): O = (s, x, z, r, q)
            return O
        for s in B.SEGS[1:-1]:
            if s[0] != e: continue
            f0, f1 = s[1], s[2]; q = ~t[f0:f1]; d = np.diff(np.r_[0, q.astype(int), 0])
            for u, w in zip(np.where(d == 1)[0] + f0, np.where(d == -1)[0] + f0):
                u, w = int(u), int(w); todo = [(u + 5 * (u > f0), w - 4 * (w < f1), KEEP)]
                while todo:
                    x, y, k = todo.pop()
                    if y - x < k + MIN: continue
                    o = best(x, y, k, f0, f1)
                    if o: out.append((e, o[1], o[2], round(o[3], 1), round(float(o[4]), 2))); todo += [(x, o[1] - 20, 30), (o[2] + 20, y, 30)] if o[2] - o[1] > 0 else []
        print(e, sum(o[0] == e for o in out), round(sum(o[2] - o[1] for o in out if o[0] == e) * F / 60, 1), 'min', flush=True)
    out.sort(); open(sys.argv[1], 'w').write(''.join(' '.join(map(str, o)) + '\n' for o in out)); print(len(out), round(sum(o[2] - o[1] for o in out) * F / 60, 1), 'min')
main()
