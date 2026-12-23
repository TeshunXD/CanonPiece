"""Whole Cake Island 01 = ALL of manga ch. 823-826, from anime eps 777, 778, 779, 783, 784 and 785, in the chapters' own scene order.

Order: Alabasta, Loguetown, Reverie, Kano (777) > Drum/Wapol, Sakura Kingdom, Dressrosa, Prodence (778) > Ryugu, Sunny (777)
> Carrot, cooking (778) > the Baltigo newspaper, storm, Zou, Kaido, the curry (779) > Sanji, Pudding's photo, Vito, Gotti (783)
> the poison fish (783, 784) > Germa 66 (784, 785) > Jimbei (785) > the "To be continued" card with the edit credit.
Cut because the chapter doesn't have it: recaps, title cards, globes, previews, Vivi's / Shirahoshi's / Chopper's / Wapol's /
Rebecca's flashbacks, Django and Fullbody's flowers, hotel glamour shots, Luffyland, the dress fitting, Carrot's nibbling gag,
the ship tour, Garp's and Carrot's flashbacks, Pekoms' check-up, Jack under water, the storm-hunger scene and most of the Sora
fight in ep 783, Caesar's moaning, the long fishing fight, Nami's cooking, hiding in the cabin, Duval's flashback, Totto Land.
Edges are decoded-frame numbers [start, end) on shot changes, found by decoding from the start: `-ss` seeking lands up to
3 frames off in these files. Decoded frame n is SHOWN at (n+1)*FD. Audio is read 80 ms later than the picture's own time,
because this release's sound trails its picture by ~95 ms (crew name-card hits). Ep 779 is the same; ep 783's sound sits 89 ms EARLIER than the
others (same narration clip cross-correlated against ep 777), 784 by 106 ms, 785 by 118 ms, so LATE is per episode.
  build_wci01.py audio | video777 | video778 | list"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci'; FD = 1001 / 24000; SR = 48000; SPF = 2002
SRCS = {777: f'{W}/src/ep777.mkv', 778: f'{W}/src/ep778.mkv', 779: f'{W}/src/ep779.mkv', **{e: f'{W}/src/ep{e}.mkv' for e in (783, 784, 785)}}
SUBS = {777: (f'{W}/subs/t4.ass', f'{W}/fonts'), 778: (f'{W}/subs778/t4.ass', f'{W}/fonts778'),
        779: (f'{W}/ch824/s779.ass', f'{W}/fonts779'), **{e: (f'{W}/ch824/s{e}.ass', f'{W}/fonts779') for e in (783, 784, 785)}}   # restyled like 779 by subs_wci01.py
LATE = {777: FD + .080, 778: FD + .080, 779: FD + .080, 783: FD + .080 - .0893, 784: FD + .080 - .1062, 785: FD + .080 - .1185}
CARD = (784, 33087, 33207)   # "To be continued", with the credit at the middle right
CREDIT = ''.join(f"drawtext=fontfile={W}/fonts779/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(n,{CARD[1]})'," for t, y in (('Edited by', 470), ('Teshun', 546)))   # clear of the lettering, which ends at x 1570
# (episode, start, end, label, seconds the sound starts before the cut, seconds it runs on after its end)
SEGS = [(777, 0, 3956, 'Opening', 0, 0), (777, 6412, 8448, 'Alabasta: departure, Hina', 0, .04),
        (777, 8729, 9315, "Vivi in the crow's nest", .10, .60), (777, 22309, 25603, 'Igaram, Cobra, suitors; Loguetown', .60, .05),
        (777, 25759, 28305, 'Stelly; Reverie; Kano', .05, .12),
        (778, 23925, 24339, 'Wapol: Black Drum Kingdom', .35, .15), (778, 27416, 27971, 'Wapol hears about Dalton', .20, .25),
        (778, 11645, 12244, 'Sakura Kingdom', .12, .40), (778, 28084, 28165, 'Dressrosa', .50, .35),
        (778, 28893, 29194, 'Viola and Rebecca', .40, .30), (778, 29823, 30298, 'Prodence: Elizabello, Riku', .40, .12),
        (777, 28305, 30215, 'Ryugu: Shirahoshi', .25, .35), (777, 31347, 33496, 'Fukaboshi; Sunny, Carrot', .55, .30),
        (778, 6425, 6765, 'Carrot?!', .08, .05), (778, 7049, 10024, 'Carrot stays; Pedro', .05, .12),
        (778, 10290, 11281, 'Who cooks?', .20, .08),
        (779, 6854, 7447, 'Baltigo headline', .15, .25), (779, 9593, 10489, 'Sabo and Dragon', .05, .10), (779, 11636, 16312, "Luffy's father; fire; storm", .05, .35),
        (779, 16642, 17778, 'Storm; Zou', .35, .10), (779, 18444, 19297, 'Bananas', .10, .05), (779, 19486, 19675, 'Extra guards', .15, .15),
        (779, 22696, 24364, 'Kaido: no more SMILE', .15, .15), (779, 24813, 25247, 'Joker!', .25, .10), (779, 25452, 26330, 'Crying drunk', .30, .20),
        (779, 26507, 27438, 'If I underestimate him?', .30, .40), (779, 27655, 28127, 'Angry drunk', .40, .25), (779, 28392, 28548, 'Calm down', .30, .30),
        (779, 28879, 33434, 'Rage; Kid; the curry', .35, 0), (783, 8420, 14588, 'Sanji and Pudding', .05, .20),
        # chapter 825
        (783, 15531, 16463, 'Vito: Sora', .10, .25), (783, 18047, 19540, 'Sora; Germa fan', .30, .10), (783, 20152, 23774, 'Door, Caesar, Gotti', .10, .15),
        (783, 24001, 25550, "Bege's wife", .15, .10), (783, 25790, 26149, 'She resembles her', .20, .15), (783, 26926, 29706, 'Heat on the Sunny', .20, .15),
        (783, 29940, 30290, 'A bite', .15, .15), (783, 30754, 31208, 'Pull it up', .15, .15), (783, 31542, 32024, 'Food!', .15, .10),
        (784, 9674, 12100, 'Poison skin', .10, .10), (784, 12526, 12781, "Sanji's recipe", .10, .10), (784, 14233, 18579, 'Dinner; Luffy is dying', .10, .10),
        (784, 19085, 19861, 'Cotton candy', .10, .15), (784, 20309, 20923, 'Warning signal', .15, .05),
        # chapter 826
        (784, 21005, 21467, 'A ship', .10, .15), (784, 22535, 22984, 'Not a Tarte', .15, .20), (784, 24415, 25813, 'Germa 66', .20, .25),
        (784, 26184, 31794, 'Yonji', .25, .15), (784, 32289, 33087, 'Reiju lands', .15, 0),
        (785, 7738, 13962, 'Vinsmoke; the poison', .10, .15), (785, 14239, 14379, 'The rash moves', .15, .15), (785, 15370, 18651, 'Poison Pink; thank you', .15, .05),
        (785, 19122, 21355, 'The bounty; thank you', .05, .15), (785, 22746, 24739, 'Pretend we saw nothing', .15, .30), (785, 25633, 26081, 'Jimbei', .30, .10),
        (*CARD, 'To be continued', .10, 0)]
FR = sum(s[2] - s[1] for s in SEGS)
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def pcm(ep): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRCS[ep], '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def audio():
    X = {e: pcm(e) for e in SRCS}; out = np.zeros((FR * SPF, 2), np.float32)
    for i, ((ep, a, b, _, pre, post), p) in enumerate(zip(SEGS, starts())):
        n = (b - a) * SPF; s = a * SPF + int(LATE[ep] * SR); po = SEGS[i-1][5] if i else 0; ni = SEGS[i+1][4] if i + 1 < len(SEGS) else 0
        A, B = int(pre * SR), int(post * SR); y = X[ep][s - A:s + n + B].copy()
        L = max(int((po + pre) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + ni) * SR), 240) if i + 1 < len(SEGS) else int(.6 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print('peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    with wave.open(f'{W}/master6.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -.97, .97) * 32767).astype('<i2').tobytes())
def video(ep):
    """Lossless picture of this episode's segments, in SOURCE order, subtitles burned in."""
    sel = '+'.join(f'between(n,{a},{b-1})' for a, b in sorted((s[1], s[2]) for s in SEGS if s[0] == ep))
    credit = CREDIT if ep == CARD[0] else ''
    ass, fonts = SUBS[ep]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRCS[ep], '-map', '0:v:0', '-vf', f"{credit}setpts=(N+1)*1001/24000/TB,subtitles={ass}:fontsdir={fonts},select='{sel}',setpts=N*1001/24000/TB",
        '-r', '24000/1001', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-g', '48', f'{W}/master{ep}.mkv'], check=True)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(f'{p*FD:8.3f} frame {p:6d}  ep{s[0]} {(s[1]+1)*FD:8.2f}-{(s[2]+1)*FD:8.2f}  {s[3]}')
        print(f'total {FR*FD:.3f} s, {FR} frames')
    elif c == 'audio': audio()
    else: video(int(c[5:]))
