"""merge.py: planned keep lists -> SEGS in build_ba.py. Zoro and Kuina's story (kuina.json) goes into the end of the duel at ep 24 frame KU.
A short gap (under 175 frames) in loud or spoken sound is closed again: a music jump is worse than a few slow seconds. fix.py holds corrections made after looking at the joins."""
import json, sys, numpy as np
sys.path.insert(0, '.'); import fix
W = '/home/user/work/ba'; F = 1001 / 24000; SR = 48000; KU = 29440; O = []; back = 0; Xc = {}; D = .35
G = [(e, str(e)) for e in range(19, 25)]; P = {n: json.load(open(f'{W}/plan/{n}.json'))['keep'] for _, n in G + [(19, 'kuina')] + [(e, str(e)) for e in range(25, 31)]}
P['24b'] = [k for k in P['24'] if k[0] >= KU]; P['24'] = [k for k in P['24'] if k[1] <= KU]; G = G[:5] + [(24, '24'), (19, 'kuina'), (24, '24b')] + [(e, str(e)) for e in range(25, 31)]
for e, n in G:
    if e not in Xc: Xc[e] = {l: np.load(f'{W}/s_{l}{e}.npy', mmap_mode='r') for l in ('jpn', 'eng')}, {l: np.load(f'{W}/v{l[0]}{e}.npy') for l in ('jpn', 'eng')}
    X, V = Xc[e]; g0 = {'jpn': 0, 'eng': 6}
    def lev(l, t): x = np.asarray(X[l][int(t*SR):int((t+.3)*SR)], np.float64); return g0[l] + 20*np.log10(np.sqrt((x**2).mean())+1e-6)
    v = lambda l, t: V[l][min(int(t/.032), len(V[l])-1)] > .5; K = [k[:] for k in fix.keep(n, P[n])]; R = [K[0]]
    for k in K[1:]:
        p = R[-1]; g = k[0] - p[1]; q = max(max(lev(l, p[1]*F-.3), lev(l, k[0]*F)) for l in X); both = [l for l in X for f in (p[1], k[0]) if v(l, f*F-.06) and v(l, f*F+.03)]
        if (n, p[1]) in fix.CLOSE or g < 175 and (q > -33 or both) and (n, p[1]) not in fix.OPEN: print(f'close {n} {p[1]}-{k[0]} {g*F:.1f}s level {q:.0f} speech {both}'); back += g; p[1] = k[1]; p[2] = p[2] if p[2] == k[2] else p[2] + '; ' + k[2]
        else: print(f'   cut {n} {p[1]}-{k[0]} {g*F:.1f}s level {q:.0f}{" SPEECH " + ",".join(both) if both else ""}'); R.append(k)
    for i, k in enumerate(R): O.append((e, *k, 0 if i == 0 else .3, 0 if i == len(R)-1 else .15, D if i == 0 and n != '19' else 0, D if i == len(R)-1 and n != '30' else 0))
O = [fix.seg(s) for s in O]
S = [(19, 0, 2662, 'Opening', 0, 0, 0, 0)] + O + [(30, *fix.CARD, 'To Be Continued', 2.1, 0, 0, 0)]
print('put back', round(back*F, 1), 's; pieces', len(S), 'minutes', round(sum(s[2]-s[1] for s in S)*F/60, 2))
t = open('build_ba.py').read(); i = t.index('SEGS = [\n') + 9; j = t.index('\n]\nFR'); open('build_ba.py', 'w').write(t[:i] + '\n'.join('    ' + repr(s) + ',' for s in S) + t[j:])
