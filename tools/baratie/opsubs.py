"""opsubs.py: opening lyrics in English only, at the top (the Japanese is burned into the picture at the bottom)"""
f = '/home/user/work/ba/sub19.ass'; o = []
for l in open(f, encoding='utf-8'):
    if l.startswith('Dialogue') and ',On Top song 4:3,' in l: continue
    o.append(l.replace(',Song Bottom 4:3,', ',On Top song 4:3,') if l.startswith('Dialogue') else l)
open(f, 'w', encoding='utf-8').writelines(o)
