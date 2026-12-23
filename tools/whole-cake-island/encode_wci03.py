"""AV1 (SVT preset 8, 10-bit 1080p, CRF 57) + Opus 80k, straight from the sources: no lossless masters, so no 25 GB of temporary files.
Must stay under 300 MB to be uploadable. Groups meet on scene cuts; finished ones are reused."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from build_wci03 import SEGS, SRCS, SUBS, FONTS, CARD, CREDIT, W, FD
OUT = f'{W}/CanonPiece_Whole_Cake_Island_03.mp4'
def crf(g):   # fast fights against open sky show blocks at 57
    return 54 if any(e == 798 and b > 24097 or e == 793 and a >= 22937 for e, a, b in g) else 57
def piece(j):
    k, g, last = j; ep, a, b = g[0][0], g[0][1], g[-1][2]; n = sum(y - x for _, x, y in g); f = f'{W}/g{ep}_{a}_{b}_{n}_{crf(g)}.ivf'
    if not os.path.exists(f):
        tail = f',fade=t=out:s={n-28}:n=26' if last else ''; c = n - (CARD[2] - CARD[1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', SRCS[ep], '-map', '0:v:0', '-frames:v', str(n), '-vf',
            f"setpts=(N+1)*1001/24000/TB,select='{'+'.join(f'between(n,{x},{y-1})' for _, x, y in g)}',subtitles={SUBS[ep][0]}:fontsdir={FONTS},setpts=N*1001/24000/TB{',' + CREDIT.replace(f'gte(n,{CARD[1]})', f'gte(n,{c})').rstrip(',') if last else ''}{tail},format=yuv420p10le",
            '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', '8', '-crf', str(crf(g)), '-g', '240', '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
        os.rename(f + '.part.ivf', f)
    print('done', f, os.path.getsize(f), flush=True); return f
G = []   # neighbours from one episode are encoded in one pass over the source (about 9000 frames each)
for ep, a, b, *_ in SEGS:
    if G and G[-1][-1][0] == ep and G[-1][-1][2] <= a and sum(y - x for _, x, y in G[-1]) < 8000: G[-1].append((ep, a, b))
    else: G.append([(ep, a, b)])
jobs = [(k, g, k == len(G) - 1) for k, g in enumerate(G)]
with ThreadPoolExecutor(4) as ex: done = list(ex.map(piece, jobs))
open(f'{W}/p.txt', 'w').write(''.join(f"file '{j}'\n" for j in done))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-f', 'concat', '-safe', '0', '-i', f'{W}/p.txt', '-i', f'{W}/master.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-af', 'volume=1.3dB,alimiter=limit=0.84:level=0:latency=1', '-c:a', 'libopus', '-b:a', '80k', '-movflags', '+faststart', '-metadata', 'title=CanonPiece Whole Cake Island 03', OUT], check=True)
print(OUT, os.path.getsize(OUT))
