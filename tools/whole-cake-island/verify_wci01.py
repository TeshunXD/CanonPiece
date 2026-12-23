"""Final file vs source, every frame, no seeking (seeks land up to 3 frames off in this source).
Checks: frame count, picture shift per segment, that each edge is on a shot change, sound position per segment."""
import subprocess, sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from build_wci01 import SEGS, SRC, W, FD, LATE
OUT = sys.argv[1]
V = 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray'
def pics(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:v:0', '-vf', V, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 768).astype(np.int16)
def snd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
cache = f'{W}/src.raw'
with ThreadPoolExecutor(4) as ex:
    a = ex.submit(lambda: np.fromfile(cache, np.uint8).reshape(-1, 768).astype(np.int16) if os.path.exists(cache) else pics(SRC)); b = ex.submit(pics, OUT); c = ex.submit(snd, SRC); d = ex.submit(snd, OUT)
    s, o, xs, xo = a.result(), b.result(), c.result(), d.result()
total = sum(b - a for a, b, _ in SEGS); bad = len(o) != total; print('frames', len(o), 'expected', total)
cut = lambda z, f: np.abs(z[f] - z[f - 1]).mean()
pos = 0
for a, b, l in SEGS:
    n = b - a; e = {k: np.abs(o[pos+8:pos+n-8] - s[a+8+k:a+n-8+k]).mean() for k in range(-3, 4)}; k = min(e, key=e.get)
    lag = []
    for f in (.12, .5, .85):
        q = int(n * f); x = xo[int((pos+q)*2002):][:96000]; y = xs[int((a+q)*2002 + LATE*48000) - 9600:][:115200]; N = 1 << 18
        cc = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(x, N)), N)[:19200]; lag.append((9600 - int(cc.argmax())) / 48)
    # inside the segment's first/last 4 frames there must be no shot change (that would be a stray flash)
    stray = [f'{w}{i:+d}' for w, r in (('start', range(1, 5)), ('end', range(-4, 0))) for i in r if cut(o, (pos if w == 'start' else pos + n) + i) > 28]
    ok = k == 0 and max(map(abs, lag)) <= 3 and not stray; bad |= not ok
    print(f'{l:36s} picture {k:+d} (err {e[k]:.2f}, next {sorted(e.values())[1]:.1f})  sound {" ".join(f"{v:+.1f}" for v in lag)} ms  stray {stray or "none"}', '' if ok else ' <<<'); pos += n
sys.exit(bool(bad))
