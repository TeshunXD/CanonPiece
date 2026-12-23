"""Redo single pieces straight from the source after a caption change: repiece_wci01.py EP A B (then run encode_wci01.py)."""
import os, subprocess, sys
from build_wci01 import SRCS, SUBS, CARD, CREDIT, W
ep, a, b = map(int, sys.argv[1:4]); ass, fonts = SUBS[ep]; n = b - a; f = f'{W}/p{ep}_{a}_{b}.ivf'
end = (ep, a) == CARD[:2]; fade = f',fade=t=out:s={n-28}:n=26' if end else ''
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', SRCS[ep], '-map', '0:v:0', '-vf', f"{CREDIT if end else ''}setpts=(N+1)*1001/24000/TB,trim=start_frame={a}:end_frame={b},subtitles={ass}:fontsdir={fonts},setpts=N*1001/24000/TB{fade},format=yuv420p10le",
    '-frames:v', str(n), '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', '8', '-crf', '50', '-g', '240', '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
os.rename(f + '.part.ivf', f); print('done', f)
