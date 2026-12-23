"""Final file vs both sources, every frame, no seeking. Checks frame count, picture shift per segment, stray frames at the cuts,
and where the sound sits in each segment (0 ms = exactly the planned position)."""
import subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from build_wci01 import SEGS, SRCS, W, LATE, FR, HOLD, starts
OUT = sys.argv[1]; V = 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray'
rd = lambda x: np.frombuffer(x, np.uint8).reshape(-1, 768).astype(np.int16)
def snd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
with ThreadPoolExecutor(4) as ex:
    o = ex.submit(lambda: rd(subprocess.run(['ffmpeg', '-v', 'error', '-i', OUT, '-map', '0:v:0', '-vf', V, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout))
    X = {e: ex.submit(snd, f) for e, f in SRCS.items()}; xo = ex.submit(snd, OUT).result(); X = {e: x.result() for e, x in X.items()}; o = o.result()
S = {777: rd(open(f'{W}/src.raw', 'rb').read()), **{e: rd(open(f'{W}/src{e}.raw', 'rb').read()) for e in (778, 779, 783)}}   # same filter V, decoded from frame 0
bad = len(o) != FR; print('frames', len(o), 'expected', FR); cut = lambda f: np.abs(o[f] - o[f - 1]).mean()
for (ep, a, b, l, pre, post), pos in zip(SEGS, starts()):
    if ep == HOLD[0] and b > HOLD[1]: b = HOLD[1] + 1
    n = b - a; s = S[ep]; e = {k: np.abs(o[pos+8:pos+n-8] - s[a+8+k:a+n-8+k]).mean() for k in range(-3, 4)}; k = min(e, key=e.get); lag = []
    for f in (.2, .5, .75):
        q = int(n * f); m = min(96000, (n - q - 20) * 2002); x = xo[(pos+q)*2002:][:m]; y = X[ep][int((a+q)*2002 + LATE[ep]*48000) - 9600:][:m + 19200]; N = 1 << 18
        cc = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(x, N)), N)[:19200]; lag.append((9600 - int(cc.argmax())) / 48)
    stray = [f'{w}{i:+d}' for w, r in (('start', range(1, 5)), ('end', range(-4, 0))) for i in r if cut((pos if w == 'start' else pos + n) + i) > 28 and abs(np.abs(s[(a if w == 'start' else b) + i] - s[(a if w == 'start' else b) + i - 1]).mean() - cut((pos if w == 'start' else pos + n) + i)) < 15]
    ok = k == 0 and max(map(abs, lag)) <= 3 and not stray; bad |= not ok
    print(f'{l:34s} picture {k:+d} (err {e[k]:.2f}, next {sorted(e.values())[1]:.1f})  sound {" ".join(f"{v:+.1f}" for v in lag)} ms  stray {stray or "none"}', '' if ok else ' <<<')
sys.exit(bool(bad))
