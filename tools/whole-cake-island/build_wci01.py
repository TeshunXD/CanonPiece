"""Whole Cake Island 01 (anime ep 777 = manga ch. 823, first half). Follows the chapter's own scene order and dialogue.

Cut (none of it is in the chapter): series intro + ep 776 recap, title card, Django/Fullbody's flowers for Hina, Vivi's
9-minute Alabasta flashback, the hotel-room glamour shots, Shirahoshi's flashback, next-episode preview.
Edges are decoded-frame numbers [start, end) on shot changes, found by decoding from the start: `-ss` seeking lands up to
3 frames off in this file. Decoded frame n is SHOWN at (n+1)*FD (the stream has one undecodable frame at the head).
Audio is sample-locked to the frames and crossfaded over each join. It is read 80 ms later than the picture's own time,
because this release's sound trails its picture by ~95 ms (8 crew name-card hits: 78-129 ms, first story shot 133 ms).
  build_wci01.py video | audio | list"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci'; SRC = f'{W}/src/ep777.mkv'; FD = 1001 / 24000; SR = 48000; SPF = 2002
LATE = FD + 0.080   # frame n is shown at (n+1)*FD, plus the source's own lag
SEGS = [(0, 3956, 'Opening'), (6412, 8448, 'Alabasta: departure, Hina'), (8729, 9315, 'Vivi in the crow\'s nest'),
        (22309, 25603, 'Igaram, Cobra, suitors; Loguetown'), (25759, 30215, 'Stelly; Reverie; Kano; Ryugu'),
        (31347, 33568, 'Fukaboshi; Sunny, Carrot')]
# per join: (seconds the outgoing sound runs past the cut, seconds the incoming sound starts before it)
XF = [(0.0, 0.0), (0.04, 0.10), (0.60, 0.60), (0.05, 0.05), (0.35, 0.55)]
GAIN = [0.0, 0.0]   # dB: opening, story
FR = sum(b - a for a, b, _ in SEGS)
def audio():
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2); out = np.zeros((FR * SPF, 2), np.float32); pos = 0
    for i, (a, b, _) in enumerate(SEGS):
        n = (b - a) * SPF; s = a * SPF + int(LATE * SR)
        po, pi = (XF[i - 1] if i else (0, 0)); no, ni = (XF[i] if i < len(XF) else (0, 0))
        pre, post = int(pi * SR), int(no * SR); y = x[s - pre:s + n + post].copy()
        L = int((po + pi) * SR)                                  # equal-power fades spanning the whole overlap
        if L: y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        else: y[:240] *= np.linspace(0, 1, 240)[:, None]
        L = int((no + ni) * SR)
        if L: y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        elif i < len(SEGS) - 1: y[-240:] *= np.linspace(1, 0, 240)[:, None]
        else: y[-2400:] *= np.linspace(1, 0, 2400)[:, None]
        y *= 10 ** (GAIN[0 if i == 0 else 1] / 20); p = pos - pre; e = min(p + len(y), len(out)); out[p:e] += y[:e - p]; pos += n
    pk = np.abs(out).max(); print('peak dBFS', round(20 * np.log10(pk), 2))
    with wave.open(f'{W}/master.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -.97, .97) * 32767).astype('<i2').tobytes())
def video():
    sel = '+'.join(f'between(n,{a},{b-1})' for a, b, _ in SEGS)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-map', '0:v:0', '-vf', f"subtitles={W}/subs/t4.ass:fontsdir={W}/fonts,select='{sel}',setpts=N*1001/24000/TB",
        '-r', '24000/1001', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-g', '48', f'{W}/master.mkv'], check=True)
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        t = 0
        for a, b, l in SEGS: print(f'{t*FD:8.3f}  ep {a*FD:8.3f}-{b*FD:8.3f}  {l}'); t += b - a
        print(f'total {t*FD:.3f} s, {t} frames')
    else: {'audio': audio, 'video': video}[sys.argv[1]]()
