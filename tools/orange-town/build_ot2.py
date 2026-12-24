"""Orange Town = manga ch. 8 to 21, from anime eps 4 to 8. One edit, two versions (Sub, Dub), made with ../arc-kit/dual.py.
Cut because the chapters don't have it or it plays twice: Shanks flashback of ep 4 (it is in Romance Dawn), replayed Shanks shots of ep 7,
recaps, title cards, eyecatches, previews, ending song, Usopp teaser of ep 8."""
W = '/home/user/work/ot2'; NAME = 'CanonPiece_Orange_Town'; TITLE = 'CanonPiece Orange Town'; FD = 1001 / 24000; SPF = 2002; SR = 48000; DIP = .35
SRCS = {e: f'{W}/src/d{e}.mkv' for e in range(4, 9)}; SUBS = {e: f'{W}/subs/{e}.4.ass' for e in SRCS}; LATE = {e: 0. for e in SRCS}
GAIN = {'j': {4: -2.5, 5: -1.6, 6: -.9, 7: -1.9, 8: -1.4, 'op': -.6}, 'e': {4: 5.9, 5: 5.9, 6: 5.7, 7: 5.5, 8: 6.5, 'op': 6.1}}
CARD = (8, 32920, 32992); HOLD = 48
# (episode, start, end, label, s of sound before, s after, fade in, fade out)
SEGS = [
    (4, 0, 2662, 'Opening', 0, 0, 0, 0),
    (4, 2662, 5612, 'Nami robs the pirates', 0, .5, 0, 0),
    (4, 5835, 7318, 'Adrift', .3, .5, 0, DIP),
    (4, 27490, 32900, 'Adrift', 0, .5, DIP, 0),
    (5, 3604, 16146, 'Nami and Luffy', .3, .5, 0, 0),
    (5, 16495, 19613, 'Nami and Luffy', .4, 0, 0, DIP),
    (5, 19961, 32793, 'Buggy', 0, .5, DIP, 0),
    (6, 3576, 4972, 'Escape', .3, .5, 0, 0),
    (6, 5214, 19134, 'Chouchou', .3, 0, 0, DIP),
    (6, 19482, 24335, 'Pet shop burns', 0, .5, DIP, 0),
    (6, 24440, 25586, 'Pet shop burns', .4, .5, 0, 0),
    (6, 25777, 32880, 'Pet shop burns', .4, .5, 0, 0),
    (7, 4054, 17934, 'Buggy pirates', .3, 0, 0, DIP),
    (7, 18330, 29146, 'Zoro and Cabaji', 0, .5, DIP, 0),
    (7, 30149, 32905, 'The hat', .3, .5, 0, 0),
    (8, 3411, 14051, 'Buggy and Shanks', .3, 0, 0, DIP),
    (8, 14399, 32761, 'Buggy falls', 0, .5, DIP, 0),
    (8, 32920, 32992, 'To Be Continued', 0, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
