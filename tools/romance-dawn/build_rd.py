"""Romance Dawn = manga ch. 1 to 7, from anime eps 1 to 3 and the Shanks flashback of ep 878. One edit, two versions: jpn (subbed) and eng (dubbed).

Cut because the chapters don't have it: every Nami scene (the manga meets Nami in ch. 8), the ballroom and the robbery of the passengers, Alvida's jumps,
the Devil Fruit and Grand Line lectures, Buggy's map, recaps, title cards, eyecatches, previews, ending song.
Edges are decoded-frame numbers [start, end); frame n of these files is SHOWN at n*1001/24000.
MS = how much later each track must play to fit the picture: English 1184 ms early in every episode file; Japanese = 1184 + its measured gap to English.
  build_rd.py list | audio jpn | audio eng      (encode_rd.py makes the picture)"""
import subprocess, sys, numpy as np
W = '/home/user/work/rd'; FD = 1001 / 24000; SR = 48000; SPF = 2002; LANGS = {'jpn': 'j', 'eng': 'e'}
SRCS = {e: f'{W}/src/d{e}.mkv' for e in (1, 2, 3, 878)}
LATE = {e: 0. for e in SRCS}   # the tracks in s_<lang><ep>.npy and a<ep>.f32 are already moved into place by shift_rd.py
MS = {'j': {1: [(0, 700), (111, 1232), (153.6, 1216), (780.5, 1200)], 2: [(0, 700), (111, 1508)], 3: [(0, 700), (111, 1228)], 878: [(0, 0)]},
      'e': {1: [(0, 1184)], 2: [(0, 1184)], 3: [(0, 1184)], 878: [(0, -230)]}}
GAIN = {'j': {1: 6.6, 2: -.7, 3: .5, 878: -.8, 'op': 6.6}, 'e': {1: 5.5, 2: 6.1, 3: 6.2, 878: .8, 'op': 6.1}}
CARD = (3, 32920, 32991); DIP = .35; HOLD = 49   # the card is a still: held to 5 s so the credit can be read
# (episode, start, end, label, s of sound before the cut, s after the end, s of fade-in inside the piece, s of fade-out inside it)
SEGS = [
    (1, 0, 2662, 'Opening', 0, 0, 0, 0),
    (878, 4317, 7434, 'Shanks', 0, 0, 0.5, 0),
    (878, 7510, 8488, 'Shanks', 0.4, 0.5, 0, 0),
    (878, 8630, 9557, 'Shanks', 0.4, 0.5, 0, 0),
    (878, 9640, 10933, 'Shanks', 0.4, 0, 0, 0.6),
    (878, 11009, 15615, 'Shanks', 0.8, 0.5, 0, 0),
    (878, 15705, 16332, 'Shanks', 0.4, 0.5, 0, 0),
    (878, 16437, 19697, 'Shanks', 0.4, 0.5, 0, 0),
    (878, 19792, 21160, 'Shanks', 0.4, 0, 0, 1.2),
    (1, 2949, 3468, 'Whirlpool', 0, 0.5, 0.4, 0),
    (1, 4185, 4549, 'Barrel hauled in', 0.3, 0.5, 0, 0),
    (1, 4692, 5022, 'Pirates sighted', 0.3, 0.5, 0, 0),
    (1, 5118, 5648, 'Pirates sighted', 0.4, 0.5, 0, 0),
    (1, 6149, 6224, 'Alvida', 0.3, 0.5, 0, 0),
    (1, 6294, 7329, 'Alvida', 0.4, 0.5, 0, 0),
    (1, 7447, 7514, 'Barrel rolls', 0.3, 0.5, 0, 0),
    (1, 7609, 7656, 'Barrel rolls', 0.4, 0.5, 0, 0),
    (1, 7871, 7942, 'Boarding', 0.3, 0.5, 0, 0),
    (1, 8014, 8301, 'Boarding', 0.4, 0.5, 0, 0),
    (1, 8448, 9599, 'Coby shoved in', 0.3, 0.5, 0, 0),
    (1, 9764, 10147, 'Storeroom', 0.3, 0.5, 0, 0),
    (1, 10727, 11682, 'Luffy wakes', 0.3, 0.5, 0, 0),
    (1, 11748, 17374, 'Luffy wakes', 0.4, 0.5, 0, 0),
    (1, 17576, 18365, 'Alvida hears', 0, 0, 0, DIP),
    (1, 18714, 22510, 'King of the Pirates', 0, 0.5, DIP, 0),
    (1, 22637, 24060, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 24189, 27466, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 27561, 28430, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 28525, 29429, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 29609, 29768, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 29857, 30662, 'King of the Pirates', 0.4, 0.5, 0, 0),
    (1, 30799, 30849, 'Boat drops', 0.8, 0.5, 0, 0),
    (1, 31089, 32586, 'To the base', 0.3, 0, 0, 0),
    (2, 2748, 3765, 'Sailing', 0.3, 0.5, 0, 0),
    (2, 3987, 16626, 'Navy town', 0.3, 0.5, 0, 0),
    (2, 16825, 18699, 'Helmeppo boasts', 0.3, 0, 0, DIP),
    (2, 19050, 27663, 'Morgan', 0, 0.5, DIP, 0),
    (2, 27960, 32767, 'Swords', 0.3, 0.5, 0, 0),
    (3, 4232, 6246, 'Zoro joins', 0.3, 0.5, 0, 0),
    (3, 6980, 14816, 'Morgan falls', 0.3, 0, 0, 0),
    (3, 16893, 19985, 'Meal', 0, 0.5, 0, 0),
    (3, 21103, 25812, 'Friends', 0.3, 0.5, 0, 0),
    (3, 25926, 26679, 'Friends', 0.4, 0.5, 0, 0),
    (3, 26780, 28368, 'Friends', 0.4, 0.5, 0, 0),
    (3, 28439, 28873, 'Friends', 0.4, 0.5, 0, 0),
    (3, 29114, 31569, 'Farewell', 0.3, 0.5, 0, 0),
    (3, 32430, 32991, 'Set sail, To Be Continued', 0.3, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def off(l, ep, t): return [m for a, m in MS[l][ep] if max(t, 0) >= a][-1] / 1000
VAD = {}
def talk(l, ep, t):
    """does this language speak at source time t (Silero, 32 ms steps, made by speech_rd.py)"""
    v = VAD.setdefault((l, ep), None) if (l, ep) in VAD else VAD.setdefault((l, ep), np.load(f'{W}/v{l}{ep}.npy')); i = int((t - off(l, ep, t)) / .032)
    return 0 <= i < len(v) and v[i] > .5
def room(l, ep, f, d, top):
    """seconds of sound beyond frame f (d=+1 after, -1 before) that hold no speech of this language, at most top"""
    r = 0.
    while d > 0 and top and r < .9 and talk(l, ep, f * FD + r): r += .02   # a word that runs over the cut is allowed to finish
    if r: return r + .06
    while r < top and not talk(l, ep, f * FD + d * (r + .06)): r += .02
    return min(r, top)
def audio(lang):
    l = LANGS[lang]; out = np.zeros((FR * SPF, 2), np.float32); have = None
    for i, ((ep, a, b, lab, pre, post, fi, fo), p) in enumerate(zip(SEGS, starts())):
        if have != ep: X = None; X = np.load(f'{W}/s_{lang}{ep}.npy', mmap_mode='r'); have = ep
        g = 10 ** (GAIN[l]['op' if lab == 'Opening' else ep] / 20); last = i + 1 == len(SEGS); n = (b - a) * SPF; s = a * SPF
        if fo == DIP and any(talk(l, ep, b * FD - k) for k in (.05, .15, .25, .35)): fo = .05   # the picture dips, the last word stays at full level
        pre = room(l, ep, a, -1, pre); post = room(l, ep, b, 1, post); A, B = int(pre * SR), int(post * SR); y = X[s - A:s + n + B] * np.float32(g)
        L = max(int((pre + fi) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + fo) * SR), 240) if not last else int(.5 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; d = max(-q, 0); q += d; y = y[d:]; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print(lang, 'peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', '-rf64', 'auto', f'{W}/master_{lang}.wav'], input=out.tobytes(), check=True)   # float: the limiter comes last
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        for s, p in zip(SEGS, starts()):
            t = p * FD; e = lambda f: ''.join(l if talk(l, s[0], f * FD - .05) and talk(l, s[0], f * FD + .05) else '-' for l in 'je')
            print(f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:06.3f}  ep{s[0]} {s[1]:6d}-{s[2]:6d}  {(s[2]-s[1])*FD:6.1f} s  speech cut in/out {e(s[1])} {e(s[2])}  {s[3]}')
        print(f'total {int(FR*FD//3600)}:{int(FR*FD%3600//60):02d}:{FR*FD%60:05.2f}, {FR} frames')
    else: audio(sys.argv[2])
