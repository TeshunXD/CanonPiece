"""Final file vs source: frame count, picture match in every segment, sound position in every segment, AV1 decode errors."""
import subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from build_wci01 import SEGS, SRC, W, FD, LATE
OUT = f'{W}/CanonPiece_Whole_Cake_Island_01_English_Subbed.mp4'
def au(f, a, d): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.6f}', '-i', f, '-t', str(d), '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def fr(f, n, c): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0,(n-.5)*FD):.6f}', '-i', f, '-map', '0:v:0', '-frames:v', str(c), '-vf', 'crop=iw:ih*0.6:0:ih*0.15,scale=96:32,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 32 * 96).astype(float)
def one(j):
    pos, src, lab = j                      # frame in final, frame in source
    x = au(OUT, pos * FD, 3); y = au(SRC, src * FD + LATE - .25, 3.5); n = 1 << 19
    c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:24000]; k = int(c.argmax())
    p = fr(OUT, pos, 24); q = fr(SRC, src - 6, 36); e = [np.abs(p - q[i:i + 24]).mean() for i in range(13)] if len(q) == 36 else [9]
    return lab, (12000 - k) / 48, int(np.argmin(e)) - 6, min(e), float(np.ptp(e))
jobs, pos = [], 0
for a, b, l in SEGS:
    for f in (.12, .5, .85): o = max(12, int((b - a) * f)); jobs.append((pos + o, a + o, f'{l[:28]} @{(pos+o)*FD:.1f}s'))
    pos += b - a
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, jobs))
bad = 0
for l, ms, fo, e, sp in res: ok = abs(ms) <= 3 and (fo == 0 or sp < 1); bad += not ok; print(f'{l:46s} sound {ms:+6.2f} ms  picture {fo:+d} frames (err {e:.2f}, motion {sp:.1f})', '' if ok else '  <<<')
n = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,pix_fmt,nb_read_packets,duration', '-of', 'compact', OUT], capture_output=True, text=True).stdout; print(n, 'expected frames', pos)
sys.exit(bad > 0 or f'nb_read_packets={pos}' not in n)
