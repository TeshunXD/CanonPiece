"""off_wn.py: how late each episode's Japanese sound sits against its own picture, relative to the others. Same picture + same sound pairs: opening, eyecatch card, To Be Continued card.
Then replayed scenes (next episode's recap repeats shots of the one before)."""
import numpy as np, sys
W = '/home/user/work/wn'; SR = 48000; F = 1001 / 24000; EPS = [890, 891, 892, 893, 894, 897, 898, 899, 900, 901, 902, 903, 904, 905, 906, 908, 909]
R = {e: np.memmap(f'{W}/src{e}.raw', np.uint8, 'r') for e in EPS}; R = {e: r[:len(r) // 768 * 768].reshape(-1, 768) for e, r in R.items()}; S = {e: np.load(f'{W}/s_jpn{e}.npy', mmap_mode='r') for e in EPS}
def get(e, t, d): return np.asarray(S[e][int(t * SR):int((t + d) * SR)], np.float32).mean(1)
def lag(a, b, w):
    N = 1 << int(np.ceil(np.log2(len(b) + 1))); B = np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)); f = np.fft.rfftfreq(N, 1 / SR); B[f < 100] = 0; c = np.fft.irfft(B, N)[:int(2 * w * SR)]; i = int(c.argmax()); k = b[i:i + len(a)]
    return round((i / SR - w) * 1000, 1), round(float(c[i] / np.sqrt((a ** 2).sum() * (k ** 2).sum() + 1e-9)), 2)
def card(name, ref, f0, n, lo, hi, eps):
    T = np.asarray(R[ref][f0:f0 + n:4], np.int16); a = get(ref, (f0 + 1) * F, n * F); o = []
    for e in eps:
        d, f = min(((np.abs(np.asarray(R[e][f:f + n:4], np.int16) - T).mean(), f) for f in range(lo, min(hi, len(R[e]) - n))))
        o.append((e, 'no match', round(float(d), 1)) if d > 8 else (e, f, f - f0, *lag(a, get(e, (f + 1) * F - .4, n * F + .8), .4)))
    print(name, *o, sep='\n   ', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'op': card('opening old', 890, 1500, 200, 1400, 1600, [890, 891]); [card(f'opening new {f}', 905, f, 200, f - 150, f + 150, EPS[2:]) for f in (900, 1800, 2700)]
    elif sys.argv[1] == 'card': card(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), EPS)
    elif sys.argv[1] == 'rep':
        for p, q in zip(EPS, EPS[1:]):
            X = np.asarray(R[q][3400:7500], np.int16)[:, ::4]; o = []
            for f in range(3600, len(R[p]) - 1500, 47):
                T = np.asarray(R[p][f], np.int16)
                if T.std() < 18: continue
                d = np.abs(X - T[::4]).mean(1); g = int(d.argmin()) + 3400
                if d.min() > 3: continue
                n = 60; A = np.asarray(R[p][f:f + n:3], np.int16)
                if np.abs(np.diff(A, axis=0)).mean() < 1: continue
                E = [np.abs(np.asarray(R[q][g + k:g + k + n:3], np.int16) - A).mean() for k in range(-5, 6)]; k = int(np.argmin(E))
                if E[k] > 2.5 or np.sort(E)[1] < E[k] + .3: continue
                g += k - 5; r = lag(get(p, (f + 1) * F, 2.5), get(q, (g + 1) * F - .4, 3.3), .4)
                if r[1] > .5: o.append((f, g, *r))
            print(p, '->', q, 'median', np.median([v[2] for v in o]) if o else None, len(o), o[:12], flush=True)
