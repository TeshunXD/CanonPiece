"""prep_rv.py EP: both soundtracks of one episode (half floats to save disk), speech maps, and how far English sits from Japanese"""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/rv'; SR = 48000; e = int(sys.argv[1]); M = get_vad_model(); Y = {}
for l in ('jpn', 'eng'):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/{e}.mkv', '-map', f'0:a:m:language:{l}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    np.save(f'{W}/s_{l}{e}.npy', x.astype(np.float16)); m = x.mean(1); b = m[240 * SR:1370 * SR]; del x; Y[l] = m[::1]; k = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1)
    np.save(f'{W}/v{l[0]}{e}.npy', np.asarray(M(k[:len(k) // 512 * 512].astype(np.float32).copy())).ravel()); print(e, l, 'body rms dB', round(20 * np.log10(np.sqrt((b ** 2).mean())), 2), 'len', round(len(m) / SR, 3), flush=True)
R = []
for t in range(10, 1430, 20):
    a, b = Y['jpn'][t * SR:(t + 16) * SR], Y['eng'][(t - 2) * SR:(t + 18) * SR]
    if len(b) < 20 * SR or np.abs(a).max() < .01: continue
    n = 2 ** 21; A = np.fft.rfft(a, n); Bf = np.fft.rfft(b, n); X = Bf * np.conj(A); f = np.fft.rfftfreq(n, 1 / SR); X[(f < 100) | (f > 6000)] = 0; c = np.fft.irfft(X, n)[:4 * SR]; i = int(c.argmax()); q = c[i] / np.sqrt((a**2).sum() * (b[i:i + len(a)]**2).sum() + 1e-9)
    R.append((t, round((i - 2 * SR) / SR * 1000, 1), round(float(q), 2)))
print(e, 'eng minus jpn ms:', [r for r in R if r[2] > .3], flush=True)
