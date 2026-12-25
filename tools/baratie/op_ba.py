"""op_ba.py: the opening song of ep 19 in Japanese. It is the recording of Syrup Village's ep 9 opening (placed at 696 ms, approved by eye), 24.9 ms further on in this file: 721 ms."""
import subprocess, numpy as np
W = '/home/user/work/ba'; SR = 48000; n = int(2662 * 2002); s = int(.7209 * SR)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/19.mkv', '-t', '115', '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
y = np.load(f'{W}/s_jpn19.npy', mmap_mode='r+'); y[:s] = 0; y[s:n] = x[:n - s]; y.flush()
r = lambda a: round(float(20 * np.log10(np.sqrt((np.asarray(a, np.float64) ** 2).mean()) + 1e-9)), 1)
print('level around the end of the opening, 0.25 s steps:', [r(y[n + int(t * SR):n + int((t + .25) * SR)]) for t in np.arange(-3, 2, .25)])
