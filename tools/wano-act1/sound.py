"""sound.py: where the sound of every kept piece sits in master_jpn.wav against its own picture (0 = as in the episode)."""
import subprocess, collections, numpy as np; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
m = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{B.W}/master_jpn.wav', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); X = {}; R = collections.defaultdict(list); bad = []; print('samples', len(m), 'expected', B.FR * 2002)
for s, p in zip(B.SEGS, B.starts()):
    x = X.setdefault(s[0], np.load(f'{B.W}/s_jpn{s[0]}.npy', mmap_mode='r')); n = min((s[2] - s[1]) // 2, 40); q = (s[2] - s[1]) // 2 - n // 2; a = m[(p + q) * 2002:][:n * 2002]; i = (s[1] + q + B.LATE) * 2002 - 9600
    if i < 0 or np.abs(a).max() < 1e-3: continue
    y = np.asarray(x[i:i + len(a) + 19200], np.float32).mean(1); N = 1 << 18; c = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(a, N)), N)[:19200]; l = (int(c.argmax()) - 9600) / 48; R[s[0]].append(l)
    if abs(l) > 1: bad.append((s[:3], round(l, 1)))
for e in sorted(R): print(e, len(R[e]), 'pieces, worst', round(max(map(abs, R[e])), 2), 'ms')
print('off', bad)
