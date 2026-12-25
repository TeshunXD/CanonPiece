"""merge.py: planned keep lists -> SEGS. A short gap (under 130 frames) in loud wordless sound is closed again: a music jump is worse than 3 slow seconds."""
import json, numpy as np
W = '/home/user/work/rv'; F = 1001 / 24000; SR = 48000; O = []; back = 0
for e in range(878, 890):
    K = [k[:] for k in json.load(open(f'{W}/plan/{e}.json'))['keep']]; X = {l: np.load(f'{W}/s_{l}{e}.npy', mmap_mode='r')[2002:] for l in ('jpn', 'eng')}; V = {l: np.load(f'{W}/v{l[0]}{e}.npy')[1:] for l in X}
    def lev(l, t): x = np.asarray(X[l][int(t*SR):int((t+.3)*SR)], np.float64); return 20*np.log10(np.sqrt((x**2).mean())+1e-6)
    R = [K[0]]
    for k in K[1:]:
        p = R[-1]; g = k[0] - p[1]; q = max(max(lev(l, p[1]*F-.3), lev(l, k[0]*F)) for l in X); talk = any(V[l][int((f*F+d)/.032)] > .5 for l in V for f in (p[1], k[0]) for d in (-.06, .03) )
        both = any(V[l][int((f*F-.06)/.032)] > .5 and V[l][int((f*F+.03)/.032)] > .5 for l in V for f in (p[1], k[0]))
        if g < 175 and (q > -33 or both): print(f'close {e} {p[1]}-{k[0]} {g*F:.1f}s level {q:.0f} speech {both}'); back += g; p[1] = k[1]
        else:
            print(f'   cut {e} {p[1]}-{k[0]} {g*F:.1f}s level {q:.0f}{" SPEECH RUNS OVER" if both else ""}'); R.append(k)
    O += [[e, *k] for k in R]
print('put back', round(back*F, 1), 's; pieces', len(O), 'total min', round(sum(o[2]-o[1] for o in O)*F/60, 2)); json.dump(O, open(f'{W}/plan/segs.json', 'w'))
import sys; sys.path.insert(0, "."); from fix import fix; O = fix(O); print("after fixes", len(O), round(sum(o[2]-o[1] for o in O)*F/60, 2))
D = .35; EYE = set(); last = {}; first = {}
for o in O: last[o[0]] = o[2]; first.setdefault(o[0], o[1])
for e in (878, 879, 880, 881, 882, 883, 884, 885, 886, 887, 888): EYE.add((e, last[e]))
S = [(878, 0, 3596, 'Opening', 0, 0, 0, 0)]; dip = False
for i, (e, a, b, lab) in enumerate(O):
    n = (e, b) in EYE; S.append((e, a, b, lab, 0 if dip else .3, 0 if n else .15, D if dip and i else 0, D if n else 0)); dip = n
S = [(*s[:7], .36) if s[:3:2] == (878, 32334) else (*s[:5], -.07, *s[6:]) if s[:3:2] == (879, 8912) else (*s[:6], .36, s[7]) if s[:2] == (889, 25439) else s for s in S]
S.append((889, 33089, 33209, 'To Be Continued', 0, 0, 0, 0))
t = open('build_rv.py').read(); i = t.index('SEGS = [\n') + 9; j = t.index('\n]\nFR'); open('build_rv.py', 'w').write(t[:i] + '\n'.join('    ' + repr(s) + ',' for s in S) + t[j:]); print(len(S), 'pieces')
