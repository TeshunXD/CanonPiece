"""sheet.py EP FIRST LAST OUT.jpg [cols] [longest piece, frames]: one picture per shot with its first frame, length (* = somebody speaks, ! = loud) and the start of each subtitle line in it.
Shots under 12 frames are joined to the one before; long shots are shown in pieces, so a hold is visible."""
import sys, re, numpy as np
from PIL import Image, ImageDraw
W = __import__('os').environ.get('WORK', '/home/user/work/wn'); F = 1001 / 24000; TS = lambda t: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*t.split(':'))
def lines(e):
    o = []
    for l in open(f'{W}/subs/{e}.ass', encoding='utf-8-sig', errors='replace'):
        if l.startswith('Dialogue'):
            p = l.rstrip('\n').split(',', 9); o.append((TS(p[1]) / F - 1, TS(p[2]) / F - 1, p[3], re.sub(' +', ' ', re.sub(r'\{.*?\}', '', p[9]).replace('\\N', ' '))))
    return sorted(o)
if __name__ == '__main__':
    e, a, b = map(int, sys.argv[1:4]); N = int(sys.argv[5]) if len(sys.argv) > 5 else 12; M = int(sys.argv[6]) if len(sys.argv) > 6 else 120
    T = np.memmap(f'{W}/th{e}.rgb', np.uint8, 'r').reshape(-1, 120, 214, 3); C = [a]
    for c in np.load(f'{W}/cuts{e}.npy'):
        if a + 11 < c < b - 6 and c - C[-1] >= 12: C.append(int(c))
    C += [b]; C = [x for u, v in zip(C, C[1:]) for x in range(u, v, M) if v - x >= 24 or x == u] + [b]; v = np.load(f'{W}/vj{e}.npy'); L = lines(e); cuts = set(map(int, np.load(f'{W}/cuts{e}.npy')))
    w, h, H = 160, 90, 124; n = len(C) - 1; I = Image.new('RGB', (N * (w + 2), (n + N - 1) // N * H), (40, 40, 40)); d = ImageDraw.Draw(I); s = np.load(f'{W}/s_jpn{e}.npy', mmap_mode='r')
    for i in range(n):
        x, y = i % N * (w + 2), i // N * H; m = (C[i] + C[i + 1]) // 2; I.paste(Image.fromarray(np.array(T[min(m // 8, len(T) - 1)])).resize((w, h)), (x, y)); q = v[int((C[i] + 1) * F / .032):int((C[i + 1] + 1) * F / .032) + 1]
        z = np.asarray(s[int((C[i] + 1) * F * 48000):int((C[i + 1] + 1) * F * 48000):7], np.float32); db = 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-4) if len(z) else -80
        d.text((x + 2, y + 1), f'{C[i]}{"" if C[i] in cuts else "~"} {(C[i+1]-C[i])*F:.1f}{" *" if (q > .5).mean() > .2 else ""} {db:.0f}', fill=(255, 255, 0), stroke_width=2, stroke_fill=0, font_size=13)
        for k, t in enumerate([f'{int(p)}{"^" if st == "On Top" else ""} {t}' for p, _, st, t in L if C[i] <= p < C[i + 1]][:3]): d.text((x + 1, y + h + k * 11), t[:29], fill=(230, 230, 230), font_size=10)
    I.save(sys.argv[4], quality=82); print(I.size, n)
