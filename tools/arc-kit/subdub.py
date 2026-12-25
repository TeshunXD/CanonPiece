"""subdub.py SUB.mp4 DUB.mp4: music and effects of the finished Sub and Dub against each other every 20 s (ms, + = Dub late)"""
import subprocess, sys, numpy as np
H = 16000; g = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a', '-ac', '1', '-ar', str(H), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
A, B = g(sys.argv[1]), g(sys.argv[2]); N = 1 << 18; f = np.fft.rfftfreq(N, 1 / H); o = []
for t in range(4, len(A) // H - 14, 20):
    a = A[t * H:(t + 10) * H]; b = B[int((t - .5) * H):int((t + 10.5) * H)]; X = np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)); X[(f < 80) | (f > 6000)] = 0; c = np.fft.irfft(X, N)[:H]; i = int(c.argmax()); k = b[i:i + len(a)]
    q = c[i] / np.sqrt((a ** 2).sum() * (k ** 2).sum() + 1e-9)
    if q > .4: o.append((t, round((i / H - .5) * 1000, 1), round(float(q), 2)))
v = np.array([x[1] for x in o]); print(len(o), 'windows; within 3 ms:', int((abs(v) <= 3).sum()), '; others:', [x for x in o if abs(x[1]) > 3])
