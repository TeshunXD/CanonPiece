"""Wano Act 1, Part 2 = manga ch. 919 to 924, from anime eps 909-916. Sub and Dub from one cut (../arc-kit/dual.py).
plan.txt: EP|START|END|label|cuts (decoded frames; 'd' after a cut or 'D' after START/END = a dip there). trims.txt: EP A B small trims.
Ep 912's Japanese track is 6.989 s early in the source file: its s_jpn912.npy / a912.f32 were given 6.9889 s of silence in front (redo that if prep runs again).
The opening is ep 892's, as in Part 1."""
import os
W = '/home/user/work/w2'; NAME = 'CanonPiece_Wano_Act_1_Part_2'; TITLE = 'CanonPiece Wano Act 1 Part 2'; CROP = 'null'; LATE = 1; OFF = {}; LANGS = 'je'
EPS = [909, 910, 911, 912, 913, 914, 915, 916]; SRCS = {e: f'{W}/src/{e}.mkv' for e in [892] + EPS}; SUBS = {e: f'{W}/subs/{e}.ass' for e in [892] + EPS}
RMS = {909: -22.77, 910: -21.45, 911: -22.54, 912: -20.43, 913: -19.51, 914: -19.94, 915: -19.47, 916: -22.35, 892: -22.22}
RMSE = {909: -28.95, 910: -27.8, 911: -27.56, 912: -25.64, 913: -25.68, 914: -26.57, 915: -24.19, 916: -27.16, 892: -28.83}
CARD = (916, 33322, 33394); HOLD = 48; I, O = .3, .15; D = .35; SHORT = 34
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: [l.split('#')[0].strip() for l in (open(f'{H}/{n}') if os.path.exists(f'{H}/{n}') else ()) if l.split('#')[0].strip()]
TRIMS = [tuple(map(int, l.split()[:3])) for l in rd('trims.txt')]; RESTORE = {tuple(map(int, l.split())) for l in rd('restore.txt')}
def merged(ep, a, b, C):
    C = sorted(C + [(x, y, False) for e, x, y in TRIMS if e == ep and a < x and y < b]); K = []
    for x, y, d in C:
        if K and x - K[-1][1] < SHORT: K[-1] = (K[-1][0], max(y, K[-1][1]), d or K[-1][2])
        else: K.append((x, y, d))
    return [k for k in K if (ep, *k[:2]) not in RESTORE]
SEGS = [(892, 0, 3131, 'Opening', 0, 0, 0, 0)]
for l in rd('plan.txt'):
    ep, a, b, lab, cuts = l.split('|'); ep = int(ep); fi, fo = D * a.endswith('D'), D * b.endswith('D'); a, b = int(a.rstrip('D')), int(b.rstrip('D')); prev, f = a, fi
    C = merged(ep, a, b, [(*map(int, c.rstrip('d').split('-')), c[-1] == 'd') for c in cuts.split()])
    for x, y, d in C + [(b, None, None)]:
        end = y is None; assert x > prev, (ep, x, prev)
        SEGS.append((ep, prev, x, lab, 0 if f else I, 0 if (fo if end else d) else O, f, fo if end else D * d)); prev, f = y, D * bool(d)
SEGS.append((*CARD, 'To Be Continued', 0, 0, 0, 0))
GAIN = {'j': {**{e: round(-24.4 - v, 1) for e, v in RMS.items()}, 'op': -3.0}, 'e': {**{e: round(-24.4 - v, 1) for e, v in RMSE.items()}, 'op': 1.6}}
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
OPENC = '8,54'
