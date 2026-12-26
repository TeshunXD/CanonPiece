"""opref.py: which source footage a One Pace release kept, worked out from its public subtitles (github.com/one-pace/one-pace-public-subtitles; free to use, credit asked).
The lines of their .ass are matched by text with the source episodes' own English subtitles; runs of lines with one steady distance = one kept piece.
  opref.py BUILD_MODULE OUT.tsv FILE.ass...      rows: file, their start, their end, source ep, source first frame, source last frame, lines
Times between two runs are uncertain by the gap between the lines (the picture edge lies somewhere in it)."""
import difflib, importlib, re, sys
sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); F = 1001 / 24000; LATE = getattr(B, 'LATE', 0)
T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':'))
norm = lambda s: re.sub(r"[^a-z0-9 ]", '', re.sub(r'\\N', ' ', s).lower().replace("'", '')).split()
def rows(f, sign=False):
    for x in open(f, encoding='utf-8-sig', errors='replace'):
        if x.startswith('Dialogue:') and len(x) < 3000:
            p = x.rstrip('\n').split(',', 9)
            if re.match('Main|Second|Flash|Thought|Narr|Default|Ital|On Top|OS', p[3]): yield T(p[1]), T(p[2]), p[9]
def texts(t):   # the shown text and every version kept in the notes ({... - CR})
    o = [re.sub(r'\{[^}]*\}', '', t)] + [re.sub(r'\s*-\s*\w+$', '', c) for c in re.findall(r'\{([^}\\][^}]*(?:\\N[^}]*)?)\}', t)]
    return [n for n in map(norm, o) if len(n) >= 2]
S = [(e, a, b, norm(re.sub(r'\{[^}]*\}', '', t))) for e, f in sorted(B.SUBS.items()) for a, b, t in rows(f)]; S = [s for s in S if len(s[3]) >= 2]; I = {}
for i, s in enumerate(S):
    for w in set(s[3]): I.setdefault(w, []).append(i)
if __name__ != "__main__": sys.argv = sys.argv[:3]
out = open(sys.argv[2], 'w')
for f in sys.argv[3:]:
    M = []
    for a, b, t in rows(f):
        for n in texts(t):
            c = {}
            for w in set(n):
                if len(I.get(w, ())) < 400:
                    for i in I.get(w, ()): c[i] = c.get(i, 0) + 1
            for i, k in c.items():
                s = S[i]
                if k >= .5 * len(set(n)) and difflib.SequenceMatcher(None, n, s[3]).ratio() > .72: M.append((a, b, s[0], s[1], s[2], s[1] - a, len(n)))
    M = sorted(set(M)); R = []   # runs: same episode, same distance (0.35 s), in order
    for m in M:
        for r in reversed(R[-60:]):
            if r['e'] == m[2] and abs(r['d'][-1] - m[5]) < .35 and m[0] - r['b'] < 60: r['b'] = max(r['b'], m[1]); r['d'].append(m[5]); r['n'] += 1; r['w'] += m[6]; break
        else: R.append(dict(e=m[2], a=m[0], b=m[1], d=[m[5]], n=1, w=m[6]))
    R = [r for r in R if r['n'] >= 2 or r['w'] >= 5]; K = []
    for r in sorted(R, key=lambda r: -r['w']):   # the strongest run wins where two claim the same time
        if all(min(r['b'], k['b']) - max(r['a'], k['a']) < .5 for k in K): K.append(r)
    for r in sorted(K, key=lambda r: r['a']):
        d = sorted(r['d'])[len(r['d']) // 2]; print(f.split('/')[-1][:2], round(r['a'], 2), round(r['b'], 2), r['e'], round((r['a'] + d) / F) - LATE, round((r['b'] + d) / F) - LATE, r['n'], sep='\t', file=out)
out.close()
