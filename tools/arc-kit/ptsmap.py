"""ptsmap.py BUILD_MODULE: real time stamp of every decoded frame against its number. A steady shift from some frame on would put the sound a frame off there.
Single frames stamped one late are normal in the Wano files (B-frames): harmless for sound and for the encoder, which counts frames, but a still taken with -ss can be ONE FRAME EARLY. Judge edges on src<ep>.raw (joincheck.py), not on such stills."""
import importlib, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); F = 1001 / 24000
def run(e):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', B.SRCS[e]], capture_output=True, text=True).stdout
    t = np.sort(np.array([float(x.strip(',')) for x in r.split() if x.strip(',') not in ('', 'N/A')])); a = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,start_time:stream_tags=language', '-of', 'csv=p=0', B.SRCS[e]], capture_output=True, text=True).stdout.split()
    k = np.round(t / F - np.arange(len(t))).astype(int); m = [int(np.median(k[i:i + 500])) for i in range(0, len(k), 500)]
    return e, len(t), 'steady shift by 500 frames:', sorted(set(m)), round(float(np.abs(t / F - np.arange(len(t)) - k).max()), 3), a[:3]
with TP(3) as ex:
    for r in ex.map(run, B.SRCS): print(*r, flush=True)
