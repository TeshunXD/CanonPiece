"""prep_gs.py: full.ass for ep 18 = header and opening lines of ep 17 (same release, same opening) + the dialogue track of the MP4."""
import re
W = '/home/user/work/gs'; T = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x))(*s.replace(',', '.').split(':')); H = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
t = open('/home/user/work/sv2/subs/17.full.ass', encoding='utf-8-sig').read(); head = t[:t.index('Dialogue:')]
out = [l for l in t.splitlines() if l.startswith('Dialogue:') and T(l.split(',')[1]) < 111]; D = []
for b in open(f'{W}/subs/s5.srt', encoding='utf-8').read().strip().split('\n\n'):
    l = b.split('\n'); a, z = map(T, l[1].split(' --> ')); x = r'\N'.join(re.sub('<.*?>', '', v).strip() for v in l[2:])
    if 111 < a < 1375 and z > a and not x.startswith("You're The Weird Creature"): D.append(f'Dialogue: 10,{H(a)},{H(z)},Subs 4:3,,0,0,0,,{x}')
open(f'{W}/subs/18.full.ass', 'w', encoding='utf-8').write(head + '\n'.join(out + D) + '\n'); print(len(out), 'opening lines,', len(D), 'dialogue lines')
