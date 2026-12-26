"""final.py OUT.jpg EP-FIRST-LAST ...: the shots an edit KEEPS in these stretches (first frame number, seconds, line said)."""
import sys, numpy as np
from PIL import Image, ImageDraw
import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1')); import check as K
F = 1001 / 24000
def main(out, rng):
    cells = []
    for r in rng:
        e, a, b = map(int, r.split('-')); T = np.memmap(f'{B.W}/th{e}.rgb', np.uint8, 'r'); T = T[:len(T) // 77040 * 77040].reshape(-1, 120, 214, 3)
        first = True
        for s in B.SEGS:
            if s[0] != e or s[2] <= a or s[1] >= b: continue
            x, y = max(a, s[1]), min(b, s[2]); c = [x] + [int(k) for k in K.C[e] if x + 6 < k < y - 6] + [y]
            for i, (p, q) in enumerate(zip(c, c[1:])):
                t = next((t for u, v, _, t in K.L[e] if u < q - 3 and v > p + 3), ''); cells.append((e, p, q, t, i == 0 and x == s[1], T[min(((p + q) // 2 + 4) // 8, len(T) - 1)]))
    n = 12; im = Image.new('RGB', (n * 162, ((len(cells) - 1) // n + 1) * 106), (40, 40, 40)); d = ImageDraw.Draw(im)
    for i, (e, p, q, t, j, x) in enumerate(cells):
        X, Y = i % n * 162, i // n * 106; im.paste(Image.fromarray(np.asarray(x)).resize((160, 90)), (X, Y)); d.text((X + 2, Y + 1), f'{p} {(q-p)*F:.1f}', fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); d.text((X + 2, Y + 92), t[:27], fill=(230, 230, 230))
        if j: d.rectangle([X, Y, X + 3, Y + 90], fill=(255, 0, 0))
    im.save(out, quality=80); print(im.size, len(cells))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
