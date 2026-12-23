"""AV1 (SVT preset 8, 10-bit 1080p, CRF 50) + Opus: the owner's choice, ~22 fps here. Encodes the edit in parallel pieces that
meet on its own cuts; finished pieces (p<ep>_<source frames>.ivf) are reused, so a re-edit only encodes what changed."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from build_wci01 import SEGS, W, FD
OUT = f'{W}/CanonPiece_Whole_Cake_Island_01.mp4'
off = {}
for ep in (777, 778, 779, 783, 784, 785):
    p = 0
    for a, b in sorted((s[1], s[2]) for s in SEGS if s[0] == ep): off[ep, a] = p; p += b - a
def piece(s):
    ep, a, b, last, n = s; f = f'{W}/p{ep}_{a}_{b}.ivf'
    if not os.path.exists(f):
        fade = f',fade=t=out:s={n-28}:n=26' if last else ''
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, (off[ep, a] - .5) * FD)), '-i', f'{W}/master{ep}.mkv', '-frames:v', str(n), '-vf', f'setpts=N*1001/24000/TB{fade},format=yuv420p10le',
            '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', '8', '-crf', '50', '-g', '240', '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
        os.rename(f + '.part.ivf', f)
    print('done', f, flush=True); return f
# neighbours that also sit next to each other in the same master become one piece (earlier versions' pieces are reused this way)
jobs = []
for i, (ep, a, b, *_) in enumerate(SEGS):
    if i > 1 and i not in (4, 12) and (i < 16 or jobs[-1][4] + b - a < 3500) and jobs[-1][0] == ep and off[ep, a] == off[ep, jobs[-1][1]] + jobs[-1][4]: j = jobs[-1]; jobs[-1] = (ep, j[1], b, False, j[4] + b - a)
    else: jobs.append((ep, a, b, i == len(SEGS) - 1, b - a))
with ThreadPoolExecutor(4) as ex:
    order = sorted(jobs, key=lambda j: -j[4]); done = dict(zip(order, ex.map(piece, order)))
open(f'{W}/p.txt', 'w').write(''.join(f"file '{done[j]}'\n" for j in jobs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-f', 'concat', '-safe', '0', '-i', f'{W}/p.txt', '-i', f'{W}/master6.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-af', 'volume=1.3dB,alimiter=limit=0.84:level=0:latency=1', '-c:a', 'libopus', '-b:a', '96k', '-movflags', '+faststart', '-metadata', 'title=CanonPiece Whole Cake Island 01', OUT], check=True)
print(OUT, os.path.getsize(OUT))
