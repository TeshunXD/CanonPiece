"""fix_ot.py sub|dub: owner's notes on Orange Town, applied to the finished file (the episodes are no longer available).
3:54 dip + music faded, 4:55 hat bit removed (frames 6791-7482), 8:41 and every later join: music faded instead of chopped.
Only the groups of pictures that change are encoded again; the rest is copied bit for bit."""
import json, os, struct, subprocess, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../arc-kit')]
import soften as S, build_ot2 as B
kind = sys.argv[1]; name = f"CanonPiece_Orange_Town_English_{'Subbed' if kind == 'sub' else 'Dubbed'}.mp4"; SRC = f'/home/user/CanonPiece/dist/{name}'; D = f'/home/user/work/ot2/fix_{kind}'; os.makedirs(D, exist_ok=True)
A, Z = 6791, 7483; CUT = Z - A; SPF = 2002; J = 5612
def ivf(f):
    d = open(f, 'rb').read(); p = 32; o = []
    while p < len(d): n = struct.unpack('<I', d[p:p+4])[0]; o.append(d[p+12:p+12+n]); p += 12 + n
    return d[:32], o
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-map', '0:v', '-c', 'copy', f'{D}/v.ivf'], check=True)
H, F = ivf(f'{D}/v.ivf'); P = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=flags', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout.split(); K = [i for i, x in enumerate(P) if 'K' in x] + [len(F)]
assert len(F) == len(P) == B.FR, (len(F), len(P), B.FR)
def save(f, o): open(f, 'wb').write(H[:16] + struct.pack('<II', 24000, 1001) + struct.pack('<I', len(o)) + H[28:] + b''.join(struct.pack('<IQ', len(x), i) + x for i, x in enumerate(o)))
def redo(ks, vf, n, tag):   # decode the groups in ks (first key, last end), filter, encode n frames
    a, b = ks; save(f'{D}/{tag}_in.ivf', F[a:b])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/{tag}_in.ivf', '-vf', f'setpts=N,{vf},setpts=N*1001/24000/TB', '-r', '24000/1001', '-frames:v', str(n), '-c:v', 'libsvtav1', '-preset', '7', '-crf', '38', '-g', '240', '-svtav1-params', 'tune=0', '-pix_fmt', 'yuv420p10le', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f'{D}/{tag}.ivf'], check=True, stderr=subprocess.DEVNULL)
    o = ivf(f'{D}/{tag}.ivf')[1]; assert len(o) == n, (tag, len(o), n); return o
lo = lambda f: max(k for k in K if k <= f); hi = lambda f: min(k for k in K if k >= f)
a1, b1 = lo(J - 10), hi(J + 9); r = J - a1
e1 = redo((a1, b1), f"fade=t=out:s={r-10}:n=10:enable='lt(n,{r})',fade=t=in:s={r}:n=9:enable='gte(n,{r})'", b1 - a1, 'dip')
a2, b2 = lo(A), hi(Z); e2 = redo((a2, b2), f"select='lt(n,{A-a2})+gte(n,{Z-a2})'", b2 - a2 - CUT, 'cut')
V = F[:a1] + e1 + F[b1:a2] + e2 + F[b2:]; assert len(V) == B.FR - CUT; save(f'{D}/new.ivf', V)
x = S.rd(SRC); n = B.FR * SPF; print('sound', len(x) - n, 'samples from picture length'); x = np.pad(x, ((0, max(n - len(x), 0)), (0, 0)))[:n]
y = np.concatenate([x[:A * SPF], x[Z * SPF:]]); t = x[A * SPF:A * SPF + 72000] * (np.cos(np.linspace(0, np.pi / 2, 72000))[:, None]); p = A * SPF; y[p:p + 240] *= np.linspace(0, 1, 240)[:, None]; y[p:p + 72000] += t
js = [s for s in list(B.starts())[2:-1] if not A <= s < Z]; js = [(s - CUT if s >= Z else s) * SPF / 48000 for s in js]
y, log = S.soften(y, js, v=S.vad(y)); print(*log, sep='\n'); print('peak', round(20 * np.log10(np.abs(y).max()), 2)); S.wr(f'{D}/a.wav', y); json.dump(js, open(f'{D}/joins.json', 'w'))
lang = 'jpn' if kind == 'sub' else 'eng'; out = f'/home/user/work/ot2/{name}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-i', f'{D}/new.ivf', '-i', f'{D}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'alimiter=limit=0.9:level=0:latency=1', '-c:a', 'libopus', '-b:a', '96k', '-metadata:s:a:0', f'language={lang}', '-movflags', '+faststart', '-metadata', f"title={B.TITLE} (English {'Subbed' if kind == 'sub' else 'Dubbed'})", out], check=True); print(out, os.path.getsize(out), len(V), len(V) * 1001 / 24000)
