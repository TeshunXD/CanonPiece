"""prep_eng.py EP: English sound of one episode on the Japanese track's clock (so B.LATE and B.OFF hold for both), its speech map and loudness.
The distance between the two tracks is measured on music and effects (whitened match, 12 s windows) and printed; one shift per steady stretch."""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/wn'; SR = 48000; e = int(sys.argv[1])
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f'{W}/src/{e}.mkv', '-map', '0:a:m:language:eng', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
J = np.load(f'{W}/s_jpn{e}.npy', mmap_mode='r'); H = 16000; mj = np.asarray(J[::3], np.float32).mean(1); me = x[::3].mean(1); N = 1 << 18; fr = np.fft.rfftfreq(N, 1 / H); R = []
for t in range(4, int(min(len(mj), len(me)) / H) - 16, 6):   # how much later the English is, up to 2 s
    a = mj[t * H:(t + 12) * H]; b = me[(t - 2) * H:(t + 14) * H]
    if np.abs(a).max() < .01 or np.abs(b).max() < .01: continue
    X = np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)); X[(fr < 80) | (fr > 7000)] = 0; X /= np.abs(X) ** .5 + 1e-9; c = np.fft.irfft(X, N)[:4 * H]; i = int(c.argmax()); q = c[i] / c.std()
    if q > 9: R.append((t, (i / H - 2) * 1000, q))
D = np.array([r[1] for r in R]); m = np.median(D); near = np.abs(D - m) < 3; steps = [(r[0], round(r[1], 1)) for r, k in zip(R, near) if not k]
sh = int(round(m * 48)); y = x[sh:] if sh >= 0 else np.concatenate([np.zeros((-sh, 2), np.float32), x]); np.save(f'{W}/s_eng{e}.npy', y.astype(np.float16)); k = y[:len(y) // 3 * 3].mean(1).reshape(-1, 3).mean(1)
np.save(f'{W}/ve{e}.npy', np.asarray(get_vad_model()(k[:len(k) // 512 * 512].copy())).ravel()); b = y[240 * SR:1370 * SR].mean(1); print(e, 'windows', len(R), 'English later by', round(float(m), 2), 'ms, agree', int(near.sum()), 'body rms', round(20 * np.log10(np.sqrt((b.astype(np.float64) ** 2).mean())), 2), 'others', steps[:14], 'len', round(len(x) / SR, 1), round(len(J) / SR, 1), flush=True)
