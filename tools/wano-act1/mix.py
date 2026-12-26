"""mix.py [jpn|eng]: the Japanese (or English) master. The picture cut stays exact; only the point where the SOUND changes over may move up to 0.6 s to the place
where both sides are wordless and sound most alike, with a crossfade there. A word running over a cut may finish. Prints every join: mix.txt / mix_eng.txt."""
import sys, subprocess, numpy as np
import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
SR, SPF, W = 48000, 2002, B.W; DIP = .35; L8 = int(.02 * SR); LG = sys.argv[1] if len(sys.argv) > 1 else 'jpn'; K = LG[0]
off = lambda e: B.LATE * SPF + round(B.OFF.get(e, 0) * 48)
X, V, FT = {}, {}, {}
def x(e): return X.setdefault(e, np.load(f'{W}/s_{LG}{e}.npy', mmap_mode='r'))
def v(e): return V.setdefault(e, np.load(f'{W}/v{K}{e}.npy'))
def raw(e, n0, n1):
    n0 += off(e); n1 += off(e); s = x(e); a, b = max(n0, 0), min(n1, len(s)); y = np.zeros((n1 - n0, 2), np.float32)
    if b > a: y[a - n0:b - n0] = s[a:b]
    return y
def talk(e, t0, t1):   # speech share of a stretch in seconds of the episode
    if t1 <= t0: return 0.
    k = v(e); o = off(e) / SR; i, j = int((t0 + o) / .032), int((t1 + o) / .032) + 1; k = k[max(i, 0):j]; return float((k > .5).mean() * (t1 - t0)) if len(k) else 0.
def gain(i): return 10 ** (B.GAIN[K]['op' if i == 0 else B.SEGS[i][0]] / 20)
db = lambda y: 20 * np.log10(np.sqrt((np.asarray(y, np.float64) ** 2).mean()) + 1e-6)
ED = np.geomspace(80, 12000, 25)
def bands(y, n=2048, hop=960):   # log band levels every 20 ms
    m = y.mean(1); k = max((len(m) - n) // hop, 0); w = np.hanning(n); S = np.abs(np.fft.rfft(np.stack([m[i * hop:i * hop + n] * w for i in range(k)]), axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    return np.stack([10 * np.log10(S[:, (f >= a) & (f < b)].sum(1) + 1e-5) for a, b in zip(ED, ED[1:])], 1)
def plan(i):
    """join between piece i and i+1: (point, half width) in seconds after the cut, or a dip, or a word that must finish"""
    A, C = B.SEGS[i], B.SEGS[i + 1]; ta, tb = A[2] * SPF / SR, C[1] * SPF / SR; gA, gC = gain(i), gain(i + 1); la, lc = (A[2] - A[1]) * SPF / SR, (C[2] - C[1]) * SPF / SR
    if A[7] or C[6]: return dict(kind='dip')
    if A[0] == C[0] and A[2] == C[1]: return dict(kind='through', c=0, h=.005)
    lim = min(.6, la * .45, lc * .45); a, c = raw(A[0], int((ta - 1) * SR), int((ta + 1) * SR)) * gA, raw(C[0], int((tb - 1) * SR), int((tb + 1) * SR)) * gC
    fa, fc = bands(a), bands(c); at = lambda f, t: f[max(int((t + 1) / .02) - 4, 0):int((t + 1) / .02) + 4].mean(0)
    run = 0.
    while run < .9 and talk(A[0], ta + run - .03, ta + run + .03) > .03 and talk(A[0], ta - .1, ta) > .05: run += .02
    pre = 0.
    while pre < .5 and talk(C[0], tb - pre - .03, tb - pre + .03) > .03 and talk(C[0], tb, tb + .1) > .05: pre += .02
    best = None
    ma, mc = at(fa, -.4), at(fc, .4); alike = float(np.corrcoef(ma, mc)[0, 1]); quiet = min(db(a[:48000]), db(c[48000:])) < -40
    for h in ((.12, .06, .03) if alike > .8 or quiet else (.3, .2, .12, .06, .03)):
        for t in np.arange(-lim, lim + .001, .02):
            if abs(t) + h > lim + .1: continue
            p = talk(A[0], ta + t - h * .6, ta) * 400 if t - h * .6 < 0 else 0          # wanted words lost
            p += talk(C[0], tb, tb + t + h * .6) * 400 if t + h * .6 > 0 else 0
            p += talk(A[0], ta + max(run + .03, 0), ta + t + h * .5) * 400 + talk(C[0], tb + t - h * .5, tb - pre - .03) * 400   # words from cut footage
            d = np.abs(at(fa, t) - at(fc, t)).mean(); lv = max(at(fa, t).max(), at(fc, t).max())
            s = p + d * .5 + max(lv - 8, 0) * .12 + abs(t) * 2.5 + (.3 - h) * 4
            if best is None or s < best[0]: best = (s, float(t), h, p, d)
    return dict(kind='x', c=best[1], h=best[2], bad=best[3], diff=best[4], alike=alike, run=run, pre=pre)
# joins of the English track set by hand from word timings: (ep, end of the piece before): (old sound stops, new sound starts, fade), seconds after the cut
HAND = {(892, 19245): (.38, .06, .04), (900, 24086): (.20, .14, .05), (908, 11822): (.43, .37, .05)} if K == 'e' else {}   # (keys follow the cut: a patched edge needs a new line in sound.txt)
# sound.txt: 'j|e|b EP END | OLD NEW FADE  # why': the same by hand for the patched joins (b = both languages); 'j|e|b EP END | like C H' = crossfade centre and half width
import os
if os.path.exists('sound.txt'):
    for l in open('sound.txt'):
        q = l.split('#')[0].split()
        if q and q[0] in (K, 'b'): HAND[int(q[1]), int(q[2])] = (float(q[5]) + float(q[6]), float(q[5]) - float(q[6]), 2 * float(q[6])) if q[4] == 'like' else tuple(map(float, q[4:7]))
def main():
    st = list(B.starts()); N = B.FR * SPF; out = np.zeros((N, 2), np.float32); P = [plan(i) for i in range(len(B.SEGS) - 1)]
    for i, s in enumerate(B.SEGS):
        e, a, b, lab, _, _, fi, fo = s; g = gain(i); n = (b - a) * SPF; S, E = 0, n; I = O = 240
        l, r = P[i - 1] if i else None, P[i] if i < len(P) else None
        if l and l['kind'] == 'dip':
            I = int((fi or .05) * SR)
            if any(talk(e, a * SPF / SR + k, a * SPF / SR + k + .05) > .03 for k in (.02, .12, .22)): I = int(.05 * SR)
        elif l: S = int((l['c'] - l['h']) * SR); I = max(int(2 * l['h'] * SR), 240)
        if r and r['kind'] == 'dip':
            O = int((fo or .05) * SR); t = b * SPF / SR
            if any(talk(e, t - k - .05, t - k) > .03 for k in (.02, .12, .22, .3)):
                O = int(.05 * SR); k = 0.
                while k < .6 and talk(e, t + k - .03, t + k + .03) > .03: k += .02
                E += int((k + .04) * SR) if k else 0
        elif r:
            E = n + int((r['c'] + r['h']) * SR); O = max(int(2 * r['h'] * SR), 240)
            if r.get('run', 0) > max(r['c'] - r['h'] * .3, 0): E = n + int((r['run'] + .09) * SR); O = max(int(.1 * SR), 240)
        h = HAND.get((B.SEGS[i - 1][0], B.SEGS[i - 1][2])) if i else None
        if h: S = int(h[1] * SR); I = int(h[2] * SR)
        h = HAND.get((e, b))
        if h: E = n + int(h[0] * SR); O = int(h[2] * SR)
        if not r: E = n + B.HOLD * SPF; O = int(.5 * SR)
        y = raw(e, a * SPF + S, a * SPF + E) * np.float32(g); I, O = min(I, len(y) // 2), min(O, len(y) // 2)
        y[:I] *= np.sin(np.linspace(0, np.pi / 2, I))[:, None]; y[-O:] *= np.cos(np.linspace(0, np.pi / 2, O))[:, None]
        q = st[i] * SPF + S; k = max(-q, 0); y = y[k:]; q += k; z = min(q + len(y), N); out[q:z] += y[:z - q]
    F = 1001 / 24000; J = []
    natural = []
    for i, p in enumerate(P):
        c = st[i + 1] * SPF + int(p.get('c', 0) * SR); u, w = db(out[c - 14400:c - 1440]), db(out[c + 1440:c + 14400]); J.append((i, u, w))
        A, C = B.SEGS[i], B.SEGS[i + 1]; t = st[i + 1] * F
        P[i]['row'] = f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f} #{i+1} {A[0]} {A[2]} | {C[0]} {C[1]} {p['kind']} at {p.get('c',0):+.2f} width {2*p.get('h',0):.2f} level {u:.0f} > {w:.0f} alike {p.get('alike',1):.2f} bad {p.get('bad',0):.1f} run {p.get('run',0):.2f} pre {p.get('pre',0):.2f}"
    open(f'{W}/mix{"" if K == "j" else "_eng"}.txt', 'w').write('\n'.join(p['row'] for p in P) + '\n'); print('peak', 20 * np.log10(np.abs(out).max()), 'joins', len(P))
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', '-rf64', 'auto', f'{W}/master_{LG}.wav'], stdin=subprocess.PIPE)
    for k in range(0, N, 1 << 22): pr.stdin.write(out[k:k + (1 << 22)].tobytes())
    pr.stdin.close(); pr.wait()
if __name__ == '__main__': main()
