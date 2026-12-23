"""Crunchyroll subtitles of eps 783-785 in ep 779's style; a line is dropped where a cut leaves only a flash (<0.35 s) of it."""
from build_wci01 import SEGS, W, FD
def T(v): h, m, s = v.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
def F(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
head = open(f'{W}/ch824/s779_5.ass', encoding='utf-8', errors='replace').read(); head = head[:head.index('Dialogue:')]
for ep in (783, 784, 785):
    out = []
    for l in open(f'{W}/ch824/s{ep}_5.ass', encoding='utf-8', errors='replace'):
        if not l.startswith('Dialogue:'): continue
        p = l.rstrip('\n').split(',', 9); a, b = T(p[1]), T(p[2])
        if p[3] not in ('Default', 'Italics', 'DefaultLow', 'On Top') or '\\p1' in p[9]: continue
        if p[9].startswith('VINSMOKE'): p[3] = 'On Top'; p[9] = r'{\an7\pos(24,30)}' + p[9]   # beside the face, off the Japanese name plate
        for s in SEGS:
            if s[0] != ep: continue
            x, y = max(a, (s[1] + 1) * FD), min(b, (s[2] + 1) * FD)
            if y - x >= min(.35, b - a - .01): p[1], p[2] = F(x), F(y); out.append(','.join(p) + '\n')
            elif y > x: print('dropped flash', ep, round(y - x, 2), p[9][:60])
    open(f'{W}/ch824/s{ep}.ass', 'w').write(head + ''.join(out)); print(ep, len(out))
