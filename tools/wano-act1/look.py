"""look.py LIST.txt OUT_PREFIX [ep ...]: trims to look at. Per row: 3 kept pictures before (green), 5 removed (red), 3 kept after (green), with the lines spoken just before and after."""
import sys, re, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '.'); from sheet import lines, W
T = [] if __name__ != "__main__" else [l.split() for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; T = [t for t in T if len(sys.argv) < 4 or t[0] in sys.argv[3:]]; w, h, H, R = 87, 49, 63, 21; X = {}; L = {}
def th(e, f, up=0): r = X.setdefault(e, np.memmap(f'{W}/th{e}.rgb', np.uint8, 'r').reshape(-1, 120, 214, 3)); return Image.fromarray(np.array(r[min(max((f + 7 * up) // 8, 0), len(r) - 1)])).resize((w, h))
for g in range(0, len(T), 2 * R):
    I = Image.new('RGB', (2 * (11 * w + 14), R * H), (30, 30, 30)); d = ImageDraw.Draw(I)
    for i, t in enumerate(T[g:g + 2 * R]):
        e, a, b = map(int, t[:3]); x0, y0 = i // R * (11 * w + 14), i % R * H; n = b - a
        for k, (f, up, c) in enumerate([(a - 40, 0, 'g'), (a - 17, 0, 'g'), (a - 1, 0, 'g')] + [(a + int(n * (j + .5) / 5), 0, 'r') for j in range(5)] + [(b, 1, 'g'), (b + 16, 1, 'g'), (b + 40, 1, 'g')]):
            I.paste(th(e, f, up), (x0 + k * w + (k > 2) * 3 + (k > 7) * 3, y0 + 13)); 
            if c == 'r': d.rectangle((x0 + k * w + 3, y0 + 60, x0 + k * w + w + 2, y0 + 61), fill=(230, 0, 0))
        Q = L.setdefault(e, lines(e)); bf = [q[3] for q in Q if q[0] < a and q[2] != 'On Top']; af = [q[3] for q in Q if q[1] > b and q[2] != 'On Top']
        d.text((x0 + 1, y0), f'{g+i} {e} {a}-{b} {n/23.976:.1f}s r{t[3] if len(t)>3 else ""}  "{(bf or [""])[-1][-42:]}" > "{(af or [""])[0][:42]}"', fill=(255, 255, 0), font_size=11)
    I.save(f'{sys.argv[2]}{g//(2*R)}.jpg', quality=84); print(f'{sys.argv[2]}{g//(2*R)}.jpg')
