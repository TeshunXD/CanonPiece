"""Gaimon Special = manga ch. 22 (plus the flag scene), anime ep 18. Sub and Dub from one edit (../arc-kit/dual.py).
Cut: title card, eyecatch, ending song, preview. The two source MP4s hold the same picture; Japanese sound moved +236.9 ms, English +219.25 ms (same rule as Syrup Village)."""
W = '/home/user/work/gs'; NAME = 'CanonPiece_Gaimon_Special'; TITLE = 'CanonPiece Gaimon Special'
SRCS = {18: f'{W}/src/sub.mp4'}; SUBS = {18: f'{W}/subs/18.full.ass'}
GAIN = {'j': {18: -1.2, 'op': 0.5}, 'e': {18: 5.5, 'op': 5.9}}
CARD = (18, 32921, 32992); HOLD = 48
SEGS = [
    (18, 0, 2662, 'Opening', 0, 0, 0, 0),
    (18, 2662, 5860, 'The flag', 0, 0.1, 0, 0),
    (18, 6135, 16088, 'Island of rare animals', 0.1, 0, 0, 0.35),
    (18, 16438, 32921, 'Gaimon', 0, 0.1, 0.35, 0),
    (18, 32921, 32992, 'To Be Continued', 0, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
