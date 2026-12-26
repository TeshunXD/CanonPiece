"""late.py: true display time of every decoded frame (whole file, no seeking) minus its number, in frames, for each episode. This is LATE."""
import subprocess, re, collections; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
from concurrent.futures import ThreadPoolExecutor
def one(e):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-threads', '2', '-i', B.SRCS[e], '-map', '0:v:0', '-vf', 'showinfo=checksum=0', '-fps_mode', 'passthrough', '-f', 'null', '-'], capture_output=True, text=True).stderr
    P = [(int(a), float(b)) for a, b in re.findall(r' n: *(\d+) pts: *\S+ pts_time:(\S+)', t)]; c = collections.Counter(round(b * 24000 / 1001 - a) for a, b in P); late = [a for a, b in P if a > 300 and round(b * 24000 / 1001 - a) != 1]
    return f'{e} frames {len(P)} shift {dict(c)}  not 1 after frame 300: {len(late)} {late[:4]} {late[-2:]}'
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, B.EPS): print(r, flush=True)
