"""sheet.py EP FIRST LAST OUT.jpg: one picture per shot (start frame printed on it, length in s, * = somebody speaks) + prints the subtitle lines of that range"""
import sys, re, numpy as np
from PIL import Image, ImageDraw
W = '/home/user/work/rv'; e, a, b = map(int, sys.argv[1:4]); T = np.memmap(f'{W}/th{e}.rgb', np.uint8, 'r').reshape(-1, 120, 214, 3); C = [a] + [int(c) for c in np.load(f'{W}/cuts{e}.npy') if a < c < b] + [b]; v = np.load(f'{W}/vj{e}.npy'); F = 1001 / 24000
n = len(C) - 1; I = Image.new('RGB', (9 * 216, (n + 8) // 9 * 122)); d = ImageDraw.Draw(I)
for i in range(n):
    x, y = i % 9 * 216, i // 9 * 122; m = (C[i] + C[i+1]) // 2; I.paste(Image.fromarray(np.array(T[min(m // 8, len(T) - 1)])), (x, y)); s = v[int(C[i]*F/.032):int(C[i+1]*F/.032)+1]
    d.text((x + 3, y + 2), f'{C[i]}  {(C[i+1]-C[i])*F:.1f}s{" *" if (s > .5).mean() > .2 else ""}', fill=(255, 255, 0), stroke_width=2, stroke_fill=0, font_size=17)
I.save(sys.argv[4], quality=80); S = lambda t: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*t.split(':'))
for l in open(f'{W}/subs/{e}.ass', encoding='utf-8'):
    if l.startswith('Dialogue'):
        p = l.rstrip('\n').split(',', 9); f, g = S(p[1]) / F, S(p[2]) / F
        if a <= f < b and (f > 3700 or p[3] in ('Default', 'Italics')): print(f'{f:.0f}-{g:.0f}', re.sub(r'\{.*?\}', '', p[9]).replace('\\N', ' '))
