"""check.py [MODULE]: every edge of the edit against the shot changes, the subtitles and the speech map. Prints only what needs a look."""
import sys, importlib, numpy as np
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('build') else __import__('os').environ.get('BUILD', 'build_wn1')); from sheet import lines
W, F = B.W, 1001 / 24000; R = {}; C = {}; L = {}; V = {}
for e in B.SRCS:
    r = np.memmap(f'{W}/src{e}.raw', np.uint8, 'r'); R[e] = r[:len(r) // 768 * 768].reshape(-1, 768); C[e] = np.load(f'{W}/cuts{e}.npy'); L[e] = lines(e); V[e] = np.load(f'{W}/vj{e}.npy')
talk = lambda e, f: V[e][int((f + 1) * F / .032)] > .5
def jump(e, k): x = np.asarray(R[e][k - 1:k + 1], np.int16); return np.abs(x[1] - x[0]).mean()
def hard(e, k): x = np.asarray(R[e][k - 1:k + 1], float); return np.abs(x[1] - x[0]).mean() > 25 and np.corrcoef(x[0], x[1])[0, 1] < .5
def near(e, f): c = C[e]; k = int(c[np.abs(c - f).argmin()]); return k - f
def main():
    st = list(B.starts()); n = 0
    for i in range(1, len(B.SEGS)):
        a, b = B.SEGS[i - 1], B.SEGS[i]; o = []; same = a[0] == b[0] and a[2] == b[1]
        if same: continue
        n1, n2 = near(a[0], a[2]), near(b[0], b[1]); dip = b[6] > 0 or a[7] > 0
        if n1 and abs(n1) < 14: o.append(f'END {a[2]} near cut {a[2]+n1}')
        if n2 and abs(n2) < 14: o.append(f'START {b[1]} near cut {b[1]+n2}')
        if n1 and n2 and not dip and i > 1: o.append(f'no shot change on either side ({n1:+d},{n2:+d})')
        x, y = np.asarray(R[a[0]][a[2] - 1], float), np.asarray(R[b[0]][b[1]], float); d = np.abs(x - y).mean(); cc = np.corrcoef(x, y)[0, 1]
        if cc > .8 and d < 22 and not dip: o.append(f'JUMP? same picture both sides corr {cc:.2f} diff {d:.0f}')
        for e, f, w in ((a[0], a[2], 'end'), (b[0], b[1], 'start')):
            for p, q, s, t in L[e]:
                if s == 'On Top' and False: continue
                u = f - p if w == 'end' else q - f   # frames of the line that stay
                if p < f < q and 1.5 < u and q - p - u > 1.5: o.append(f'{w} {f}: line {int(p)}-{int(q)} "{t[:40]}" keeps {u:.0f} loses {q-p-u:.0f}')
            if (talk(e, f - 3) and talk(e, f + 1)): o.append(f'{w} {f}: talking')
        for e, s0, s1 in ((a[0], a[1], a[2]), (b[0], b[1], b[2])):
            pass
        for k in range(a[2] - 9, a[2]):
            if hard(a[0], k) and k > a[1]: o.append(f'flash before end: shot change at {k}'); break
        for k in range(b[1] + 1, b[1] + 10):
            if hard(b[0], k) and k < b[2]: o.append(f'flash after start: shot change at {k}'); break
        if o: n += 1; print(f'{int(st[i]*F//60)}:{st[i]*F%60:04.1f} #{i} ep{a[0]} {a[2]} | ep{b[0]} {b[1]} : ' + '; '.join(o))
    print(n, 'of', len(B.SEGS) - 1, 'edges to look at')
if __name__ == '__main__': main()
