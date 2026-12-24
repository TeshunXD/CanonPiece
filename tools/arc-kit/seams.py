"""seams.py WORK MODULE OUT.jpg [first last]: every join as the viewer meets it. Per join: 5 frames before the cut | 5 after, and the 5 REMOVED frames on each side of the gap,
so a chopped lead-in, reaction or establishing shot is visible. Also prints the sound level under the cut, and any tail / lead-in that reaches into removed footage that is much louder
(an eyecatch jingle leaking in). Needs WORK/th<ep>.rgb (214x120, every 8th frame), s_<lang><ep>.npy."""
import sys, importlib, numpy as np
from PIL import Image, ImageDraw
W, M, OUT = sys.argv[1:4]; sys.path.insert(0, '.'); B = importlib.import_module(M); S = B.SEGS; T = {}
th = lambda e, f: Image.fromarray(np.array(T.setdefault(e, np.memmap(f'{W}/th{e}.rgb', np.uint8, 'r').reshape(-1, 120, 214, 3))[min(max(int(f), 0) // 8, len(T[e]) - 1)]))
J = [i for i in range(len(S) - 1)]; J = J[int(sys.argv[4]):int(sys.argv[5])] if len(sys.argv) > 5 else J
im = Image.new('RGB', (20 * 98 + 20, len(J) * 72)); d = ImageDraw.Draw(im); st = [sum(s[2] - s[1] for s in S[:i]) for i in range(len(S))]
def lev(lang, e, t, n=.25):
    x = np.load(f'{W}/s_{lang}{e}.npy', mmap_mode='r')[int(max(t, 0) * 48000):int((max(t, 0) + n) * 48000)]; return 20 * np.log10(np.sqrt((np.asarray(x, np.float64) ** 2).mean()) + 1e-5) if len(x) else -100
for y, i in enumerate(J):
    a, b = S[i], S[i + 1]; t = st[i + 1] * 1001 / 24000
    row = [(a[0], a[2] - k, 'k') for k in (60, 40, 24, 12, 1)] + [(a[0], a[2] + k, 'x') for k in (8, 24, 48, 80, 120)] + [(b[0], b[1] - k, 'x') for k in (120, 80, 48, 24, 8)] + [(b[0], b[1] + k, 'k') for k in (8, 16, 28, 44, 64)]
    for k, (e, f, c) in enumerate(row):
        X = k * 98 + (k // 5) * 6; im.paste(th(e, f).resize((97, 54)), (X, y * 72 + 14)); d.rectangle((X, y * 72 + 69, X + 97, y * 72 + 71), fill=(0, 200, 0) if c == 'k' else (220, 0, 0))
    d.text((2, y * 72 + 1), f'{int(t//60)}:{t%60:04.1f}  #{i+1}  ep{a[0]} {a[2]} | ep{b[0]} {b[1]}  {a[3]} > {b[3]}', fill=(255, 255, 0)); o = []
    for l in ("jpn", "eng"):
        e1, e2 = a[2] * 1001 / 24000, b[1] * 1001 / 24000; p, q = (lev(l, a[0], e1 - .3), lev(l, a[0], e1 + .15)), (lev(l, b[0], e2 - .3), lev(l, b[0], e2 + .1))
        o.append(f'{l} {p[0]:.0f}>{p[1]:.0f} | {q[0]:.0f}>{q[1]:.0f}' + (' TAIL-LEAK' if a[5] and p[1] > p[0] + 8 else '') + (' LEAD-LEAK' if b[4] and q[0] > q[1] + 8 else ''))
    print(f'{int(t//60)}:{t%60:04.1f} #{i+1} {a[3]} > {b[3]}   ' + '   '.join(o))
im.save(OUT, quality=88)
