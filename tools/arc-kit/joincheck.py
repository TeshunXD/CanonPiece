"""joincheck.py BUILD_MODULE [NOTES.txt]: faults a viewer sees at joins, measured from the pictures, sound and speech. Run before every encode; look at every flag (seams.py), repair or be able to say why it stays.
flash  1 or 2 frames of the neighbouring shot are left
stray  a few frames of another shot are left at the edge (looks like a flash)      mid    leaves a shot in the middle while something moves (chopped kick, slash, run)
start  enters a shot in the middle while something moves                           short  a kept piece under 2.5 s between two cuts
jump   same scene and same framing on both sides, a bit further on (jump cut)       music  loud sound on both sides that is not the same music
word   speech runs through the edge
Joins are printed worst first by risk (fitted on the owner's 54 Wano notes; joins left out of the fit: the top 20% held 38% of the notes, the top half 62%). None of these faults
alone tells a bad join from a good one, so this is the ORDER to look in, never a reason to skip a join. With NOTES (time first on each line) it also prints how often each fault sits under a note and elsewhere."""
import importlib, sys, numpy as np
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); W = B.W; F = 1001 / 24000; FP, CU, VJ, AU = {}, {}, {}, {}
def fp(e):
    if e not in FP: FP[e] = np.fromfile(f'{W}/src{e}.raw', np.uint8).reshape(-1, 768).astype(np.float32); CU[e] = np.load(f'{W}/cuts{e}.npy').ravel(); VJ[e] = np.load(f'{W}/vj{e}.npy') > .5; AU[e] = np.memmap(f'{W}/a{e}.f32', np.float32, 'r')
    return FP[e]
mv = lambda e, a, b: float(np.abs(np.diff(fp(e)[max(a, 0):b], axis=0)).mean()) if b - a > 1 else 0.
def tone(e, f0, f1):   # level and 12-tone colour of the music in the wordless part of a stretch
    a = np.asarray(AU[e][int((f0 + B.LATE) * 2002):int((f1 + B.LATE) * 2002)]); n = len(a) // 8192
    if n < 2: return 0, np.zeros(12)
    X = np.abs(np.fft.rfft(a[:n * 8192].reshape(n, 8192) * np.hanning(8192), axis=1)).mean(0); f = np.fft.rfftfreq(8192, 1 / 48000); c = np.zeros(12); s = (f > 110) & (f < 2000); np.add.at(c, np.round(12 * np.log2(f[s] / 440)).astype(int) % 12, X[s] ** 2); return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-6), c / (np.linalg.norm(c) + 1e-9)
def faults(p, s):
    e, u, v = p[0], p[1], p[2]; g, a, b = s[0], s[1], s[2]; fp(e); fp(g); R = {}
    out, inn = v - CU[e], CU[g] - a; o = out[out >= -1].min() if (out >= -1).any() else 999; q = -out[out < 0].max() if (out < 0).any() else 999; i = inn[inn >= -1]; i = i.min() if len(i) else 999; r = -inn[inn < 0].max() if (inn < 0).any() else 999
    if 2 <= o <= 14: R['stray'] = int(o)
    if 2 <= i <= 14: R['stray'] = int(min(i, R.get('stray', 99)))
    dv, dg = np.abs(np.diff(fp(e)[v - 12:v + 3], axis=0)).mean(1), np.abs(np.diff(fp(g)[a - 3:a + 12], axis=0)).mean(1)   # 1 or 2 frames of the neighbouring shot, on the encoder's own frame count
    for D, I in ((dv, (9, 10)), (dg, (3, 4))):   # dv[k] = change into frame v-11+k: 10 -> only frame v-1 is the new shot; dg[3] -> only frame a is the old one
        for k in I:
            if D[k] > 9 and D[k] >= D.max() - .01 and D[k] > 1.6 * np.median(D): R['flash'] = 11 - k if D is dv else k - 2
    if o > 14 and q > 2 and (m := max(mv(e, v - 6, v), mv(e, v, v + 6))) > 2.2: R['mid'] = round(m, 1)
    if r > 2 and i > 14 and (m := mv(g, a, a + 6)) > 2.2: R['start'] = round(m, 1)
    if b - a < 60: R['short'] = round((b - a) * F, 1)
    if e == g and 0 < a - v < 4000 and (d := float(np.abs(fp(e)[v - 1] - fp(g)[a]).mean())) < 14: R['jump'] = round(d, 1)
    (l0, c0), (l1, c1) = tone(e, max(u, v - 48), v), tone(g, a, min(b, a + 48))
    if min(l0, l1) > -34 and float(c0 @ c1) < .6: R['music'] = round(float(c0 @ c1), 2)
    for E, f in ((e, v), (g, a)):
        k = int((f + B.LATE) * F / .032)
        if VJ[E][max(k - 3, 0):k + 3].all(): R['word'] = 1
    return R
def risk(p, s):
    e, u, v, g, a, b = p[0], p[1], p[2], s[0], s[1], s[2]; fp(e); c = CU[e]; c = c[c < v - 2]; short = min(v - u, b - a) * F
    z = [np.log1p(min(abs(a - v) * F if e == g else 120, 120)), np.log1p(mv(e, v - 8, v)), -np.log1p(min((v - c.max()) * F if len(c) else 6, 6)), -np.log1p(min(short, 20)), float(bool(p[7] or s[6])), float(short < 2.5)]
    return float(((np.array(z) - [2.55, 1.03, -1.081, -2.233, .05, .055]) / [.94, .988, .476, .612, .217, .227]) @ [.28, .37, .1, .07, .15, .29])
if __name__ == '__main__':
    S = [s for s in B.SEGS]; st = list(B.starts()); T = [x * F for x in st]; hms = lambda t: f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:04.1f}'; Q = [(T[i + 1], S[i], S[i + 1], faults(S[i], S[i + 1])) for i in range(len(S) - 1) if not (S[i][0] == S[i + 1][0] and abs(S[i][2] - S[i + 1][1]) < 2)]
    if len(sys.argv) > 2:
        N = [sum(int(x) * 60 ** k for k, x in enumerate(reversed(l.split()[0].split(':')))) for l in open(sys.argv[2]) if l.strip()]; hit = [any(n - 2.6 <= t <= n + 3.1 for n in N) for t, *_ in Q]; h = sum(hit); print(len(Q), 'joins', h, 'under a note')
        for k in ('flash', 'stray', 'mid', 'start', 'short', 'jump', 'music', 'word'): a = sum(k in r[3] and x for r, x in zip(Q, hit)); b = sum(k in r[3] and not x for r, x in zip(Q, hit)); print(f'{k:6} under notes {a:3} = {100*a/h:.0f}%   elsewhere {b:3} = {100*b/(len(Q)-h):.0f}%')
        for m in (1, 2, 3): print(f'{m}+ faults: under notes', sum(len(r[3]) >= m and x for r, x in zip(Q, hit)), 'elsewhere', sum(len(r[3]) >= m and not x for r, x in zip(Q, hit)))
    else:
        for k, t, p, s, r in sorted(((risk(p, s), t, p, s, r) for t, p, s, r in Q), key=lambda q: -q[0]): print(f'{k:+.2f}', hms(t), f'{p[0]}:{p[2]} -> {s[0]}:{s[1]}', r or '')
