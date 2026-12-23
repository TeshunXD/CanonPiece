"""verify_rd.py sub|dub: the finished file against its sources, every frame, no seeking: frame count, picture shift and stray frames per piece, and where the sound sits (0 ms = as planned)."""
import subprocess, sys, numpy as np
from build_rd import SEGS, W, FR, HOLD, starts
KIND = sys.argv[1]; lang = {'sub': 'jpn', 'dub': 'eng'}[KIND]; OUT = f"{W}/CanonPiece_Romance_Dawn_English_{'Subbed' if KIND == 'sub' else 'Dubbed'}.mp4"
T = 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray'; R = {k: f'{W}/o_{KIND}_{k}.raw' for k in ('w', 'n')}
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-filter_complex', f'[0:v]split[a][b];[a]{T}[w];[b]crop=1440:1080:240:0,{T}[n]', '-map', '[w]', '-fps_mode', 'passthrough', '-f', 'rawvideo', R['w'], '-map', '[n]', '-fps_mode', 'passthrough', '-f', 'rawvideo', R['n'],
    '-map', '0:a', '-ac', '1', '-ar', '48000', '-f', 'f32le', f'{W}/o_{KIND}.f32'], check=True)
rd = lambda f: np.fromfile(f, np.uint8).reshape(-1, 768).astype(np.float32); O = {k: rd(f) for k, f in R.items()}; xo = np.fromfile(f'{W}/o_{KIND}.f32', np.float32)
print('frames', len(O['w']), 'expected', FR, ' sound', round(len(xo) / 48000, 3), 's, picture', round(FR * 1001 / 24000, 3), 's'); bad = len(O['w']) != FR; S = {}; worst = 0
for (ep, a, b, l, *_), pos in zip(SEGS, starts()):
    s = S.setdefault(ep, None) if ep in S else S.setdefault(ep, rd(f'{W}/src{ep}.raw')); o = O['w' if ep == 878 else 'n']; n = b - a; m = 16
    e = {k: np.abs(o[pos+m:pos+n-m] - s[a+m+k:a+n-m+k]).mean() for k in range(-3, 4)}; k = min(e, key=e.get); X = np.load(f'{W}/s_{lang}{ep}.npy', mmap_mode='r'); lag = []
    for f in (.2, .5, .75):
        q = int(n * f); c = min(96000, (n - q - 14) * 2002); c = max(c, 20000); i = (a + q) * 2002 - 9600
        if i < 0: continue
        x = xo[(pos + q) * 2002:][:c]; y = np.asarray(X[i:i + c + 19200]).mean(1); N = 1 << 18; cc = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(x, N)), N)[:19200]; lag.append((9600 - int(cc.argmax())) / 48)
    d = lambda z, f: np.abs(z[f] - z[f - 1]).mean(); stray = [(w, j) for w, r in (('start', range(1, 9)), ('end', range(-8, 0))) for j in r for f in [(pos if w == 'start' else pos + n) + j] if d(o, f) > 30 and d(o, f) > 2.4 * max(d(o, f + t) for t in (-3, -2, 2, 3) if f + t < len(o))]
    ok = k == 0 and max(map(abs, lag)) <= 3 and not stray; bad |= not ok; worst = max(worst, *map(abs, lag)); print(f'{l:28s} picture {k:+d} (err {e[k]:.2f})  sound {" ".join(f"{v:+.1f}" for v in lag)} ms  stray {stray or "none"}', '' if ok else ' <<<')
print('worst sound', worst, 'ms', 'CHECK' if bad else 'ALL OK')
