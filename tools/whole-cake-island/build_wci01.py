"""Whole Cake Island 01 = ALL of manga ch. 823, from anime ep 777 + ep 778, in the chapter's own scene order.

Order: Alabasta, Loguetown, Reverie, Kano (777) > Drum/Wapol, Sakura Kingdom, Dressrosa, Prodence (778) > Ryugu, Sunny (777)
> Carrot, cooking, the Baltigo newspaper (778).
Cut because the chapter doesn't have it: recaps, title cards, globes, previews, Vivi's / Shirahoshi's / Chopper's / Wapol's /
Rebecca's flashbacks, Django and Fullbody's flowers, hotel glamour shots, Luffyland, the dress fitting, Carrot's nibbling gag,
the ship tour.
Edges are decoded-frame numbers [start, end) on shot changes, found by decoding from the start: `-ss` seeking lands up to
3 frames off in these files. Decoded frame n is SHOWN at (n+1)*FD. Audio is read 80 ms later than the picture's own time,
because this release's sound trails its picture by ~95 ms in both episodes (crew name-card hits).
  build_wci01.py audio | video777 | video778 | list"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci'; FD = 1001 / 24000; SR = 48000; SPF = 2002
SRCS = {777: f'{W}/src/ep777.mkv', 778: f'{W}/src/ep778.mkv'}
SUBS = {777: (f'{W}/subs/t4.ass', f'{W}/fonts'), 778: (f'{W}/subs778/t4.ass', f'{W}/fonts778')}
LATE = FD + 0.080
HOLD = (33448, 114)   # ep 778: the last line runs over the "To be continued" card; hold the newspaper shot under it instead
# (episode, start, end, label, seconds the sound starts before the cut, seconds it runs on after its end)
SEGS = [(777, 0, 3956, 'Opening', 0, 0), (777, 6412, 8448, 'Alabasta: departure, Hina', 0, .04),
        (777, 8729, 9315, "Vivi in the crow's nest", .10, .60), (777, 22309, 25603, 'Igaram, Cobra, suitors; Loguetown', .60, .05),
        (777, 25759, 28305, 'Stelly; Reverie; Kano', .05, .12),
        (778, 23925, 24339, 'Wapol: Black Drum Kingdom', .35, .15), (778, 27416, 27971, 'Wapol hears about Dalton', .20, .25),
        (778, 11645, 12244, 'Sakura Kingdom', .12, .40), (778, 28084, 28165, 'Dressrosa', .50, .35),
        (778, 28893, 29194, 'Viola and Rebecca', .40, .30), (778, 29823, 30298, 'Prodence: Elizabello, Riku', .40, .12),
        (777, 28305, 30215, 'Ryugu: Shirahoshi', .25, .35), (777, 31347, 33496, 'Fukaboshi; Sunny, Carrot', .55, .30),
        (778, 6425, 6765, 'Carrot?!', .08, .05), (778, 7049, 10024, 'Carrot stays; Pedro', .05, .12),
        (778, 10290, 11281, 'Who cooks?', .20, .08), (778, 32871, 33563, 'Baltigo headline', .30, 0)]
FR = sum(s[2] - s[1] for s in SEGS)
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def pcm(ep): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRCS[ep], '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def audio():
    X = {e: pcm(e) for e in SRCS}; out = np.zeros((FR * SPF, 2), np.float32)
    for i, ((ep, a, b, _, pre, post), p) in enumerate(zip(SEGS, starts())):
        n = (b - a) * SPF; s = a * SPF + int(LATE * SR); po = SEGS[i-1][5] if i else 0; ni = SEGS[i+1][4] if i + 1 < len(SEGS) else 0
        A, B = int(pre * SR), int(post * SR); y = X[ep][s - A:s + n + B].copy()
        L = max(int((po + pre) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + ni) * SR), 240) if i + 1 < len(SEGS) else int(.6 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print('peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    with wave.open(f'{W}/master4.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -.97, .97) * 32767).astype('<i2').tobytes())
def video(ep):
    """Lossless picture of this episode's segments, in SOURCE order, subtitles burned in."""
    sel = '+'.join(f'between(n,{a},{b-1})' for a, b in sorted((s[1], s[2]) for s in SEGS if s[0] == ep))
    hold = f'loop=loop={HOLD[1]}:size=1:start={HOLD[0]},' if ep == 778 else ''
    ass, fonts = SUBS[ep]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRCS[ep], '-map', '0:v:0', '-vf', f"{hold}setpts=(N+1)*1001/24000/TB,subtitles={ass}:fontsdir={fonts},select='{sel}',setpts=N*1001/24000/TB",
        '-r', '24000/1001', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-g', '48', f'{W}/master{ep}.mkv'], check=True)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(f'{p*FD:8.3f} frame {p:6d}  ep{s[0]} {(s[1]+1)*FD:8.2f}-{(s[2]+1)*FD:8.2f}  {s[3]}')
        print(f'total {FR*FD:.3f} s, {FR} frames')
    elif c == 'audio': audio()
    else: video(int(c[5:]))
