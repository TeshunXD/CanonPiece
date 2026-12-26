"""opnotes.py: adds what One Pace kept around every noted join (ref.tsv from ../arc-kit/opref.py) to W/notes/NN.txt, and compares the lengths of both cuts per scene block."""
import build_wn1 as B, notesheet as N
F = 1001 / 24000; R = [l.split('\t') for l in open('/home/user/work/op/ref.tsv')]; R = [(r[0], float(r[1]), float(r[2]), int(r[3]), int(r[4]), int(r[5]), int(r[6])) for r in R]
def around(e, a, b):
    """One Pace's kept runs of episode e touching a..b, and what they removed between neighbours"""
    P = [r for r in R if r[3] == e]; o = []; Z = sorted(P, key=lambda r: (r[0], r[1]))
    for i, r in enumerate(Z):
        if r[5] >= a and r[4] <= b: o.append(f'    kept with speech {r[4]}-{r[5]}')
        if i + 1 < len(Z) and Z[i + 1][0] == r[0] and Z[i + 1][4] >= r[5] - 5 and r[5] < b and Z[i + 1][4] > a:
            n = Z[i + 1]; g = n[1] - r[2]; s = (n[4] - r[5]) * F; o.append(f'    between {r[5]} and {n[4]} ({s:.1f} s in the episode) their cut runs {g:.1f} s: ' + (f'about {s - g:.1f} s removed' if s - g > .3 else 'nothing removed'))
    return o
if __name__ == '__main__':
    for k, l, near in N.Q:
        f = f'{B.W}/notes/{k:02d}.txt'; t = open(f).read().split('ONE PACE')[0].rstrip('\n'); o = []
        for i in near:
            A, C = B.SEGS[i], B.SEGS[i + 1]
            for e, a, b in ([(A[0], A[2] - 150, C[1] + 150)] if A[0] == C[0] and 0 < C[1] - A[2] < 6000 else [(A[0], A[2] - 150, A[2] + 150), (C[0], C[1] - 150, C[1] + 150)]): o += [f'  join #{i+1}, ep {e} {a}..{b}'] + (around(e, a, b) or ['    no matched lines here (no speech, or they left this part out)'])
        open(f, 'w').write(t + '\nONE PACE at the same place\n' + '\n'.join(o) + '\n')
