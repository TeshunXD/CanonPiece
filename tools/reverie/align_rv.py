"""align_rv.py EP: moves the English track onto the Japanese clock. The gap is measured in 12 s windows, grouped into steady stretches, and the English is rebuilt stretch by stretch
(changes happen in the breaks of the episode). Speech map redone. The untouched track stays in the mkv."""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/rv'; SR = 48000; e = int(sys.argv[1]); J = np.load(f'{W}/s_jpn{e}.npy', mmap_mode='r')
E = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/{e}.mkv', '-map', '0:a:m:language:eng', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
def lag(t, d, w=1.0, off=0.0):   # English position minus Japanese position, in samples
    a = np.asarray(J[int(t * SR):int((t + d) * SR)], np.float32).mean(1); s = int((t - w + off) * SR); b = E[max(s, 0):s + int((d + 2 * w) * SR)].mean(1); b = np.pad(b, (max(-s, 0), 0))
    if len(a) < d * SR * .9 or len(b) < len(a) + SR // 10 or np.abs(a).max() < .01: return None
    n = 1 << int(np.ceil(np.log2(len(b)))); X = np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < 80) | (f > 7000)] = 0; c = np.fft.irfft(X, n)[:len(b) - len(a) + 1]; i = int(c.argmax()); k = b[i:i + len(a)]
    return i - w * SR + off * SR, float(c[i] / np.sqrt((a ** 2).sum() * (k ** 2).sum() + 1e-9))
P = [(t, *r) for t in np.arange(0, len(J) / SR - 13, 4) for r in [lag(t, 12)] if r and r[1] > .3]; G = []
for t, d, q in P:
    if G and abs(d - np.median(G[-1][2])) < 60: G[-1][1] = t + 12; G[-1][2].append(d)
    else: G.append([t, t + 12, [d]])
G = [g for g in G if len(g[2]) >= 2]; H = []
for g in G:
    if H and abs(np.median(g[2]) - np.median(H[-1][2])) < 60: H[-1][1] = g[1]; H[-1][2] += g[2]
    else: H.append(g)
out = np.zeros((len(J), 2), np.float16); edge = [0] + [int((a[1] + b[0]) / 2 * SR) for a, b in zip(H, H[1:])] + [len(J)]; D = [int(round(np.median(g[2]))) for g in H]
for d, a, b in zip(D, edge, edge[1:]):
    s = max(a + d, 0); k = E[s:b + d]; p = s - d; out[p:p + len(k)] = k
np.save(f'{W}/s_eng{e}.npy', out); m = out.astype(np.float32).mean(1); k = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1); np.save(f'{W}/ve{e}.npy', np.asarray(get_vad_model()(k[:len(k) // 512 * 512].copy())).ravel()); E = out.astype(np.float32)
C = [(int(t), round(r[0] / 48, 1)) for t in np.arange(0, len(J) / SR - 13, 6) for r in [lag(t, 12)] if r and r[1] > .3]
print(e, 'shifts', [(round(a / SR), round(b / SR), round(d / 48, 1), len(g[2])) for a, b, d, g in zip(edge, edge[1:], D, H)], '| after: windows', len(C), 'worst', max((abs(x) for _, x in C)), 'off by >3 ms:', [c for c in C if abs(c[1]) > 3][:12], flush=True)
