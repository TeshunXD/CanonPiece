"""subcheck.py BUILD_MODULE: reads the finished sub<ep>.ass: leaked tags, the same line twice, two bottom lines at once, lines too short to read, and speech in the kept pieces with no line."""
import importlib, re, sys
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); F = 1001 / 24000; T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':'))
TALK = re.compile('Main|Second|Flash|Thought|Narr'); n = 0
for ep in B.SRCS:
    L = []
    for l in open(f'{B.W}/sub{ep}.ass', encoding='utf-8'):
        if l.startswith('Dialogue:'):
            p = l.rstrip('\n').split(',', 9); t = re.sub(r'\{.*?\}', '', p[9]).replace('\\N', ' ').strip()
            if '}' in t or '{' in t: print(ep, 'leaked tag', t[:80])
            if TALK.search(p[3]): L.append((T(p[1]), T(p[2]), t, bool(re.search(r'\\an[789]|\\pos', p[9])) or 'Narr' in p[3]))
    L.sort(); n += len(L)
    for i, a in enumerate(L):
        if a[1] - a[0] < .5 and len(a[2]) > 12: print(ep, round(a[0] / F), 'very short', round(a[1] - a[0], 2), a[2][:60])
        for b in L[i + 1:i + 6]:
            o = min(a[1], b[1]) - max(a[0], b[0])
            if o > .1 and re.sub(r'\W', '', a[2].lower()) == re.sub(r'\W', '', b[2].lower()): print(ep, round(b[0] / F), 'twice', a[2][:60])
            elif o > .15 and not a[3] and not b[3]: print(ep, round(b[0] / F), 'two at once', round(o, 2), '|', a[2][:50], '|', b[2][:50])
    raw = [(T(p[1]) - B.LATE * F, T(p[2]) - B.LATE * F, re.sub(r'\{.*?\}', '', p[9]).strip()) for l in open(B.SUBS[ep], encoding='utf-8-sig', errors='replace') if l.startswith('Dialogue:') for p in [l.split(',', 9)] if p[3] == 'Default']
    for s in B.SEGS:
        if s[0] == ep:
            for x, y, t in raw:
                u, v = max(x, s[1] * F), min(y, s[2] * F)
                if v - u > .6 * (y - x) and sum(max(min(v, q[1]) - max(u, q[0]), 0) for q in L) < .3 * (v - u) and not (ep == 892 and x < 131): print(ep, round(x / F), 'no line for', t[:60])
print(n, 'lines read')
