"""better_op.py sub|dub CRF: re-encode only the opening (up to the next keyframe after it) at a better quality and splice it into the finished first piece. Sizes printed; the old piece is kept as *.first"""
import sys, glob, os, struct, subprocess, shutil, build_rv as B
k, crf = sys.argv[1:3]; W = B.W; f = [x for x in glob.glob(f'{W}/enc_{k}/878_0_32334_*.ivf') if 'part' not in x]; f = max(f, key=os.path.getmtime); fs = [x for x in glob.glob(f'{W}/enc_{k}/878_0_32334_*.ivf') if 'part' not in x]
if not os.path.exists(f + '.first'): shutil.copy(f, f + '.first')
def ivf(p):
    b = open(p, 'rb').read(); q = 32; o = []
    while q < len(b): n = struct.unpack('<I', b[q:q + 4])[0]; o.append(b[q + 12:q + 12 + n]); q += 12 + n
    return b[:32], o
hd, pk = ivf(f + '.first'); fl = subprocess.run(['ffprobe', '-v', 'error', '-f', 'ivf', '-show_entries', 'packet=flags', '-of', 'csv=p=0', f + '.first'], capture_output=True, text=True).stdout.split()
k1 = min(i for i, x in enumerate(fl) if x.startswith('K') and i >= 3596); N = B.SEGS[0][2] + B.SEGS[1][2] - B.SEGS[1][1]; assert len(pk) == N == len(fl)
v = f"setpts=N*1001/24000/TB,select='lt(n,3596)+between(n,22280,{22280 + max(k1 - 3596, 1) - 1})'" + (f',subtitles={W}/sub878.ass:fontsdir={W}/fonts' if k == 'sub' else '') + ',setpts=N*1001/24000/TB,format=yuv420p10le'; t = f'{W}/op_{k}.ivf'
assert B.SEGS[0][6:] == (0, 0) and B.SEGS[1][6] == 0
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B.SRCS[878], '-map', '0:v:0', '-frames:v', str(k1), '-vf', v, '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', '8', '-crf', crf, '-g', '240', '-svtav1-params', 'tune=0',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', t], check=True, stderr=subprocess.DEVNULL)
m = ivf(t)[1]; assert len(m) == k1; o = m + pk[k1:]; print(k, 'opening', k1, 'frames', sum(map(len, pk[:k1])) // 1000, 'kB ->', sum(map(len, m)) // 1000, 'kB')
d = hd[:24] + struct.pack('<I', len(o)) + hd[28:] + b''.join(struct.pack('<IQ', len(x), i) + x for i, x in enumerate(o))
for x in set(fs): os.path.exists(x) and os.unlink(x); open(x, 'wb').write(d)   # new file, hard links to the old one stay untouched
