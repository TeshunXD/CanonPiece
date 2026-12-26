"""joins.py OUT_DIR: one sheet per stretch with every join: two pictures before (green), two after, with output time, number and the lines either side."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
from sheet import lines
X, L = {}, {}; w, h, C, H = 118, 66, 4, 100; F = 1001 / 24000
def th(e, f, up): r = X.setdefault(e, np.memmap(f'{B.W}/th{e}.rgb', np.uint8, 'r')); r = r[:len(r) // 77040 * 77040].reshape(-1, 120, 214, 3); return Image.fromarray(np.array(r[min(max((f + 7 * up) // 8, 0), len(r) - 1)])).resize((w, h))
hms = lambda t: f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:04.1f}'
def main(D):
    os.makedirs(D, exist_ok=True); st = list(B.starts()); G = {}
    for i, (s, t) in enumerate(zip(B.SEGS, B.SEGS[1:])): G.setdefault(t[3], []).append((i + 1, st[i + 1] * F, s, t))
    for n, (lab, J) in enumerate(G.items()):
        W = 4 * w + 10; I = Image.new('RGB', (C * W, -(-len(J) // C) * H), (30, 30, 30)); d = ImageDraw.Draw(I)
        for k, (i, t, a, b) in enumerate(J):
            x, y = k % C * W, k // C * H; na, nb = a[2] - a[1], b[2] - b[1]
            for m, (e, f, u) in enumerate([(a[0], a[2] - min(30, na), 1), (a[0], a[2] - 1, 0), (b[0], b[1], 1), (b[0], b[1] + min(30, nb - 8), 0)]): I.paste(th(e, f, u), (x + m * w + (m > 1) * 4, y + 13))
            d.rectangle((x + 2 * w, y + 13, x + 2 * w + 3, y + 13 + h), fill=(255, 40, 40)); q = [z[3] for z in L.setdefault(a[0], lines(a[0])) if a[1] < z[1] and z[0] < a[2] - 6]; r = [z[3] for z in L.setdefault(b[0], lines(b[0])) if z[1] > b[1] + 9 and z[0] < b[2]]
            d.text((x, y), f'#{i} {hms(t)}  {a[0]} {a[2]} | {b[0]} {b[1]}', fill=(255, 255, 0), font_size=11); d.text((x, y + 13 + h), (q or [''])[-1][-38:], fill=(230, 230, 230), font_size=10); d.text((x + 2 * w + 4, y + 13 + h), (r or [''])[0][:38], fill=(230, 230, 230), font_size=10)
        o = f'{D}/{n:02d}_{"".join(c if c.isalnum() else "_" for c in lab)}.jpg'; I.save(o, quality=86); print(o, I.size, len(J))
if __name__ == '__main__': main(sys.argv[1])
