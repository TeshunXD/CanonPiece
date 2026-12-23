"""Whole Cake Island 02 = manga ch. 827-831, from anime eps 785 (rest) to 791, in 31 pieces (the best-paced cut; the 20-piece, 1:30:30 one is in git history).

Few cuts on purpose: every edge sits where the source's own music has stopped or is ringing out (see joinscore.py), and where it hasn't
the sound is faded inside the shot (last two columns) instead of chopped.
Cut because the chapters don't have it: recaps, title cards, eyecatches, previews, costume modelling, the egg/flour/fruit raids, Sanji and
Judge in the fog, the repeated Germa battle, the second sea centipede, repeated Sweet City destruction, the giant fruit fish, Jimbei's
flashbacks, the submarine ride, splitting up and eating in the candy forest, and,
for pace, anime-only padding: the police chase before Pudding lands, Germa's ship before the battle, the talk before Jam Island, the centipede's
first feints, extra rampage shots, the crowd clearing Moscato away (ch. 830 opens on Jimbei), the middle of the ant fight, the walk before Sanji appears, a middle round of Luffy vs Luffy.
Edges are decoded-frame numbers [start, end); decoded frame n is SHOWN at (n+1)*FD. LATE was measured per episode on the shared opening narration.
  build_wci02.py audio | list   (encode_wci02.py makes the picture)"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci2'; FD = 1001 / 24000; SR = 48000; SPF = 2002
EPS = range(785, 792); FONTS = '/home/user/work/wci/fonts779'
SRCS = {e: f'{W}/src/ep{e}.mkv' for e in EPS}; SUBS = {e: (f'{W}/sub{e}.ass', FONTS) for e in EPS}   # restyled by subs_wci02.py
LATE = {e: FD + .080 - .1185 + d for e, d in zip(EPS, (0, .0084, .0294, .0123, .0004, .0085, .0294))}
CARD = (791, 33089, 33209)
CREDIT = ''.join(f"drawtext=fontfile={FONTS}/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(n,{CARD[1]})'," for t, y in (('Edited by', 470), ('Teshun', 546)))
# (episode, start, end, label, s of sound before the cut, s after the end, s of fade-in inside the piece, s of fade-out inside it)
SEGS = [(786, 0, 3596, 'Opening', 0, 0, 0, 0),
        # chapter 827
        (785, 27210, 33137, '34 islands; Tarte; chocolate town', .05, 1.0, 0, 0), (786, 7194, 10077, 'Chocolat Town', 0, .10, 0, 0),
        (786, 11201, 17054, 'Totto Land; the cafe', .10, .15, 0, 0), (786, 17669, 18438, 'The flying carpet', .02, .20, 0, 0), (786, 18786, 27480, 'Pudding', 0, .20, 0, 0),
        (786, 29316, 33091, 'Whole Cake Island: Big Mom', .30, .90, .70, 0),
        # chapter 828
        (787, 7068, 19300, "Sanji's fiancee", .05, .15, 0, 0), (787, 19648, 26804, 'The map', 0, .10, 0, 0),
        (787, 30160, 33134, 'Turn back', .05, .04, 2.0, 0), (787, 28028, 28233, 'Broc Coli Island', .05, 1.0, .30, 0),
        (787, 28811, 30160, 'Germa arrives', .02, 2.0, 0, 0),
        # chapter 829
        (788, 9384, 14973, 'Ichiji and Niji; under way', .10, .15, .40, 0), (788, 15417, 20089, 'Jam Island', .05, .15, .25, .60),
        (788, 20536, 21186, 'Sea centipede', 0, .15, 0, 0), (788, 21665, 22861, 'There it is', .10, .10, 0, 0), (788, 23067, 23606, 'Knocked out', .05, .15, 0, 0),
        (788, 27358, 29391, "Mama's hunger pangs", .05, .10, 0, 0), (788, 29613, 30491, 'Sweet City', .05, .10, 0, 0), (788, 30703, 31195, 'Mama, stop', .02, .15, 0, 0),
        (789, 10466, 21892, 'Moscato; Jimbei', .15, .15, 0, 0),
        # chapter 830
        (790, 10094, 20356, 'Sun Pirates; the roulette', .10, .15, 0, .80), (790, 20704, 29341, 'Syrup sea; the ants', 0, .10, 0, 0), (790, 29886, 33087, 'The coast', .05, .30, 0, 0),
        # chapter 831
        (791, 8532, 11231, 'Brook and Pedro leave', 0, .10, 0, 0), (791, 13096, 15508, 'Landing', .10, .15, .60, 0), (791, 15801, 16910, 'Sanji?', .15, .20, 0, 0), (791, 17116, 18661, 'The candy forest', .15, .15, 0, 0),
        (791, 21661, 23304, 'The bridge', .15, .30, 0, 0), (791, 23845, 31205, 'Crocodile; Luffy vs Luffy', 0, .10, 0, 0), (791, 32052, 33209, 'Luffy vs Luffy; To be continued', 0, 0, 0, 0)]
FR = sum(s[2] - s[1] for s in SEGS)
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def pcm(ep): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRCS[ep], '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def audio():
    X = {e: pcm(e) for e in SRCS}; out = np.zeros((FR * SPF, 2), np.float32)
    for i, ((ep, a, b, _, pre, post, fi, fo), p) in enumerate(zip(SEGS, starts())):
        n = (b - a) * SPF; s = a * SPF + int(LATE[ep] * SR); last = i + 1 == len(SEGS)
        A, B = int(pre * SR), int(post * SR); s0 = max(s - A, 0); A -= s0 - (s - A) if s - A < 0 else 0; y = X[ep][s0:s0 + A + n + B].copy()
        L = max(int((pre + fi) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + fo) * SR), 240) if not last else int(.6 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; d = max(-q, 0); q += d; y = y[d:]; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print('peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    with wave.open(f'{W}/master.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -.97, .97) * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(f'{p*FD:8.3f} frame {p:6d}  ep{s[0]} {(s[1]+1)*FD:8.2f}-{(s[2]+1)*FD:8.2f}  {s[3]}')
        print(f'total {FR*FD:.3f} s, {FR} frames')
    else: audio()
