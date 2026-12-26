"""opsub.py BUILD_MODULE CONFIG.json: subtitles in the One Pace look for a cut of ours (their files are free to use, credit asked: github.com/one-pace/one-pace-public-subtitles).
Writes W/sub<ep>.ass (Sub: dialogue + translated on-screen text) and W/sign<ep>.ass (Dub: only the on-screen text, opening lyrics and lines nobody speaks in English).
Their lines are moved onto the source episode with the distances opref.py finds, refined to the frame; lines of ours they left out keep the episode's own text in the same look.
CONFIG: {"files": [ass...], "opening": {"file": ass, "ep": n, "shift": s (match the karaoke syllable starts to the sound), "end": s, "signs_end": frame}, "names": {"Cat Viper": "Nekomamushi"}, "drop": [regex], "signs": [[ep, first, last, text, x, y]...], "skip": [[ep, first, last, regex]...] (signs), "fix": [[ep, frame, regex] (drop a spoken line) or [ep, frame, regex, start s, end s, new text]...], "stretch": [[ep, their last frame, ours]...], "restyle": {style: [style, tags, tags]}, "top": [[ep, first, last]...] (talk goes to the top there)}"""
import collections, importlib, json, re, sys
import numpy as np
sys.path[:0] = ['.', __file__.rsplit('/', 1)[0]]; C = json.load(open(sys.argv[2])); sys.argv = ['x', sys.argv[1], '/dev/null']; import opref as R; B = R.B; F = 1001 / 24000; T = R.T; LATE = B.LATE
hms = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
TALK = re.compile('Main|Second|Flash|Thought|Narr'); clean = lambda t: re.sub(r'\{(?!\s*\\)[^}]*\}', '', t)
def events(f):
    for x in open(f, encoding='utf-8-sig', errors='replace'):
        if x.startswith('Dialogue:'): p = x.rstrip('\n').split(',', 9); yield [p[0], T(p[1]), T(p[2]), *p[3:9], clean(p[9])]
def runs(f):
    """[(their start, their end, ep, distance in s)] with the distance on the most common exact value"""
    M = []
    for a, b, t in R.rows(f):
        for n in R.texts(t):
            c = collections.Counter(i for w in set(n) if len(R.I.get(w, ())) < 400 for i in R.I.get(w, ()))
            for i, k in c.items():
                s = R.S[i]
                if k >= .5 * len(set(n)) and R.difflib.SequenceMatcher(None, n, s[3]).ratio() > .72: M.append((a, b, s[0], s[1] - a, s[2] - b, len(n), i))
    M = sorted(set(M)); Q = []
    for m in M:
        for r in reversed(Q[-60:]):
            if r['e'] == m[2] and abs(r['d'][-1] - m[3]) < .35 and m[0] - r['b'] < 60: r['b'] = max(r['b'], m[1]); r['d'].append(m[3]); r['x'] += [m[3], m[4]]; r['w'] += m[5]; r['i'].add(m[6]); break
        else: Q.append(dict(e=m[2], a=m[0], b=m[1], d=[m[3]], x=[m[3], m[4]], w=m[5], i={m[6]}))
    Q = [r for r in Q if len(r['d']) >= 2 or r['w'] >= 5]; K = []
    for r in sorted(Q, key=lambda r: -r['w']):
        if all(min(r['b'], k['b']) - max(r['a'], k['a']) < .5 for k in K): K.append(r)
    for r in K:   # densest 0.05 s of start and end distances; the median of that bunch
        x = sorted(r['x']); best = max(x, key=lambda v: sum(abs(u - v) < .025 for u in x)); g = [u for u in x if abs(u - best) < .025]; r['v'] = sum(g) / len(g); r['k'] = len(g), len(x)
    return sorted(K, key=lambda r: r['a'])
def main():
    S = [(s[0], s[1], s[2]) for s in B.SEGS]; styles, seen = {}, set(); D = collections.defaultdict(list); talked = collections.defaultdict(list); used = set(); lost = []
    for f in C['files']:
        Q = runs(f); print(f.split('/')[-1], 'runs', len(Q), 'on the frame', sum(r['k'][0] >= 2 for r in Q))
        tag = f.split('/')[-1][:2]
        for x in open(f, encoding='utf-8-sig', errors='replace'):
            if x.startswith('Style:'): n, r = x[6:].strip().split(',', 1); styles[f'{tag} {n}'] = r
        for e in events(f):
            if e[3] in ('Warning',) or e[3].startswith(('Credits', 'Title')): continue
            c = [r for r in Q if r['a'] - .1 <= e[1] and e[2] <= r['b'] + .1] or sorted((r for r in Q if (len(r['d']) > 1 or TALK.match(e[3])) and r['a'] - 12 < e[2] and e[1] < r['b'] + 12), key=lambda r: max(r['a'] - e[2], e[1] - r['b']))[:1]
            if not c: lost.append((tag, round(e[1], 1), e[3], re.sub(r'\{.*?\}', '', e[9])[:40])) if not TALK.match(e[3]) else None; continue
            r = c[0]; talk = bool(TALK.match(e[3])); D[r['e']].append((e[1] + r['v'], e[2] + r['v'], talk, f'{tag} {e[3]}', e[0], e[4:9], e[9], (len(r['d']), r['w'], r['a'], tag), 0))
        used |= {i for r in Q for i in r['i']}
    main_ = next(k for k in styles if 'Main-207+' in k); cap = next((k for k in styles if 'Captions-207+' in k), main_); note = next((k for k in styles if 'Note-207+' in k), cap)
    for ep in B.SRCS:
        out = {'sub': [], 'sign': []}; O = C.get('opening', {}); X = []
        own = []; words = lambda t: re.sub(r'[^a-z ]', '', re.sub(r'\{.*?\}', '', t).replace('\\N', ' ').lower()); same = lambda u, v: R.difflib.SequenceMatcher(None, words(u), words(v)).ratio()
        for l in open(B.SUBS[ep], encoding='utf-8-sig', errors='replace'):
            if l.startswith('Dialogue:'): p = l.rstrip('\n').split(',', 9); own.append((T(p[1]), T(p[2]), p[9]))
        A = []   # talk: the run with the most matched lines wins; a weak run must agree with the episode's own line there
        for a, b, talk, st, ly, rest, t, k, _ in sorted(D[ep], key=lambda q: (-q[7][0], -q[7][1], q[0])):
            if not talk: X.append((a, b, talk, st, ly, rest, t)); continue
            if any(k != q[2] and min(b, q[1]) - max(a, q[0]) > min(.3, .3 * (b - a)) for q in A): continue
            near = ' '.join(q[2] for q in own if min(b, q[1]) - max(a, q[0]) > .2)
            if k[0] < 4 and (not near or max([same(t, near)] + [same(t, q[2]) for q in own if min(b, q[1]) - max(a, q[0]) > .2]) < .45): continue
            A.append((a, b, k, t)); X.append((a, b, talk, st, ly, rest, t)); talked[ep].append((a, b))
        for l in open(B.SUBS[ep], encoding='utf-8-sig', errors='replace'):
            if not l.startswith('Dialogue:'): continue
            p = l.rstrip('\n').split(',', 9); a, b = T(p[1]), T(p[2]); t = p[9]; plain = re.sub(r'\{.*?\}', '', t).replace('\\N', ' ').strip()
            if O.get('ep') == ep and a < O['end']: continue
            if any(re.search(d, plain) for d in C.get('drop', [])): continue
            up = plain.isupper() and len(plain) > 6 and not re.search('[!?]', plain) and '{' not in t
            if sum(max(min(b, v) - max(a, u), 0) for u, v in talked[ep]) > .4 * (b - a) and not up: continue
            if not up:
                if any(abs(q[0] - a) < 3 and same(t, q[3]) > .75 for q in A): continue
                for u, v in sorted(talked[ep]):   # never two lines at once: shorten ours
                    if u <= a < v: a = v
                    elif a < u < b: b = u
                if b - a < .5: continue
            if up and any(not q[2] and min(b, q[1]) - max(a, q[0]) > -.5 for q in X): continue
            for u, v in C.get('names', {}).items(): t = re.sub(rf'\b{u}\b', v, t)
            if up: X.append((a, b, False, note, '5', ['', '0', '0', '0', ''], '{\\an8\\i0}' + __import__('string').capwords(plain))); print(ep, 'sign from the episode', round(a / F), plain)
            else: X.append((a, b, True, main_, '0', ['', '0', '0', '0', ''], t))
        if O.get('ep') == ep:
            for x in open(O['file'], encoding='utf-8-sig', errors='replace'):
                if x.startswith('Style:'): n, r = x[6:].strip().split(',', 1); styles[f'op {n}'] = r
            for e in events(O['file']):
                y = e[2] + O['shift']
                if e[3].startswith('Sign') and 'signs_end' in O: y = min(y, (O['signs_end'] + LATE) * F)
                if y > e[1] + O['shift']: X.append((e[1] + O['shift'], y, False, f'op {e[3]}', e[0], e[4:9], e[9]))
        for a0, b0, t in [(s[1], s[2], s[3:]) for s in C.get('signs', []) if s[0] == ep]: X.append(((a0 + LATE) * F, (b0 + LATE) * F, False, note if len(t) < 3 else cap, '6', ['', '0', '0', '0', ''], t[0] if len(t) < 3 else f'{{\\an5\\pos({t[1]},{t[2]})}}{t[0]}'))
        cu = np.load(f'{B.W}/cuts{ep}.npy').ravel()
        for a, b, talk, st, ly, rest, t in X:
            if st in C.get('restyle', {}): st, u, v = C['restyle'][st]; t = u + t.replace('\\N', '\\N' + v, 1)   # [style, tags for the name, tags for the lines under it]
            a -= LATE * F; b -= LATE * F; tx = re.sub(r'\{.*?\}', '', t)
            if any(k[0] == ep and k[1] <= a / F <= k[2] and re.search(k[3], tx) for k in C.get('skip', [])) and not talk: continue
            fx = next((k for k in C.get('fix', []) if talk and k[0] == ep and abs(a / F - k[1]) < 8 and re.search(k[2], tx)), None)
            if fx and len(fx) == 3: continue
            if fx: a, b, t = fx[3], fx[4], t.replace(tx, fx[5]) if len(fx) > 5 else t
            if talk and '\\an' not in t and any(k[0] == ep and a / F < k[2] and b / F > k[1] for k in C.get('top', [])): t = '{\\an8}' + t
            for k in C.get('stretch', []):   # a card our cut shows longer than theirs: hold the last state
                if k[0] == ep and not talk and abs(b / F - k[1]) < 2.5: b = k[2] * F
            if not st.startswith('op '):
                for z in cu[np.abs(cu - b / F) <= 2.5][:1]: b = z * F
                for z in cu[np.abs(cu - a / F) <= 1.6][:1]: a = z * F if b - a > .1 else a
            for e, u, v in S:   # time shown in each kept piece; a piece edge ends it on the frame
                if e != ep or b <= u * F or a >= v * F: continue
                x, y = max(a, u * F), min(b, v * F)
                if talk and y - x < max(min(.35, b - a - .01), .4 * (b - a)): continue
                if y - x < F * .5: continue
                tt = t if x == a else re.sub(r'\\fad\((\d+),(\d+)\)', r'\\fad(0,\2)', t)
                if x > a + .02 and '\\move' in t: print(ep, 'moving text starts at a cut', round(x / F), re.sub(r'\{.*?\}', '', t)[:40])
                l = f'Dialogue: {ly.split(":")[-1].strip()},{hms(max(x - .004, 0))},{hms(y - .004)},{st},{",".join(rest)},{tt}'
                out['sub'].append((x, l)); 
                if not talk: out['sign'].append((x, l))
        head = '[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
        for k in out:
            L = [l for _, l in sorted(out[k], key=lambda q: q[0])]; u = {l.split(',', 4)[3] for l in L}
            open(f'{B.W}/{"sub" if k == "sub" else "sign"}{ep}.ass', 'w', encoding='utf-8').write(head + ''.join(f'Style: {n},{r}\n' for n, r in styles.items() if n in u) + '\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(L) + '\n')
        print(ep, 'sub', len(out['sub']), 'sign', len(out['sign']), flush=True)
    print('signs with no place in the episodes:', *lost, sep='\n  ')
if __name__ == '__main__': main()
