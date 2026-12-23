"""How hard each join sounds: joinscore.py BUILD_MODULE FILE_OR_WAV. For every join: level just before/after (dB), and how much of the tonal
bed (music) stops or starts there. A natural scene change has a quiet bed on both sides; MUSIC CUT / MUSIC BURSTS IN / LEVEL JUMP need a new edge or a longer blend."""
import importlib, subprocess, sys, numpy as np
from numpy.lib.stride_tricks import sliding_window_view as win
B = importlib.import_module(sys.argv[1]); SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[2], '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
db = lambda v: 10 * np.log10(float(np.mean(v ** 2)) + 1e-9)
def bed(y):
    """tonal bed in dB: the part of the spectrum that holds still in time (median over ~1 s) and stands out in frequency"""
    n, h = 8192, 1024; k = np.arange(0, len(y) - n, h); S = np.abs(np.fft.rfft(y[k[:, None] + np.arange(n)] * np.hanning(n), axis=1))[:, 15:850] / n * 4
    m = np.median(S, axis=0); t = np.maximum(m - 1.5 * np.median(win(np.pad(m, 15, 'edge'), 31), axis=1), 0); return 10 * np.log10(float((t ** 2).sum()) / 2 + 1e-9), t
for i, (s, p) in enumerate(zip(B.SEGS, B.starts())):
    if not i: continue
    c = p * 2002; a, b = x[c - int(1.3 * SR):c - int(.1 * SR)], x[c + int(.1 * SR):c + int(1.3 * SR)]
    la, lb = db(a[-SR // 2:]), db(b[:SR // 2]); (ba, ta), (bb, tb) = bed(a), bed(b); same = float((ta * tb).sum() / (np.sqrt((ta ** 2).sum() * (tb ** 2).sum()) + 1e-12)); f = []
    if ba > -45 and same < .5 and ba > bb - 6: f.append('MUSIC CUT')
    if bb > -45 and same < .5 and bb > ba - 6: f.append('MUSIC BURSTS IN')
    if abs(la - lb) > 12 and max(la, lb) > -30: f.append('LEVEL JUMP')
    print(f'{p*B.FD:8.1f}  level {la:6.1f} > {lb:6.1f}   bed {ba:6.1f} > {bb:6.1f}  same {same:.2f}  {B.SEGS[i-1][3][:24]:24s} > {s[3][:24]:24s} {" + ".join(f)}')
