"""Which story lines did One Pace keep? Text-match One Pace subs (same translation) to the episodes' subs,
story parts only, following story order."""
import re, sys, glob, json, difflib
sys.path.insert(0, '/home/user/CanonPiece/tools/arc-kit'); import arckit as K
STORY = {9:[(111.03,162.95),(172.0,657.99),(672.59,1373.08)],10:[(157.03,176.55),(185.6,892.02),(906.53,1373.04)],
11:[(214.6,217.6),(226.6,680.97),(695.57,1373.04)],12:[(156.2,827.91),(832.54,1372.95)],13:[(176.76,195.49),(204.04,857.02),(871.54,1373.04)],
14:[(163.25,749.04),(763.55,1373.08)],15:[(189.1,633.01),(647.6,1373.08)],16:[(225.68,808.06),(822.57,1373.04)],17:[(141.81,589.96),(604.56,1373.08)]}
def srt(p):
    out = []
    for m in re.finditer(r'(\d\d):(\d\d):(\d\d),(\d+) --> (\d\d):(\d\d):(\d\d),(\d+)\n(.*?)(?:\n\n|\Z)', open(p, encoding='utf-8', errors='replace').read(), re.S):
        g = m.groups(); a = int(g[0])*3600+int(g[1])*60+int(g[2])+int(g[3])/1000
        txt = g[8]
        if txt.startswith('{\\an7}') or '\\p1' in txt or '\\k' in txt: continue
        out.append((a, re.sub(r'<[^>]+>|{[^}]*}', '', txt).replace('\n', ' ')))
    return out
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'\s+', ' ', s.lower().replace('-', ' ').replace('\\n', ' '))).strip()
LINES = []   # (global story pos, ep, start, end, text, norm)
G = 0.0
for n, parts in STORY.items():
    L = [l for l in K.ass_lines(f'/home/user/work/sv/subs/e{n}.s4.ass') if re.search(r'subs|default', l[2], re.I)]
    for a, b in parts:
        for x0, x1, st, t in L:
            if a <= x0 < b: LINES.append([G + x0 - a, n, x0, x1, t, norm(t), None])
        G += b - a
LINES.sort()
import bisect
for part in sorted(glob.glob('/home/user/work/sv/onepace/sv0*.srt')):
    cues = [(u, norm(t)) for u, t in srt(part)]
    pairs = []                                  # (cue idx, line idx, weight)
    for ci, (u, k) in enumerate(cues):
        if len(k) < 4: continue
        for li, L in enumerate(LINES):
            kk = L[5]
            if abs(len(kk) - len(k)) > 0.4 * max(len(k), 10): continue
            r = difflib.SequenceMatcher(None, k, kk).ratio()
            if r >= 0.84: pairs.append((ci, li, r * min(len(k), 40)))
    # max-weight chain increasing in both cue index and line index (O(n^2) is fine here)
    pairs.sort(); best = [w for _, _, w in pairs]; prev = [-1] * len(pairs)
    for j in range(len(pairs)):
        cj, lj, wj = pairs[j]
        for i in range(j):
            ci, li, wi = pairs[i]
            if ci < cj and li < lj and best[i] + wj > best[j]: best[j] = best[i] + wj; prev[j] = i
    j = max(range(len(pairs)), key=lambda x: best[x]); chain = []
    while j >= 0: chain.append(pairs[j]); j = prev[j]
    for ci, li, w in chain:
        if LINES[li][6] is None: LINES[li][6] = (part[-6:-4], round(cues[ci][0], 2))
    print(part[-8:], 'chain', len(chain), 'lines; ep range', LINES[min(c[1] for c in chain)][1], '-', LINES[max(c[1] for c in chain)][1])
json.dump(LINES, open('/home/user/work/sv/opkept.json', 'w'))
for n in STORY:
    sel = [L for L in LINES if L[1] == n]
    print(f'ep{n}: {sum(L[6] is not None for L in sel)}/{len(sel)} story lines kept by One Pace')
