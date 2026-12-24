"""Find footage that drags and joins that jar, without anyone watching.

  pace.py prep  WORK EP VIDEO SUBS.ass      fingerprints, mono sound and shot cuts for one episode (once per episode)
  pace.py train WORK LABELS.npz             fit the drag model on what a reference edit kept; prints accuracy on episodes left out
  pace.py drag  WORK BUILD_MODULE [N]       worst N drags in an edit, in output time
  pace.py trims WORK BUILD_MODULE [N]       a trim for each of the worst N drags (whole shots, quiet join), with trims.jpg to look at
  pace.py joins WORK BUILD_MODULE MIX.wav   every join against the show's own shot changes; lists only the unnatural ones

BUILD_MODULE needs SEGS rows (ep, start_frame, end_frame, label, ...). WORK holds src<ep>.raw (48x16 gray), a<ep>.f32 (48 kHz mono),
cuts<ep>.npy and s<ep>_cr.ass. The model (pace_model.json) is learned from One Pace's edit of eps 792-798: it predicts what those
editors would trim INSIDE a scene. It knows nothing about the manga, so story scenes still have to be checked on the pages."""
import importlib, json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = f'{HERE}/pace_model.json'; FD = 1001 / 24000; SPF = 2002
NAMES = ['log shot length', 'motion', 'log motion', 'speech share', 'gap since speech', 'gap to speech', 'wordless stretch', 'seen before', 'like last shot', 'loudness', 'loudness change', 'wordless x length', 'wordless x still', 'brightness']

def prep(W, ep, video, subs):
    V = 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray'
    P = [subprocess.Popen(['ffmpeg', '-v', 'fatal', '-y', '-i', video, '-filter_complex', f"[0:v]split[p][q];[p]{V}[u];[q]select='not(mod(n,8))',scale=214:120[v]",   # one decode for both
        '-map', '[u]', '-fps_mode', 'passthrough', '-f', 'rawvideo', f'{W}/src{ep}.raw', '-map', '[v]', '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', f'{W}/th{ep}.rgb',
        '-map', '0:a:m:language:jpn', '-ac', '1', '-ar', '48000', '-f', 'f32le', f'{W}/a{ep}.f32'])]
    if any(p.wait() for p in P): sys.exit('ffmpeg failed')
    if os.path.abspath(subs) != os.path.abspath(f'{W}/s{ep}_cr.ass'): open(f'{W}/s{ep}_cr.ass', 'wb').write(open(subs, 'rb').read())
    x = np.fromfile(f'{W}/src{ep}.raw', np.uint8).reshape(-1, 768).astype(np.float32); d = np.r_[0, np.abs(np.diff(x, axis=0)).mean(1)]; c = []
    for i in range(6, len(d) - 8):   # a local peak, with a different picture 3 frames before and after
        if d[i] >= 9 and d[i] >= d[i-4:i+5].max() and np.abs(x[i-3] - x[i+3]).mean() > 12 and d[i] > 1.6 * np.median(d[i-5:i+6]) and (not c or i - c[-1] >= 10): c.append(i)
    np.save(f'{W}/cuts{ep}.npy', np.array(c)); print(ep, len(x), 'frames', len(c), 'shots')

def lines(W, ep):
    T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':')); o = []
    for l in open(f'{W}/s{ep}_cr.ass', encoding='utf-8', errors='replace'):
        if not l.startswith('Dialogue'): continue
        p = l.rstrip('\n').split(',', 9); t = re.sub(r'\{.*?\}', '', p[9]).replace('\\N', ' ').strip()
        if t and not t.isupper(): o.append((T(p[1]) / FD - 1, T(p[2]) / FD - 1, t))
    return sorted(o)

class Ep:
    def __init__(s, W, ep):
        x = np.fromfile(f'{W}/src{ep}.raw', np.uint8).reshape(-1, 768).astype(np.float32); s.n = len(x); s.lum = x.mean(1)
        s.d = np.r_[0, np.abs(np.diff(x, axis=0)).mean(1)]; s.lines = lines(W, ep)
        y = x - x.mean(1, keepdims=True); s.z = y / np.maximum(np.linalg.norm(y, axis=1, keepdims=True), 60)
        a = np.memmap(f'{W}/a{ep}.f32', np.float32, 'r'); k = min(len(a) // SPF, s.n); s.db = np.full(s.n, -60.)
        s.db[:k] = 10 * np.log10((np.array(a[:k * SPF]).reshape(k, SPF) ** 2).mean(1) + 1e-6)
        s.talk = np.zeros(s.n, bool)
        for p, q, _ in s.lines: s.talk[max(int(p), 0):int(q)] = 1
        c = sorted({0, *map(int, np.load(f'{W}/cuts{ep}.npy')), s.n}); s.shots = []
        for u, v in zip(c, c[1:]):
            for i in range(u, v, 96):   # long shots in 4 s pieces, so a stretched hold shows
                if v - i >= 8: s.shots.append((i, min(i + 96, v), u, v))

def features(E, shots=None):
    """one row per piece of shot; what came before is taken from the same list, so it also works on an edited order"""
    shots = shots or [(E, *t) for t in E.shots]; F = []; pos = np.cumsum([0] + [t[2] - t[1] for t in shots])
    talk = np.concatenate([t[0].talk[t[1]:t[2]] for t in shots]); n = len(talk); i = np.arange(n)
    last = np.maximum.accumulate(np.where(talk, i, -240)); nxt = np.minimum.accumulate(np.where(talk, i, n + 240)[::-1])[::-1]
    key = np.array([t[0].z[(t[1] + t[2]) // 2] for t in shots]); pl = -30.
    for k, (e, a, b, u, v) in enumerate(shots):
        p, q = pos[k], pos[k + 1]; m = float(np.median(e.d[a + 1:b])) if b - a > 1 else 0; sp = float(e.talk[a:b].mean()); ln = np.log((v - u) * FD)
        g0, g1 = min(p - last[p], 240) * FD, min(nxt[q - 1] - q + 1, 240) * FD; L = float(e.db[a:b].mean())
        j = [x for x in range(max(0, k - 40), k)]; sim = float((key[j] @ key[k]).max()) if j else 0; prev = float(key[k - 1] @ key[k]) if k else 0
        w = 0 if sp > .15 else np.log1p(max(g0, 0) + max(g1, 0) + (q - p) * FD)
        F.append([ln, m, np.log(m + .1), sp, max(g0, 0), max(g1, 0), w, sim, prev, L / 10, (L - pl) / 10, (1 - sp) * ln, (1 - sp) / (m + .5), float(e.lum[a:b].mean()) / 64]); pl = L
    return np.array(F)

def fit(X, y, w, l2=3.):
    mu, sd = X.mean(0), X.std(0) + 1e-6; Z = np.c_[(X - mu) / sd, np.ones(len(X))]; t = np.zeros(Z.shape[1]); R = np.eye(len(t)) * l2; R[-1, -1] = 0
    for _ in range(30):
        p = 1 / (1 + np.exp(-Z @ t)); h = w * p * (1 - p) + 1e-9; t += np.linalg.solve(Z.T @ (Z * h[:, None]) + R, Z.T @ (w * (y - p)) - R @ t)
    return dict(mu=mu.tolist(), sd=sd.tolist(), t=t.tolist())
def score(M, X): return 1 / (1 + np.exp(-(np.c_[(X - M['mu']) / np.array(M['sd']), np.ones(len(X))] @ np.array(M['t']))))
def auc(y, p, w): 
    o = np.argsort(p); y, w = y[o], w[o]; neg = np.cumsum(w * (1 - y)); return float((w * y * neg).sum() / ((w * y).sum() * (w * (1 - y)).sum()))

def train(W, labels):
    L = np.load(labels); D = {}
    for ep in sorted(L.files, key=int):
        E = Ep(W, ep); X = features(E); k = L[ep]; lab = np.array([k[a:b].mean() if b <= len(k) else -1 for a, b, *_ in E.shots])   # 1 kept, 0 dropped, -9 not judged
        ok = lab >= 0; D[ep] = X[ok], 1 - lab[ok], np.array([b - a for a, b, *_ in E.shots])[ok] / 48
    A = []; allp = []; ally = []; allw = []
    for ep in D:
        T = [D[x] for x in D if x != ep]; M = fit(np.concatenate([t[0] for t in T]), np.concatenate([t[1] for t in T]), np.concatenate([t[2] for t in T]))
        X, y, w = D[ep]; p = score(M, X); y = (y > .5) * 1.; A.append(auc(y, p, w)); allp += [p]; ally += [y]; allw += [w]
        print(ep, f'left out: ranks a trimmed shot above a kept one {A[-1]:.0%} of the time; {(w*y).sum()*2*1.001:.0f} of {w.sum()*2*1.001:.0f} s trimmed')
    p, y, w = map(np.concatenate, (allp, ally, allw)); o = np.argsort(-p); base = float((w * y).sum() / w.sum()); M = fit(*[np.concatenate([D[e][i] for e in D]) for i in range(3)])
    for frac in (.05, .1, .2):
        k = o[np.cumsum(w[o]) <= frac * w.sum()]; print(f'worst {frac:.0%} of footage: {(w[k]*y[k]).sum()/w[k].sum():.0%} of it was trimmed by the reference (chance {base:.0%})')
    M.update(auc=float(np.mean(A)), base=base, p90=float(np.quantile(p, .9)), p80=float(np.quantile(p, .8)), names=NAMES); json.dump(M, open(MODEL, 'w'), indent=1)
    print('mean', f'{np.mean(A):.3f}'); print({n: round(t, 2) for n, t in zip(NAMES, M['t'])})

def edit(W, mod):
    sys.path.insert(0, os.getcwd()); B = importlib.import_module(mod); E = {}; out = []
    for s in B.SEGS:
        ep, a, b = s[:3]; e = E.setdefault(ep, Ep(W, ep) if ep not in E else None); 
        if s[3].startswith('Opening'): out.append(None if not out else out[-1]); out.pop(); continue
        for x, y, u, v in e.shots:
            x, y = max(x, a), min(y, b)
            if y - x >= 6: out.append((e, x, y, max(u, a), min(v, b), ep, s))
    return B, E, out
def drag(W, mod, N=40):
    M = json.load(open(MODEL)); B, E, S = edit(W, mod); p = score(M, features(None, [t[:5] for t in S])); off = {}; q = 0
    for s in B.SEGS: off[id(s)] = q; q += s[2] - s[1]
    at = [off[id(t[6])] + t[1] - t[6][1] for t in S]; hot = p > M['p80']; runs = []
    for k, h in enumerate(hot):
        if h and runs and runs[-1][-1] == k - 1 and S[k][5] == S[k - 1][5]: runs[-1].append(k)
        elif h: runs.append([k])
    tot = sum(t[2] - t[1] for t in S) * FD; R = []
    for r in runs:
        d = sum(S[k][2] - S[k][1] for k in r) * FD
        if d >= 1.7: R.append((float(sum((p[k] - M['base']) * (S[k][2] - S[k][1]) * FD for k in r)), d, r))
    R.sort(key=lambda t: -t[0]); m = sum(r[1] for r in R)
    print(f'{len(R)} slow stretches, {m:.0f} s = {m/tot:.1%} of the edit'); hh = lambda f: f'{int(f*FD//3600)}:{int(f*FD%3600//60):02d}:{f*FD%60:04.1f}'
    for v, d, r in R[:N]:
        k, z = r[0], r[-1]; e = S[k][0]; nx = next((t for a, b, t in e.lines if b > S[z][2]), ''); bf = [t for a, b, t in e.lines if a < S[k][1]]
        print(f'{hh(at[k])}  {d:4.1f} s  p {np.mean(p[r]):.2f}  ep{S[k][5]} {S[k][1]}-{S[z][2]}  after "{(bf or [""])[-1][:38]}" before "{nx[:38]}"')
    json.dump([[S[r[0]][5], S[r[0]][1], S[r[-1]][2], round(at[r[0]] * FD, 2), round(d, 2)] for _, d, r in R], open(f'{W}/drag.json', 'w')); return R

EDG = np.geomspace(60, 9000, 25)
def side(x):   # spectrum in bands, level and steady-tone part of about half a second
    n = 4096; k = range(0, len(x) - n + 1, 1024); P = np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 for i in k]) / 4e5; f = np.fft.rfftfreq(n, 1 / 48000)
    med = np.median(P, 0); return np.array([10 * np.log10(med[(f >= a) & (f < b)].mean() + 1e-7) for a, b in zip(EDG, EDG[1:])]), 10 * np.log10(np.mean(x ** 2) + 1e-7)
def rough(x, c):
    if c < 30000 or c + 30000 > len(x): return None
    (s0, l0), (s1, l1) = side(x[c - 26000:c - 1000]), side(x[c + 1000:c + 26000]); w = np.clip((np.maximum(s0, s1) + 62) / 25, 0, 1)
    y = x[c - 480:c + 480]; j = np.abs(np.diff(y, 2)); click = float(j[430:530].max() / (np.r_[j[:380], j[580:]].max() + 1e-4))
    return float((np.abs(s0 - s1) * w).mean()), abs(l0 - l1) * min(1, max(0, (max(l0, l1) + 50) / 25)), click
def joins(W, mod, mix):
    sys.path.insert(0, os.getcwd()); B = importlib.import_module(mod); rng = np.random.default_rng(1); ref = []
    for ep in sorted({s[0] for s in B.SEGS}):
        a = np.memmap(f'{W}/a{ep}.f32', np.float32, 'r'); c = np.load(f'{W}/cuts{ep}.npy'); c = c[(c > 5500) & (c < 33000)]
        ref += [r for i in rng.choice(c, min(110, len(c)), False) if (r := rough(a, int(i) * SPF))]
    ref = np.array(ref); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mix, '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    print(f'natural shot changes in the show: tone change median {np.median(ref[:,0]):.1f}, 95% under {np.quantile(ref[:,0],.95):.1f} dB'); q = 0; rows = []
    for i, s in enumerate(B.SEGS):
        if i and (r := rough(x, q * SPF)): pc = [float((ref[:, k] < r[k]).mean()) for k in range(3)]; rows.append((max(pc[0], pc[1] if pc[1] > .97 else 0, pc[2] if r[2] > 3 else 0), q * FD, r, pc, B.SEGS[i - 1], s))
        q += s[2] - s[1]
    bad = sorted([r for r in rows if r[0] > .95], key=lambda r: -r[0]); print(f'{len(rows)} joins: {len(bad)} rougher than 95% of natural shot changes (chance alone gives about {len(rows)*.05:.0f})')
    for m, t, r, pc, a, b in bad: print(f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:04.1f}  tone {r[0]:4.1f} dB (rougher than {pc[0]:.0%})  level {r[1]:4.1f} ({pc[1]:.0%})  click {r[2]:.1f}  ep{a[0]} {a[2]} > ep{b[0]} {b[1]}  gap {(b[1]-a[2])*FD if a[0]==b[0] else 0:.1f} s  {b[3][:26]}')
    json.dump([[round(r[1], 2), r[4][0], r[4][2], r[5][0], r[5][1], round(r[0], 3)] for r in rows], open(f'{W}/joins.json', 'w'))
def trims(W, mod, N=30):
    from PIL import Image, ImageDraw
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): R = drag(W, mod)
    R = json.load(open(f'{W}/drag.json'))[:N]; B = importlib.import_module(mod); T = []; E = {}; row = []
    for ep, a, b, t, d in R:
        e = E.setdefault(ep, None) or E.__setitem__(ep, Ep(W, ep)) or E[ep]; snd = np.memmap(f'{W}/a{ep}.f32', np.float32, 'r')
        for s in B.SEGS:   # a drag can run over a join: look inside each piece it touches
            if s[0] != ep: continue
            x0, y0 = max(a - 24, s[1] + 30), min(b + 24, s[2] - 30); c = [u for u in sorted({u for *_, u, v in e.shots}) if x0 <= u <= y0]; best = None
            for i, x in enumerate(c):
                for y in c[i + 1:]:
                    n = (y - x) * FD
                    if n < 1.7 or e.talk[x:y].any() or n > (min(b, s[2]) - max(a, s[1])) * FD * .8 or e.talk[max(x - 3, 0):x].any() and e.talk[x]: continue
                    s0, s1 = side(snd[x * SPF - 26000:x * SPF - 500]), side(snd[y * SPF + 500:y * SPF + 26000]); g = np.clip((np.maximum(s0[0], s1[0]) + 62) / 25, 0, 1)
                    r = float((np.abs(s0[0] - s1[0]) * g).mean()) + .15 * abs(s0[1] - s1[1]) + (4 if float(e.z[x - 1] @ e.z[y]) > .93 else 0); v = r - 1.1 * n
                    if r < 9 and v < 1.5 and (best is None or v < best[0]): best = v, x, y, r
            if best and [ep, best[1], best[2]] not in T: T.append([ep, best[1], best[2]]); row.append((t, best[3]))
    w, h = 150, 84; M = 18; S = Image.new('RGB', (-(-len(T) // M) * (7 * w + 8), min(M, len(T)) * (h + 4)), (160, 0, 0))
    for i, (ep, a, b) in enumerate(T):
        th = np.memmap(f'{W}/th{ep}.rgb', np.uint8, 'r').reshape(-1, 120, 214, 3)
        for j, f in enumerate([a - 10] + [int(a + (b - a) * (k + .5) / 5) for k in range(5)] + [b + 10]):
            I = Image.fromarray(np.array(th[min(f // 8, len(th) - 1)])).resize((w, h)); D = ImageDraw.Draw(I)
            if j in (0, 6): D.rectangle((0, 0, w - 1, h - 1), outline=(0, 255, 0), width=3)
            if not j: D.rectangle((0, 0, 104, 14), fill=0); D.text((4, 1), f'{i} {ep} {(b-a)*FD:.1f}s r{row[i][1]:.0f}', fill=(255, 255, 0), font_size=12)
            S.paste(I, ((i // M) * (7 * w + 8) + j * w, (i % M) * (h + 4)))
    S.save(f'{W}/trims.jpg', quality=85); json.dump(T, open(f'{W}/trims.json', 'w')); print(len(T), 'trims', round(sum(b - a for _, a, b in T) * FD), 's')
if __name__ == '__main__':
    c, *a = sys.argv[1:] or ['']
    {'prep': prep, 'train': train, 'drag': lambda W, m, n=40: drag(W, m, int(n)), 'joins': joins, 'trims': lambda W, m, n=30: trims(W, m, int(n))}.get(c, lambda *_: sys.exit(__doc__))(*a)
