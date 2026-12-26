"""signlook.py BUILD_MODULE OUTDIR FONTSDIR [sub|sign] [ep...]: every on-screen text of the finished subtitle files on its own picture (start, middle, end), to check place and timing."""
import importlib, os, re, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); D, FT, K = sys.argv[2:5]; EP = [int(x) for x in sys.argv[5:]] or list(B.SRCS); F = 1001 / 24000
T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':')); os.makedirs(D, exist_ok=True)
for ep in EP:
    G = []; f = f'{B.W}/{K}{ep}.ass'
    for l in open(f, encoding='utf-8'):
        if l.startswith('Dialogue:'):
            p = l.rstrip('\n').split(',', 9); a, b = T(p[1]), T(p[2]); t = re.sub(r'\{.*?\}', '', p[9])
            if p[3].startswith('op ') or re.search('Main|Second|Flash|Thought|Narr', p[3]) or re.search(r'\\p[1-9]', p[9]): continue
            for g in reversed(G[-12:]):
                if g[2] == t and a - g[1] < .1: g[1] = max(g[1], b); break
            else: G.append([a, b, t, p[3]])
    if not G: continue
    im = Image.new('RGB', (3 * 430, len(G) * 262), 'black'); d = ImageDraw.Draw(im)
    for i, (a, b, t, s) in enumerate(G):
        for j, q in enumerate((a + .03, (a + b) / 2, b - .11)):
            n = max(round(q / F), 0); o = f'{D}/_{ep}.png'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-ss', f'{max(n * F - .01, 0):.3f}', '-copyts', '-i', B.SRCS[ep], '-map', '0:v:0', '-vf', f'subtitles={f}:fontsdir={FT},scale=426:-1', '-frames:v', '1', o]); im.paste(Image.open(o), (j * 430, i * 262 + 20))
        d.text((4, i * 262 + 4), f'{ep} {round(a/F)}-{round(b/F)}  [{s}]  {t[:110]}', fill='yellow')
    im.save(f'{D}/{K}{ep}.jpg', quality=85); print(ep, len(G), im.size, flush=True)
