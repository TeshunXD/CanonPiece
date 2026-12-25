"""opsubs.py: run after `dual.py build_rv subs`. Opening: the English lyrics only, at the top (the picture already has the Japanese ones at the bottom)."""
import re, build_rv as B
f = f'{B.W}/sub878.ass'; o = []
for x in open(f, encoding='utf-8'):
    p = x.split(',', 9)
    if x.startswith('Dialogue') and p[1] < '0:02:30':
        if p[3] == 'On Top': continue
        if '\\an8' not in p[9]: p[9] = '{\\an8}' + p[9]
        x = ','.join(p)
    o.append(x)
open(f, 'w', encoding='utf-8').writelines(o)
