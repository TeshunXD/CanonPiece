"""Whole Cake Island 03 = manga ch. 831 (end) to 837 (first half), from anime eps 792 to 798.

Few cuts on purpose: every edge sits where the source's own music has stopped or is ringing out (see joinscore.py), and where it hasn't
the sound is faded inside the shot (last two columns) instead of chopped.
Cut because the chapters don't have it: recaps, title cards, eyecatches, previews, long silent stares and walks, Luffy chasing the fakes in the woods, apple juice with
Pound, the replayed starts after the ad breaks, Jimbei's flashback, the replay of Brulee's attack, Big Mom sending Cracker out, the Thriller Bark
flashback (the vivre card stays), and Urouge's fight with Cracker, which the manga only mentions.
Edges are decoded-frame numbers [start, end); decoded frame n is SHOWN at (n+1)*FD. LATE was measured per episode on the shared opening narration.
  build_wci03.py audio | list   (encode_wci03.py makes the picture)"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci3'; FD = 1001 / 24000; SR = 48000; SPF = 2002
EPS = range(792, 799); FONTS = '/home/user/work/wci3/fonts779'
SRCS = {e: f'{W}/src/ep{e}.mkv' for e in EPS}; SUBS = {e: (f'{W}/sub{e}.ass', FONTS) for e in EPS}   # restyled by subs_wci03.py
LATE = {e: FD + .080 - .1185 + d for e, d in zip(EPS, (.0042, .0024, .0139, .0296, .0177, .0261, -.0488))}
CARD = (798, 33086, 33206)
CREDIT = ''.join(f"drawtext=fontfile={FONTS}/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(n,{CARD[1]})'," for t, y in (('Edited by', 470), ('Teshun', 546)))
# (episode, start, end, label, s of sound before the cut, s after the end, s of fade-in inside the piece, s of fade-out inside it)
SEGS = [(792, 0, 3596, 'Opening', 0, 0, 0, 0),
        # chapter 831 (end), 832
        (792, 8257, 19038, 'The Seducing Woods; Randolph', .05, .10, .30, 3.5), (792, 19386, 19777, 'Germa', 0, .30, 0, .60), (792, 20486, 33088, 'Yonji and Sanji; Brulee', .20, 1.6, .50, 0),
        # chapter 833
        (793, 7462, 17885, 'Judge', .05, .10, 0, 0), (793, 19739, 22452, 'The duel', .10, .30, 0, 0), (793, 22937, 33086, 'Father and son', .10, .10, .20, 0),
        (794, 7899, 10632, 'Reiju', .05, .10, .60, 0), (794, 11441, 14183, 'Zeff', .10, .40, 0, 0), (794, 23338, 28578, 'The bracelets', 0, .10, 0, 0), (794, 31409, 33102, "Zeff's hands", .02, 1.5, 0, 0),
        # chapter 834
        (794, 18053, 20468, 'Sweet City', .05, .10, 0, 0), (795, 6660, 8354, 'The paper: Jimbei', .10, .05, .15, 0),
        (795, 9114, 17023, 'Pudding; Pekoms and Bege', .02, .15, .15, 0), (795, 17673, 18351, 'Bege shoots', .10, .10, 0, 0),
        (795, 20896, 32883, 'Big Mom and Caesar; the fakes', 0, .02, 0, 0),
        # chapter 835
        (796, 5477, 8230, 'Leave or Life', .02, 0, 0, 0), (796, 8455, 11386, 'The giant woman', 0, .10, 0, .30), (796, 11956, 19158, 'Brulee', .02, .10, .10, 0),
        (796, 19506, 23862, 'Homies', 0, .10, 0, 0), (796, 25692, 33105, 'King Baum; Cracker', .05, 1.8, 0, 0),
        # chapter 836
        (797, 7606, 13547, 'Cracker', 0, .10, 0, 0), (797, 16307, 20044, "Lola's vivre card", .02, .10, 0, 0), (797, 20392, 33087, 'Noble Croc; the vivre card', 0, 1.0, 0, .40),
        # chapter 837
        (798, 8306, 9029, 'Luffy vs Cracker', .10, .30, 0, .60), (798, 9449, 17500, 'Gear Two', .20, .30, .40, .40), (798, 17808, 19544, 'Out of there', .10, 2.6, 0, 0), (798, 19962, 21893, 'The Worst Generation', 0, .10, 0, 0),
        (798, 24097, 33206, 'Nami and the homies; Luffy vs Cracker; To be continued', .05, 0, 0, 0)]
FR = sum(s[2] - s[1] for s in SEGS)
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def pcm(ep): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRCS[ep], '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def audio():
    out = np.zeros((FR * SPF, 2), np.float32); have = None
    for i, ((ep, a, b, _, pre, post, fi, fo), p) in enumerate(zip(SEGS, starts())):
        if have != ep: X = None; X = {ep: pcm(ep)}; have = ep   # one episode at a time: all seven don't fit in memory
        n = (b - a) * SPF; s = a * SPF + int(LATE[ep] * SR); last = i + 1 == len(SEGS)
        A, B = int(pre * SR), int(post * SR); s0 = max(s - A, 0); A -= s0 - (s - A) if s - A < 0 else 0; y = X[ep][s0:s0 + A + n + B].copy()
        L = max(int((pre + fi) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + fo) * SR), 240) if not last else int(.6 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; d = max(-q, 0); q += d; y = y[d:]; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print('peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    with wave.open(f'{W}/master.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); [w.writeframes((np.clip(out[k:k + SR * 60], -.97, .97) * 32767).astype('<i2').tobytes()) for k in range(0, len(out), SR * 60)]
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(f'{p*FD:8.3f} frame {p:6d}  ep{s[0]} {(s[1]+1)*FD:8.2f}-{(s[2]+1)*FD:8.2f}  {s[3]}')
        print(f'total {FR*FD:.3f} s, {FR} frames')
    else: audio()
