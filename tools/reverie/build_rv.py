"""Reverie = manga ch. 903 to 908, from anime eps 878 to 889. Sub and Dub from one edit (../arc-kit/dual.py)."""
W = '/home/user/work/rv'; NAME = 'CanonPiece_Reverie'; TITLE = 'CanonPiece Reverie'; CROP = 'null'; LATE = 1
EPS = range(878, 890); SRCS = {e: f'{W}/src/{e}.mkv' for e in EPS}; SUBS = {e: f'{W}/subs/{e}.ass' for e in EPS}
GAIN = {'j': {878: -2.0, 879: -1.2, 880: -1.5, 881: -1.7, 882: -1.7, 883: -0.6, 884: -2.4, 885: -1.3, 886: -3.2, 887: -2.0, 888: -1.3, 889: -1.4, 'op': -3.0},
        'e': {878: 0.2, 879: 1.0, 880: 0.9, 881: 0.1, 882: 0.4, 883: 2.2, 884: 0.6, 885: 2.4, 886: -0.1, 887: -0.3, 888: 1.7, 889: 1.4, 'op': -3.0}}
CARD = (889, 33089, 33209); HOLD = 0
SEGS = [
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
