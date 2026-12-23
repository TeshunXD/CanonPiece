"""AV1 (SVT preset 8, 10-bit 1080p, CRF 60) + Opus 80k, straight from the sources: no lossless masters, so no 25 GB of temporary files.
Must stay under 300 MB to be uploadable: the first pieces at CRF 58 pointed to about 320 MB for this longer, busier part.
Pieces meet on scene cuts; finished ones are reused."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from build_wci03 import SEGS, SRCS, SUBS, FONTS, CARD, CREDIT, W, FD
OUT = f'{W}/CanonPiece_Whole_Cake_Island_03.mp4'
BETTER = {(798, 24097): 53, (793, 22937): 55}   # fast fights against open sky: CRF 60 left visible blocks there
def piece(s):
    ep, a, b, last = s; f = f'{W}/p{ep}_{a}_{b}.ivf'
    if not os.path.exists(f):
        n = b - a; tail = f',fade=t=out:s={n-28}:n=26' if last else ''
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', SRCS[ep], '-map', '0:v:0', '-frames:v', str(n), '-vf',
            f"select='between(n,{a},{b-1})',setpts=(N+{a+1})*1001/24000/TB,subtitles={SUBS[ep][0]}:fontsdir={FONTS},setpts=N*1001/24000/TB{',' + CREDIT.replace(f'gte(n,{CARD[1]})', f'gte(n,{CARD[1]-a})').rstrip(',') if last else ''}{tail},format=yuv420p10le",
            '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', '8', '-crf', str(BETTER.get((ep, a), 60)), '-g', '240', '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
        os.rename(f + '.part.ivf', f)
    print('done', f, flush=True); return f
jobs = [(ep, a, b, i == len(SEGS) - 1) for i, (ep, a, b, *_) in enumerate(SEGS)]
with ThreadPoolExecutor(4) as ex:
    order = sorted(jobs, key=lambda j: j[1] - j[2]); done = dict(zip(order, ex.map(piece, order)))
open(f'{W}/p.txt', 'w').write(''.join(f"file '{done[j]}'\n" for j in jobs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-f', 'concat', '-safe', '0', '-i', f'{W}/p.txt', '-i', f'{W}/master.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-af', 'volume=1.3dB,alimiter=limit=0.84:level=0:latency=1', '-c:a', 'libopus', '-b:a', '80k', '-movflags', '+faststart', '-metadata', 'title=CanonPiece Whole Cake Island 03', OUT], check=True)
print(OUT, os.path.getsize(OUT))
