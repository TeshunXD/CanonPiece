"""subpatch.py BUILD sub|dub PRESET,CRF OLDDIR: after the subtitle text changed (cuts the same), re-encode only the keyframe blocks the changed lines touch and splice them into the finished pieces.
OLDDIR holds the .ass files the finished pieces were made with. dual.py encode then finds the new pieces and only joins and adds sound."""
import sys, os, re, struct, hashlib, subprocess, importlib
sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; name, kind, enc, OLDD = sys.argv[1:5]; sys.argv = ['dual.py', name, 'none']; B = importlib.import_module(name); import dual as D
W = B.W; FD = 1001 / 24000; HOLD = getattr(D, 'HOLD', 0); CARD = B.CARD; preset, crf = enc.split(','); pre = 'sub' if kind == 'sub' else 'sign'; dirn = f'{W}/enc_{kind}'
rng = lambda l: (D.T(l.split(',', 3)[1]), D.T(l.split(',', 3)[2]))
def text(f, a, b): return [l for l in open(f, encoding='utf-8') if l.startswith('Style:') or l.startswith('Dialogue') and rng(l)[0] < b * FD and rng(l)[1] > a * FD]
def path(g, tx): return f"{dirn}/{g[0][0]}_{g[0][1]}_{g[-1][2]}_{hashlib.md5(repr([(s[:3], s[6:]) for s in g] + [''.join(tx)]).encode()).hexdigest()[:8]}_{preset}_{crf}.ivf"
def ivf(f):
    b = open(f, 'rb').read(); p = 32; o = []
    while p < len(b): n = struct.unpack('<I', b[p:p + 4])[0]; o.append(b[p + 12:p + 12 + n]); p += 12 + n
    return b[:32], o
def keys(f): return [i for i, x in enumerate(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'packet=flags', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()) if x.startswith('K')]
for g in D.groups():
    ep, a, b = g[0][0], g[0][1], g[-1][2]; o = text(f'{OLDD}/{pre}{ep}.ass', a, b); n = text(f'{W}/{pre}{ep}.ass', a, b); new, old = path(g, n), path(g, o)
    if new == old or os.path.exists(new): continue
    assert os.path.exists(old), old
    assert {l for l in o if l[0] == 'S'} >= {l for l in n if l[0] == 'S'}
    last = b == CARD[2]; N = [f for s in g for f in range(s[1], s[2])]; hd, pk = ivf(old); K = keys(old); tot = len(N) + HOLD * last; assert len(pk) == tot, (len(pk), tot); hit = set()
    for l in set(o) ^ set(n):
        if l[0] == 'S': continue
        u, v = rng(l)
        for i, f in enumerate(N):
            if u - .1 < f * FD < v + .1: hit.add(max(k for k in K if k <= i))
    done = 0
    for k0 in sorted(hit):
        k1 = min([k for k in K if k > k0] + [tot]); end = last and k1 > len(N); M = N[k0:min(k1, len(N))]; R = []
        for f in M:
            if R and R[-1][1] == f - 1: R[-1][1] = f
            else: R.append([f, f])
        v = "setpts=N*1001/24000/TB,select='" + '+'.join(f'between(n,{x},{y})' for x, y in R) + f"',subtitles={W}/{pre}{ep}.ass:fontsdir={W}/fonts"
        for s in g:
            if s[6]: v += f",fade=t=in:st={s[1]*FD:.4f}:d={s[6]}:enable='between(t,{s[1]*FD-.01:.4f},{s[1]*FD+s[6]+.1:.4f})'"
            if s[7]: v += f",fade=t=out:st={(s[2]-1)*FD-s[7]:.4f}:d={s[7]}:enable='between(t,{s[2]*FD-s[7]-.2:.4f},{s[2]*FD-.01:.4f})'"
        cr = ''.join(f",drawtext=fontfile={W}/fonts/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(t,{CARD[1]*FD-.01:.3f})'" for t, y in (('Edited by', 470), ('Teshun', 546)))
        v += ',pad=1920:1080:(ow-iw)/2:0:black' + (cr if last else '') + ',setpts=N*1001/24000/TB' + (f',tpad=stop={HOLD}:stop_mode=clone,fade=t=out:s={len(M)+HOLD-14}:n=13' if end else '') + ',format=yuv420p10le'; tmp = f'{dirn}/patch.tmp'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B.SRCS[ep], '-map', '0:v:0', '-frames:v', str(k1 - k0), '-vf', v, '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', preset, '-crf', crf, '-g', '240', '-svtav1-params', 'tune=0',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-f', 'ivf', tmp], check=True, stderr=subprocess.DEVNULL)
        mp = ivf(tmp)[1]; assert len(mp) == k1 - k0, (len(mp), k0, k1); pk[k0:k1] = mp; done += k1 - k0; os.remove(tmp)
    open(new + '.part', 'wb').write(hd[:24] + struct.pack('<I', len(pk)) + hd[28:] + b''.join(struct.pack('<IQ', len(x), i) + x for i, x in enumerate(pk))); os.rename(new + '.part', new)
    print(os.path.basename(new), done, 'of', tot, 'frames made again at', sorted(hit), flush=True)
