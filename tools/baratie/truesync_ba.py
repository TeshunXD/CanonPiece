"""truesync_ba.py FILE LANG: like arc-kit/truesync, with a 2 s search window (this source's tracks sit up to 1.2 s off the picture). Prints reading minus the measured offset."""
import subprocess, sys, numpy as np, build_ba as B
from concurrent.futures import ThreadPoolExecutor
F = 1001 / 24000; f, l = sys.argv[1:3]
E = {**{e: 1184 for e in range(19, 27)}, 22: 1150.2, 25: 1182.4, **{e: 182.4 for e in range(27, 31)}}
J = {19: 1216.6, 20: 1185.4, 21: 1224.8, 22: 1219.1, 23: 1188.8, 24: 1190.9, 25: 1149.2, 26: 1192.6, 27: 1191.5, 28: 1216.1, 29: 1191.9, 30: 1215.7}
def au(p, m, t, d): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t-3:.6f}' if t > 3 else '0', '-i', p, '-ss', '3' if t > 3 else f'{t}', '-t', str(d), '-map', m, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def one(j):
    p, s = j; n = s[2] - s[1]; t = (p + n / 2) * F - 2; a = au(f, '0:a', t, 4); b = au(B.SRCS[s[0]], f'0:a:m:language:{l}', (s[1] + n / 2) * F - 4, 8); N = 1 << 20
    c = np.fft.irfft(np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)), N)[:4 * 48000]; return s[0], t, 2000 - int(c.argmax()) / 48 - (E if l == 'eng' else J)[s[0]] + B.OFF[s[0]]
p = 0; T = []
for s in B.SEGS:
    if (s[2] - s[1]) * F > 9: T.append((p, s))
    p += s[2] - s[1]
R = list(ThreadPoolExecutor(4).map(one, T))
for ep in range(19, 31): print(ep, [round(x[2], 1) for x in R if x[0] == ep])
