"""patch.py MODULE sub|dub PRESET CRF_NAME CRF: after moving an edge, re-encode only from the keyframe before the change to the keyframe after it and splice into the finished piece.
Run in the build module's folder. A finished piece of the same episode that shares the most frames is the base; dual.py encode then finds the new piece and only joins and adds sound."""
import sys, os, glob, struct, hashlib, subprocess, importlib, json; sys.path[:0] = ['.']
B = importlib.import_module(sys.argv[1]); kind, preset, name, crf = sys.argv[2:6]; W = B.W; D = f'{W}/enc_{kind}'; FD = 1001 / 24000; OLD = json.load(open(f'{W}/old_segs.json'))
def groups(S):
    G = []
    for s in S:
        if G and G[-1][-1][0] == s[0] and G[-1][-1][2] <= s[1] and sum(x[2] - x[1] for x in G[-1]) < 7000: G[-1].append(tuple(s))
        else: G.append([tuple(s)])
    return G
def path(g): return f"{D}/{g[0][0]}_{g[0][1]}_{g[-1][2]}_{hashlib.md5(repr([(s[:3], s[6:]) for s in g]).encode()).hexdigest()[:8]}_{preset}_{name}.ivf"
def frames(g): return [f for s in g for f in range(s[1], s[2])]
def ivf(f):
    b = open(f, 'rb').read(); p = 32; o = []
    while p < len(b): n = struct.unpack('<I', b[p:p + 4])[0]; o.append(b[p + 12:p + 12 + n]); p += 12 + n
    return b[:32], o
def keys(f): return [i for i, x in enumerate(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'packet=flags', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()) if x.startswith('K')]
O = {path(g): g for g in groups(OLD)}
for g in groups(B.SEGS):
    new = path(g)
    if os.path.exists(new): continue
    N = frames(g); old, og = max(((p, h) for p, h in O.items() if h[0][0] == g[0][0] and os.path.exists(p)), key=lambda t: len(set(frames(t[1])) & set(N))); F = frames(og); hd, pk = ivf(old); K = keys(old) + [len(F)]; assert len(pk) == len(F)
    h = next((i for i, (a, b) in enumerate(zip(F, N)) if a != b), min(len(F), len(N))); t = next((i for i, (a, b) in enumerate(zip(F[::-1], N[::-1])) if a != b), min(len(F), len(N)))
    if any(s[6] for s in g) and h == 0: t = min(t, len(N) - 24)      # a fade-in at the start moves with the edge
    k0 = max(k for k in K if k <= h) if h else 0; k1 = min(k for k in K if k >= len(F) - t); cut = len(F) - k1; M = N[k0:len(N) - cut]
    assert g[-1][2] != B.CARD[2] and F[:k0] == N[:k0] and F[k1:] == N[len(N) - cut:]
    R = []
    for f in M:
        if R and R[-1][1] == f - 1: R[-1][1] = f
        else: R.append([f, f])
    v = "setpts=N*1001/24000/TB,select='" + '+'.join(f'between(n,{a},{b})' for a, b in R) + "'"
    if kind == 'sub': v += f',subtitles={W}/sub{g[0][0]}.ass:fontsdir={W}/fonts'
    for s in g:
        if s[6]: v += f",fade=t=in:st={s[1]*FD:.4f}:d={s[6]}:enable='between(t,{s[1]*FD-.01:.4f},{s[1]*FD+s[6]+.1:.4f})'"
        if s[7]: v += f",fade=t=out:st={(s[2]-1)*FD-s[7]:.4f}:d={s[7]}:enable='between(t,{s[2]*FD-s[7]-.2:.4f},{s[2]*FD-.01:.4f})'"
    v += ',pad=1920:1080:(ow-iw)/2:0:black,setpts=N*1001/24000/TB,format=yuv420p10le'; tmp = f'{D}/patch_{g[0][1]}.ivf'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B.SRCS[g[0][0]], '-map', '0:v:0', '-frames:v', str(len(M)), '-vf', v, '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', preset, '-crf', crf, '-g', '240', '-svtav1-params', 'tune=0',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', tmp], check=True, stderr=subprocess.DEVNULL)
    mp = ivf(tmp)[1]; assert len(mp) == len(M), (len(mp), len(M)); out = pk[:k0] + mp + pk[k1:]; assert len(out) == len(N)
    open(new, 'wb').write(hd[:24] + struct.pack('<I', len(out)) + hd[28:] + b''.join(struct.pack('<IQ', len(x), i) + x for i, x in enumerate(out)))
    print(os.path.basename(old), '->', os.path.basename(new), 'frames', k0, '-', k0 + len(M), 'of', len(N), 're-encoded', flush=True)
