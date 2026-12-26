"""subs_wn.py: dual.py subs, then: one header for all episodes (outline scales with the picture), opening lyrics in English only and at the top (the Japanese is in the picture at the bottom)."""
import subprocess, sys, re
import build_wn1 as B
subprocess.run([sys.executable, '../arc-kit/dual.py', 'build_wn1', 'subs'], check=True)
seen = 0
for e in B.EPS:
    f = f'{B.W}/sub{e}.ass'; o = []; L = open(f, encoding='utf-8').read().split('\n')
    for l in L:
        if l.lower().startswith('scaledborder'): continue
        if l.startswith('Dialogue'):
            p = l.split(',', 9)
            if e == 892 and p[2] < '0:02:12' and '{\\i1}' in p[9]:
                if p[3] == 'On Top': continue
                p[3] = 'On Top'; l = ','.join(p)
            if p[3] == 'Default' and p[9].replace('\\N', ' ').isupper() and len(p[9]) > 9 and not re.search('[!?]', p[9]) and '{' not in p[9]: p[3] = 'On Top'; l = ','.join(p); print(e, 'sign moved up', p[9])
            if l in o: seen += 1; continue
        o.append(l)
        if l.startswith('[Script Info]'): o.append('ScaledBorderAndShadow: yes')
    open(f, 'w', encoding='utf-8').write('\n'.join(o))
    D = sorted((p[1], p[2], p[3], re.sub(r'\{.*?\}', '', p[9])) for p in (l.split(',', 9) for l in o if l.startswith('Dialogue')))
    for a, b in zip(D, D[1:]):
        if a[1] > b[0] and a[2] == b[2]: print(e, 'overlap in one style', a, b)
        if a[3] == b[3] and a[1] >= b[0]: print(e, 'same text twice', a, b)
print('doubles dropped', seen)
