"""subvoice.py BUILD: subtitle lines that sit in the wrong place. Reads the finished sub<ep>.ass beside the episode's own subs/<ep>.ass:
   MOVED  = the line's words match an own line that starts more than 0.9 s away, better than the own line it sits on
   ALONE  = no own line under it and (almost) no voice in the Japanese track (vj<ep>.npy) - an extra, a repeat, or a line from another scene"""
import re, sys, importlib, difflib, numpy as np
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); W = B.W; F = 1001 / 24000
def T(s): h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + float(x)
def rd(f):
    o = []
    for l in open(f, encoding='utf-8'):
        if l.startswith('Dialogue'):
            p = l.rstrip('\n').split(',', 9); x = re.sub(r'\{[^}]*\}', '', p[9]).replace('\\N', ' ').strip()
            if x and not re.search(r'\\p[1-9]', p[9]): o.append((T(p[1]), T(p[2]), x))
    return sorted(set(o))
nz = lambda s: re.sub(r"[^a-z' ]", '', s.lower()).split()
def sim(a, b):   # how much of the shorter line's words turn up in the other, in order
    a, b = nz(a), nz(b)
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b).get_matching_blocks()) / max(1, min(len(a), len(b))) if a and b else 0
n = 0
for ep in sorted({s[0] for s in B.SEGS}):
    sg = {(round(x[0], 1), x[2]) for x in rd(f'{W}/sign{ep}.ass')}; own = rd(f'{W}/subs/{ep}.ass'); v = np.load(f'{W}/vj{ep}.npy')
    for a, b, x in rd(f'{W}/sub{ep}.ass'):
        if (round(a, 1), x) in sg or not any(s[0] == ep and s[1] * F < b - .2 and s[2] * F > a + .2 for s in B.SEGS): continue
        n += 1; near = [o for o in own if o[0] < b + 6 and o[1] > a - 6]; under = [o for o in near if min(b, o[1]) - max(a, o[0]) > .15]
        gap = lambda o: max(0, a - o[1], o[0] - b); best = max(near, key=lambda o: (round(sim(x, o[2]), 1), -gap(o)), default=None); here = max([sim(x, o[2]) for o in under], default=0)
        vo = float((v[int(a / .032):int(b / .032) + 1] > .4).mean())
        if best and len(nz(x)) > 1 and sim(x, best[2]) >= .6 and here < sim(x, best[2]) - .3 and gap(best) > .5: print(f'MOVED {ep} {round(a/F)} {a:.1f}-{b:.1f} "{x[:70]}"  own: {best[0]:.1f}-{best[1]:.1f} "{best[2][:60]}"  under it: {[o[2][:40] for o in under]}  voice {vo:.2f}')
        elif not under and vo < .25: print(f'ALONE {ep} {round(a/F)} {a:.1f}-{b:.1f} "{x[:70]}"  voice {vo:.2f}')
print(n, 'lines read')
