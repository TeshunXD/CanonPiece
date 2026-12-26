"""One edit list -> a Sub and a Dub release. Run from the folder that holds the build module.
  dual.py MODULE list | audio jpn|eng | subs | flags | encode sub|dub [workers] | verify sub|dub
MODULE: W (work dir), NAME, TITLE, SRCS {ep: video}, SUBS {ep: ass}, SEGS rows (ep, start, end, label, sound before, sound after, fade in, fade out),
GAIN {'j'|'e': {ep: dB, 'op': dB}}, CARD (ep, first, end), HOLD. A fade of DIP seconds dips picture and sound (use it where an eyecatch was removed).
OFF {ep: ms}: how late that episode's sound sits against its picture (same opening compared across episodes: tools/arc-kit/epoff.py).
LATE: frames missing at the start of the files (decoded frame n is really shown at (n + LATE) * 1001/24000; check with truesync.py), default 0.
OPENC 'preset,crf': a better encode for the opening alone (fast cuts look blocky at the film's setting).
The first row is the opening. W holds src<ep>.raw, s_<jpn|eng><ep>.npy (sound already moved into sync) and v<j|e><ep>.npy (speech on that same clock)."""
import importlib, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); W, SEGS, SRCS, CARD, HOLD = B.W, B.SEGS, B.SRCS, B.CARD, B.HOLD
FD = 1001 / 24000; LATE = getattr(B, 'LATE', 0); OFF = {e: LATE * 2002 + round(getattr(B, 'OFF', {}).get(e, 0) * 48) for e in B.SRCS}; SR = 48000; SPF = 2002; DIP = .35; LONG = {'j': 'jpn', 'e': 'eng'}; FR = sum(s[2] - s[1] for s in SEGS) + HOLD; ENC = os.environ.get('ENC', '10,54')
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
V = {}
def talk(l, ep, t):
    t += OFF[ep] / SR; v = V.setdefault((l, ep), None) if (l, ep) in V else V.setdefault((l, ep), np.load(f'{W}/v{l}{ep}.npy')); i = int(t / .032); return 0 <= i < len(v) and v[i] > .5
def room(l, ep, f, d, top):
    r = 0.
    while d > 0 and top and r < .9 and talk(l, ep, f * FD + r): r += .02   # a word that runs over the cut is allowed to finish
    if r: return r + .06
    while r < top and not talk(l, ep, f * FD + d * (r + .06)): r += .02
    return min(r, top)
S = {}
def moved(x, n): return x[n:] if n >= 0 else np.concatenate([np.zeros((-n, x.shape[1]), x.dtype), x])
def snd(l, ep): return S.setdefault((l, ep), None) if (l, ep) in S else S.setdefault((l, ep), moved(np.load(f'{W}/s_{LONG[l]}{ep}.npy', mmap_mode='r'), OFF[ep]))
def level(l, ep, t, n=.25):
    x = np.asarray(snd(l, ep)[int(max(t, 0) * SR):int((max(t, 0) + n) * SR)], np.float64); return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-5) if len(x) else -100
def leak(l, ep, f, d):
    """is the removed footage next to this edge much louder than the kept side (an eyecatch jingle, the next scene's music)?"""
    t = f * FD; return (level(l, ep, t + .12) > level(l, ep, t - .3) + 8) if d > 0 else (level(l, ep, t - .37) > level(l, ep, t + .05) + 8)
hms = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
def audio(lang):
    l = lang[0]; out = np.zeros((FR * SPF, 2), np.float32); st = list(starts())
    for i, ((ep, a, b, lab, pre, post, fi, fo), p) in enumerate(zip(SEGS, st)):
        X = snd(l, ep); g = 10 ** (B.GAIN[l]['op' if i == 0 else ep] / 20); last = i + 1 == len(SEGS); n = (b - a) * SPF; s = a * SPF
        if fo >= DIP and any(talk(l, ep, b * FD - k) for k in (.05, .15, .25, .35)): fo = .05   # the picture dips, the last word stays at full level
        if fi >= DIP and any(talk(l, ep, a * FD + k) for k in (.05, .15, .25, .35)): fi = .05
        X0 = -post if post < 0 else 0; post = max(post, 0)   # a negative value = exactly that long, no waiting for the word to end
        if post and leak(l, ep, b, 1) and not talk(l, ep, b * FD): post = 0
        if pre and leak(l, ep, a, -1): pre = 0
        pre = room(l, ep, a, -1, pre); post = X0 or room(l, ep, b, 1, post); A, Z = int(pre * SR), int(post * SR); y = X[max(s - A, 0):s + n + Z] * np.float32(g)
        L = max(int((pre + fi) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + fo) * SR), 240) if not last else int(.5 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; d = max(-q, 0); q += d; y = y[d:]; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print(lang, 'peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', '-rf64', 'auto', f'{W}/master_{lang}.wav'], input=out.tobytes(), check=True)
T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':'))
def events(ep):
    for x in open(B.SUBS[ep], encoding='utf-8-sig', errors='replace'):
        if x.startswith('Dialogue:'):
            p = x.rstrip('\n').split(',', 9)
            if not re.search('name|titt?le', p[3], re.I): yield p, T(p[1]) - LATE * FD, T(p[2]) - LATE * FD
def subs():
    for ep in SRCS:
        t = open(B.SUBS[ep], encoding='utf-8-sig', errors='replace').read(); head = t[:t.index('Dialogue:')]; out = []
        for p, a, b in events(ep):
            for s in SEGS:
                if s[0] != ep: continue
                x, y = max(a, s[1] * FD), min(b, s[2] * FD)
                if y - x >= max(min(.35, b - a - .01), .4 * (b - a)): out.append(','.join([p[0], hms(x), hms(y), *p[3:]]))
        open(f'{W}/sub{ep}.ass', 'w', encoding='utf-8').write(head + '\n'.join(out) + '\n'); print(ep, len(out), 'lines')
def flags():
    """what the owner notices: speech cut at an edge, sound leaks, a line shown for only part of its time, very short pieces"""
    st = list(starts())
    for i, s in enumerate(SEGS):
        ep, a, b = s[:3]; o = []
        for l in getattr(B, 'LANGS', 'je'):
            if i and talk(l, ep, a * FD + .03) and talk(l, ep, a * FD - .06): o.append(f'{LONG[l]} speech running at start')
            if i + 1 < len(SEGS) and talk(l, ep, b * FD - .06) and talk(l, ep, b * FD + .03): o.append(f'{LONG[l]} speech running at end')
            if i + 1 < len(SEGS) and leak(l, ep, b, 1): o.append(f'{LONG[l]} loud sound right after end (tail dropped)')
        for p, x, y in events(ep):
            v = min(y, b * FD) - max(x, a * FD)
            if .02 < v < y - x - .1: o.append(f'line shown {v:.1f} of {y-x:.1f} s: ' + re.sub(r'\{.*?\}', '', p[9])[:46])
        if b - a < 48: o.append(f'only {(b-a)*FD:.1f} s long')
        if o: print(hms(st[i] * FD), '-', hms((st[i] + b - a) * FD), f'ep{ep} {a}-{b} {s[3]}: ' + '; '.join(o))
def groups():
    G = []
    for s in SEGS:
        if G and not (len(G) == 1 and getattr(B, 'OPENC', '')) and G[-1][-1][0] == s[0] and G[-1][-1][2] <= s[1] and sum(x[2] - x[1] for x in G[-1]) < 7000: G[-1].append(s)
        else: G.append([s])
    return G
def encode(kind, workers):
    D = f'{W}/enc_{kind}'; os.makedirs(D, exist_ok=True); preset, crf = ENC.split(','); lang = {'sub': 'jpn', 'dub': 'eng'}[kind]; out = f"{W}/{B.NAME}_English_{'Subbed' if kind == 'sub' else 'Dubbed'}.mp4"
    credit = ''.join(f",drawtext=fontfile={W}/fonts/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(t,{CARD[1]*FD-.01:.3f})'" for t, y in (('Edited by', 470), ('Teshun', 546)))
    def piece(g):
        import hashlib
        preset, crf = (B.OPENC if g[0] == SEGS[0] and getattr(B, 'OPENC', '') else ENC).split(','); ep, a, b = g[0][0], g[0][1], g[-1][2]; n = sum(s[2] - s[1] for s in g); last = b == CARD[2]; ass = f'{W}/{"sub" if kind == "sub" else "sign"}{ep}.ass'   # Dub: translated on-screen text only (opsub.py)
        tx = [l for l in open(ass, encoding='utf-8') if l.startswith('Style:') or l.startswith('Dialogue') and T(l.split(',', 3)[1]) < b * FD and T(l.split(',', 3)[2]) > a * FD] if os.path.exists(ass) else []
        key = hashlib.md5(repr([(s[:3], s[6:]) for s in g] + [''.join(tx)]).encode()).hexdigest()[:8]; f = f'{D}/{ep}_{a}_{b}_{key}_{preset}_{crf}.ivf'
        if not os.path.exists(f):
            v = f"setpts=N*1001/24000/TB,select='{'+'.join(f'between(n,{s[1]},{s[2]-1})' for s in g)}'"
            if os.path.exists(ass): v += f',subtitles={ass}:fontsdir={W}/fonts'
            for s in g:   # enable= keeps a fade from blacking out the other pieces of the same pass
                if s[6]: v += f",fade=t=in:st={s[1]*FD:.4f}:d={s[6]}:enable='between(t,{s[1]*FD-.01:.4f},{s[1]*FD+s[6]+.1:.4f})'"
                if s[7]: v += f",fade=t=out:st={(s[2]-1)*FD-s[7]:.4f}:d={s[7]}:enable='between(t,{s[2]*FD-s[7]-.2:.4f},{s[2]*FD-.01:.4f})'"
            v += ',pad=1920:1080:(ow-iw)/2:0:black' + (credit if last else '') + ',setpts=N*1001/24000/TB' + (f',tpad=stop={HOLD}:stop_mode=clone,fade=t=out:s={n+HOLD-14}:n=13' if last else '') + ',format=yuv420p10le'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', SRCS[ep], '-map', '0:v:0', '-frames:v', str(n + HOLD * last), '-vf', v, '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', preset, '-crf', crf, '-g', '240',
                '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
            os.rename(f + '.part.ivf', f)
        print('done', os.path.basename(f), os.path.getsize(f), flush=True); return f
    with ThreadPoolExecutor(workers) as ex: done = list(ex.map(piece, groups()))
    open(f'{D}/p.txt', 'w').write(''.join(f"file '{j}'\n" for j in done))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-f', 'concat', '-safe', '0', '-i', f'{D}/p.txt', '-i', f'{W}/master_{lang}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'volume=1.8dB,alimiter=limit=0.84:level=0:latency=1',
        '-c:a', 'libopus', '-b:a', os.environ.get('AB', '80k'), '-metadata:s:a:0', f'language={lang}', '-movflags', '+faststart', '-metadata', f'title={B.TITLE} (English {"Subbed" if kind == "sub" else "Dubbed"})', out], check=True); print(out, os.path.getsize(out), 'bytes,', FR, 'frames expected')
def verify(kind):
    """every frame of the finished file against the sources, no seeking: count, picture shift, stray frames, and where the sound sits (a still card matches at any shift, so a tie counts as 0)"""
    l = {'sub': 'j', 'dub': 'e'}[kind]; out = f"{W}/{B.NAME}_English_{'Subbed' if kind == 'sub' else 'Dubbed'}.mp4"; F = 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f'{getattr(B, "CROP", "crop=1440:1080:240:0")},{F}', '-map', '0:v', '-fps_mode', 'passthrough', '-f', 'rawvideo', f'{W}/o_{kind}.raw', '-map', '0:a', '-ac', '1', '-ar', '48000', '-f', 'f32le', f'{W}/o_{kind}.f32'], check=True)
    rd = lambda f: np.fromfile(f, np.uint8).reshape(-1, 768).astype(np.float32); o = rd(f'{W}/o_{kind}.raw'); xo = np.fromfile(f'{W}/o_{kind}.f32', np.float32); R = {}; bad = len(o) != FR; worst = 0
    print('frames', len(o), 'expected', FR, ' sound', round(len(xo) / SR, 3), 's, picture', round(FR * FD, 3), 's')
    for (ep, a, b, lab, *_), pos in zip(SEGS, starts()):
        if ep not in R: R.clear(); R[ep] = rd(f'{W}/src{ep}.raw')
        s = R[ep]; n = b - a; m = min(16, n // 4); e = {k: np.abs(o[pos+m:pos+n-m] - s[a+m+k:a+n-m+k]).mean() for k in range(-3, 4)}; k = min(e, key=e.get); k = 0 if e[0] - e[k] < .02 else k; X = snd(l, ep); lag = []
        for f in (.2, .5, .75):
            q = int(n * f); c = max(min(96000, (n - q - 14) * SPF), 20000); i = (a + q) * SPF - 9600
            if i < 0: continue
            x = xo[(pos + q) * SPF:][:c]; y = np.asarray(X[i:i + c + 19200]).mean(1); N = 1 << 18; cc = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(x, N)), N)[:19200]; lag.append((9600 - int(cc.argmax())) / 48)
        d = lambda f: np.abs(o[f] - o[f - 1]).mean(); st = [(w, j) for w, r in (('start', range(1, 9)), ('end', range(-8, 0))) for j in r for f in [(pos if w == 'start' else pos + n) + j] if 3 < f < len(o) - 4 and d(f) > 30 and d(f) > 2.4 * max(d(f + t) for t in (-3, -2, 2, 3))]
        ok = k == 0 and max(map(abs, lag)) <= 3 and not st; bad |= not ok; worst = max(worst, *map(abs, lag)); print(f'{hms(pos*FD)} {lab:26s} picture {k:+d} (err {e[k]:.2f})  sound {" ".join(f"{v:+.1f}" for v in lag)} ms  stray {st or "none"}', '' if ok else ' <<<')
    print('worst sound', worst, 'ms', 'CHECK' if bad else 'ALL OK')
if __name__ == '__main__':
    c = sys.argv[2]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(hms(p * FD), f'ep{s[0]} {s[1]:6d}-{s[2]:6d} {(s[2]-s[1])*FD:7.1f} s  {s[3]}')
        print('total', hms(FR * FD), FR, 'frames')
    elif c == 'audio': audio(sys.argv[3])
    elif c == 'encode': encode(sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2)
    elif c == 'verify': verify(sys.argv[3])
    else: {'subs': subs, 'flags': flags}[c]()
