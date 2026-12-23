"""Full-dialogue subtitles for the Sub version, clipped to the edit: title-card lines and flashes under 0.35 s are dropped. The Dub has no signs left to translate."""
import re
from build_rd import SEGS, W, FD
T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':')); F = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
for ep, f in ((1, '1.4'), (2, '2.4'), (3, '3.3'), (878, '878.4')):
    t = open(f'{W}/subs/{f}.ass', encoding='utf-8-sig', errors='replace').read(); head = t[:t.index('Dialogue:')]; out = []; styles = {}
    for l in t[len(head):].splitlines():
        if not l.startswith('Dialogue:'): continue
        p = l.split(',', 9); a, b = T(p[1]), T(p[2])
        if re.search('name|title', p[3], re.I): continue
        for s in SEGS:
            if s[0] != ep: continue
            x, y = max(a, s[1] * FD), min(b, s[2] * FD)
            if y - x >= min(.35, b - a - .01): out.append(','.join([p[0], F(x), F(y), *p[3:]])); styles[p[3]] = styles.get(p[3], 0) + 1
            elif y - x > .02: print('dropped flash', ep, round(y - x, 2), p[9][:60])
    open(f'{W}/sub{ep}.ass', 'w', encoding='utf-8').write(head + '\n'.join(out) + '\n'); print(ep, len(out), styles)
