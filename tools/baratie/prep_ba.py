"""prep_ba.py EP: both soundtracks on the picture's clock (s_<lang><ep>.npy, half floats) + speech maps (v<j|e><ep>.npy).
These files' English track is in the same place in every episode: 1184 ms early (measured by eye on Romance Dawn, used for Syrup Village). Later files hold it elsewhere (E0, measured on the shared opening song, ba_off.py). The Japanese one drifts per episode and
between the opening and the body, so its distance to the English is measured on music and effects in 12 s windows and it is moved stretch by stretch."""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/ba'; SR = 48000; e = int(sys.argv[1]); E0 = {22: 1.1502, 25: 1.1824, 27: .1824, 28: .1824, 29: .1824, 30: .1824}.get(e, 1.184); D0 = int(E0 * SR); M = get_vad_model()
rd = lambda l: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/{e}.mkv', '-map', f'0:a:m:language:{l}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
J, E = rd('jpn'), rd('eng'); mj, me = J[::3].mean(1), E[::3].mean(1); H = 16000; w = 1.; N = 1 << 18; fr = np.fft.rfftfreq(N, 1 / H)
def lag(t, d=12):   # how far the Japanese track must move to sit on the picture, ms: whitened match with the English; only answers near the other episodes' (1100-1280) count
    a = me[int(t * H):int((t + d) * H)]; u = int((t + (E0 - 1.28) - .1) * H); b = mj[max(u, 0):u + int((d + .4) * H)]
    if u < 0 or len(b) < (d + .4) * H - 2 or np.abs(a).max() < .01: return None
    X = np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)); X[(fr < 80) | (fr > 7000)] = 0; X /= np.abs(X) ** .5 + 1e-9; c = np.fft.irfft(X, N)[:int(.4 * H)]; i = int(c.argmax())
    m = E0 * 1000 - (u + i) / H * 1000 + t * 1000; return (m, float(c[i] / c.std())) if 1100 < m < 1280 else None
P = [(t, *r) for t in np.arange(116, len(me) / H - 14, 6) for r in [lag(t)] if r and r[1] > 9]; G = []
for t, d, q in P:
    if G and abs(d - np.median(G[-1][2])) < 2: G[-1][1] = t + 12; G[-1][2].append(d)
    else: G.append([t, t + 12, [d]])
G = [g for g in G if len(g[2]) >= 3]; K = []
for g in G:
    if K and abs(np.median(g[2]) - np.median(K[-1][2])) < 2: K[-1][1] = g[1]; K[-1][2] += g[2]
    else: K.append(g)
def put(X, parts, n):
    y = np.zeros((n, 2), np.float16)
    for a, b, sh in parts:   # output samples a..b come from X at a-sh
        s = a - sh; p = max(-s, 0); k = X[max(s, 0):b - sh]; y[a + p:a + p + len(k)] = k[:n - a - p]
    return y
n = len(E) + SR; ed = [0] + [int(((a[1] + b[0]) / 2) * SR) + D0 for a, b in zip(K, K[1:])] + [n]; sh = [int(round(np.median(g[2]) * 48)) for g in K]
ye = put(E, [(0, n, D0)], n); yj = put(J, list(zip(ed, ed[1:], sh)), n)
for l, y in (('jpn', yj), ('eng', ye)):
    np.save(f'{W}/s_{l}{e}.npy', y); m = y.astype(np.float32).mean(1); b = m[200 * SR:1370 * SR]; k = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1); np.save(f'{W}/v{l[0]}{e}.npy', np.asarray(M(k[:len(k) // 512 * 512].copy())).ravel())
    print(e, l, 'body rms dB', round(20 * np.log10(np.sqrt((b.astype(np.float64) ** 2).mean())), 2), 'opening', round(20 * np.log10(np.sqrt((m[5 * SR:108 * SR].astype(np.float64) ** 2).mean())), 2))
print(e, 'windows', len(P), 'Japanese moved by ms:', [(round(a / SR), round(b / SR), round(s / 48, 1), len(g[2])) for a, b, s, g in zip(ed, ed[1:], sh, K)], flush=True)
